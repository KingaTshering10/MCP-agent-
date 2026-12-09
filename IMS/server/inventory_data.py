"""
Simulated Inventory Management dataset used by the MCP server.

In a real environment this module would be replaced by calls to:
- ERP systems (SAP, Oracle, Dynamics)
- Inventory databases
- Warehouse Management Systems (WMS)
- E-commerce platforms

For this lab we use a small in-memory dataset.
"""

from datetime import datetime, timezone


# product_id -> inventory snapshot
PRODUCTS = {
    "LAPTOP-001": {
        "name": "Dell Latitude 5440",
        "category": "Laptops",
        "supplier": "Dell Technologies",
        "warehouse": "Warehouse-A",
        "quantity_in_stock": 45,
        "reorder_level": 20,
        "unit_price": 1200,
        "status": "In Stock",
        "last_restock_date": "2026-08-15",
    },

    "LAPTOP-002": {
        "name": "HP EliteBook 840",
        "category": "Laptops",
        "supplier": "HP",
        "warehouse": "Warehouse-A",
        "quantity_in_stock": 12,
        "reorder_level": 15,
        "unit_price": 1150,
        "status": "Low Stock",
        "last_restock_date": "2026-07-28",
    },

    "MONITOR-001": {
        "name": "Dell 24-inch Monitor",
        "category": "Monitors",
        "supplier": "Dell Technologies",
        "warehouse": "Warehouse-B",
        "quantity_in_stock": 78,
        "reorder_level": 25,
        "unit_price": 250,
        "status": "In Stock",
        "last_restock_date": "2026-08-10",
    },

    "KEYBOARD-001": {
        "name": "Logitech Wireless Keyboard",
        "category": "Accessories",
        "supplier": "Logitech",
        "warehouse": "Warehouse-A",
        "quantity_in_stock": 150,
        "reorder_level": 50,
        "unit_price": 45,
        "status": "In Stock",
        "last_restock_date": "2026-08-20",
    },

    "MOUSE-001": {
        "name": "Logitech Wireless Mouse",
        "category": "Accessories",
        "supplier": "Logitech",
        "warehouse": "Warehouse-A",
        "quantity_in_stock": 95,
        "reorder_level": 40,
        "unit_price": 30,
        "status": "In Stock",
        "last_restock_date": "2026-08-21",
    },

    "PRINTER-001": {
        "name": "HP LaserJet Pro",
        "category": "Printers",
        "supplier": "HP",
        "warehouse": "Warehouse-C",
        "quantity_in_stock": 4,
        "reorder_level": 10,
        "unit_price": 450,
        "status": "Low Stock",
        "last_restock_date": "2026-06-30",
    },

    "ROUTER-001": {
        "name": "Cisco Business Router",
        "category": "Networking",
        "supplier": "Cisco",
        "warehouse": "Warehouse-B",
        "quantity_in_stock": 18,
        "reorder_level": 10,
        "unit_price": 350,
        "status": "In Stock",
        "last_restock_date": "2026-08-01",
    },

    "HEADSET-001": {
        "name": "Jabra Evolve2 Headset",
        "category": "Accessories",
        "supplier": "Jabra",
        "warehouse": "Warehouse-C",
        "quantity_in_stock": 2,
        "reorder_level": 8,
        "unit_price": 180,
        "status": "Critical",
        "last_restock_date": "2026-05-15",
    },
}


def get_snapshot_time() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def list_product_ids() -> list:
    return sorted(PRODUCTS.keys())