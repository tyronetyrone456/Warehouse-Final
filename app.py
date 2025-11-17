from flask import Flask, render_template, request, jsonify, redirect, url_for
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import json

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  
    'password': 'tyrone', 
    'database': 'warehouse_db'
}

def get_db_connection():
    """Create and return a database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def execute_query(query, params=None, fetch=True):
    """Execute a query and return results"""
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
        else:
            connection.commit()
            result = cursor.lastrowid
        
        cursor.close()
        connection.close()
        return result
    except Error as e:
        print(f"Error executing query: {e}")
        return None

# Routes
@app.route('/')
def index():
    """Dashboard page"""
    return render_template('index.html')

@app.route('/products')
def products_page():
    """Products page"""
    return render_template('products.html')

@app.route('/sales')
def sales_page():
    """Sales page"""
    return render_template('sales.html')

@app.route('/orders')
def orders_page():
    """Orders page"""
    return render_template('orders.html')

@app.route('/orderdetails')
def orderdetails_page():
    """Order Details page"""
    return render_template('orderdetails.html')

@app.route('/customers')
def customers_page():
    """Customers page"""
    return render_template('customers.html')

@app.route('/deliveries')
def deliveries_page():
    """Deliveries page"""
    return render_template('deliveries.html')

@app.route('/employees')
def employees_page():
    """Employees page"""
    return render_template('employees.html')

@app.route('/suppliers')
def suppliers_page():
    """Suppliers page"""
    return render_template('suppliers.html')

@app.route('/couriers')
def couriers_page():
    """Couriers page"""
    return render_template('couriers.html')

@app.route('/payments')
def payments_page():
    """Payments page"""
    return render_template('payments.html')

@app.route('/inventory')
def inventory_page():
    """Inventory page"""
    return render_template('inventory.html')

# API Routes
@app.route('/api/dashboard')
def api_dashboard():
    """Get dashboard statistics"""
    stats = {}
    
    # Total revenue
    revenue_query = "SELECT SUM(TotalAmount) as total FROM Sales"
    revenue_result = execute_query(revenue_query)
    stats['total_revenue'] = float(revenue_result[0]['total'] or 0)
    
    # Total sales count
    sales_count_query = "SELECT COUNT(*) as count FROM Sales"
    sales_count = execute_query(sales_count_query)
    stats['total_sales'] = sales_count[0]['count']
    
    # Total products
    products_query = "SELECT COUNT(*) as count FROM Products"
    products_count = execute_query(products_query)
    stats['total_products'] = products_count[0]['count']
    
    # Total customers
    customers_query = "SELECT COUNT(*) as count FROM Customers"
    customers_count = execute_query(customers_query)
    stats['total_customers'] = customers_count[0]['count']
    
    # Total employees
    employees_query = "SELECT COUNT(*) as count FROM Employees"
    employees_count = execute_query(employees_query)
    stats['total_employees'] = employees_count[0]['count']
    
    # Total suppliers
    suppliers_query = "SELECT COUNT(*) as count FROM Suppliers"
    suppliers_count = execute_query(suppliers_query)
    stats['total_suppliers'] = suppliers_count[0]['count']
    
    # Pending orders
    pending_orders_query = "SELECT COUNT(*) as count FROM Orders WHERE Status = 'Pending'"
    pending_orders = execute_query(pending_orders_query)
    stats['pending_orders'] = pending_orders[0]['count']
    
    # Pending deliveries
    pending_deliveries_query = "SELECT COUNT(*) as count FROM Deliveries WHERE DeliveryStatus != 'Delivered'"
    pending_deliveries = execute_query(pending_deliveries_query)
    stats['pending_deliveries'] = pending_deliveries[0]['count']
    
    # Low stock items
    low_stock_query = """
        SELECT COUNT(*) as count FROM Inventory i
        JOIN Products p ON i.ProductID = p.ProductID
        WHERE i.QuantityInStock <= p.ReorderLevel
    """
    low_stock = execute_query(low_stock_query)
    stats['low_stock_items'] = low_stock[0]['count']
    
    # Recent sales
    recent_sales_query = """
        SELECT s.SaleID, p.ProductName, c.CustomerName, s.SaleDate, 
               s.QtySold, s.TotalAmount, e.FullName as EmployeeName
        FROM Sales s
        JOIN Products p ON s.ProductID = p.ProductID
        JOIN Customers c ON s.CustomerID = c.CustomerID
        LEFT JOIN Employees e ON s.EmployeeID = e.EmployeeID
        ORDER BY s.SaleDate DESC LIMIT 5
    """
    stats['recent_sales'] = execute_query(recent_sales_query)
    
    # Low stock products details
    low_stock_details_query = """
        SELECT p.ProductName, i.QuantityInStock, p.ReorderLevel
        FROM Inventory i
        JOIN Products p ON i.ProductID = p.ProductID
        WHERE i.QuantityInStock <= p.ReorderLevel
    """
    stats['low_stock_details'] = execute_query(low_stock_details_query)
    
    return jsonify(stats)

# Products API
@app.route('/api/products')
def api_get_products():
    """Get all products with inventory"""
    query = """
        SELECT p.ProductID, p.ProductName, p.Category, p.UnitPrice, 
               p.ReorderLevel, p.DateAdded, i.QuantityInStock, i.WarehouseLocation
        FROM Products p
        LEFT JOIN Inventory i ON p.ProductID = i.ProductID
        ORDER BY p.ProductName
    """
    products = execute_query(query)
    return jsonify(products)

@app.route('/api/products', methods=['POST'])
def api_add_product():
    """Add a new product"""
    data = request.json
    
    product_query = """
        INSERT INTO Products (ProductName, Category, UnitPrice, ReorderLevel)
        VALUES (%s, %s, %s, %s)
    """
    product_id = execute_query(
        product_query, 
        (data['name'], data['category'], data['price'], data['reorder_level']),
        fetch=False
    )
    
    inventory_query = """
        INSERT INTO Inventory (ProductID, QuantityInStock, WarehouseLocation)
        VALUES (%s, %s, %s)
    """
    execute_query(
        inventory_query,
        (product_id, data.get('stock', 0), data.get('location', 'Main Warehouse')),
        fetch=False
    )
    
    return jsonify({'success': True, 'product_id': product_id})

# GET /api/products  (meron ka na)
# POST /api/products (meron ka na)

# ADD THESE:

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def api_update_product(product_id):
    data = request.json
    # update product info
    product_query = """
        UPDATE Products 
        SET ProductName=%s, Category=%s, UnitPrice=%s, ReorderLevel=%s
        WHERE ProductID=%s
    """
    execute_query(product_query, (
        data['name'],
        data['category'],
        data['price'],
        data['reorder_level'],
        product_id
    ), fetch=False)

    # update inventory
    inventory_query = """
        UPDATE Inventory 
        SET QuantityInStock=%s, WarehouseLocation=%s
        WHERE ProductID=%s
    """
    execute_query(inventory_query, (
        data['stock'],
        data['location'],
        product_id
    ), fetch=False)

    return jsonify({'success': True})


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def api_delete_product(product_id):
    # delete inventory first (foreign key)
    execute_query("DELETE FROM Inventory WHERE ProductID=%s", (product_id,), fetch=False)
    execute_query("DELETE FROM Products WHERE ProductID=%s", (product_id,), fetch=False)
    return jsonify({'success': True})


# Sales API
@app.route('/api/sales', methods=['GET'])
def get_sales():
    conn = get_db_connection()
    if not conn:
        return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.SaleID, p.ProductName, c.CustomerName, s.SaleDate, s.QtySold, s.TotalAmount, e.FullName as EmployeeName
        FROM Sales s
        JOIN Products p ON s.ProductID = p.ProductID
        JOIN Customers c ON s.CustomerID = c.CustomerID
        LEFT JOIN Employees e ON s.EmployeeID = e.EmployeeID
        ORDER BY s.SaleDate DESC
    """)
    sales = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(sales)

