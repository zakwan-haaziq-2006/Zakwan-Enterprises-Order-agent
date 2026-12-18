from zakwan_agent.storage.database import get_connection


def list_products() -> dict:
    """List all available products and their unit prices in INR."""

    try:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT id, name, price FROM products ORDER BY id ASC"
            ).fetchall()

        products = [
            {
                "id" : row["id"],
                "name" : row["name"],
                "price" : row["price"] / 100,

            }

            for row in rows
        ]

        return {
            "status" : "success",
            "products" : products
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve products: {e}",
        }


def get_product(product_name: str) -> dict:
    """Retrieve the details of a specific product by its name."""
    name = product_name.strip()

    if not name:
        return {
            "status" : "error",
            "message" : "Product name cannot be empty."
        }

    try:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id, name, price FROM products WHERE LOWER(name) = LOWER(?)",
                (name,)
            ).fetchone()

            if row is None:
                return {
                    "status" : "error",
                    "message" : f"Product {name} not found"
                }

            return {
                "status" : "success",
                "product_id" : row["id"],
                "name" : row["name"],
                "price" : row["price"] / 100,
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve product: {e}",
        }