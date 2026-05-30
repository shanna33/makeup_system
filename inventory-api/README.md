# 💄 BloomShelf Backend — Premium Makeup & Skincare Inventory API

Welcome to the state-of-the-art **BloomShelf Backend API**, a high-performance inventory management system built with **FastAPI** and **PostgreSQL** (`asyncpg`). This service provides real-time stock tracking, purchase order auditing, batch lot monitoring (crucial for formulation shelf-life), and advanced business intelligence analytics for luxury cosmetics and scientific skincare.

---

## 🌟 What the App Does

BloomShelf's backend acts as the single source of truth for inventory control and retail operations. It implements strict database-level domain verification and high-performance transactional logic:

### **Key Operations**
- 🏷️ **Cosmetics Cataloging**: Tracks items organized by Categories (e.g., Lips, Face, Skincare) and Brands (e.g., Fenty Beauty, Charlotte Tilbury).
- 🎨 **Variant Specifiers**: Manages precise variant models (shade name, size volume, unique UPC barcodes, and retail pricing).
- 📆 **Lot & Expiration Tracking (Batch)**: Critical for skincare formulations with active ingredients (serums, retinols, SPF). Tracks manufacturer batch lots, receipt dates, and upcoming expiration warnings.
- 📈 **Transaction Ledger Audit**: Records every movement of stock—from vendor restocking and sales to damage write-offs and expired batch disposals.
- 💼 **Purchase Order (PO) Pipelines**: Streamlines vendor procurement with formal PO items, expected delivery dates, and status auditing (PENDING, RECEIVED, CANCELLED).
- 🧠 **Business Intelligence Analytics**: Serves real-time analytical queries such as warning lists of expiring lots, low-stock reorder threshold alerts, and detailed aggregations.

---

## 🛠️ Tech Stack

The backend uses a cutting-edge async Python ecosystem to guarantee high concurrency and ultra-low database latency:

| Layer | Technology | Key Features / Purpose |
| :--- | :--- | :--- |
| **Framework** | **FastAPI** | High-performance asynchronous REST API, auto-generating Swagger UI and Redoc documentation. |
| **Database** | **PostgreSQL** | Strict constraints, custom triggers, index-optimized UUID primary keys. Hosted on **Supabase**. |
| **Driver** | **asyncpg** | High-performance, zero-overhead asynchronous driver for PostgreSQL database interactions. |
| **Validation**| **Pydantic v2** | Powerful serialization and schema validation for inbound/outbound payload validation. |
| **Server** | **Uvicorn** | Fast ASGI web server for handling concurrent HTTP requests. |
| **Env** | **python-dotenv** | Standardized configuration separation via local environment variables. |

---

## 📊 Database Schema (ERD)

The database schema utilizes strict foreign key relationships, cascade behaviors, and specialized indices (`INDEX`) for rapid querying of stock batches and variants:

```mermaid
erDiagram
    %% Entities
    CATEGORY {
        uuid id PK
        string name "e.g., Skincare, Lips, Face, Eyes"
        string description
    }

    BRAND {
        uuid id PK
        string name "e.g., Fenty Beauty, The Ordinary, Rare Beauty"
        string contact_email
    }

    PRODUCT {
        uuid id PK
        uuid category_id FK
        uuid brand_id FK
        string name "e.g., Gloss Bomb Lip Luminizer"
        string description
        boolean is_active
    }

    VARIANT {
        uuid id PK
        uuid product_id FK
        string sku "Unique SKU"
        string barcode "UPC/EAN Barcode"
        string shade_name "e.g., Fenty Glow"
        string size_volume "e.g., 9ml, 30ml"
        decimal retail_price
        integer reorder_threshold "Alert level"
    }

    SUPPLIER {
        uuid id PK
        string name
        string email
        string phone
        string address
    }

    PURCHASE_ORDER {
        uuid id PK
        uuid supplier_id FK
        string status "PENDING, RECEIVED, CANCELLED"
        date order_date
        date expected_delivery
    }

    PO_ITEM {
        uuid id PK
        uuid purchase_order_id FK
        uuid variant_id FK
        integer quantity_ordered
        decimal unit_cost
    }

    BATCH {
        uuid id PK
        uuid variant_id FK
        string lot_number "Manufacturer batch lot"
        date expiry_date "Shelf-life tracker"
        integer current_stock "Lot remaining quantity"
        date received_at
    }

    INVENTORY_TRANSACTION {
        uuid id PK
        uuid batch_id FK
        string type "SALE, RESTOCK, DAMAGE, EXPIRED"
        integer quantity "Stock delta (+/-)"
        string notes "Audit trailing context"
        timestamp created_at
    }

    %% Relationships
    CATEGORY ||--o{ PRODUCT : "classifies"
    BRAND ||--o{ PRODUCT : "manufactures"
    PRODUCT ||--|{ VARIANT : "has"
    VARIANT ||--o{ BATCH : "stocked_in"
    BATCH ||--o{ INVENTORY_TRANSACTION : "logged_by"
    
    SUPPLIER ||--o{ PURCHASE_ORDER : "fulfills"
    PURCHASE_ORDER ||--|{ PO_ITEM : "contains"
    VARIANT ||--o{ PO_ITEM : "ordered_via"
```

