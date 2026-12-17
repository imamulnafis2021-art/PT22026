
from flask import Flask, request, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD", "app123"),
    "database": os.getenv("DB_NAME", "course_db")
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def initialize_database():
    for attempt in range(30):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS courses (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(150) NOT NULL UNIQUE,
                    instructor VARCHAR(100) NOT NULL,
                    duration VARCHAR(50) NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS registrations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_name VARCHAR(100) NOT NULL,
                    email VARCHAR(150) NOT NULL,
                    course_id INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_registration (email, course_id),
                    FOREIGN KEY (course_id) REFERENCES courses(id)
                )
            """)

            sample_courses = [
                ("Introduction to Python", "Ahmed Zahir", "8 Weeks"),
                ("Machine Learning", "John Smith", "10 Weeks"),
                ("Web Development", "Sarah Lee", "6 Weeks"),
                ("Database Management", "David Kim", "8 Weeks")
            ]

            cursor.executemany("""
                INSERT IGNORE INTO courses (title, instructor, duration)
                VALUES (%s, %s, %s)
            """, sample_courses)

            conn.commit()
            cursor.close()
            conn.close()

            print("Database initialized successfully!")
            return

        except mysql.connector.Error as error:
            print(f"Database connection attempt {attempt + 1}: {error}")
            time.sleep(2)

    raise RuntimeError("Could not connect to MySQL database.")


@app.route("/api/health")
def health():
    return jsonify({"status": "Backend is running"})


@app.route("/api/courses", methods=["GET"])
def get_courses():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM courses ORDER BY id")
    courses = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(courses)


@app.route("/api/registrations", methods=["GET"])
def get_registrations():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.id, r.student_name, r.email,
               c.title AS course_title
        FROM registrations r
        JOIN courses c ON r.course_id = c.id
        ORDER BY r.id DESC
    """)

    registrations = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(registrations)


@app.route("/api/registrations", methods=["POST"])
def add_registration():
    data = request.get_json(silent=True) or {}

    name = str(data.get("student_name", "")).strip()
    email = str(data.get("email", "")).strip()
    course_id = data.get("course_id")

    if not name or not email or not course_id:
        return jsonify({"error": "All fields are required."}), 400

    try:
        course_id = int(course_id)
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO registrations
            (student_name, email, course_id)
            VALUES (%s, %s, %s)
        """, (name, email, course_id))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Registration successful!"}), 201

    except mysql.connector.IntegrityError:
        return jsonify({
            "error": "This email is already registered for this course, or the course does not exist."
        }), 409

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid course ID."}), 400


@app.route("/api/registrations/<int:registration_id>", methods=["DELETE"])
def delete_registration(registration_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM registrations WHERE id = %s",
        (registration_id,)
    )

    deleted = cursor.rowcount
    conn.commit()

    cursor.close()
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Registration not found."}), 404

    return jsonify({"message": "Registration deleted successfully."})


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
