from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import uuid
from datetime import datetime, timedelta
import boto3
from security_config import security
import logging
import time

auth_bp = Blueprint('auth', __name__)
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
users_table = dynamodb.Table('textile_users')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    try:
        email_hash = security.hash_sensitive_data(data['email'])
        response = users_table.scan(
            FilterExpression='email_hash = :eh',
            ExpressionAttributeValues={':eh': email_hash}
        )
        if response['Items']:
            return jsonify({'msg': 'Email already exists'}), 400
    except:
        pass
    
    hashed_pw = security.hash_password(data['password'])
    
    user = {
        'user_id': str(uuid.uuid4()),
        'email': security.encrypt_data(data['email']),
        'email_hash': security.hash_sensitive_data(data['email']),
        'name': security.encrypt_data(data['name']),
        'password': hashed_pw,
        'role': data.get('role', 'biller'),
        'created_at': datetime.now().isoformat(),
        'last_login': None,
        'login_attempts': 0,
        'locked_until': None
    }
    
    users_table.put_item(Item=user)
    return jsonify({'msg': 'User registered successfully'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    try:
        email_hash = security.hash_sensitive_data(data['email'])
        response = users_table.scan(
            FilterExpression='email_hash = :eh',
            ExpressionAttributeValues={':eh': email_hash}
        )
        if not response['Items']:
            time.sleep(1)  # Prevent timing attacks
            return jsonify({'msg': 'Invalid credentials'}), 401
        
        user = response['Items'][0]
        
        # Check account lockout
        if user.get('locked_until') and datetime.fromisoformat(user['locked_until']) > datetime.now():
            return jsonify({'msg': 'Account temporarily locked'}), 423
        
        if security.verify_password(data['password'], user['password']):
            # Reset login attempts and update last login
            users_table.update_item(
                Key={'email_hash': email_hash},
                UpdateExpression='SET login_attempts = :zero, last_login = :now, locked_until = :null',
                ExpressionAttributeValues={
                    ':zero': 0,
                    ':now': datetime.now().isoformat(),
                    ':null': None
                }
            )
            
            access_token = create_access_token(
                identity=user['user_id'],
                expires_delta=timedelta(hours=8)
            )
            return jsonify({
                'access_token': access_token,
                'role': user['role'],
                'name': security.decrypt_data(user['name']),
                'user_id': user['user_id']
            })
        else:
            # Increment login attempts
            attempts = user.get('login_attempts', 0) + 1
            locked_until = None
            
            if attempts >= 5:
                locked_until = (datetime.now() + timedelta(minutes=30)).isoformat()
            
            users_table.update_item(
                Key={'email_hash': email_hash},
                UpdateExpression='SET login_attempts = :attempts, locked_until = :locked',
                ExpressionAttributeValues={
                    ':attempts': attempts,
                    ':locked': locked_until
                }
            )
            
            time.sleep(1)  # Prevent timing attacks
        
        return jsonify({'msg': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'msg': 'Login failed'}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    
    try:
        response = users_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        
        if response['Items']:
            user = response['Items'][0]
            return jsonify({
                'name': security.decrypt_data(user['name']),
                'email': security.decrypt_data(user['email']),
                'role': user['role'],
                'created_at': user['created_at'],
                'last_login': user.get('last_login')
            })
        
        return jsonify({'msg': 'User not found'}), 404
    except Exception as e:
        return jsonify({'msg': 'Error fetching profile'}), 500

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        update_expression = 'SET #name = :name'
        expression_values = {':name': data['name']}
        expression_names = {'#name': 'name'}
        
        if 'newPassword' in data and 'currentPassword' in data:
            # Verify current password
            response = users_table.scan(
                FilterExpression='user_id = :uid',
                ExpressionAttributeValues={':uid': user_id}
            )
            
            if not response['Items']:
                return jsonify({'msg': 'User not found'}), 404
            
            user = response['Items'][0]
            if not security.verify_password(data['currentPassword'], user['password']):
                return jsonify({'msg': 'Current password is incorrect'}), 400
            
            hashed_pw = security.hash_password(data['newPassword'])
            update_expression += ', password = :password'
            expression_values[':password'] = hashed_pw
        
        # Encrypt name if being updated
        if 'name' in data:
            expression_values[':name'] = security.encrypt_data(data['name'])
        
        users_table.update_item(
            Key={'email_hash': user['email_hash']},
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_values,
            ExpressionAttributeNames=expression_names
        )
        
        return jsonify({'msg': 'Profile updated successfully'})
    except Exception as e:
        return jsonify({'msg': 'Error updating profile'}), 500