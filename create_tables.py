import sqlite3
import pandas as pd

# الاتصال بقاعدة البيانات
conn = sqlite3.connect("inventory.db")
cursor = conn.cursor()

# إنشاء جدول المنتجات
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    category TEXT,
    stock_quantity INTEGER,
    cost_price REAL,
    selling_price REAL,
    safety_stock INTEGER
)
""")

# إنشاء جدول المستخدمين
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT,
    role TEXT
)
""")

# إنشاء جدول المبيعات
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    quantity INTEGER,
    sale_date TEXT,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
""")

#إنشاء جدول التنبيهات
cursor.execute("""
CREATE TABLE IF NOT EXISTS notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    message TEXT,
    date TEXT,
    status TEXT,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
""")


# قراءة Sheet المنتجات
products_data = pd.read_excel("inventory_dataset.xlsx", sheet_name="Products")

for product in products_data.to_dict('records'):
    cursor.execute("""
    INSERT INTO products 
    (product_name, category, stock_quantity, cost_price, selling_price, safety_stock)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        product["product_name"],
        product["category"],
        product["stock_quantity"],
        product["cost_price"],
        product["selling_price"],
        product["safety_stock"]
    ))

# قراءة Sheet المستخدمين
users_data = pd.read_excel("inventory_dataset.xlsx", sheet_name="Users")

# تحديد الأعمدة المطلوبة فقط لتجنب أي عمود إضافي
required_columns = ["username", "password", "role"]
users_data = users_data[required_columns]

for user in users_data.to_dict('records'):
    cursor.execute("""
    INSERT INTO users (username, password, role)
    VALUES (?, ?, ?)
    """, (
        user["username"],
        user["password"],
        user["role"]
    ))

# قراءة Sheet المبيعات
sales_data = pd.read_excel("inventory_dataset.xlsx", sheet_name="Sales")

for index, row in sales_data.iterrows():
    cursor.execute("""
    INSERT INTO sales (product_id, quantity, sale_date)
    VALUES (?, ?, ?)
    """, (
        row["product_id"],
        row["quantity"],
        row["sale_date"]
    ))


# قراءة Sheet التنبيهات
notifications_data = pd.read_excel("inventory_dataset.xlsx", sheet_name="Notifications")

for index, row in notifications_data.iterrows():
    cursor.execute("""
    INSERT INTO notifications (product_id, message, date, status)
    VALUES (?, ?, ?, ?)
    """, (
        row["product_id"],
        row["message"],
        row["date"],
        row["status"]
    ))

# هنا فقط بعد ما يخلص كل الصفوف
conn.commit()
conn.close()

print("Database created and Excel data imported successfully")