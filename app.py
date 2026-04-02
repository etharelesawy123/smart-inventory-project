from flask import Flask
from routes.product_routes import product_routes
from routes.user_routes import user_routes
from routes.sales_routes import sales_routes
from routes.ai_routes import ai_routes


app = Flask(__name__)

app.register_blueprint(product_routes)
app.register_blueprint(user_routes)
app.register_blueprint(sales_routes)
app.register_blueprint(ai_routes)

@app.route("/")
def home():
    return "Smart Inventory System Backend Running"

if __name__ == "__main__":
    app.run(debug=True)