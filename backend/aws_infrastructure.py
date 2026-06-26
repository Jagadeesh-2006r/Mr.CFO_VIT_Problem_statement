import boto3
import json

def create_aws_infrastructure():
    """Create AWS infrastructure for textile boutique backend"""
    
    # Initialize AWS clients
    dynamodb = boto3.client('dynamodb', region_name='us-east-1')
    s3 = boto3.client('s3', region_name='us-east-1')
    
    # Create DynamoDB Tables
    tables = [
        {
            'TableName': 'textile_users',
            'KeySchema': [{'AttributeName': 'email', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'email', 'AttributeType': 'S'}],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'textile_expenses',
            'KeySchema': [{'AttributeName': 'expense_id', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'expense_id', 'AttributeType': 'S'}],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'textile_sales',
            'KeySchema': [{'AttributeName': 'sale_id', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'sale_id', 'AttributeType': 'S'}],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'textile_inventory',
            'KeySchema': [{'AttributeName': 'item_id', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'item_id', 'AttributeType': 'S'}],
            'BillingMode': 'PAY_PER_REQUEST'
        }
    ]
    
    # Create tables
    for table in tables:
        try:
            response = dynamodb.create_table(**table)
            print(f"Created table: {table['TableName']}")
        except dynamodb.exceptions.ResourceInUseException:
            print(f"Table {table['TableName']} already exists")
    
    # Create S3 bucket for receipts/images
    bucket_name = 'textile-boutique-receipts'
    try:
        s3.create_bucket(Bucket=bucket_name)
        print(f"Created S3 bucket: {bucket_name}")
    except s3.exceptions.BucketAlreadyExists:
        print(f"Bucket {bucket_name} already exists")

if __name__ == '__main__':
    create_aws_infrastructure()