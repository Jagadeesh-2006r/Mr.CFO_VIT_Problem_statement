from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
import subprocess
import os
import json
import uuid
from datetime import datetime
from security_config import security

invoice_bp = Blueprint('invoice', __name__)

@invoice_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_invoice():
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['customer_name', 'items', 'payment_method']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    try:
        # Generate unique invoice ID
        invoice_id = str(uuid.uuid4())[:8]
        
        # Prepare invoice data
        invoice_data = {
            'invoice_id': invoice_id,
            'customer_name': data['customer_name'],
            'customer_phone': data.get('customer_phone', ''),
            'items': data['items'],
            'payment_method': data['payment_method'],
            'date': datetime.now().strftime('%Y-%m-%d'),
            'user_id': get_jwt_identity()
        }
        
        # Calculate totals
        subtotal = sum(item['quantity'] * item['price'] for item in data['items'])
        tax = subtotal * 0.18  # 18% GST
        total = subtotal + tax
        
        invoice_data.update({
            'subtotal': subtotal,
            'tax': tax,
            'total': total
        })
        
        # Generate PDF using Java
        pdf_path = generate_pdf_invoice(invoice_data)
        
        return jsonify({
            'success': True,
            'invoice_id': invoice_id,
            'pdf_path': pdf_path,
            'total': total
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_pdf_invoice(invoice_data):
    """Generate PDF using Java invoice generator"""
    
    # Create temp JSON file for Java app
    temp_file = f"temp_invoice_{invoice_data['invoice_id']}.json"
    with open(temp_file, 'w') as f:
        json.dump(invoice_data, f)
    
    try:
        # Run Java invoice generator
        java_dir = "invoice-generator/InvoiceApp"
        cmd = [
            "java", "-cp", "target/classes:lib/*",
            "com.mycompany.invoiceapp.InvoiceAPI",
            temp_file
        ]
        
        result = subprocess.run(cmd, cwd=java_dir, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"Java process failed: {result.stderr}")
        
        pdf_path = f"Invoice_{invoice_data['customer_name'].replace(' ', '_')}_{invoice_data['invoice_id']}.pdf"
        return pdf_path
        
    finally:
        # Clean up temp file
        if os.path.exists(temp_file):
            os.remove(temp_file)

@invoice_bp.route('/download/<invoice_id>')
@jwt_required()
def download_invoice(invoice_id):
    try:
        # Find PDF file
        pdf_files = [f for f in os.listdir('.') if f.startswith('Invoice_') and invoice_id in f]
        
        if not pdf_files:
            return jsonify({'error': 'Invoice not found'}), 404
        
        return send_file(pdf_files[0], as_attachment=True)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500