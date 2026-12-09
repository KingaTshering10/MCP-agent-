"""
Inventory Management MCP Server

Run:
    python server/mcp_server.py
    npx @modelcontextprotocol/inspector python inventory_mcp_server.py


The AI agent launches this MCP server over stdio and uses
the exposed tools through the MCP protocol.
"""

from mcp.server.fastmcp import FastMCP

from inventory_data import (
    PRODUCTS,
    get_snapshot_time,
    list_product_ids,
)

mcp = FastMCP("inventory-server")


# ---------------------------------------------------------
# Product Details
# ---------------------------------------------------------
@mcp.tool()
def get_product_details(product_id: str) -> dict:
    """
    Get complete inventory information for a product.
    """

    product_id = product_id.strip().upper()

    if product_id not in PRODUCTS:
        return {
            "error": f"Product '{product_id}' not found.",
            "known_products": list_product_ids(),
        }

    product = PRODUCTS[product_id]

    inventory_value = (
        product["quantity_in_stock"]
        * product["unit_price"]
    )

    return {
        "snapshot_time": get_snapshot_time(),
        "product_id": product_id,
        "inventory_value": inventory_value,
        **product,
    }


# ---------------------------------------------------------
# List All Products
# ---------------------------------------------------------
@mcp.tool()
def get_all_products() -> dict:
    """
    Retrieve complete inventory snapshot.
    """

    return {
        "snapshot_time": get_snapshot_time(),
        "product_count": len(PRODUCTS),
        "products": PRODUCTS,
    }


# ---------------------------------------------------------
# Stock Level
# ---------------------------------------------------------
@mcp.tool()
def get_stock_level(product_id: str) -> dict:
    """
    Get stock quantity for a specific product.
    """

    product_id = product_id.strip().upper()

    if product_id not in PRODUCTS:
        return {
            "error": f"Product '{product_id}' not found."
        }

    product = PRODUCTS[product_id]

    return {
        "product_id": product_id,
        "product_name": product["name"],
        "quantity_in_stock": product["quantity_in_stock"],
        "reorder_level": product["reorder_level"],
        "status": product["status"],
    }


# ---------------------------------------------------------
# Low Stock Products
# ---------------------------------------------------------
@mcp.tool()
def get_low_stock_products() -> dict:
    """
    Returns products whose stock is at or below
    reorder level.
    """

    low_stock = {}

    for product_id, product in PRODUCTS.items():

        if product["quantity_in_stock"] <= product["reorder_level"]:

            low_stock[product_id] = {
                "name": product["name"],
                "quantity_in_stock": product["quantity_in_stock"],
                "reorder_level": product["reorder_level"],
                "warehouse": product["warehouse"],
                "supplier": product["supplier"],
                "status": product["status"],
            }

    return {
        "snapshot_time": get_snapshot_time(),
        "low_stock_count": len(low_stock),
        "products": low_stock,
    }


# ---------------------------------------------------------
# Category Search
# ---------------------------------------------------------
@mcp.tool()
def get_products_by_category(category: str) -> dict:
    """
    Get products belonging to a category.
    """

    results = {}

    for product_id, product in PRODUCTS.items():

        if product["category"].lower() == category.lower():

            results[product_id] = product

    return {
        "category": category,
        "product_count": len(results),
        "products": results,
    }


# ---------------------------------------------------------
# Supplier Search
# ---------------------------------------------------------
@mcp.tool()
def get_products_by_supplier(supplier: str) -> dict:
    """
    Get products supplied by a supplier.
    """

    results = {}

    for product_id, product in PRODUCTS.items():

        if product["supplier"].lower() == supplier.lower():

            results[product_id] = product

    return {
        "supplier": supplier,
        "product_count": len(results),
        "products": results,
    }


# ---------------------------------------------------------
# Warehouse Search
# ---------------------------------------------------------
@mcp.tool()
def get_products_by_warehouse(warehouse: str) -> dict:
    """
    Get all products in a warehouse.
    """

    results = {}

    for product_id, product in PRODUCTS.items():

        if product["warehouse"].lower() == warehouse.lower():

            results[product_id] = product

    return {
        "warehouse": warehouse,
        "product_count": len(results),
        "products": results,
    }


# ---------------------------------------------------------
# Inventory Value
# ---------------------------------------------------------
@mcp.tool()
def get_inventory_value() -> dict:
    """
    Calculate total inventory value.
    """

    total_value = 0
    product_values = {}

    for product_id, product in PRODUCTS.items():

        value = (
            product["quantity_in_stock"]
            * product["unit_price"]
        )

        total_value += value

        product_values[product_id] = {
            "name": product["name"],
            "inventory_value": value,
        }

    return {
        "snapshot_time": get_snapshot_time(),
        "total_inventory_value": total_value,
        "products": product_values,
    }


# ---------------------------------------------------------
# Product Search
# ---------------------------------------------------------
@mcp.tool()
def search_products(keyword: str) -> dict:
    """
    Search by product name or category.
    """

    keyword = keyword.lower()

    matches = {}

    for product_id, product in PRODUCTS.items():

        if (
            keyword in product["name"].lower()
            or keyword in product["category"].lower()
        ):
            matches[product_id] = product

    return {
        "keyword": keyword,
        "matches_found": len(matches),
        "products": matches,
    }


# ---------------------------------------------------------
# Reorder Recommendations
# ---------------------------------------------------------
@mcp.tool()
def get_reorder_recommendations() -> dict:
    """
    Suggest products that should be reordered.
    """

    recommendations = {}

    for product_id, product in PRODUCTS.items():

        current_stock = product["quantity_in_stock"]
        reorder_level = product["reorder_level"]

        if current_stock <= reorder_level:

            recommended_qty = (
                reorder_level * 2
            ) - current_stock

            recommendations[product_id] = {
                "product_name": product["name"],
                "supplier": product["supplier"],
                "current_stock": current_stock,
                "reorder_level": reorder_level,
                "recommended_order_quantity":
                    recommended_qty,
            }

    return {
        "recommendation_count": len(recommendations),
        "recommendations": recommendations,
    }


if __name__ == "__main__":
    mcp.run()