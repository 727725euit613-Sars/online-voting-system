from flask import Flask, request, jsonify
import sqlite3
import hashlib
import os

app = Flask(__name__)

# Absolute DB path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "voters.db")


def check_admin(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    cursor.execute(
        "SELECT * FROM admin WHERE username=? AND password=?",
        (username, hashed_password)
    )

    admin = cursor.fetchone()
    conn.close()
    return admin


@app.route("/admin_login", methods=["POST"])
def admin_login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    admin = check_admin(username, password)

    if admin:
        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "failed"})


@app.route("/get_voters", methods=["GET"])
def get_voters():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT voter_id, name, gender, age, aadhaar, has_voted
            FROM voters
        """)

        rows = cursor.fetchall()

        columns = ["voter_id", "name", "gender", "age", "aadhaar", "has_voted"]
        data = [dict(zip(columns, row)) for row in rows]

        conn.close()
        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == "__main__":
    app.run(port=5000)