# POST add sale
@app.route('/api/sales', methods=['POST'])
def add_sale():
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False}), 500
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Sales (ProductID, CustomerID, SaleDate, QtySold, TotalAmount, EmployeeID)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (data['product_id'], data['customer_id'], data['sale_date'], data['qty_sold'], data['total_amount'], data.get('employee_id')))
    conn.commit()
    sale_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({'success': True, 'SaleID': sale_id})

# PUT update sale
@app.route('/api/sales/<int:sale_id>', methods=['PUT'])
def update_sale(sale_id):
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False}), 500
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE Sales
        SET ProductID=%s, CustomerID=%s, SaleDate=%s, QtySold=%s, TotalAmount=%s, EmployeeID=%s
        WHERE SaleID=%s
    """, (data['product_id'], data['customer_id'], data['sale_date'], data['qty_sold'], data['total_amount'], data.get('employee_id'), sale_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'success': True})

# DELETE sale
@app.route('/api/sales/<int:sale_id>', methods=['DELETE'])
def delete_sale(sale_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False}), 500
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Sales WHERE SaleID=%s", (sale_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'success': True})

# Orders API
@app.route('/api/orders')
def api_get_orders():
    """Get all orders with details"""
    query = """
        SELECT o.OrderID, s.SupplierName, o.OrderDate, o.Status,
               GROUP_CONCAT(CONCAT(p.ProductName, ' (', od.QtyOrdered, ')') SEPARATOR ', ') as Items,
               SUM(od.QtyOrdered * od.UnitPrice) as TotalAmount
        FROM Orders o
        JOIN Suppliers s ON o.SupplierID = s.SupplierID
        JOIN OrderDetails od ON o.OrderID = od.OrderID
        JOIN Products p ON od.ProductID = p.ProductID
        GROUP BY o.OrderID, s.SupplierName, o.OrderDate, o.Status
        ORDER BY o.OrderDate DESC
    """
    orders = execute_query(query)
    return jsonify(orders)

@app.route('/api/orders', methods=['POST'])
def api_add_order():
    """Add a new order with details"""
    data = request.json
    
    order_query = """
        INSERT INTO Orders (SupplierID, OrderDate, Status)
        VALUES (%s, %s, %s)
    """
    order_id = execute_query(
        order_query,
        (data['supplier_id'], data['order_date'], data.get('status', 'Pending')),
        fetch=False
    )
    
    for item in data['items']:
        order_detail_query = """
            INSERT INTO OrderDetails (OrderID, ProductID, QtyOrdered, UnitPrice)
            VALUES (%s, %s, %s, %s)
        """
        execute_query(
            order_detail_query,
            (order_id, item['product_id'], item['qty_ordered'], item['unit_price']),
            fetch=False
        )
    
    return jsonify({'success': True, 'order_id': order_id})

@app.route('/api/orders/<int:order_id>')
def api_get_order_details(order_id):
    """Get specific order details"""
    query = """
        SELECT od.OrderID, p.ProductID, p.ProductName, od.QtyOrdered, 
               od.UnitPrice, (od.QtyOrdered * od.UnitPrice) as Total
        FROM OrderDetails od
        JOIN Products p ON od.ProductID = p.ProductID
        WHERE od.OrderID = %s
    """
    details = execute_query(query, (order_id,))
    return jsonify(details)

# DELETE ORDER
@app.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Orders WHERE OrderID=%s", (order_id,))
        conn.commit()
        return jsonify({'success': True})
    except Error as e:
        print("Error deleting order:", e)
        return jsonify({'success': False}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# Customers API
@app.route('/api/customers')
def api_get_customers():
    """Get all customers"""
    query = "SELECT * FROM Customers ORDER BY CustomerName"
    customers = execute_query(query)
    return jsonify(customers)

@app.route('/api/customers', methods=['POST'])
def api_add_customer():
    """Add a new customer"""
    data = request.json
    query = """
        INSERT INTO Customers (CustomerName, ContactNumber, Address)
        VALUES (%s, %s, %s)
    """
    customer_id = execute_query(
        query,
        (data['name'], data['contact'], data['address']),
        fetch=False
    )
    return jsonify({'success': True, 'customer_id': customer_id})

# PUT /api/customers/<id>
@app.route('/api/customers/<int:customer_id>', methods=['PUT'])
def api_update_customer(customer_id):
    data = request.json
    execute_query(
        "UPDATE Customers SET CustomerName=%s, ContactNumber=%s, Address=%s WHERE CustomerID=%s",
        (data['name'], data['contact'], data['address'], customer_id),
        fetch=False
    )
    return jsonify({'success': True})

# DELETE /api/customers/<id>
@app.route('/api/customers/<int:customer_id>', methods=['DELETE'])
def api_delete_customer(customer_id):
    execute_query("DELETE FROM Customers WHERE CustomerID=%s", (customer_id,), fetch=False)
    return jsonify({'success': True})



# Deliveries API
@app.route('/api/deliveries')
def api_get_deliveries():
    """Get all deliveries"""
    query = """
        SELECT d.DeliveryID, d.SaleID, c.CourierName, d.DeliveryDate,
               d.DeliveryStatus, d.TrackingNumber, e.FullName as EmployeeName,
               cust.CustomerName
        FROM Deliveries d
        JOIN Couriers c ON d.CourierID = c.CourierID
        JOIN Sales s ON d.SaleID = s.SaleID
        JOIN Customers cust ON s.CustomerID = cust.CustomerID
        LEFT JOIN Employees e ON d.EmployeeID = e.EmployeeID
        ORDER BY d.DeliveryDate DESC
    """
    deliveries = execute_query(query)
    return jsonify(deliveries)

@app.route('/api/deliveries', methods=['POST'])
def api_add_delivery():
    data = request.json
    query = """
        INSERT INTO Deliveries (SaleID, CourierID, DeliveryDate, DeliveryStatus, TrackingNumber, EmployeeID)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    delivery_id = execute_query(
        query,
        (
            data['sale_id'],
            data['courier_id'],
            data['delivery_date'],
            data.get('status', 'Pending'),
            data.get('tracking_number', ''),
            data.get('employee_id', None)
        ),
        fetch=False
    )
    return jsonify({'success': True, 'delivery_id': delivery_id})


