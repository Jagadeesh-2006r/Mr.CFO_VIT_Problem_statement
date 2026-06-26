from security_config import security
from decimal import Decimal
import json
import logging

class DataEncryption:
    
    @staticmethod
    def encrypt_expense_data(expense_data):
        """Encrypt sensitive expense data"""
        encrypted = expense_data.copy()
        
        # Encrypt sensitive fields
        if 'description' in encrypted:
            encrypted['description'] = security.encrypt_data(encrypted['description'])
        if 'receipt_url' in encrypted:
            encrypted['receipt_url'] = security.encrypt_data(encrypted['receipt_url'])
        if 'vendor' in encrypted:
            encrypted['vendor'] = security.encrypt_data(encrypted['vendor'])
            
        return encrypted
    
    @staticmethod
    def decrypt_expense_data(encrypted_data):
        """Decrypt expense data for display"""
        decrypted = encrypted_data.copy()
        
        try:
            if 'description' in decrypted:
                decrypted['description'] = security.decrypt_data(decrypted['description'])
            if 'receipt_url' in decrypted:
                decrypted['receipt_url'] = security.decrypt_data(decrypted['receipt_url'])
            if 'vendor' in decrypted:
                decrypted['vendor'] = security.decrypt_data(decrypted['vendor'])
        except Exception as e:
            logging.error(f"Decryption error: {e}")
            
        return decrypted
    
    @staticmethod
    def encrypt_sales_data(sales_data):
        """Encrypt sensitive sales data"""
        encrypted = sales_data.copy()
        
        if 'customer_name' in encrypted:
            encrypted['customer_name'] = security.encrypt_data(encrypted['customer_name'])
        if 'customer_phone' in encrypted:
            encrypted['customer_phone'] = security.encrypt_data(encrypted['customer_phone'])
        if 'notes' in encrypted:
            encrypted['notes'] = security.encrypt_data(encrypted['notes'])
            
        return encrypted
    
    @staticmethod
    def decrypt_sales_data(encrypted_data):
        """Decrypt sales data for display"""
        decrypted = encrypted_data.copy()
        
        try:
            if 'customer_name' in decrypted:
                decrypted['customer_name'] = security.decrypt_data(decrypted['customer_name'])
            if 'customer_phone' in decrypted:
                decrypted['customer_phone'] = security.decrypt_data(decrypted['customer_phone'])
            if 'notes' in decrypted:
                decrypted['notes'] = security.decrypt_data(decrypted['notes'])
        except Exception as e:
            logging.error(f"Decryption error: {e}")
            
        return decrypted
    
    @staticmethod
    def secure_json_response(data):
        """Secure JSON response with encryption"""
        if isinstance(data, list):
            return [DataEncryption.decrypt_expense_data(item) if 'expense_id' in item 
                   else DataEncryption.decrypt_sales_data(item) for item in data]
        return data