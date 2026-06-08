from flask import (
    Flask,
    render_template,
    request,
    send_from_directory,
    redirect
)
import subprocess
import os
import numpy as np
import json

from face_utils import get_face_encoding
from db import get_connection

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------- HOME ----------------
@app.route("/")
def index():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return render_template(
        "index.html",
        user_count=user_count
    )


# ---------------- SERVE IMAGES ----------------
@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        department = request.form["department"]

        file = request.files["image"]

        filename = file.filename

        filepath = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        file.save(filepath)

        encoding = get_face_encoding(filepath)

        if encoding is None:
            return "No face detected in image."

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE name = %s",
            (name,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            cursor.close()
            conn.close()

            return "User already registered."

        cursor.execute("""
            INSERT INTO users
            (name, department, image_path, face_encoding)
            VALUES (%s, %s, %s, %s)
        """, (
            name,
            department,
            f"/uploads/{filename}",
            json.dumps(encoding.tolist())
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return "User Registered Successfully!"

    return render_template("register.html")


# ---------------- RECOGNIZE ----------------
@app.route("/recognize", methods=["GET", "POST"])
def recognize():

    if request.method == "POST":

        file = request.files["image"]

        filepath = os.path.join(
            UPLOAD_FOLDER,
            file.filename
        )

        file.save(filepath)

        unknown_encoding = get_face_encoding(filepath)

        if unknown_encoding is None:
            return "No face detected in image."

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                name,
                department,
                image_path,
                face_encoding
            FROM users
        """)

        users = cursor.fetchall()

        best_match = None
        best_distance = 999

        for user in users:

            name, department, image_path, encoding_str = user

            stored_encoding = np.array(
                json.loads(encoding_str)
            )

            distance = np.linalg.norm(
                stored_encoding - unknown_encoding
            )

            if distance < best_distance:

                best_distance = distance

                best_match = (
                    name,
                    department,
                    image_path
                )

        cursor.close()
        conn.close()

        if best_match and best_distance < 0.45:

            confidence = round(
                (1 - best_distance) * 100,
                2
            )

            return render_template(
                "result.html",
                name=best_match[0],
                department=best_match[1],
                image_path=best_match[2],
                confidence=confidence
            )

        return render_template("no_match.html")

    return render_template("recognize.html")


# ---------------- DIRECTORY ----------------
@app.route("/directory")
def directory():

    search_query = request.args.get(
        "search",
        ""
    )

    conn = get_connection()
    cursor = conn.cursor()

    if search_query:

        cursor.execute(
            """
            SELECT
                name,
                department,
                image_path
            FROM users
            WHERE name LIKE %s
            """,
            (f"%{search_query}%",)
        )

    else:

        cursor.execute(
            """
            SELECT
                name,
                department,
                image_path
            FROM users
            """
        )

    users = cursor.fetchall()

    user_count = len(users)

    cursor.close()
    conn.close()

    return render_template(
        "directory.html",
        users=users,
        user_count=user_count,
        search_query=search_query
    )


# ---------------- DELETE USER ----------------
@app.route("/delete/<name>")
def delete_user(name):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT image_path FROM users WHERE name = %s",
        (name,)
    )

    user = cursor.fetchone()

    if user:

        image_path = user[0]

        filename = image_path.replace(
            "/uploads/",
            ""
        )

        full_path = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        if os.path.exists(full_path):
            os.remove(full_path)

    cursor.execute(
        "DELETE FROM users WHERE name = %s",
        (name,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/directory")


# ---------------- EDIT USER ----------------
@app.route("/edit/<name>", methods=["GET", "POST"])
def edit_user(name):

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        new_name = request.form["name"]
        department = request.form["department"]

        cursor.execute(
            """
            UPDATE users
            SET name=%s,
                department=%s
            WHERE name=%s
            """,
            (
                new_name,
                department,
                name
            )
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/directory")

    cursor.execute(
        """
        SELECT name, department
        FROM users
        WHERE name=%s
        """,
        (name,)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template(
        "edit_user.html",
        user=user
    )
@app.route("/webcam")
def webcam():

    import os

    os.system("start cmd /k python webcam_recognition.py")

    return """
    <h2>Webcam Recognition Started</h2>
    <a href="/">Back to Home</a>
    """
# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)