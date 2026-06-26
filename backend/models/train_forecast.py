import pandas as pd
from prophet import Prophet
import joblib
import numpy as np

# =========================
# CONFIG (tune freely)
# =========================
EXPECTED_MARGIN_PCT = 25.0             # Target profit % on revenue
SAFE_REINVEST_MULT = 0.40              # Portion of excess profit to safely reinvest
AGGR_REINVEST_MULT = 0.70              # Portion of excess profit for aggressive growth
MARKETING_EFFICIENCY = 0.20            # Assumed profit yield of targeted marketing/investment (₹1 invest -> ₹0.20 profit)
MIN_ROWS_FOR_MODEL = 7                 # Prophet needs at least a handful of points
RS_CURRENCY = "₹"                      # Currency symbol

# =========================
# 1) LOAD & VALIDATE
# =========================
sales = pd.read_json("sales.json")
purchases = pd.read_json("purchases.json")

for df, name in [(sales, "sales.json"), (purchases, "purchases.json")]:
    if "date" not in df.columns:
        raise ValueError(f"`date` column missing in {name}")
sales["date"] = pd.to_datetime(sales["date"])
purchases["date"] = pd.to_datetime(purchases["date"])

# Ensure expected columns
sales_cols = {"transaction_type", "product_category", "amount"}
purch_cols = {"product_category", "cost"}
missing_sales = sales_cols - set(sales.columns)
missing_purch = purch_cols - set(purchases.columns)
if missing_sales:
    raise ValueError(f"Missing column(s) in sales.json: {missing_sales}")
if missing_purch:
    raise ValueError(f"Missing column(s) in purchases.json: {missing_purch}")

# =========================
# 2) REVENUE CORE
# =========================
revenue_df = sales[sales["transaction_type"].str.lower() == "sale"].copy()
daily_revenue = revenue_df.groupby("date", as_index=False)["amount"].sum()
monthly_revenue = (revenue_df
                   .groupby(revenue_df["date"].dt.to_period("M"))["amount"]
                   .sum()
                   .reset_index())
monthly_revenue["date"] = monthly_revenue["date"].astype(str)

category_revenue = (revenue_df
                    .groupby("product_category", as_index=False)["amount"]
                    .sum()
                    .sort_values("amount", ascending=False))

# =========================
# 3) PROFIT CORE
# =========================
purchases_grouped = (purchases
                     .groupby(["date", "product_category"], as_index=False)["cost"]
                     .sum())
revenue_grouped = (revenue_df
                   .groupby(["date", "product_category"], as_index=False)["amount"]
                   .sum())

profit_df = revenue_grouped.merge(
    purchases_grouped,
    on=["date", "product_category"],
    how="left"
)
profit_df["cost"] = profit_df["cost"].fillna(0.0)
profit_df["profit"] = profit_df["amount"] - profit_df["cost"]

total_revenue = float(profit_df["amount"].sum())
total_cost = float(profit_df["cost"].sum())
total_profit = float(profit_df["profit"].sum())
profit_pct = (total_profit / total_revenue * 100.0) if total_revenue > 0 else 0.0

# =========================
# 4) CATEGORY‑LEVEL MARGINS
# =========================
category_profit = (profit_df
                   .groupby("product_category", as_index=False)[["amount", "cost", "profit"]]
                   .sum())
category_profit["profit_percent"] = np.where(
    category_profit["amount"] > 0,
    category_profit["profit"] / category_profit["amount"] * 100.0,
    0.0
)

# Rankers
top3_profit = category_profit.sort_values("profit", ascending=False).head(3)
bottom3_profit = category_profit.sort_values("profit", ascending=True).head(3)

# =========================
# 5) SEASONAL / MONTHLY TRENDS
# =========================
monthly_trends = (revenue_df
                  .assign(month=revenue_df["date"].dt.month)
                  .groupby(["month", "product_category"], as_index=False)["amount"]
                  .sum()
                  .sort_values(["product_category", "amount"], ascending=[True, False]))

# Helpful: per category best/worst months
best_months = (monthly_trends
               .sort_values(["product_category", "amount"], ascending=[True, False])
               .groupby("product_category", as_index=False).first()
               .rename(columns={"month": "best_month", "amount": "best_month_amount"}))

