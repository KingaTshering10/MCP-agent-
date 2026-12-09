# Inventory Management MCP Server & Agent

## Objective

In this lab, we will:

1. Build and validate an Inventory Management MCP Server.
2. Test MCP tools using MCP Inspector.
3. Validate tool responses using a predefined JSON test suite.
4. Connect an Azure OpenAI-powered Agent to the MCP Server.
5. Execute natural language inventory queries and observe tool invocation.
6. Verify that the AI agent provides grounded inventory responses using MCP tool outputs.

---

# Project Structure

```text
Inventory-MCP/
│
├── client/
│   └── agent_client.py
│
├── server/
│   ├── inventory_data.py
│   └── inventory_mcp_server.py
│
├── tests/
│   └── inventory_mcp_test_cases.json
│
├── .env
├── requirements.txt
└── README.md
```

---

# A. Environment Setup

## Step 1: Open Project in VS Code

Open the following folder in VS Code:

```text
Inventory-MCP
```

---

## Step 2: Create Python Virtual Environment

Open a terminal from the project root and execute:

```bash
python -m venv venv
```

Activate the virtual environment.

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

## Step 3: Install Dependencies

Install all required packages:

```bash
python -m pip install -r requirements.txt
```

Verify installation:

```bash
pip list
```

Expected packages include:

```text
mcp
openai
python-dotenv
```

---

# B. Configure Azure OpenAI

## Step 4: Create .env File

Create a `.env` file in the project root directory.

```env
AZURE_OAI_KEY=<your-azure-openai-key>

AZURE_OAI_ENDPOINT=https://your-resource.openai.azure.com

AZURE_OAI_DEPLOYMENT=gpt-4o

AZURE_OAI_API_VERSION=2024-10-21
```

Replace the values with your Azure OpenAI resource configuration.

---

# C. Verify Inventory MCP Server

## Step 5: Open Server Folder

Open a terminal and navigate to:

```bash
cd server
```

---

## Step 6: Run MCP Server

Execute:

```bash
python inventory_mcp_server.py
```

Expected Result:

```text
Server starts successfully.
```

Stop the server using:

```text
Ctrl + C
```

---

# D. Launch MCP Inspector

## Step 7: Start MCP Inspector

From the server folder execute:

```bash
npx @modelcontextprotocol/inspector python inventory_mcp_server.py
```

The MCP Inspector interface will launch in a browser.

---

## Step 8: Verify Tool Discovery

The Inspector should discover the following tools:

```text
get_product_details

get_all_products

get_stock_level

get_low_stock_products

get_products_by_category

get_products_by_supplier

get_products_by_warehouse

get_inventory_value

search_products

get_reorder_recommendations
```

---

# E. Validate MCP Tools Using JSON Test Suite

## Step 9: Open Test File

Open:

```text
tests/inventory_mcp_test_cases.json
```

This file contains all predefined tool test cases.

---

## Step 10: Test Product Detail Tool

### Tool

```text
get_product_details
```

### Input

```json
{
  "product_id": "LAPTOP-001"
}
```

### Expected Output

```text
Product: Dell Latitude 5440
Status: In Stock
Warehouse: Warehouse-A
```

---

## Step 11: Test Stock Level Tool

### Tool

```text
get_stock_level
```

### Input

```json
{
  "product_id": "HEADSET-001"
}
```

### Expected Output

```text
Quantity: 2
Reorder Level: 8
Status: Critical
```

---

## Step 12: Test Low Stock Products

### Tool

```text
get_low_stock_products
```

### Input

```json
{}
```

### Expected Products

```text
LAPTOP-002

PRINTER-001

HEADSET-001
```

Expected Count:

```text
3
```

---

## Step 13: Test Category Lookup

### Tool

```text
get_products_by_category
```

### Input

```json
{
  "category": "Laptops"
}
```

### Expected Products

```text
LAPTOP-001

LAPTOP-002
```

Expected Count:

```text
2
```

---

## Step 14: Test Supplier Lookup

### Tool

```text
get_products_by_supplier
```

### Input

```json
{
  "supplier": "HP"
}
```