# PUT /api/deliveries/<id>
@app.route('/api/deliveries/<int:delivery_id>', methods=['PUT'])
def api_update_delivery(delivery_id):
    data = request.json
    execute_query("""
        UPDATE Deliveries 
        SET SaleID=%s, CourierID=%s, DeliveryDate=%s, DeliveryStatus=%s, TrackingNumber=%s, EmployeeID=%s 
        WHERE DeliveryID=%s
    """, (data['sale_id'], data['courier_id'], data['delivery_date'], data['delivery_status'], data['tracking_number'], data.get('employee_id'), delivery_id), fetch=False)
    return jsonify({'success': True})

# DELETE /api/deliveries/<id>
@app.route('/api/deliveries/<int:delivery_id>', methods=['DELETE'])
def api_delete_delivery(delivery_id):
    execute_query("DELETE FROM Deliveries WHERE DeliveryID=%s", (delivery_id,), fetch=False)
    return jsonify({'success': True})


# Employees API
@app.route('/api/employees')
def api_get_employees():
    """Get all employees"""
    query = "SELECT * FROM Employees ORDER BY FullName"
    employees = execute_query(query)
    return jsonify(employees)

@app.route('/api/employees', methods=['POST'])
def api_add_employee():
    """Add a new employee"""
    data = request.json
    query = """
        INSERT INTO Employees (FullName, Role, ContactNumber, DateHired)
        VALUES (%s, %s, %s, %s)
    """
    employee_id = execute_query(
        query,
        (data['name'], data['role'], data['contact'], data.get('date_hired', datetime.now().date())),
        fetch=False
    )
    return jsonify({'success': True, 'employee_id': employee_id})

