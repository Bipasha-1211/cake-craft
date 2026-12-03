import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "sweet_craft.db"

DEFAULT_CAKES = [
    ("Strawberry Dream", "Celebration", 42.00, "Vanilla sponge layered with strawberry filling and soft vanilla cream.", "🎂"),
    ("Midnight Chocolate", "Classics", 38.00, "A rich chocolate cake finished with smooth chocolate ganache.", "🍫"),
    ("Lemon Cloud", "Mini Treats", 8.00, "A bright lemon treat with a cloud of soft meringue.", "🍋"),
    ("Blush Birthday", "Celebration", 48.00, "Raspberry cream and vanilla bean in a party-ready cake.", "🌸"),
    ("Garden Party", "Classics", 40.00, "A light cake topped with seasonal fruit and whipped cream.", "🍓"),
    ("Party Cupcakes", "Mini Treats", 16.00, "A box of four seasonal cupcakes, made for sharing.", "🧁"),
    ("Vanilla Wedding Cake", "Wedding", 120.00, "Elegant vanilla layers with smooth buttercream for your special day.", "💍"),
    ("Caramel Biscoff", "Classics", 44.00, "Soft sponge with caramel cream and a biscoff-inspired finish.", "🍯"),
]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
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
            price REAL NOT NULL CHECK(price >= 0),
            description TEXT NOT NULL,
            image TEXT NOT NULL DEFAULT '🍰',
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            cake_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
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
                DEFAULT_CAKES,
            )

def get_cakes():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM cakes WHERE active=1 ORDER BY id").fetchall()
        return [dict(row) for row in rows]

def create_orders(user_id, order_lines, needed_date, occasion="", notes=""):
    """Save all cart lines as one atomic database transaction."""
    if not order_lines:
        raise ValueError("Your cart is empty.")
    clean_lines = []
    for cake_id, quantity in order_lines:
        cake_id = int(cake_id)
        quantity = int(quantity)
        if quantity < 1 or quantity > 20:
            raise ValueError("Each cake quantity must be between 1 and 20.")
        clean_lines.append((cake_id, quantity))
    order_ids = []
    try:
        with connect() as conn:
            for cake_id, quantity in clean_lines:
                cake = conn.execute(
                    "SELECT id, price FROM cakes WHERE id=? AND active=1", (cake_id,)
                ).fetchone()
                if cake is None:
                    raise ValueError("One of the selected cakes is no longer available.")
                unit_price = float(cake["price"])
                total = unit_price * quantity
                cursor = conn.execute(
                    """INSERT INTO orders
                       (user_id,cake_id,quantity,needed_date,occasion,notes,unit_price,total)
                       VALUES(?,?,?,?,?,?,?,?)""",
                    (
                        int(user_id), cake_id, quantity, str(needed_date),
                        occasion.strip(), notes.strip(), unit_price, total,
                    ),
                )
                order_ids.append(cursor.lastrowid)
    except sqlite3.IntegrityError as exc:
        raise RuntimeError("We couldn't save this order. Please log in again and retry.") from exc
    return order_ids

def get_user_orders(user_id):
    with connect() as conn:
        rows = conn.execute(
            """SELECT o.*, c.name AS cake_name
               FROM orders o JOIN cakes c ON c.id=o.cake_id
               WHERE o.user_id=? ORDER BY o.created_at DESC, o.id DESC""",
            (int(user_id),),
        ).fetchall()
        return [dict(row) for row in rows]

def get_all_orders():
    with connect() as conn:
        rows = conn.execute(
            """SELECT o.*, c.name AS cake_name, u.name AS customer_name, u.email
               FROM orders o
               JOIN cakes c ON c.id=o.cake_id
               JOIN users u ON u.id=o.user_id
               ORDER BY o.created_at DESC, o.id DESC"""
        ).fetchall()
        return [dict(row) for row in rows]

def update_order_status(order_id, status):
    allowed = {"Pending", "Confirmed", "Preparing", "Completed", "Cancelled"}
    if status not in allowed:
        raise ValueError("Invalid order status.")
    with connect() as conn:
        conn.execute("UPDATE orders SET status=? WHERE id=?", (status, int(order_id)))

def save_contact_message(name, email, message):
    with connect() as conn:
        conn.execute(
            "INSERT INTO contact_messages(name,email,message) VALUES(?,?,?)",
            (name.strip(), email.strip().lower(), message.strip()),
        )

def get_contact_messages():
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM contact_messages ORDER BY created_at DESC, id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

def get_dashboard_stats():
    with connect() as conn:
        return {
            "users": conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "orders": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            "messages": conn.execute("SELECT COUNT(*) FROM contact_messages").fetchone()[0],
        }