### Expected Products

```text
LAPTOP-002

PRINTER-001
```

Expected Count:

```text
2
```

---

## Step 15: Test Warehouse Lookup

### Tool

```text
get_products_by_warehouse
```

### Input

```json
{
  "warehouse": "Warehouse-A"
}
```

### Expected Products

```text
LAPTOP-001

LAPTOP-002

KEYBOARD-001

MOUSE-001
```

Expected Count:

```text
4
```

---

## Step 16: Test Product Search

### Tool

```text
search_products
```

### Input

```json
{
  "keyword": "laptop"
}
```

### Expected Matches

```text
LAPTOP-001

LAPTOP-002
```

Expected Count:

```text
2
```

---

## Step 17: Test Inventory Value

### Tool

```text
get_inventory_value
```

### Input

```json
{}
```

### Expected Output

```text
Total Inventory Value = 105360
```

---

## Step 18: Test Reorder Recommendations

### Tool

```text
get_reorder_recommendations
```

### Input

```json
{}
```

### Expected Output

```text
LAPTOP-002 -> 18

PRINTER-001 -> 16

HEADSET-001 -> 14
```

Expected Recommendation Count:

```text
3
```

---

## Step 19: Complete Test Validation

Validate all tools against the test cases in:

```text
inventory_mcp_test_cases.json
```

Checklist:

```text
✓ Product Details

✓ All Products

✓ Stock Levels

✓ Category Search

✓ Supplier Search

✓ Warehouse Search

✓ Product Search

✓ Inventory Value

✓ Low Stock Products

✓ Reorder Recommendations
```

---

# F. Run Inventory Agent

## Step 20: Navigate to Project Root

If currently inside the server folder:

```bash
cd ..
```

Current location should be:

```text
Inventory-MCP
```

---

## Step 21: Launch Inventory Agent

Execute:

```bash
python client/agent_client.py
```

Expected Output:

```text
[MCP CONNECTED]

Available Tools:

get_product_details
get_all_products
get_stock_level
get_low_stock_products
get_products_by_category
get_products_by_supplier
get_products_by_warehouse
get_inventory_value
search_products
get_reorder_recommendations
```

---

# G. Agent Testing Scenarios

## Product Lookup

### User Query

```text
Show details of LAPTOP-001
```

Expected Tool:

```text
get_product_details
```

---

## Stock Check

### User Query

```text
How many units of HEADSET-001 are available?
```

Expected Tool:

```text
get_stock_level
```

---

## Low Stock Analysis

### User Query

```text
Which products are low in stock?
```

Expected Tool:

```text
get_low_stock_products
```

---

## Category Analysis

### User Query

```text
Show all laptops.
```

Expected Tool:

```text
get_products_by_category
```

---

## Supplier Analysis

### User Query

```text
Show all products supplied by HP.
```

Expected Tool:

```text
get_products_by_supplier
```

---

## Warehouse Analysis

### User Query

```text
Show products in Warehouse-A.
```

Expected Tool:

```text
get_products_by_warehouse
```

---

## Product Search

### User Query

```text
Find monitor products.
```

Expected Tool:

```text
search_products
```

---

## Inventory Valuation

### User Query

```text
What is the current inventory value?
```

Expected Tool:

```text
get_inventory_value
```

---

## Procurement Recommendation

### User Query

```text
Give me reorder recommendations.
```

Expected Tool:

```text
get_reorder_recommendations
```

---

## Executive Summary

### User Query

```text
Provide an inventory summary.
```

Expected Behavior:

```text
The agent should retrieve inventory information
and provide a concise management-friendly summary.
```

---

# H. Sample Agent Queries

Use the following sample prompts to validate natural language interaction.

```text
Show details of LAPTOP-001

Show all HP products

Find monitor products

Which products are low in stock?

What is the inventory value?

Show inventory in Warehouse-A

Give me reorder recommendations

Show products supplied by Dell Technologies

Find accessories

Provide inventory summary

Which inventory items need immediate replenishment?
```

---

# Expected Learning Outcomes

After completing this lab, participants will be able