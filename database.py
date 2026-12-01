import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "sweet_craft.db"

DEFAULT_CAKES = [
    ("Strawberry Dream", "Celebration", 42.00, "Vanilla sponge layered with fresh strawberries and soft vanilla cream.", "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=1000&q=85"),
    ("Midnight Chocolate", "Classics", 38.00, "A rich chocolate cake finished with smooth dark chocolate ganache.", "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=1000&q=85"),
    ("Lemon Cloud", "Mini Treats", 8.00, "A bright little lemon treat with a cloud of soft meringue.", "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=1000&q=85"),
    ("Blush Birthday", "Celebration", 48.00, "Raspberry cream and vanilla bean in a pretty party-ready cake.", "https://images.unsplash.com/photo-1558301211-0d8c8dbee6ec?auto=format&fit=crop&w=1000&q=85"),
    ("Garden Party", "Classics", 40.00, "A light cake topped with seasonal fruit and whipped cream.", "https://images.unsplash.com/photo-1565958011703-44f9829ba187?auto=format&fit=crop&w=1000&q=85"),
    ("Party Cupcakes", "Mini Treats", 16.00, "A box of four seasonal cupcakes, made for sharing.", "https://images.unsplash.com/photo-1486427944299-d1955d23e34d?auto=format&fit=crop&w=1000&q=85"),
]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'customer',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS cakes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT NOT NULL,
            image TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            cake_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            needed_date TEXT NOT NULL,
            occasion TEXT,
            notes TEXT,
            unit_price REAL NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(cake_id) REFERENCES cakes(id)
        );
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)
        count = conn.execute("SELECT COUNT(*) FROM cakes").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO cakes(name,category,price,description,image) VALUES(?,?,?,?,?)",
                DEFAULT_CAKES
            )

def get_cakes():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM cakes WHERE active=1 ORDER BY id").fetchall()
        return [dict(row) for row in rows]

def get_cake(cake_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM cakes WHERE id=? AND active=1", (cake_id,)).fetchone()
        return dict(row) if row else None

def create_order(user_id, cake_id, quantity, needed_date, occasion, notes):
    cake = get_cake(cake_id)
    if not cake:
        raise ValueError("Selected cake does not exist")
    total = cake["price"] * quantity
    with connect() as conn:
        cur = conn.execute(
            """INSERT INTO orders(user_id,cake_id,quantity,needed_date,occasion,notes,unit_price,total)
               VALUES(?,?,?,?,?,?,?,?)""",
            (user_id, cake_id, quantity, needed_date, occasion, notes, cake["price"], total)
        )
        return cur.lastrowid

def get_user_orders(user_id):
    with connect() as conn:
        rows = conn.execute(
            """SELECT o.*, c.name AS cake_name FROM orders o
               JOIN cakes c ON c.id=o.cake_id WHERE o.user_id=?
               ORDER BY o.created_at DESC""", (user_id,)
        ).fetchall()
        return [dict(row) for row in rows]

def get_all_orders():
    with connect() as conn:
        rows = conn.execute(
            """SELECT o.*, c.name AS cake_name, u.name AS customer_name, u.email
               FROM orders o JOIN cakes c ON c.id=o.cake_id
               JOIN users u ON u.id=o.user_id ORDER BY o.created_at DESC"""
        ).fetchall()
        return [dict(row) for row in rows]

def update_order_status(order_id, status):
    allowed = {"Pending", "Confirmed", "Preparing", "Completed", "Cancelled"}
    if status not in allowed:
        raise ValueError("Invalid order status")
    with connect() as conn:
        conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))

def save_contact_message(name, email, message):
    with connect() as conn:
        conn.execute(
            "INSERT INTO contact_messages(name,email,message) VALUES(?,?,?)",
            (name.strip(), email.strip().lower(), message.strip())
        )

def get_contact_messages():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM contact_messages ORDER BY created_at DESC").fetchall()
        return [dict(row) for row in rows]

def get_dashboard_stats():
    with connect() as conn:
        return {
            "users": conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "orders": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            "messages": conn.execute("SELECT COUNT(*) FROM contact_messages").fetchone()[0],
        }
