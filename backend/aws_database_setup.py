import boto3
import json
from datetime import datetime

class AWSTextileDatabase:
    """AWS Cloud Database Setup for Textile Boutique"""
    
    def __init__(self, region='us-east-1'):
        self.dynamodb = boto3.resource('dynamodb', region_name=region)
        self.client = boto3.client('dynamodb', region_name=region)
        
    def create_all_tables(self):
        """Create all required DynamoDB tables"""
        
        tables_config = [
            {
                'TableName': 'TextileUsers',
                'KeySchema': [
                    {'AttributeName': 'user_id', 'KeyType': 'HASH'}
                ],
                'AttributeDefinitions': [
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'email', 'AttributeType': 'S'}
                ],
                'GlobalSecondaryIndexes': [
                    {
                        'IndexName': 'EmailIndex',
                        'KeySchema': [{'AttributeName': 'email', 'KeyType': 'HASH'}],
                        'Projection': {'ProjectionType': 'ALL'}
                    }
                ],
                'BillingMode': 'PAY_PER_REQUEST'
            },
            {
                'TableName': 'TextileExpenses',
                'KeySchema': [
                    {'AttributeName': 'expense_id', 'KeyType': 'HASH'}
                ],
                'AttributeDefinitions': [
                    {'AttributeName': 'expense_id', 'AttributeType': 'S'},
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'date', 'AttributeType': 'S'}
                ],
                'GlobalSecondaryIndexes': [
                    {
                        'IndexName': 'UserDateIndex',
                        'KeySchema': [
                            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
                            {'AttributeName': 'date', 'KeyType': 'RANGE'}
                        ],
                        'Projection': {'ProjectionType': 'ALL'}
                    }
                ],
                'BillingMode': 'PAY_PER_REQUEST'
            },
            {
                'TableName': 'TextileSales',
                'KeySchema': [
                    {'AttributeName': 'sale_id', 'KeyType': 'HASH'}
                ],
                'AttributeDefinitions': [
                    {'AttributeName': 'sale_id', 'AttributeType': 'S'},
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'date', 'AttributeType': 'S'}
                ],
                'GlobalSecondaryIndexes': [
                    {
                        'IndexName': 'UserDateIndex',
                        'KeySchema': [
                            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
                            {'AttributeName': 'date', 'KeyType': 'RANGE'}
                        ],
                        'Projection': {'ProjectionType': 'ALL'}
                    }
                ],
                'BillingMode': 'PAY_PER_REQUEST'
            },
            {
                'TableName': 'TextileInventory',
                'KeySchema': [
                    {'AttributeName': 'item_id', 'KeyType': 'HASH'}
                ],
                'AttributeDefinitions': [
                    {'AttributeName': 'item_id', 'AttributeType': 'S'},
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'category', 'AttributeType': 'S'}
                ],
                'GlobalSecondaryIndexes': [
                    {
                        'IndexName': 'UserCategoryIndex',
                        'KeySchema': [
                            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
                            {'AttributeName': 'category', 'KeyType': 'RANGE'}
                        ],
                        'Projection': {'ProjectionType': 'ALL'}
                    }
                ],
                'BillingMode': 'PAY_PER_REQUEST'
            },
            {
                'TableName': 'TextileCustomers',
                'KeySchema': [
                    {'AttributeName': 'customer_id', 'KeyType': 'HASH'}
                ],
                'AttributeDefinitions': [
                    {'AttributeName': 'customer_id', 'AttributeType': 'S'},
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'phone', 'AttributeType': 'S'}
                ],
                'GlobalSecondaryIndexes': [
                    {
                        'IndexName': 'UserPhoneIndex',
                        'KeySchema': [
                            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
                            {'AttributeName': 'phone', 'KeyType': 'RANGE'}
                        ],
                        'Projection': {'ProjectionType': 'ALL'}
                    }
                ],
                'BillingMode': 'PAY_PER_REQUEST'
            },
            {
                'TableName': 'TextileReports',
                'KeySchema': [
                    {'AttributeName': 'report_id', 'KeyType': 'HASH'}
                ],
                'AttributeDefinitions': [
                    {'AttributeName': 'report_id', 'AttributeType': 'S'},
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'report_type', 'AttributeType': 'S'}
                ],
                'GlobalSecondaryIndexes': [
                    {
                        'IndexName': 'UserTypeIndex',
                        'KeySchema': [
                            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
                            {'AttributeName': 'report_type', 'KeyType': 'RANGE'}
                        ],
                        'Projection': {'ProjectionType': 'ALL'}
                    }
                ],
                'BillingMode': 'PAY_PER_REQUEST'
            }
        ]
        
        for table_config in tables_config:
            try:
                table = self.client.create_table(**table_config)
                print(f"✅ Created table: {table_config['TableName']}")
                
                # Wait for table to be active
                waiter = self.client.get_waiter('table_exists')
                waiter.wait(TableName=table_config['TableName'])
                
            except self.client.exceptions.ResourceInUseException:
                print(f"⚠️  Table {table_config['TableName']} already exists")
            except Exception as e:
                print(f"❌ Error creating table {table_config['TableName']}: {str(e)}")
    
    def insert_sample_data(self):
        """Insert sample data for testing"""
        
        # Sample user
        users_table = self.dynamodb.Table('TextileUsers')
        sample_user = {
            'user_id': 'user_001',
            'email': 'admin@textile.com',
            'name': 'Admin User',
            'password': '$2b$12$sample_hashed_password',
            'role': 'admin',
            'phone': '+1234567890',
            'address': '123 Textile Street',
            'created_at': datetime.now().isoformat()
        }
        users_table.put_item(Item=sample_user)
        
        # Sample expenses
        expenses_table = self.dynamodb.Table('TextileExpenses')
        sample_expenses = [
            {
                'expense_id': 'exp_001',
                'user_id': 'user_001',
                'category': 'Fabric',
                'description': 'Cotton fabric purchase',
                'amount': 5000.00,
                'payment_method': 'Bank Transfer',
                'supplier': 'ABC Textiles',
                'date': '2024-01-15',
                'created_at': datetime.now().isoformat()
            },
            {
                'expense_id': 'exp_002',
                'user_id': 'user_001',
                'category': 'Labor',
                'description': 'Tailoring charges',
                'amount': 3000.00,
                'payment_method': 'Cash',
                'date': '2024-01-16',
                'created_at': datetime.now().isoformat()
            }
        ]
        
        for expense in sample_expenses:
            expenses_table.put_item(Item=expense)
        
        # Sample sales
        sales_table = self.dynamodb.Table('TextileSales')
        sample_sales = [
            {
                'sale_id': 'sale_001',
                'user_id': 'user_001',
                'product_name': 'Cotton Shirt',
                'category': 'Shirts',
                'quantity': 2,
                'unit_price': 1500.00,
                'total_amount': 3000.00,
                'customer_name': 'John Doe',
                'customer_phone': '+9876543210',
                'payment_method': 'Card',
                'date': '2024-01-17',
                'created_at': datetime.now().isoformat()
            },
            {
                'sale_id': 'sale_002',
                'user_id': 'user_001',
                'product_name': 'Silk Saree',
                'category': 'Sarees',
                'quantity': 1,
                'unit_price': 8000.00,
                'total_amount': 8000.00,
                'customer_name': 'Jane Smith',
                'customer_phone': '+9876543211',
                'payment_method': 'Cash',
                'date': '2024-01-18',
                'created_at': datetime.now().isoformat()
            }
        ]
        
        for sale in sample_sales:
            sales_table.put_item(Item=sale)
        
        # Sample inventory
        inventory_table = self.dynamodb.Table('TextileInventory')
        sample_inventory = [
            {
                'item_id': 'inv_001',
                'user_id': 'user_001',
                'product_name': 'Cotton Fabric',
                'category': 'Raw Materials',
                'quantity': 100,
                'unit_price': 50.00,
                'total_value': 5000.00,
                'supplier': 'ABC Textiles',
                'reorder_level': 20,
                'date_added': '2024-01-10',
                'created_at': datetime.now().isoformat()
            },
            {
                'item_id': 'inv_002',
                'user_id': 'user_001',
                'product_name': 'Ready Shirts',
                'category': 'Finished Goods',
                'quantity': 50,
                'unit_price': 1200.00,
                'total_value': 60000.00,
                'reorder_level': 10,
                'date_added': '2024-01-12',
                'created_at': datetime.now().isoformat()
            }
        ]
        
        for item in sample_inventory:
            inventory_table.put_item(Item=item)
        
        print("✅ Sample data inserted successfully")
    
    def create_s3_buckets(self):
        """Create S3 buckets for file storage"""
        s3 = boto3.client('s3')
        
        buckets = [
            'textile-boutique-receipts',
            'textile-boutique-product-images',
            'textile-boutique-reports'
        ]
        
        for bucket_name in buckets:
            try:
                s3.create_bucket(Bucket=bucket_name)
                print(f"✅ Created S3 bucket: {bucket_name}")
                
                # Set bucket policy for public read access to product images
                if 'product-images' in bucket_name:
                    bucket_policy = {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Sid": "PublicReadGetObject",
                                "Effect": "Allow",
                                "Principal": "*",
                                "Action": "s3:GetObject",
                                "Resource": f"arn:aws:s3:::{bucket_name}/*"
                            }
                        ]
                    }
                    s3.put_bucket_policy(
                        Bucket=bucket_name,
                        Policy=json.dumps(bucket_policy)
                    )
                    
            except s3.exceptions.BucketAlreadyExists:
                print(f"⚠️  Bucket {bucket_name} already exists")
            except Exception as e:
                print(f"❌ Error creating bucket {bucket_name}: {str(e)}")
    
    def setup_cloudwatch_alarms(self):
        """Setup CloudWatch alarms for monitoring"""
        cloudwatch = boto3.client('cloudwatch')
        
        # DynamoDB read/write capacity alarms
        tables = ['TextileUsers', 'TextileExpenses', 'TextileSales', 'TextileInventory']
        
        for table in tables:
            try:
                # High read capacity alarm
                cloudwatch.put_metric_alarm(
                    AlarmName=f'{table}-HighReadCapacity',
                    ComparisonOperator='GreaterThanThreshold',
                    EvaluationPeriods=2,
                    MetricName='ConsumedReadCapacityUnits',
                    Namespace='AWS/DynamoDB',
                    Period=300,
                    Statistic='Sum',
                    Threshold=80.0,
                    ActionsEnabled=True,
                    AlarmDescription=f'High read capacity for {table}',
                    Dimensions=[
                        {'Name': 'TableName', 'Value': table}
                    ]
                )
                
                # High write capacity alarm
                cloudwatch.put_metric_alarm(
                    AlarmName=f'{table}-HighWriteCapacity',
                    ComparisonOperator='GreaterThanThreshold',
                    EvaluationPeriods=2,
                    MetricName='ConsumedWriteCapacityUnits',
                    Namespace='AWS/DynamoDB',
                    Period=300,
                    Statistic='Sum',
                    Threshold=80.0,
                    ActionsEnabled=True,
                    AlarmDescription=f'High write capacity for {table}',
                    Dimensions=[
                        {'Name': 'TableName', 'Value': table}
                    ]
                )
                
                print(f"✅ Created CloudWatch alarms for {table}")
                
            except Exception as e:
                print(f"❌ Error creating alarms for {table}: {str(e)}")

def main():
    """Main setup function"""
    print("🚀 Setting up AWS Cloud Database for Textile Boutique...")
    
    db_setup = AWSTextileDatabase()
    
    # Create DynamoDB tables
    print("\n📊 Creating DynamoDB tables...")
    db_setup.create_all_tables()
    
    # Create S3 buckets
    print("\n🪣 Creating S3 buckets...")
    db_setup.create_s3_buckets()
    
    # Insert sample data
    print("\n📝 Inserting sample data...")
    db_setup.insert_sample_data()
    
    # Setup monitoring
    print("\n📈 Setting up CloudWatch monitoring...")
    db_setup.setup_cloudwatch_alarms()
    
    print("\n🎉 AWS Cloud Database setup completed successfully!")
    print("\n📋 Database Summary:")
    print("   - 6 DynamoDB tables created")
    print("   - 3 S3 buckets created")
    print("   - Sample data inserted")
    print("   - CloudWatch monitoring enabled")
    print("\n🔗 Next steps:")
    print("   1. Update your application with AWS credentials")
    print("   2. Deploy your Flask application to EC2/Lambda")
    print("   3. Configure API Gateway for public access")

if __name__ == '__main__':
    main()