worst_months = (monthly_trends
                .sort_values(["product_category", "amount"], ascending=[True, True])
                .groupby("product_category", as_index=False).first()
                .rename(columns={"month": "worst_month", "amount": "worst_month_amount"}))

category_seasonality = category_profit.merge(best_months, on="product_category", how="left") \
                                      .merge(worst_months, on="product_category", how="left")

# =========================
# 6) ALERTS & INVESTMENT PLANNER
# =========================
def alert_band(p):
    if p >= 30:
        return "GREEN (Aggressive OK) ✅"
    if p >= 20:
        return "YELLOW (Balanced) ⚠️"
    return "RED (Protect Margin) ❌"

status_sign = "+" if profit_pct >= EXPECTED_MARGIN_PCT else "-"
overall_alert = f"{status_sign} {alert_band(profit_pct)} — Current Margin: {profit_pct:.2f}% | Target: {EXPECTED_MARGIN_PCT:.2f}%"

tips = {"status": overall_alert}

if profit_pct >= EXPECTED_MARGIN_PCT:
    # Excess profit above target
    target_profit_amt = EXPECTED_MARGIN_PCT / 100.0 * total_revenue
    excess_profit = max(0.0, total_profit - target_profit_amt)
    invest_safe = excess_profit * SAFE_REINVEST_MULT
    invest_aggr = excess_profit * AGGR_REINVEST_MULT

    # Allocate by category share of profit (avoids overfunding weak lines)
    prof_shares = category_profit.copy()
    total_prof_pos = float(prof_shares["profit"].clip(lower=0).sum()) or 1.0
    prof_shares["alloc_share"] = prof_shares["profit"].clip(lower=0) / total_prof_pos
    prof_shares["safe_alloc"] = prof_shares["alloc_share"] * invest_safe
    prof_shares["aggr_alloc"] = prof_shares["alloc_share"] * invest_aggr

    tips.update({
        "excess_profit": f"{RS_CURRENCY}{excess_profit:,.2f}",
        "investment_safe": f"Reinvest {RS_CURRENCY}{invest_safe:,.2f} (steady growth)",
        "investment_aggressive": f"Reinvest {RS_CURRENCY}{invest_aggr:,.2f} (rapid expansion)",
        "focus_summary": f"Expand winning SKUs; top category: {top3_profit.iloc[0]['product_category'] if len(top3_profit)>0 else 'N/A'}"
    })

    category_invest_plan = prof_shares[["product_category", "safe_alloc", "aggr_alloc"]]
else:
    # Gap to target: how much more profit we need
    target_profit_amt = EXPECTED_MARGIN_PCT / 100.0 * total_revenue
    profit_gap = max(0.0, target_profit_amt - total_profit)

    # If we plan to invest X and expect MARKETING_EFFICIENCY profit/₹, required invest:
    # X * MARKETING_EFFICIENCY = profit_gap  =>  X = profit_gap / MARKETING_EFFICIENCY
    recommended_invest = profit_gap / MARKETING_EFFICIENCY if MARKETING_EFFICIENCY > 0 else 0.0

    # Revenue needed to hit target given current costs:
    # Let R be required revenue; desired profit = R * (target%) = R*t
    # Current cost C is fixed baseline, but cost will rise with R. For simplicity assume same cost ratio as now.
    cost_ratio = (total_cost / total_revenue) if total_revenue > 0 else 0.0
    target_margin = EXPECTED_MARGIN_PCT / 100.0
    # Profit = R*(1 - cost_ratio) ; set equal to R*target_margin => if margin structure < target, need uplift
    # For actionable guidance, compute required additional revenue to close profit gap at current realized margin:
    realized_margin = (total_profit / total_revenue) if total_revenue > 0 else 0.0
    addl_revenue_needed = (profit_gap / realized_margin) if realized_margin > 0 else float("inf")

    tips.update({
        "profit_gap_to_target": f"{RS_CURRENCY}{profit_gap:,.2f}",
        "recommended_invest": f"{RS_CURRENCY}{recommended_invest:,.2f} (assumes {MARKETING_EFFICIENCY*100:.0f}% profit yield)",
        "additional_revenue_needed": f"{RS_CURRENCY}{addl_revenue_needed:,.2f} at current margin",
        "focus_summary": f"Fix weakest lines first; key drag: {bottom3_profit.iloc[0]['product_category'] if len(bottom3_profit)>0 else 'N/A'}"
    })

    # Allocate investment toward bottom categories proportional to their revenue shortfall
    bottom = bottom3_profit.copy()
    bot_weight = float(bottom["amount"].sum()) or 1.0
    bottom["alloc_share"] = bottom["amount"] / bot_weight
    bottom["recommended_alloc"] = bottom["alloc_share"] * recommended_invest
    category_invest_plan = bottom[["product_category", "recommended_alloc"]]

