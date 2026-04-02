from flask import Blueprint, request, jsonify
from database.db_connection import get_db_connection

ai_routes = Blueprint("ai_routes", __name__)

@ai_routes.route("/ask", methods=["POST"])
def ask_ai():

    data = request.json
    question = data.get("question", "").lower().strip()

    conn = get_db_connection()
    response = {}

    # ==============================
    # 1️⃣ Best Selling Product
    # ==============================
    if (
        "best" in question
        or "top" in question
        or "افضل" in question
    ):

        result = conn.execute("""
            SELECT p.product_name, SUM(s.quantity) as total_sold
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            GROUP BY s.product_id
            ORDER BY total_sold DESC
            LIMIT 1
        """).fetchone()

        if result and result["product_name"]:
            response = {
                "message": f"🔥 Top selling product is {result['product_name']}",
                "recommendation": "Consider increasing stock for this product",
                "data": {
                    "product_name": result["product_name"],
                    "total_sold": result["total_sold"] or 0
                }
            }
        else:
            response = {
                "message": "⚠ No sales data available",
                "recommendation": "Add sales data to get insights",
                "data": {}
            }

    # ==============================
    # 2️⃣ Low Stock Products
    # ==============================
    elif (
        "low" in question
        or "stock" in question
        or "مخزون" in question
        or "قليل" in question
    ):

        products = conn.execute("""
            SELECT product_name, stock_quantity
            FROM products
            WHERE stock_quantity <= safety_stock
        """).fetchall()

        data_list = [dict(p) for p in products]
        count = len(data_list)

        if count > 0:
            message = f"⚠ {count} products are low in stock."
            recommendation = "Order stock within 2-3 days"
        else:
            message = "✅ All products are in good stock."
            recommendation = "No action needed"

        response = {
            "message": message,
            "recommendation": recommendation,
            "data": data_list
        }

    # ==============================
    # 3️⃣ Total Sales
    # ==============================
    elif (
        ("total" in question and "sales" in question)
        or "اجمالي" in question
        or "مبيعات" in question
    ):

        result = conn.execute("""
            SELECT SUM(s.quantity * p.selling_price) as total_sales
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
        """).fetchone()

        total = result["total_sales"] if result and result["total_sales"] else 0

        response = {
            "message": f"💰 Total sales = {total}",
            "recommendation": "Monitor sales trends for better decisions",
            "data": {
                "total_sales": total
            }
        }

    # ==============================
    # 4️⃣ Needs Restock
    # ==============================
    elif (
        "restock" in question
        or "order" in question
        or "اطلب" in question
        or "طلب" in question
        or "محتاج" in question
        or "ناقص" in question
    ):

        products = conn.execute("""
            SELECT product_name
            FROM products
            WHERE stock_quantity <= safety_stock
        """).fetchall()

        data_list = [dict(p) for p in products]
        count = len(data_list)

        if count > 0:
            message = f"📦 {count} products need restocking."
            recommendation = "Place an order as soon as possible"
        else:
            message = "✅ No products need restocking."
            recommendation = "Stock levels are fine"

        response = {
            "message": message,
            "recommendation": recommendation,
            "data": data_list
        }
        # ==============================
    # 5️⃣ Least Selling Products
    # ==============================
    elif (
        "least" in question
        or "worst" in question
        or "اقل" in question
    ):

        products = conn.execute("""
            SELECT p.product_name, SUM(s.quantity) as total_sold
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            GROUP BY s.product_id
            ORDER BY total_sold ASC
            LIMIT 5
        """).fetchall()

        data_list = [dict(p) for p in products]

        response = {
            "message": "📉 Least selling products",
            "recommendation": "Consider promotions or discounts",
            "data": data_list
        }

    # ==============================
    # ❌ Unknown Question
    # ==============================
    else:
        response = {
            "message": "❌ Sorry, I didn't understand the question",
            "recommendation": "Try asking about sales, stock, or products",
            "data": []
        }

    conn.close()

    return jsonify(response)