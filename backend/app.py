from flask import Flask, request, jsonify
from flask_cors import CORS
import oracledb
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB_USER = "system"
DB_PASSWORD = "Admin#123"
DB_DSN = oracledb.makedsn("127.0.0.1", 1521, sid="xe")


# ---------------- GET ITEMS ----------------
@app.route("/items", methods=["GET"])
def get_items():
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, quantity, g_date, reminder, status
            FROM LISHA_NAIK_GROCERY
            ORDER BY id
        """)

        rows = cursor.fetchall()

        items = []
        for r in rows:
            items.append({
                "id": r[0],
                "name": r[1],
                "quantity": r[2],
                "date": r[3].strftime("%Y-%m-%d") if r[3] else "",
                "reminder": r[4],
                "status": r[5]
            })

        cursor.close()
        conn.close()
        return jsonify(items)

    except Exception as e:
        print("GET ITEMS ERROR:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- ADD ITEM ----------------
@app.route("/add_product", methods=["POST"])
def add_product():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data received"}), 400

        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        # Smallest available ID
        cursor.execute("""
            SELECT NVL(MIN(id), 1)
            FROM (
                SELECT LEVEL AS id
                FROM dual
                CONNECT BY LEVEL <= (SELECT NVL(MAX(id),0)+1 FROM LISHA_NAIK_GROCERY)
                MINUS
                SELECT id FROM LISHA_NAIK_GROCERY
            )
        """)
        next_id = cursor.fetchone()[0]

        # Convert date
        try:
            g_date = datetime.strptime(data.get("date"), "%Y-%m-%d").date()
        except Exception:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400

        # OUT parameter for message
        status_message = cursor.var(str)

        # Call ADD procedure
        cursor.callproc("add_grocery_proc", [
            next_id,
            data.get("name"),
            int(data.get("quantity")),
            g_date,
            data.get("reminder"),
            status_message
        ])

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": status_message.getvalue()})

    except Exception as e:
        print("ADD PRODUCT ERROR:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- UPDATE ITEM ----------------
@app.route("/update/<int:item_id>", methods=["PUT"])
def update_item(item_id):
    try:
        data = request.get_json()

        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        # Convert date
        try:
            g_date = datetime.strptime(data.get("date"), "%Y-%m-%d").date()
        except Exception:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400

        # OUT message
        status_message = cursor.var(str)

        # Call UPDATE procedure
        cursor.callproc("update_grocery_proc", [
            item_id,
            data.get("name"),
            int(data.get("quantity")),
            g_date,
            data.get("reminder"),
            status_message
        ])

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": status_message.getvalue()})

    except Exception as e:
        print("UPDATE ERROR:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- DELETE ITEM ----------------
@app.route("/delete/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        cursor.callproc("delete_grocery_proc", [item_id])

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Item deleted successfully"})

    except Exception as e:
        print("DELETE ERROR:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("Backend is running at http://127.0.0.1:5000")
    app.run(debug=True)
