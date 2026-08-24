import sqlite3

def get_db():
    conn = sqlite3.connect("food.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()

def add_food():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price INTEGER NOT NULL,
            category TEXT,
            emoji TEXT
        )
    """)

    count = db.execute("SELECT COUNT(*) FROM foods").fetchone()[0]

    if count == 0:
        foods = [
            ("Margherita Pizza", "Classic cheese & tomato pizza", 199, "Pizza", "🍕"),
            ("Cheese Burger", "Juicy burger with fresh cheese", 149, "Burger", "🍔"),
            ("Italian Pasta", "Creamy pasta with herbs", 179, "Pasta", "🍝"),
            ("Veg Sandwich", "Fresh vegetables & delicious sauce", 99, "Sandwich", "🥪")
        ]

        db.executemany(
            "INSERT INTO foods (name, description, price, category, emoji) VALUES (?, ?, ?, ?, ?)",
            foods
        )

    db.commit()
    db.close()

add_food()