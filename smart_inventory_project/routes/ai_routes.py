from flask import Blueprint, request, jsonify
from database.db_connection import get_db_connection

ai_routes = Blueprint("ai_routes", __name__)

@ai_routes.route("/ask_ai", methods=["POST"])
def ask_ai():

    data = request.json
    question = data["question"].lower()

    conn = get_db_connection()

    # Best selling product
    if "best" in question and "product" in question:

        result = conn.execute("""
            SELECT p.product_name, SUM(s.quantity) as total_sold
            FROM sales s
            JOIN products p
            ON s.product_id = p.product_id
            GROUP BY s.product_id
            ORDER BY total_sold DESC
            LIMIT 1
        """).fetchone()

        conn.close()

        return jsonify({
            "answer": f"The best selling product is {result['product_name']} with {result['total_sold']} sales."
        })

    # Low stock products
    elif "low" in question and "stock" in question:

        products = conn.execute("""
            SELECT product_name, stock_quantity
            FROM products
            WHERE stock_quantity <= safety_stock
        """).fetchall()

        conn.close()

        result = []

        for p in products:
            result.append(dict(p))

        return jsonify(result)

    # Total sales
    elif "total" in question and "sales" in question:

        result = conn.execute("""
            SELECT SUM(s.quantity * p.selling_price) as total_sales
            FROM sales s
            JOIN products p
            ON s.product_id = p.product_id
        """).fetchone()

        conn.close()

        return jsonify({
            "answer": f"Total sales are {result['total_sales']}"
        })

    else:
        conn.close()

        return jsonify({
            "answer": "Sorry, I don't understand the question."
        })