# PUT /api/employees/<id>
@app.route('/api/employees/<int:employee_id>', methods=['PUT'])
def api_update_employee(employee_id):
    data = request.json
    execute_query(
        "UPDATE Employees SET FullName=%s, Role=%s, ContactNumber=%s, DateHired=%s WHERE EmployeeID=%s",
        (data['name'], data['role'], data['contact'], data['date_hired'], employee_id),
        fetch=False
    )
    return jsonify({'success': True})

# DELETE /api/employees/<id>
@app.route('/api/employees/<int:employee_id>', methods=['DELETE'])
def api_delete_employee(employee_id):
    execute_query("DELETE FROM Employees WHERE EmployeeID=%s", (employee_id,), fetch=False)
    return jsonify({'success': True})


# Suppliers API
@app.route('/api/suppliers')
def api_get_suppliers():
    """Get all suppliers"""
    query = "SELECT * FROM Suppliers ORDER BY SupplierName"
    suppliers = execute_query(query)
    return jsonify(suppliers)

@app.route('/api/suppliers', methods=['POST'])
def api_add_supplier():
    """Add a new supplier"""
    data = request.json
    query = """
        INSERT INTO Suppliers (SupplierName, ContactPerson, Phone, Email, Address)
        VALUES (%s, %s, %s, %s, %s)
    """
    supplier_id = execute_query(
        query,
        (data['name'], data['contact_person'], data['phone'], data['email'], data['address']),
        fetch=False
    )
    return jsonify({'success': True, 'supplier_id': supplier_id})

