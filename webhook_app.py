import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)


def clean_phone(phone_val):
    if not phone_val:
        return ""
    digits = "".join(filter(str.isdigit, str(phone_val)))
    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]
    return digits


# Ensure database table exists
def init_db():
    conn = sqlite3.connect("consultbae.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT,
            email TEXT,
            phone TEXT,
            city TEXT,
            experience_years REAL,
            skills TEXT,
            source TEXT
        )
    """
    )
    conn.commit()
    conn.close()


@app.route("/webhook/candidate", methods=["POST"])
def receive_candidate():
    data = request.get_json(force=True)

    # Standardize incoming payload
    full_name = str(data.get("full_name", "")).strip().title()
    email = str(data.get("email", "")).strip().lower()
    phone = clean_phone(data.get("phone", ""))
    city = str(data.get("city", "")).strip().title()
    experience_years = data.get("experience_years", None)
    skills = str(data.get("skills", ""))
    source = str(data.get("source", "webhook"))

    # Insert into database
    conn = sqlite3.connect("consultbae.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO candidates (full_name, email, phone, city, experience_years, skills, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        (full_name, email, phone, city, experience_years, skills, source),
    )
    conn.commit()
    conn.close()

    return (
        jsonify(
            {
                "status": "success",
                "message": "Candidate added via webhook!",
                "data": {"full_name": full_name, "email": email, "phone": phone},
            }
        ),
        200,
    )


if __name__ == "__main__":
    init_db()
    app.run(port=5000, debug=True)