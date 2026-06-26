from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
import boto3

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
users_table = dynamodb.Table('textile_users')

def get_user_role(user_id):
    try:
        response = users_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        return response['Items'][0]['role'] if response['Items'] else None
    except:
        return None

def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            user_role = get_user_role(user_id)
            
            if user_role != required_role and user_role != 'admin':
                return jsonify({'msg': f'{required_role} access required'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        if get_user_role(user_id) != 'admin':
            return jsonify({'msg': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function