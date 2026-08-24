from flask import Flask, render_template, request, redirect, session
from database import get_db
from ai import recommend_food, chatbot_response, smart_food_search, personalized_recommendation

app = Flask(__name__)
app.secret_key = "food_secret_key"

@app.route("/")
def home():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        try:
            db = get_db()
            db.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            db.commit()
            db.close()
            return redirect("/login")
        except:
            return "Email already registered!"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        db.close()

        if user:
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect("/home")

        return "Invalid email or password!"

    return render_template("login.html")

@app.route("/home")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    foods = db.execute("SELECT * FROM foods").fetchall()
    db.close()

    return render_template(
        "home.html",
        name=session["name"],
        foods=foods
    )

@app.route("/add_to_cart/<int:food_id>")
def add_to_cart(food_id):

    if "user_id" not in session:
        return redirect("/login")

    cart = session.get("cart", [])

    cart.append(food_id)

    session["cart"] = cart

    return redirect("/home")

@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect("/login")

    cart = session.get("cart", [])
    db = get_db()

    foods = []

    for food_id in cart:
        food = db.execute(
            "SELECT * FROM foods WHERE id=?",
            (food_id,)
        ).fetchone()

        if food:
            foods.append(food)

    db.close()

    total = sum(food["price"] for food in foods)

    return render_template(
        "cart.html",
        foods=foods,
        total=total
    )


@app.route("/place_order", methods=["POST"])
def place_order():
    if "user_id" not in session:
        return redirect("/login")

    cart = session.get("cart", [])

    if not cart:
        return redirect("/cart")

    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            food_items TEXT,
            total INTEGER,
            status TEXT
        )
    """)

    food_names = []

    total = 0

    for food_id in cart:

        food = db.execute(
            "SELECT * FROM foods WHERE id=?",
            (food_id,)
        ).fetchone()

        if food:
            food_names.append(food["name"])
            total += food["price"]

    db.execute(
        """
        INSERT INTO orders
        (user_id, food_items, total, status)
        VALUES (?, ?, ?, ?)
        """,
        (
            session["user_id"],
            ", ".join(food_names),
            total,
            "Pending"
        )
    )

    db.commit()
    db.close()

    session["cart"] = []

    return redirect("/orders")

@app.route("/orders")
def orders():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    orders = db.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()

    db.close()

    return render_template("orders.html", orders=orders)


@app.route("/recommendations")
def recommendations():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    orders = db.execute(
        "SELECT * FROM orders WHERE user_id=?",
        (session["user_id"],)
    ).fetchall()

    foods = db.execute(
        "SELECT * FROM foods"
    ).fetchall()

    db.close()

    recommended = recommend_food(orders, foods)

    return render_template(
        "recommendations.html",
        foods=recommended
    )

@app.route("/admin")
def admin():
    if session.get("admin") != True:
        return redirect("/admin_login")

    db = get_db()

    foods = db.execute(
        "SELECT * FROM foods ORDER BY id DESC"
    ).fetchall()

    orders = db.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()

    db.close()

    return render_template(
        "admin.html",
        foods=foods,
        orders=orders
    )


@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        if email == "admin@foodie.com" and password == "admin123":
            session["admin"] = True
            return redirect("/admin")

        return "Invalid Admin Login!"

    return render_template("login.html", admin=True)

@app.route("/admin/add_food", methods=["POST"])
def admin_add_food():

    if session.get("admin") != True:
        return redirect("/admin_login")

    name = request.form["name"]
    description = request.form["description"]
    price = request.form["price"]
    category = request.form["category"]
    emoji = request.form["emoji"]

    db = get_db()

    db.execute(
        """
        INSERT INTO foods
        (name, description, price, category, emoji)
        VALUES (?, ?, ?, ?, ?)
        """,
        (name, description, price, category, emoji)
    )

    db.commit()
    db.close()

    return redirect("/admin")

@app.route("/admin/delete_food/<int:food_id>")
def delete_food(food_id):

    if session.get("admin") != True:
        return redirect("/admin_login")

    db = get_db()

    db.execute(
        "DELETE FROM foods WHERE id=?",
        (food_id,)
    )

    db.commit()
    db.close()

    return redirect("/admin")

@app.route("/admin/status/<int:order_id>/<status>")
def update_status(order_id, status):

    if session.get("admin") != True:
        return redirect("/admin_login")

    db = get_db()

    db.execute(
        "UPDATE orders SET status=? WHERE id=?",
        (status, order_id)
    )

    db.commit()
    db.close()

    return redirect("/admin")

@app.route("/chatbot")
def chatbot():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("chatbot.html")


@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return redirect("/login")

    message = request.form["message"]

    db = get_db()
    foods = db.execute("SELECT * FROM foods").fetchall()
    db.close()

    response = chatbot_response(message, foods)

    return render_template(
        "chatbot.html",
        response=response,
        message=message
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/smart-search", methods=["GET", "POST"])
def smart_search():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    foods = db.execute(
        "SELECT * FROM foods"
    ).fetchall()

    results = []
    query = ""

    if request.method == "POST":
        query = request.form.get("query", "")
        results = smart_food_search(query, foods)

    db.close()

    return render_template(
        "smart_search.html",
        foods=results,
        query=query
    )

@app.route("/ai-recommendations", methods=["GET", "POST"])
def ai_recommendations():
    db = get_db()
    foods = db.execute("SELECT * FROM foods").fetchall()

    if request.method == "POST":
        preferences = {
            "category": request.form.get("category", ""),
            "spicy": request.form.get("spicy", ""),
            "type": request.form.get("type", ""),
            "max_price": float(request.form.get("max_price") or 0)
        }

        recommended = personalized_recommendation(
            preferences, foods
        )

        return render_template(
            "recommendations.html",
            foods=recommended
        )

    return render_template(
        "recommendations.html",
        foods=[]
    )
if __name__ == "__main__":
    app.run(debug=True)