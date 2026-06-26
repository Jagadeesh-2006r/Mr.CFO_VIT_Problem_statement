from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import json
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

# HTML template for invoice form
INVOICE_FORM = '''
<!DOCTYPE html>
<html>
<head>
    <title>Invoice Generator</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select, textarea { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .item-row { border: 1px solid #ddd; padding: 10px; margin: 10px 0; border-radius: 4px; }
        .result { margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 4px; }
    </style>
</head>
<body>
    <h1>Invoice Generator</h1>
    
    <form id="invoiceForm">
        <div class="form-group">
            <label>Customer Name:</label>
            <input type="text" id="customerName" required>
        </div>
        
        <div class="form-group">
            <label>Customer Phone:</label>
            <input type="tel" id="customerPhone">
        </div>
        
        <div class="form-group">
            <label>Payment Method:</label>
            <select id="paymentMethod">
                <option value="Cash">Cash</option>
                <option value="Card">Card</option>
                <option value="UPI">UPI</option>
                <option value="Bank Transfer">Bank Transfer</option>
            </select>
        </div>
        
        <h3>Items</h3>
        <div id="itemsContainer">
            <div class="item-row">
                <label>Item Name:</label>
                <input type="text" class="item-name" required>
                <label>Quantity:</label>
                <input type="number" class="item-quantity" min="1" required>
                <label>Price per unit:</label>
                <input type="number" class="item-price" step="0.01" min="0" required>
            </div>
        </div>
        
        <button type="button" onclick="addItem()">Add Item</button>
        <button type="submit">Generate Invoice</button>
    </form>
    
    <div id="result" class="result" style="display:none;"></div>
    
    <script>
        function addItem() {
            const container = document.getElementById('itemsContainer');
            const itemRow = document.createElement('div');
            itemRow.className = 'item-row';
            itemRow.innerHTML = `
                <label>Item Name:</label>
                <input type="text" class="item-name" required>
                <label>Quantity:</label>
                <input type="number" class="item-quantity" min="1" required>
                <label>Price per unit:</label>
                <input type="number" class="item-price" step="0.01" min="0" required>
                <button type="button" onclick="this.parentElement.remove()">Remove</button>
            `;
            container.appendChild(itemRow);
        }
        
        document.getElementById('invoiceForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const customerName = document.getElementById('customerName').value;
            const customerPhone = document.getElementById('customerPhone').value;
            const paymentMethod = document.getElementById('paymentMethod').value;
            
            const items = [];
            const itemRows = document.querySelectorAll('.item-row');
            
            itemRows.forEach(row => {
                const name = row.querySelector('.item-name').value;
                const quantity = parseInt(row.querySelector('.item-quantity').value);
                const price = parseFloat(row.querySelector('.item-price').value);
                
                if (name && quantity && price) {
                    items.push({ name, quantity, price });
                }
            });
            
            if (items.length === 0) {
                alert('Please add at least one item');
                return;
            }
            
            try {
                const response = await fetch('/generate-invoice', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        customer_name: customerName,
                        customer_phone: customerPhone,
                        payment_method: paymentMethod,
                        items: items
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('result').innerHTML = `
                        <h3>Invoice Generated Successfully!</h3>
                        <p><strong>Invoice ID:</strong> ${result.invoice_id}</p>
                        <p><strong>Customer:</strong> ${customerName}</p>
                        <p><strong>Subtotal:</strong> ₹${result.subtotal.toFixed(2)}</p>
                        <p><strong>Tax (18%):</strong> ₹${result.tax.toFixed(2)}</p>
                        <p><strong>Total:</strong> ₹${result.total.toFixed(2)}</p>
                        <p><strong>Date:</strong> ${new Date().toLocaleDateString()}</p>
                    `;
                    document.getElementById('result').style.display = 'block';
                } else {
                    alert('Error generating invoice: ' + result.error);
                }
            } catch (error) {
                alert('Error: ' + error.message);
            }
        });
    </script>
</body>
</html>
'''

@app.route('/')
def invoice_form():
    return render_template_string(INVOICE_FORM)

@app.route('/generate-invoice', methods=['POST'])
def generate_invoice():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('customer_name') or not data.get('items'):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Generate invoice ID
        invoice_id = str(uuid.uuid4())[:8].upper()
        
        # Calculate totals
        subtotal = sum(item['quantity'] * item['price'] for item in data['items'])
        tax = subtotal * 0.18  # 18% GST
        total = subtotal + tax
        
        # Create invoice data
        invoice_data = {
            'invoice_id': invoice_id,
            'customer_name': data['customer_name'],
            'customer_phone': data.get('customer_phone', ''),
            'payment_method': data.get('payment_method', 'Cash'),
            'items': data['items'],
            'subtotal': subtotal,
            'tax': tax,
            'total': total,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time': datetime.now().strftime('%H:%M:%S'),
            'generated_at': datetime.now().isoformat()
        }
        
        # Save invoice to file
        filename = f'invoice_{invoice_id}.json'
        with open(filename, 'w') as f:
            json.dump(invoice_data, f, indent=2)
        
        return jsonify({
            'success': True,
            'invoice_id': invoice_id,
            'subtotal': subtotal,
            'tax': tax,
            'total': total,
            'filename': filename
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/invoice/list')
def list_invoices():
    import os
    import glob
    
    invoice_files = glob.glob('invoice_*.json')
    invoices = []
    
    for file in invoice_files:
        try:
            with open(file, 'r') as f:
                invoice = json.load(f)
                invoices.append({
                    'invoice_id': invoice['invoice_id'],
                    'customer_name': invoice['customer_name'],
                    'total': invoice['total'],
                    'date': invoice['date'],
                    'filename': file
                })
        except:
            continue
    
    return jsonify(invoices)

@app.route('/api/invoice/<invoice_id>')
def get_invoice(invoice_id):
    filename = f'invoice_{invoice_id}.json'
    
    try:
        with open(filename, 'r') as f:
            invoice = json.load(f)
        return jsonify(invoice)
    except FileNotFoundError:
        return jsonify({'error': 'Invoice not found'}), 404

if __name__ == '__main__':
    print("Standalone Invoice Generator starting...")
    print("Access the invoice form at: http://localhost:5555")
    print("API endpoints:")
    print("- POST /generate-invoice")
    print("- GET /api/invoice/list")
    print("- GET /api/invoice/<id>")
    
    app.run(debug=True, host='0.0.0.0', port=5555)