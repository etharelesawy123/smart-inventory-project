from flask import Blueprint, request, jsonify
from database.db_connection import get_db_connection

# إنشاء Blueprint خاص بالمبيعات
sales_routes = Blueprint("sales_routes", __name__)


# ==============================
# إضافة عملية بيع
# ==============================
@sales_routes.route("/add_sale", methods=["POST"])
def add_sale():

    data = request.json

    product_id = data["product_id"]
    quantity = data["quantity"]
    sale_date = data["sale_date"]

    conn = get_db_connection()

    # تسجيل عملية البيع
    conn.execute(
        "INSERT INTO sales (product_id, quantity, sale_date) VALUES (?, ?, ?)",
        (product_id, quantity, sale_date)
    )

    # تقليل كمية المنتج في المخزون
    conn.execute(
        "UPDATE products SET stock_quantity = stock_quantity - ? WHERE product_id = ?",
        (quantity, product_id)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Sale recorded successfully"})


# ==============================
# عرض كل المبيعات (مع اسم المنتج)
# ==============================
@sales_routes.route("/sales")
def get_sales():

    conn = get_db_connection()

    sales = conn.execute("""
        SELECT s.sale_id, p.product_name, s.quantity, s.sale_date
        FROM sales s
        JOIN products p
        ON s.product_id = p.product_id
    """).fetchall()

    conn.close()

    return jsonify([dict(sale) for sale in sales])


# ==============================
# إجمالي المبيعات
# ==============================
@sales_routes.route("/total_sales")
def total_sales():

    conn = get_db_connection()

    result = conn.execute("""
        SELECT SUM(s.quantity * p.selling_price) AS total_sales
        FROM sales s
        JOIN products p
        ON s.product_id = p.product_id
    """).fetchone()

    conn.close()

    return jsonify({
        "total_sales": result["total_sales"]
    })


# ==============================
# المنتج الأكثر مبيعًا
# ==============================
@sales_routes.route("/best_selling_product")
def best_selling_product():

    conn = get_db_connection()

    result = conn.execute("""
        SELECT p.product_name, SUM(s.quantity) AS total_sold
        FROM sales s
        JOIN products p
        ON s.product_id = p.product_id
        GROUP BY p.product_name
        ORDER BY total_sold DESC
        LIMIT 1
    """).fetchone()

    conn.close()

    return jsonify(dict(result))


# ==============================
# اتجاه المبيعات (Trend)
# ==============================
@sales_routes.route("/sales_trend")
def sales_trend():

    conn = get_db_connection()

    result = conn.execute("""
        SELECT 
        strftime('%m', sale_date) as month,
        SUM(quantity) as total_sales
        FROM sales
        GROUP BY month
        ORDER BY month DESC
        LIMIT 2
    """).fetchall()

    conn.close()

    if len(result) < 2:
        return jsonify({"trend": "Not enough data"})

    last_month = result[0]["total_sales"]
    previous_month = result[1]["total_sales"]

    if last_month > previous_month:
        trend = "Increasing"
    elif last_month < previous_month:
        trend = "Decreasing"
    else:
        trend = "Stable"

    return jsonify({
        "trend": trend
    })


# ==============================
# Monthly Sales (للـ Chart)
# ==============================
@sales_routes.route("/monthly_sales")
def monthly_sales():

    conn = get_db_connection()

    result = conn.execute("""
        SELECT 
        strftime('%m', sale_date) as month,
        SUM(quantity) as total_sales
        FROM sales
        GROUP BY month
    """).fetchall()

    conn.close()

    return jsonify([dict(row) for row in result])


# ==============================
# Dashboard API 
# ==============================
@sales_routes.route("/dashboard")
def dashboard():

    conn = get_db_connection()

    total_sales = conn.execute("""
        SELECT SUM(s.quantity * p.selling_price) AS total
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
    """).fetchone()["total"]
    best_product = conn.execute("""
        SELECT p.product_name, SUM(s.quantity) AS total_sold
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_name
        ORDER BY total_sold DESC
        LIMIT 1
    """).fetchone()

    low_stock = conn.execute("""
        SELECT COUNT(*) as count
        FROM products
        WHERE stock_quantity <= safety_stock
    """).fetchone()["count"]

    monthly_sales = conn.execute("""
        SELECT 
        strftime('%m', sale_date) as month,
        SUM(quantity) as total
        FROM sales
        GROUP BY month
    """).fetchall()

    conn.close()

    return jsonify({
        "total_sales": total_sales,
        "best_product": dict(best_product) if best_product else None,
        "low_stock_count": low_stock,
        "monthly_sales": [dict(row) for row in monthly_sales]
    })


# ==============================
# Inventory Status 
# ==============================
@sales_routes.route("/inventory-status")
def inventory_status():

    conn = get_db_connection()

    result = conn.execute("""
        SELECT 
            p.product_id,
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

    inventory_list = []

    for row in result:

        avg_daily_sales = row["avg_daily_sales"]

        reorder_point = (avg_daily_sales * row["lead_time"]) + row["safety_stock"]

        inventory_list.append({
            "product_name": row["product_name"],
            "current_stock": row["stock_quantity"],
            "average_daily_sales": round(avg_daily_sales, 2),
            "reorder_point": round(reorder_point, 2)
        })

    conn.close()

    return jsonify(inventory_list)

# ==============================
# Smart Recommendations 
# ==============================
@sales_routes.route("/recommendations")
def recommendations():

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

    recommendations_list = []

    for row in result:

        avg_daily_sales = row["avg_daily_sales"]

        reorder_point = (avg_daily_sales * row["lead_time"]) + row["safety_stock"]

        current_stock = row["stock_quantity"]

        # شرط التنبيه
        if current_stock <= reorder_point:

            recommended_order = int((reorder_point - current_stock) + 10)

            recommendations_list.append({
                "product_name": row["product_name"],
                "current_stock": current_stock,
                "reorder_point": round(reorder_point, 2),
                "recommended_order": recommended_order,
                "message": f"Order {recommended_order} units now"
            })

    conn.close()

    return jsonify(recommendations_list)