# PUT /api/suppliers/<id>
@app.route('/api/suppliers/<int:supplier_id>', methods=['PUT'])
def api_update_supplier(supplier_id):
    data = request.json
    execute_query(
        "UPDATE Suppliers SET SupplierName=%s, ContactPerson=%s, Phone=%s, Email=%s, Address=%s WHERE SupplierID=%s",
        (data['name'], data['contact_person'], data['phone'], data['email'], data['address'], supplier_id),
        fetch=False
    )
    return jsonify({'success': True})

# DELETE /api/suppliers/<id>
@app.route('/api/suppliers/<int:supplier_id>', methods=['DELETE'])
def api_delete_supplier(supplier_id):
    execute_query("DELETE FROM Suppliers WHERE SupplierID=%s", (supplier_id,), fetch=False)
    return jsonify({'success': True})


# Couriers API
@app.route('/api/couriers')
def api_get_couriers():
    """Get all couriers"""
    query = "SELECT * FROM Couriers ORDER BY CourierName"
    couriers = execute_query(query)
    return jsonify(couriers)

@app.route('/api/couriers', methods=['POST'])
def api_add_courier():
    """Add a new courier"""
    data = request.json
    query = """
        INSERT INTO Couriers (CourierName, CourierPhone)
        VALUES (%s, %s)
    """
    courier_id = execute_query(
        query,
        (data['name'], data['phone']),
        fetch=False
    )
    return jsonify({'success': True, 'courier_id': courier_id})

# PUT /api/couriers/<id>
@app.route('/api/couriers/<int:courier_id>', methods=['PUT'])
def api_update_courier(courier_id):
    data = request.json
    execute_query(
        "UPDATE Couriers SET CourierName=%s, CourierPhone=%s WHERE CourierID=%s",
        (data['name'], data['phone'], courier_id),
        fetch=False
    )
    return jsonify({'success': True})

# DELETE /api/couriers/<id>
@app.route('/api/couriers/<int:courier_id>', methods=['DELETE'])
def api_delete_courier(courier_id):
    execute_query("DELETE FROM Couriers WHERE CourierID=%s", (courier_id,), fetch=False)
    return jsonify({'success': True})


# Payments API
@app.route('/api/payments')
def api_get_payments():
    """Get all payments"""
    query = """
        SELECT p.PaymentID, p.SaleID, s.TotalAmount as SaleAmount,
               p.PaymentMethod, p.AmountPaid, p.PaymentDate, p.Status,
               c.CustomerName, prod.ProductName
        FROM Payments p
        JOIN Sales s ON p.SaleID = s.SaleID
        JOIN Customers c ON s.CustomerID = c.CustomerID
        JOIN Products prod ON s.ProductID = prod.ProductID
        ORDER BY p.PaymentDate DESC
    """
    payments = execute_query(query)
    return jsonify(payments)

