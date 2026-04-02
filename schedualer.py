import schedule
import time
from database.db_connection import get_db_connection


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

    print("Alerts checked and generated")


# تشغيله كل يوم
schedule.every().day.at("09:00").do(generate_alerts)

while True:
    schedule.run_pending()
    time.sleep(60)