from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

app = Flask(__name__)
app.config.from_object(Config)


def get_db_connection():
    return pymysql.connect(
        host=app.config["DB_HOST"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        database=app.config["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def ensure_default_admin():
    """Creates a default admin account (admin / admin123) if users table is empty."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM users")
            if cur.fetchone()["cnt"] == 0:
                cur.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    ("admin", generate_password_hash("admin123")),
                )
        conn.commit()
    finally:
        conn.close()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access SmartStock.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# -------------------- AUTHENTICATION --------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    ensure_default_admin()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cur.fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# -------------------- DASHBOARD --------------------

@app.route("/")
@login_required
def dashboard():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total_products FROM products")
            total_products = cur.fetchone()["total_products"]

            cur.execute("SELECT COALESCE(SUM(quantity), 0) AS total_units FROM products")
            total_units = cur.fetchone()["total_units"]

            cur.execute("SELECT COALESCE(SUM(quantity * unit_price), 0) AS total_value FROM products")
            total_value = cur.fetchone()["total_value"]

            cur.execute("SELECT * FROM products WHERE quantity <= min_stock ORDER BY quantity ASC")
            low_stock_items = cur.fetchall()

            cur.execute("SELECT * FROM stock_history ORDER BY created_at DESC LIMIT 8")
            recent_transactions = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_units=total_units,
        total_value=total_value,
        low_stock_items=low_stock_items,
        recent_transactions=recent_transactions,
    )


# -------------------- READ & SEARCH PRODUCTS --------------------

@app.route("/products")
@login_required
def products():
    search = request.args.get("search", "").strip()
    filter_status = request.args.get("status", "all")

    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if search:
        query += " AND (name LIKE %s OR sku LIKE %s OR category LIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if filter_status == "low":
        query += " AND quantity <= min_stock"

    query += " ORDER BY name ASC"

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            product_list = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "products.html",
        products=product_list,
        search=search,
        filter_status=filter_status,
    )


# -------------------- CREATE PRODUCT --------------------

@app.route("/products/add", methods=["GET", "POST"])
@login_required
def add_product():
    if request.method == "POST":
        sku = request.form.get("sku", "").strip().upper()
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        quantity = int(request.form.get("quantity", 0))
        min_stock = int(request.form.get("min_stock", 10))
        unit_price = float(request.form.get("unit_price", 0.0))

        if quantity < 0 or min_stock < 0 or unit_price < 0:
            flash("Quantities and price cannot be negative.", "danger")
            return redirect(url_for("add_product"))

        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO products (sku, name, category, quantity, min_stock, unit_price)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (sku, name, category, quantity, min_stock, unit_price),
                )
                product_id = cur.lastrowid

                if quantity > 0:
                    cur.execute(
                        """INSERT INTO stock_history
                           (product_id, product_name, action_type, quantity_changed, previous_quantity, new_quantity, note, performed_by)
                           VALUES (%s, %s, 'INITIAL', %s, 0, %s, 'Initial stock on product creation', %s)""",
                        (product_id, name, quantity, quantity, session["username"]),
                    )
            conn.commit()
            flash(f"Product '{name}' added successfully.", "success")
            return redirect(url_for("products"))
        except pymysql.IntegrityError:
            conn.rollback()
            flash(f"SKU '{sku}' already exists. Please use a unique SKU.", "danger")
        finally:
            conn.close()

    return render_template("add_product.html")


# -------------------- UPDATE PRODUCT DETAILS --------------------

@app.route("/products/edit/<int:product_id>", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM products WHERE id = %s", (product_id,))
            product = cur.fetchone()

            if not product:
                flash("Product not found.", "danger")
                return redirect(url_for("products"))

            if request.method == "POST":
                sku = request.form.get("sku", "").strip().upper()
                name = request.form.get("name", "").strip()
                category = request.form.get("category", "").strip()
                min_stock = int(request.form.get("min_stock", 10))
                unit_price = float(request.form.get("unit_price", 0.0))

                cur.execute(
                    """UPDATE products
                       SET sku = %s, name = %s, category = %s, min_stock = %s, unit_price = %s
                       WHERE id = %s""",
                    (sku, name, category, min_stock, unit_price, product_id),
                )
                conn.commit()
                flash(f"Updated '{name}' details.", "success")
                return redirect(url_for("products"))
    except pymysql.IntegrityError:
        conn.rollback()
        flash("SKU conflict with another product.", "danger")
    finally:
        conn.close()

    return render_template("edit_product.html", product=product)


# -------------------- DELETE PRODUCT --------------------

@app.route("/products/delete/<int:product_id>", methods=["POST"])
@login_required
def delete_product(product_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT name FROM products WHERE id = %s", (product_id,))
            product = cur.fetchone()
            if product:
                cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
                conn.commit()
                flash(f"Deleted '{product['name']}'.", "info")
    finally:
        conn.close()
    return redirect(url_for("products"))


# -------------------- STOCK MANAGEMENT (+ ADD / - REMOVE) --------------------

@app.route("/products/stock/<int:product_id>", methods=["POST"])
@login_required
def update_stock(product_id):
    action = request.form.get("action")  # 'ADD' or 'REMOVE'
    amount = int(request.form.get("amount", 0))
    note = request.form.get("note", "").strip() or ("Restocked inventory" if action == "ADD" else "Sold / Issued stock")

    if amount <= 0:
        flash("Quantity change must be greater than zero.", "danger")
        return redirect(url_for("products"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM products WHERE id = %s FOR UPDATE", (product_id,))
            product = cur.fetchone()

            if not product:
                flash("Product not found.", "danger")
                return redirect(url_for("products"))

            prev_qty = product["quantity"]

            if action == "ADD":
                new_qty = prev_qty + amount
            elif action == "REMOVE":
                if amount > prev_qty:
                    flash(f"Cannot remove {amount} units of '{product['name']}' — only {prev_qty} in stock.", "danger")
                    return redirect(url_for("products"))
                new_qty = prev_qty - amount
            else:
                flash("Invalid stock action.", "danger")
                return redirect(url_for("products"))

            cur.execute("UPDATE products SET quantity = %s WHERE id = %s", (new_qty, product_id))
            cur.execute(
                """INSERT INTO stock_history
                   (product_id, product_name, action_type, quantity_changed, previous_quantity, new_quantity, note, performed_by)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (product_id, product["name"], action, amount, prev_qty, new_qty, note, session["username"]),
            )
        conn.commit()

        status_msg = f"Updated {product['name']}: {prev_qty} → {new_qty}."
        if new_qty <= product["min_stock"]:
            flash(f"{status_msg} WARNING: Low stock alert triggered!", "warning")
        else:
            flash(status_msg, "success")
    finally:
        conn.close()

    return redirect(url_for("products"))


# -------------------- STOCK HISTORY --------------------

@app.route("/history")
@login_required
def stock_history():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM stock_history ORDER BY created_at DESC")
            transactions = cur.fetchall()
    finally:
        conn.close()

    return render_template("stock_history.html", transactions=transactions)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)