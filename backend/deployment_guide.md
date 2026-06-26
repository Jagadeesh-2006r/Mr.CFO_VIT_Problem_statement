# AWS Textile Boutique Backend Deployment Guide

## Architecture Overview
- **Backend**: Flask API on AWS EC2/Lambda
- **Database**: DynamoDB (NoSQL)
- **Storage**: S3 for receipts/images
- **Authentication**: JWT tokens
- **Analytics**: Real-time charts and dashboards

## AWS Services Used
1. **DynamoDB**: User data, expenses, sales, inventory
2. **S3**: Receipt storage, image uploads
3. **EC2/Lambda**: API hosting
4. **CloudWatch**: Monitoring and logs

## Deployment Steps

### 1. Setup AWS Credentials
```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Default region: us-east-1
```

### 2. Create Infrastructure
```bash
python aws_infrastructure.py
```

### 3. Deploy to EC2
```bash
# Launch EC2 instance (t3.micro for free tier)
# Install dependencies
sudo yum update -y
sudo yum install python3 pip3 -y
pip3 install -r requirements.txt

# Run application
python3 aws_textile_backend.py
```

### 4. Deploy to Lambda (Serverless)
```bash
# Install serverless framework
npm install -g serverless
serverless deploy
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login

### Expenses
- `POST /api/expenses` - Add expense
- `GET /api/expenses` - Get all expenses
- `PUT /api/expenses/<id>` - Update expense
- `DELETE /api/expenses/<id>` - Delete expense

### Sales
- `POST /api/sales` - Add sale
- `GET /api/sales` - Get all sales

### Analytics
- `GET /api/analytics/expense-chart` - Expense pie/line charts
- `GET /api/analytics/income-chart` - Income pie/line charts
- `GET /api/analytics/dashboard` - Complete dashboard data

### Inventory
- `POST /api/inventory` - Add inventory item
- `GET /api/inventory` - Get inventory

## Chart Data Format

### Pie Chart Response
```json
{
  "pie_chart": {
    "labels": ["Fabric", "Labor", "Utilities"],
    "data": [5000, 3000, 1500]
  }
}
```

### Line Chart Response
```json
{
  "line_chart": {
    "labels": ["2024-01", "2024-02", "2024-03"],
    "data": [15000, 18000, 22000]
  }
}
```

### Dashboard Response
```json
{
  "total_income": 50000,
  "total_expenses": 30000,
  "profit": 20000,
  "monthly_income": 8000,
  "monthly_expenses": 5000,
  "monthly_profit": 3000
}
```

## Security Features
- JWT authentication
- Password hashing with bcrypt
- User-specific data isolation
- AWS IAM roles and policies

## Monitoring
- CloudWatch logs for API calls
- DynamoDB metrics
- S3 access logs
- Custom business metrics

## Cost Optimization
- DynamoDB on-demand pricing
- S3 lifecycle policies
- EC2 auto-scaling
- Lambda pay-per-use model