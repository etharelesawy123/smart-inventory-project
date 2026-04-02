from flask import Blueprint, request, jsonify
from database.db_connection import get_db_connection

user_routes = Blueprint("user_routes", __name__)


# Login API
@user_routes.route("/login", methods=["POST"])
def login():

    data = request.json

    username = data["username"]
    password = data["password"]

    conn = get_db_connection()

    user = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    ).fetchone()

    conn.close()

    if user:
        return jsonify({
            "message": "Login successful",
            "role": user["role"]
        })
    else:
        return jsonify({
            "message": "Invalid username or password"
        })


# Get all users API
@user_routes.route("/users")
def get_users():

    conn = get_db_connection()

    users = conn.execute("SELECT * FROM users").fetchall()

    conn.close()

    user_list = []

    for user in users:
        user_list.append(dict(user))

    return jsonify(user_list)