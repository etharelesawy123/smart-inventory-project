from flask import Blueprint, request, jsonify
from database.db_connection import get_db_connection

product_routes = Blueprint("product_routes", __name__)

# عرض كل المنتجات
@product_routes.route("/products")
def get_products():

    conn = get_db_connection()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()

    product_list = []

    for product in products:
        product_list.append(dict(product))

    return jsonify(product_list)


# إضافة منتج جديد
@product_routes.route("/add_product", methods=["POST"])
def add_product():

    data = request.json

    product_name = data["product_name"]
    category = data["category"]
    stock_quantity = data["stock_quantity"]
    cost_price = data["cost_price"]
    selling_price = data["selling_price"]
    safety_stock = data["safety_stock"]

    conn = get_db_connection()

    conn.execute(
        "INSERT INTO products (product_name, category, stock_quantity, cost_price, selling_price, safety_stock) VALUES (?, ?, ?, ?, ?, ?)",
        (product_name, category, stock_quantity, cost_price, selling_price, safety_stock)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Product added successfully"})


# المنتجات التي مخزونها قليل
@product_routes.route("/low_stock")
def low_stock():

    conn = get_db_connection()

    products = conn.execute(
        "SELECT * FROM products WHERE stock_quantity <= safety_stock"
    ).fetchall()

    conn.close()

    low_stock_list = []

    for product in products:
        low_stock_list.append(dict(product))

    return jsonify(low_stock_list)


# توليد التنبيهات
@product_routes.route("/generate_alerts")
def generate_alerts():

    conn = get_db_connection()

    products = conn.execute(
        "SELECT * FROM products WHERE stock_quantity <= safety_stock"
    ).fetchall()

    for product in products:

        message = f"Low stock alert for {product['product_name']}"

        conn.execute(
            "INSERT INTO notifications (product_id, message, date, status) VALUES (?, ?, date('now'), 'unread')",
            (product["product_id"], message)
        )

    conn.commit()
    conn.close()

    return jsonify({"message": "Alerts generated successfully"})


# ==============================
# Smart Notifications 🔔
# ==============================
@product_routes.route("/notifications")
def get_notifications():

    conn = get_db_connection()

    result = conn.execute("""
        SELECT 
            p.product_name,
            p.stock_quantity,
            p.safety_stock,
            p.lead_time,

            IFNULL(SUM(s.quantity) / 
            COUNT(DISTINCT DATE(s.sale_date)), 0) AS avg_daily_sales

        FROM products p
        LEFT JOIN sales s 
        ON p.product_id = s.product_id

        GROUP BY p.product_id
    """).fetchall()

    notifications = []

    for row in result:

        avg_daily_sales = row["avg_daily_sales"]

        reorder_point = (avg_daily_sales * row["lead_time"]) + row["safety_stock"]

        current_stock = row["stock_quantity"]

        if current_stock <= reorder_point:

            recommended_order = int((reorder_point - current_stock) + 10)

            notifications.append({
                "product_name": row["product_name"],
                "current_stock": current_stock,
                "reorder_point": round(reorder_point, 2),
                "recommended_order": recommended_order,
                "alert": "⚠ Low Stock"
            })

    conn.close()

    return jsonify(notifications)