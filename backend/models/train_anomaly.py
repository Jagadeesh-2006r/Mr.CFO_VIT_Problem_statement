import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib

# =========================
# CONFIG
# =========================
OUTLIER_CONTAMINATION = 0.05  # 5% anomalies
ROLLING_WINDOW = 3            # days for moving avg/std to detect trend anomalies
RS_CURRENCY = "₹"

# =========================
# 1) LOAD DATA
# =========================
sales = pd.read_json("sales.json")
purchases = pd.read_json("purchases.json")

sales["date"] = pd.to_datetime(sales["purchaseDate"])
purchases["date"] = pd.to_datetime(purchases["purchaseDate"])

# =========================
# 2) AGGREGATE DAILY PROFIT
# =========================
revenue_df = sales.copy()
purchases_grouped = purchases.groupby("date", as_index=False)["totalAmount"].sum().rename(columns={"totalAmount": "cost"})
revenue_grouped = revenue_df.groupby("date", as_index=False)["totalAmount"].sum().rename(columns={"totalAmount": "revenue"})

profit_df = revenue_grouped.merge(purchases_grouped, on="date", how="left")
profit_df["cost"] = profit_df["cost"].fillna(0.0)
profit_df["profit"] = profit_df["revenue"] - profit_df["cost"]
profit_df = profit_df.sort_values("date")

# =========================
# 3) FEATURE ENGINEERING
# =========================
profit_df["profit_delta"] = profit_df["profit"].diff().fillna(0.0)
profit_df["profit_pct_change"] = profit_df["profit_delta"] / (profit_df["profit"].shift(1).replace(0, np.nan)).fillna(1.0) * 100

# Rolling statistics
profit_df["profit_roll_mean"] = profit_df["profit"].rolling(ROLLING_WINDOW).mean()
profit_df["profit_roll_std"] = profit_df["profit"].rolling(ROLLING_WINDOW).std().fillna(0.0)
profit_df["z_score"] = (profit_df["profit"] - profit_df["profit_roll_mean"]) / (profit_df["profit_roll_std"].replace(0, 1))

# Multi-day trend flags
profit_df["consecutive_drop"] = (profit_df["profit_delta"] < 0).astype(int)
profit_df["consecutive_rise"] = (profit_df["profit_delta"] > 0).astype(int)

# =========================
# 4) ISOLATION FOREST ANOMALY DETECTION
# =========================
features = profit_df[["profit", "profit_delta", "profit_pct_change", "z_score"]].fillna(0.0)
model = IsolationForest(contamination=OUTLIER_CONTAMINATION, random_state=42)
profit_df["anomaly_flag"] = model.fit_predict(features)  # -1 anomaly, 1 normal

# =========================
# 5) LABEL ANOMALIES INTELLIGENTLY
# =========================
def label_anomaly(row):
    if row["anomaly_flag"] == -1:
        if row["profit_delta"] > 0 and row["z_score"] > 2:
            return "Sudden Profit Surge"
        elif row["profit_delta"] < 0 and row["z_score"] < -2:
            return "Sudden Loss Spike"
        elif row["consecutive_drop"] == 1:
            return "Prolonged Profit Drop"
        elif row["consecutive_rise"] == 1:
            return "Prolonged Profit Increase"
        else:
            return "Anomaly (Unclassified)"
    return "Normal"

profit_df["anomaly"] = profit_df.apply(label_anomaly, axis=1)

# =========================
# 6) SAVE TRAINING DATA
# =========================
profit_df.to_csv("advanced_anomaly_training.csv", index=False)
joblib.dump(model, "advanced_anomaly_model.pkl")

# =========================
# 7) SUMMARY
# =========================
summary = {
    "total_points": len(profit_df),
    "sudden_profit_surges": int((profit_df["anomaly"] == "Sudden Profit Surge").sum()),
    "sudden_loss_spikes": int((profit_df["anomaly"] == "Sudden Loss Spike").sum()),
    "prolonged_profit_drop": int((profit_df["anomaly"] == "Prolonged Profit Drop").sum()),
    "prolonged_profit_increase": int((profit_df["anomaly"] == "Prolonged Profit Increase").sum())
}
pd.Series(summary).to_json("advanced_anomaly_summary.json", orient="values")

print("✅ Advanced anomaly dataset saved to advanced_anomaly_training.csv")
print("⚠️ Summary:", summary)