---

## 🚀 Local Setup Steps

### **1. Prerequisites**
- **Python 3.12+**
- **PostgreSQL Database** (local instance or remote Supabase connection)

### **2. Set Up Virtual Environment**
Navigate to the `inventory-api` directory, create a virtual environment, and activate it:
```powershell
# Create environment
python -m venv .venv

# Windows PowerShell Activation
.\.venv\Scripts\activate

# macOS / Linux Activation
source .venv/bin/activate
```

### **3. Install Dependencies**
Install standard packages in editable mode:
```bash
pip install -e .
```

### **4. Configure Environment Variables**
Create a `.env` file in the root of the `inventory-api` directory:
```env
DATABASE_URL=postgresql://postgres.aeuxsovojparielhxbvd:qazwsx!219uiAo@aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres
```

### **5. Initialize & Seed Database**
Generate the database schema and populate realistic cosmetics mock data (Fenty Beauty, The Ordinary, Charlotte Tilbury, CeraVe, Rare Beauty):
```bash
python init_db.py --seed
```

### **6. Run the ASGI Development Server**
Start the live reload server:
```bash
uvicorn main:app --reload
```
Open interactive Swagger docs at: **`http://localhost:8000/docs`**

---

## 🔌 API Overview

Below is a breakdown of the primary RESTful routing endpoints available on **`http://localhost:8000`**:

### **🏷️ Catalog Management**
- `GET /api/v1/categories` - Fetch registered categories.
- `POST /api/v1/categories` - Add a new product category.
- `GET /api/v1/brands` - Fetch cosmetics brands.
- `POST /api/v1/brands` - Register a wholesale vendor/brand.
- `GET /api/v1/products` - Retrieve all products (filterable by brand, category, active status).
- `POST /api/v1/products` - Catalog a new product catalog entry.
- `GET /api/v1/variants` - Retrieve product variant models (shade name, size volume, SKUs, retail price).
- `POST /api/v1/variants` - Catalog a new variant.

### **📦 Inventory & Audit Transactions**
- `GET /api/v1/batches` - Retrieve stock batches across all storage systems.
- `POST /api/v1/batches` - Receive a newly manufactured production lot.
- `GET /api/v1/inventory/transactions` - Fetch transaction ledger (RESTOCK, SALE, DAMAGE, EXPIRED).
- `POST /api/v1/inventory/transactions` - Log stock adjustment (atomically updates batch stock).

### **🧠 Business Intelligence (BI)**
- `GET /api/v1/inventory/low-stock` - Retrieve variants whose total stock falls below their reorder threshold.
- `GET /api/v1/inventory/expiring-soon` - Retrieve batches expiring within a specified window (essential for skincare shelf-life).
- `GET /api/v1/inventory/stock-summary/{variant_id}` - Detailed stock aggregation for a variant.

---

## 🌐 Live Demo
- **Interactive Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Live Demo Link**: **TBD**
