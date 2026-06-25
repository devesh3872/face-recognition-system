import subprocess
from datetime import datetime
from flask import session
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
app.secret_key = "face-recognition-secret"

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

        employee_type = request.form["employee_type"]

        end_date = request.form["end_date"]

        if end_date == "":
            end_date = None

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
            (
                 name,
                 department,
                image_path,
                face_encoding,
                employee_type,
                end_date
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            name,
            department,
            f"/uploads/{filename}",
            json.dumps(encoding.tolist()),
            employee_type,
            end_date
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

    print("TRYING TO DELETE:", name)

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            "DELETE FROM users WHERE name=%s",
            (name,)
        )

        print("ROWS AFFECTED:", cursor.rowcount)

        conn.commit()

        print("DELETE SUCCESS")

    except Exception as e:

        print("DELETE ERROR:", e)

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
    """
@app.route("/cart/<name>")
def cart(name):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM cart WHERE user_name=%s",
        (name,)
    )

    cart_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT product_name, price
        FROM products
        """
    )

    products = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "cart.html",
        name=name,
        products=products,
        cart_count=cart_count
    )
@app.route("/add_to_cart/<name>/<product>/<int:price>")
def add_to_cart(name, product, price):

    try:

        conn = get_connection()
        cursor = conn.cursor()

        print("CONNECTED TO DB")

        cursor.execute(
            """
            INSERT INTO cart
            (user_name, product_name, price)
            VALUES (%s, %s, %s)
            """,
            (name, product, price)
        )

        conn.commit()

        print("INSERT SUCCESS")

        cursor.execute("SELECT * FROM cart")
        rows = cursor.fetchall()

        print("ROWS IN CART:", rows)

        cursor.close()
        conn.close()

    except Exception as e:

        print("ERROR:", e)

    return redirect(f"/cart/{name}")
@app.route("/checkout/<name>")
def checkout(name):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT product_name, price
        FROM cart
        WHERE user_name = %s
        """,
        (name,)
    )

    cart = cursor.fetchall()

    total = sum(
        item[1]
        for item in cart
    )

    cursor.close()
    conn.close()

    return render_template(
        "checkout.html",
        name=name,
        cart=cart,
        total=total
    )
@app.route("/start_cart/<name>")
def start_cart(name):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM cart WHERE user_name=%s",
        (name,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect(f"/cart/{name}")
@app.route("/bill/<name>")
def bill(name):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT product_name, price
        FROM cart
        WHERE user_name=%s
        """,
        (name,)
    )

    items = cursor.fetchall()

    subtotal = sum(item[1] for item in items)

    gst = round(subtotal * 0.18)

    grand_total = subtotal + gst

    invoice_no = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    current_date = datetime.now().strftime(
        "%d-%b-%Y %I:%M %p"
    )

    cursor.close()
    conn.close()

    return render_template(
        "bill.html",
        name=name,
        items=items,
        subtotal=subtotal,
        gst=gst,
        grand_total=grand_total,
        invoice_no=invoice_no,
        current_date=current_date
    )
@app.route("/admin")
def admin():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, product_name, price
        FROM products
        """
    )

    products = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "admin.html",
        products=products
    )
@app.route("/add_product", methods=["POST"])
def add_product():

    product_name = request.form["product_name"]
    price = request.form["price"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO products(product_name, price)
        VALUES(%s, %s)
        """,
        (product_name, price)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/admin")
@app.route("/delete_product/<int:id>")
def delete_product(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM products
        WHERE id=%s
        """,
        (id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/admin")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True, port=8000)