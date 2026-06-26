import React from 'react';

const BillModal = ({ bill, onClose }) => {
  if (!bill) return null;

  const subtotal = bill.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
  const totalTax = bill.items.reduce((sum, item) => sum + (item.tax || 0), 0);

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-2xl font-bold text-gray-800">Bill Details</h3>
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700 text-2xl font-bold"
            >
              ×
            </button>
          </div>

          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <p className="text-sm text-gray-600">Bill ID</p>
              <p className="font-semibold text-lg">{bill.id}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Customer</p>
              <p className="font-semibold text-lg">{bill.customerName}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Date</p>
              <p className="font-semibold">{bill.date}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Tax Status</p>
              <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                bill.taxApplied ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
              }`}>
                {bill.taxApplied ? 'Tax Applied' : 'No Tax'}
              </span>
            </div>
          </div>

          <div className="mb-6">
            <h4 className="text-lg font-semibold mb-4">Items</h4>
            <div className="overflow-x-auto">
              <table className="w-full table-auto">
                <thead>
                  <tr className="bg-gray-50 border-b">
                    <th className="text-left py-2 px-3 font-semibold text-gray-700">Item</th>
                    <th className="text-left py-2 px-3 font-semibold text-gray-700">Price</th>
                    <th className="text-left py-2 px-3 font-semibold text-gray-700">Qty</th>
                    <th className="text-left py-2 px-3 font-semibold text-gray-700">Subtotal</th>
                    {bill.taxApplied && (
                      <th className="text-left py-2 px-3 font-semibold text-gray-700">Tax</th>
                    )}
                    <th className="text-left py-2 px-3 font-semibold text-gray-700">Total</th>
                  </tr>
                </thead>
                <tbody>
                  {bill.items.map((item, index) => (
                    <tr key={index} className="border-b">
                      <td className="py-2 px-3">{item.name}</td>
                      <td className="py-2 px-3">₹{item.price}</td>
                      <td className="py-2 px-3">{item.quantity}</td>
                      <td className="py-2 px-3">₹{(item.price * item.quantity).toLocaleString()}</td>
                      {bill.taxApplied && (
                        <td className="py-2 px-3 text-red-600">
                          ₹{(item.tax || 0).toLocaleString()}
                          {item.tax > 0 && (
                            <span className="text-xs text-gray-500 ml-1">
                              ({item.price > 1000 ? '12%' : '5%'})
                            </span>
                          )}
                        </td>
                      )}
                      <td className="py-2 px-3 font-semibold">
                        ₹{((item.price * item.quantity) + (item.tax || 0)).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="border-t pt-4">
            <div className="flex justify-between items-center mb-2">
              <span className="text-gray-600">Subtotal:</span>
              <span className="font-semibold">₹{subtotal.toLocaleString()}</span>
            </div>
            {bill.taxApplied && (
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-600">Total Tax:</span>
                <span className="font-semibold text-red-600">₹{totalTax.toLocaleString()}</span>
              </div>
            )}
            <div className="flex justify-between items-center text-lg font-bold border-t pt-2">
              <span>Total:</span>
              <span className="text-green-600">₹{bill.total.toLocaleString()}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default BillModal;