# =========================
# 7) PLAYBOOK (DATA‑DRIVEN ACTIONS)
# =========================
def action_pack(row):
    cat = row["product_category"]
    m = row.get("profit_percent", 0.0)
    best_m = int(row.get("best_month", 0)) if not pd.isna(row.get("best_month", np.nan)) else None
    worst_m = int(row.get("worst_month", 0)) if not pd.isna(row.get("worst_month", np.nan)) else None

    acts = []
    if m >= EXPECTED_MARGIN_PCT:
        acts.append(f"✅ {cat}: Maintain pricing; scale inventory before month {best_m} (seasonal peak).")
        acts.append(f"✅ {cat}: Run lookalike ads and influencer collabs 10–14 days before peak.")
        acts.append(f"✅ {cat}: Bundle premium accessories to lift AOV by 10–15%.")
    else:
        acts.append(f"❌ {cat}: Improve margin — revisit supplier terms or raise price by 3–5% with value add.")
        acts.append(f"❌ {cat}: Clearance on slow SKUs in month {worst_m}; recycle cash to winners.")
        acts.append(f"❌ {cat}: Launch targeted promos (BOGO/combos); aim +{EXPECTED_MARGIN_PCT - m:.1f}pp margin delta.")

    return {"product_category": cat, "actions": acts}

per_category_actions = [
    action_pack(r._asdict() if hasattr(r, "_asdict") else r)
    for _, r in category_seasonality.iterrows()
]

# =========================
# 8) FORECAST (TOTAL PROFIT)
# =========================
profit_ts = (profit_df.groupby("date", as_index=False)["profit"].sum()
             .rename(columns={"date": "ds", "profit": "y"}))
forecast_meta = {"model_saved": False, "note": ""}

if len(profit_ts) >= MIN_ROWS_FOR_MODEL and profit_ts["y"].abs().sum() > 0:
    m = Prophet()
    m.fit(profit_ts)
    joblib.dump(m, "boutique_forecast_model.pkl")
    forecast_meta["model_saved"] = True
    forecast_meta["note"] = "Prophet model trained on daily profit and saved as boutique_forecast_model.pkl"
else:
    forecast_meta["note"] = "Not enough data to train Prophet (need more daily points)."

# =========================
# 9) JSON OUTPUT (single file)
# =========================
# Category investment plan -> clean names
if "safe_alloc" in category_invest_plan.columns or "aggr_alloc" in category_invest_plan.columns:
    category_invest_plan = category_invest_plan.rename(columns={
        "safe_alloc": "safe_invest",
        "aggr_alloc": "aggressive_invest"
    })

analysis = {
    "kpis": {
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "profit_percent": profit_pct,
        "target_profit_percent": EXPECTED_MARGIN_PCT,
        "status": tips["status"]
    },
    "daily_revenue": daily_revenue.to_dict(orient="records"),
    "monthly_revenue": monthly_revenue.to_dict(orient="records"),
    "category_revenue": category_revenue.to_dict(orient="records"),
    "profit_analysis": profit_df.to_dict(orient="records"),
    "category_profit": category_profit.sort_values("profit", ascending=False).to_dict(orient="records"),
    "category_seasonality": category_seasonality.to_dict(orient="records"),
    "investment_tips": tips,
    "category_investment_plan": category_invest_plan.to_dict(orient="records"),
    "per_category_actions": per_category_actions,
    "monthly_trends": monthly_trends.to_dict(orient="records"),
    "forecast": forecast_meta
}

pd.Series(analysis).to_json("boutique_analysis.json", orient="values", date_format="iso")

print("✅ Advanced, decision‑grade boutique analysis saved to boutique_analysis.json")
print("ℹ️  Status:", tips["status"])