@app.route('/api/payments', methods=['GET'])
def get_payments():
    conn = get_db_connection()
    if not conn:
        return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.PaymentID, s.SaleID, c.CustomerName, p.PaymentDate, p.Amount, p.PaymentMethod
        FROM Payments p
        JOIN Sales s ON p.SaleID = s.SaleID
        JOIN Customers c ON s.CustomerID = c.CustomerID
        ORDER BY p.PaymentDate DESC
    """)
    payments = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(payments)

# POST add payment
@app.route('/api/payments', methods=['POST'])
def add_payment():
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False}), 500
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Payments (SaleID, PaymentDate, Amount, PaymentMethod)
        VALUES (%s, %s, %s, %s)
    """, (data['sale_id'], data['payment_date'], data['amount'], data['method']))
    conn.commit()
    payment_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({'success': True, 'PaymentID': payment_id})

# PUT update payment
@app.route('/api/payments/<int:payment_id>', methods=['PUT'])
def update_payment(payment_id):
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False}), 500
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE Payments
        SET SaleID=%s, PaymentDate=%s, Amount=%s, PaymentMethod=%s
        WHERE PaymentID=%s
    """, (data['sale_id'], data['payment_date'], data['amount'], data['method'], payment_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'success': True})

# DELETE payment
@app.route('/api/payments/<int:payment_id>', methods=['DELETE'])
def delete_payment(payment_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False}), 500
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Payments WHERE PaymentID=%s", (payment_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'success': True})


# Inventory API
@app.route('/api/inventory')
def api_get_inventory():
    """Get all inventory"""
    query = """
        SELECT i.InventoryID, i.ProductID, p.ProductName, p.Category,
               i.QuantityInStock, i.WarehouseLocation, i.LastUpdated,
               p.ReorderLevel, p.UnitPrice
        FROM Inventory i
        JOIN Products p ON i.ProductID = p.ProductID
        ORDER BY p.ProductName
    """
    inventory = execute_query(query)
    return jsonify(inventory)

@app.route('/api/inventory', methods=['POST'])
def api_add_inventory():
    data = request.json
    try:
        query = """INSERT INTO Inventory (ProductID, QuantityInStock, WarehouseLocation)
                   VALUES (%s, %s, %s)"""
        inventory_id = execute_query(
            query,
            (data['product_id'], data.get('quantity', 0), data.get('location', 'Main Warehouse')),
            fetch=False
        )
        return jsonify({'success': True, 'inventory_id': inventory_id})
    except Exception as e:
        print(f"Error adding inventory: {e}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/inventory/<int:inventory_id>', methods=['PUT'])
def api_update_inventory(inventory_id):
    """Update inventory"""
    data = request.json
    query = """
        UPDATE Inventory 
        SET QuantityInStock = %s, WarehouseLocation = %s
        WHERE InventoryID = %s
    """
    execute_query(query, (data['quantity'], data['location'], inventory_id), fetch=False)
    return jsonify({'success': True})

# DELETE /api/inventory/<id>
@app.route('/api/inventory/<int:inventory_id>', methods=['DELETE'])
def api_delete_inventory(inventory_id):
    execute_query("DELETE FROM Inventory WHERE InventoryID=%s", (inventory_id,), fetch=False)
    return jsonify({'success': True})


# Order Details API
@app.route('/api/orderdetails')
def api_get_order_details_all():
    """Get all order details"""
    query = """
        SELECT od.OrderID, o.OrderDate, s.SupplierName, 
               p.ProductName, od.QtyOrdered, od.UnitPrice,
               (od.QtyOrdered * od.UnitPrice) as Total
        FROM OrderDetails od
        JOIN Orders o ON od.OrderID = o.OrderID
        JOIN Suppliers s ON o.SupplierID = s.SupplierID
        JOIN Products p ON od.ProductID = p.ProductID
        ORDER BY od.OrderID DESC
    """
    details = execute_query(query)
    return jsonify(details)

@app.route('/api/orderdetails', methods=['POST'])
def api_add_order_detail():
    """Add a new order detail to an existing order"""
    data = request.json
    query = """
        INSERT INTO OrderDetails (OrderID, ProductID, QtyOrdered, UnitPrice)
        VALUES (%s, %s, %s, %s)
    """
    order_detail_id = execute_query(
        query,
        (data['order_id'], data['product_id'], data['qty_ordered'], data['unit_price']),
        fetch=False
    )
    return jsonify({'success': True, 'order_detail_id': order_detail_id})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

