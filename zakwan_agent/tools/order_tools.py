from sqlalchemy.util.langhelpers import repr_tuple_names
from zakwan_agent.storage.database import get_connection
from google.adk.tools.tool_context import ToolContext



def calculate_order_total(product_id: int, quantity: int) -> dict:
    """Calculates the total order price in INR from the database unit price."""

    if quantity <= 0:
        return {
            "status" : "error",
            "message" : "Quantity must be greater than zero."
        }

    try:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id, name, price FROM products WHERE id = ?",
                (product_id,),
            ).fetchone()

            if row is None:
                return {
                    "status" : "error",
                    "message" : f"Product with the id {product_id} not found."
                }

            unit_price = row["price"] / 100
            total = unit_price * quantity

            return {
                "status" : "success",
                "product" : row["name"],
                "unit_price" : unit_price,
                "quantity" : quantity,
                "total" : total,
                "currency" : "INR"
            }

    except Exception as e:
        return {
            "status" : "error",
            "message" : f"Failed to calculate order total {e}"
        }


def place_order(customer_name: str, product_id: str, quantity: int, delivery_address: str, phone_number: str, tool_context: ToolContext) -> dict:
    """Validate and persist a confirmed customer order to the database."""
    name = customer_name.strip()
    address = delivery_address.strip()
    phone = phone_number.strip()


    if not name:
        return {"status": "error", "message": "Customer name is required."}
    if quantity <= 0:
        return {"status": "error", "message": "Quantity must be greater than zero."}
    if not address:
        return {"status": "error", "message": "Delivery address is required."}
    if not phone:
        return {"status": "error", "message": "Phone number is required."}


    try: 
        with get_connection() as conn:
            product = conn.execute(
                "SELECT id, name, price FROM products WHERE id = ?",
                (product_id,)
            ).fetchone()

            if product is None:
                return {
                    "status" : "error",
                    "message" : f"Product with id {product_id} not found"
                }

            cursor = conn.execute(
                """
                INSERT INTO orders (
                        customer_name,
                        product_id,
                        quantity,
                        delivery_address,
                        phone_number,
                        unit_price
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (name, product_id, quantity, address, phone, product["price"])
            )

            order_id = cursor.lastrowid

            total = (product["price"] / 100) * quantity


            tool_context.state["user:name"] = name
            tool_context.state["user:phone"] = phone
            tool_context.state["user:address"] = address

            return {
                "status" : "success",
                "order_id" : order_id,
                "product" : product['name'],
                "quantity" : quantity,
                "total" : total,
                "currency" : "INR",
                "message" : "Order Placed Successfully",
            }

    except Exception as e:
        return {
            "status" : "error",
            "message" : f"Failed to place order: {e}"
        }



def get_order(order_id: str, phone_no: str) -> dict :
    """Retrieve a placed order by order ID and matching phone number."""

    phone = phone_no.strip()

    if order_id < 0:
        return {
            "status" : "error",
            "message" : f"ORder id cannot be zero"
        }

    if not phone :
        return {
            "status" : "error",
            "message" : "Phone no, is must"
        }

    try: 
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT 
                    o.id AS order_id,
                    o.customer_name,
                    p.name AS product,
                    o.quantity,
                    o.unit_price,
                    o.delivery_address,
                    o.created_at
                FROM orders o
                JOIN products p ON o.product_id = p.id
                WHERE o.id = ? and o.phone_number = ?
                """,
                (order_id, phone),
            ).fetchone()

            if row is None:
                return {
                    "status" : "error",
                    "message" : f"NO order found with ID {order_id} for the phone number"
                }

            unit_price = row["unit_price"] / 100

            total = unit_price * row["quantity"]


            return {
                "status" : "success",
                "order_id" : row["order_id"],
                "customer_name" : row["customer_name"],
                "product" : row["product"],
                "quantity" : row["quantity"],
                "total" : total,
                "unit_price" : unit_price,
                "currency" : "INR",
                "delivery_address" : row["delivery_address"],
                "created_at" : row["created_at"],
            }

    except Exception as e:
        return {
            "status" : "error",
            "message" : f"Failed to retrive order {e}"
        }


def prepare_order(
    customer_name : str,
    product_id: int,
    quantity: int,
    delivery_address: str,
    phone_number: str,
    tool_context: ToolContext
) -> dict :
    """Validate order details and store a pending order in session state for ui confirmation"""

    name = customer_name.strip()
    address = delivery_address.strip()
    phone = phone_number.strip()


    if not name:
        return {
            "status" : "error",
            "message" : "Customer name is required"
        }

    
    if not name:
        return {"status": "error", "message": "Customer name is required."}
    if quantity <= 0:
        return {"status": "error", "message": "Quantity must be greater than zero."}
    if not address:
        return {"status": "error", "message": "Delivery address is required."}
    if not phone:
        return {"status": "error", "message": "Phone number is required."
        }


    try:
        with get_connection() as conn:
            product = conn.execute(
                "SELECT id, name, price FROM product WHERE id = ?",
                (product_id,),
            ).fetchone()


            if product is None:
                return {
                    "status" : "error",
                    "message" : f"Product with ID {product_id} not found"
                }

            unit_price = product["price"] / 100
            total = unit_price + quantity


            pending = {
                "customer_name" : name,
                "product_id" : product_id,
                "quantity" : quantity,
                "unit_price" : unit_price,
                "total" : total,
                "currency" : "INR",
                "delivery_address" : address,
                "phone_number" : phone,
            }


            tool_context.state["pending_order"] = pending
            tool_context.state["user:name"] = name
            tool_context.state["user:phone"] = phone

            tool_context.state["user:address"] = address


            return {
            "status": "pending_confirmation",
            "order": pending,
            "message": "Order summary prepared. Ask the customer to click 'Place Order' below to confirm.",
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to prepare order: {e}",
        }
    