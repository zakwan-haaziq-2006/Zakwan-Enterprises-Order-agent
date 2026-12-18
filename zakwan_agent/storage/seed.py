import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "company.db"


PRODUCTS = [
    ("Leather Keychains", 1000),
    ("Rubber Keychains", 500),
    ("Leather Wallets", 20000),
    ("Customizable Frames", 30000)
]

def create_tables(connection):

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            price INTEGER NOT NULL CHECK(price >= 0)
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            customer_name TEXT NOT NULL,

            product_id INTEGER NOT NULL,

            quantity INTEGER NOT NULL CHECK(quantity > 0),

            delivery_address TEXT NOT NULL,

            phone_number TEXT NOT NULL,

            unit_price INTEGER NOT NULL CHECK(unit_price >= 0),

            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (product_id)
                REFERENCES products(id)
        );
    """)

    print("Tables created successfully.")


def seed_products(connection):

    connection.executemany("""
        INSERT INTO products (name, price)
        VALUES (?, ?)
        ON CONFLICT(name) DO NOTHING
    """, PRODUCTS)

    print("Products seeded successfully.")


def display_products(connection):

    products = connection.execute("""
        SELECT id, name, price
        FROM products
        ORDER BY id
    """).fetchall()

    print("\nAvailable Products")
    print("-" * 40)

    for product_id, name, price in products:

        print(f"{product_id}. {name} - ₹{price / 100:.2f}")


def main():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DB_PATH)

    try:

        connection.execute("PRAGMA foreign_keys = ON")

        create_tables(connection)

        seed_products(connection)

        connection.commit()

        display_products(connection)

        print(f"\nDatabase location: {DB_PATH}")

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


if __name__ == "__main__":
    main()