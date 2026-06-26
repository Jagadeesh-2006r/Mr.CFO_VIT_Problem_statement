from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import boto3
from datetime import datetime
from security_config import security
import logging

user_bp = Blueprint('users', __name__)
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

def admin_required(f):
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        if get_user_role(user_id) != 'admin':
            return jsonify({'msg': 'Admin access required'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@user_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
    try:
        response = users_table.scan()
        users = []
        for user in response['Items']:
            users.append({
                'user_id': user['user_id'],
                'name': security.decrypt_data(user['name']),
                'email': security.decrypt_data(user['email']),
                'role': user['role'],
                'created_at': user['created_at'],
                'last_login': user.get('last_login'),
                'login_attempts': user.get('login_attempts', 0)
            })
        return jsonify(users)
    except Exception as e:
        return jsonify({'msg': 'Error fetching users'}), 500

@user_bp.route('/users/<user_id>/role', methods=['PUT'])
@jwt_required()
@admin_required
def update_user_role(user_id):
    data = request.get_json()
    new_role = data.get('role')
    
    if new_role not in ['admin', 'biller']:
        return jsonify({'msg': 'Invalid role'}), 400
    
    try:
        response = users_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        
        if not response['Items']:
            return jsonify({'msg': 'User not found'}), 404
        
        user = response['Items'][0]
        users_table.update_item(
            Key={'email_hash': user['email_hash']},
            UpdateExpression='SET #role = :role',
            ExpressionAttributeNames={'#role': 'role'},
            ExpressionAttributeValues={':role': new_role}
        )
        
        return jsonify({'msg': 'User role updated successfully'})
    except Exception as e:
        return jsonify({'msg': 'Error updating user role'}), 500

@user_bp.route('/settings', methods=['GET'])
@jwt_required()
def get_settings():
    user_id = get_jwt_identity()
    role = get_user_role(user_id)
    
    settings = {
        'notifications': True,
        'theme': 'light',
        'language': 'en'
    }
    
    if role == 'admin':
        settings.update({
            'user_management': True,
            'system_settings': True,
            'reports_access': True
        })
    else:
        settings.update({
            'billing_access': True,
            'inventory_view': True
        })
    
    return jsonify(settings)

@user_bp.route('/settings', methods=['PUT'])
@jwt_required()
def update_settings():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Encrypt sensitive settings
    encrypted_settings = {}
    for key, value in data.items():
        if key in ['email_notifications', 'backup_location']:
            encrypted_settings[key] = security.encrypt_data(str(value))
        else:
            encrypted_settings[key] = value
    
    # Log settings change
    logging.info(f'Settings updated for user: {user_id}')
    
    return jsonify({'msg': 'Settings updated successfully'})