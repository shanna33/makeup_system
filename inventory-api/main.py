import logging
from contextlib import asynccontextmanager
from typing import List, Optional
from uuid import UUID
import asyncpg
from fastapi import FastAPI, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from database import db_manager
import models
from init_db import init_db

# Configure logger
logger = logging.getLogger("makeup_inventory.main")
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handles application startup and shutdown lifespans.
    Initializes and cleans up the asyncpg connection pool.
    """
    logger.info("Starting up Makeup Inventory API...")
    try:
        await db_manager.connect()
    except Exception as e:
        logger.error(f"Startup database connection failure: {e}")

    yield

    logger.info("Shutting down Makeup Inventory API...")
    await db_manager.disconnect()


# Initialize the FastAPI App
app = FastAPI(
    title="Makeup & Skincare Inventory API",
    description=(
        "A comprehensive inventory management system for makeup and skincare products. "
        "Tracks products by category, brand, variant (shade/size), supplier, purchase orders, "
        "stock batches with expiry dates, and every stock movement transaction. "
        "Includes business intelligence endpoints for low-stock alerts and expiry warnings."
    ),
    version="1.0.0",
    lifespan=lifespan,
    contact={
        "name": "Inventory Operations",
        "email": "ops@makeupinventory.com"
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse, tags=["System"], summary="Home endpoint")
async def home(conn: asyncpg.Connection = Depends(db_manager.get_connection)):
    """Welcome page displaying database status, Swagger links, and live Categories."""
    rows = await conn.fetch("SELECT id, name, description FROM category ORDER BY name")
    categories = [dict(row) for row in rows]
    
    # Beautiful responsive glassmorphic HTML
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>BloomShelf — Makeup & Skincare Inventory API</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
        <style>
            :root {{
                --pink-primary: #ec4899;
                --rose-gradient: linear-gradient(135deg, #f43f5e 0%, #ec4899 100%);
                --glass-bg: rgba(255, 255, 255, 0.7);
                --glass-border: rgba(255, 255, 255, 0.4);
                --text-dark: #1f2937;
                --text-muted: #6b7280;
            }}
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}
            body {{
                font-family: 'Outfit', sans-serif;
                background: linear-gradient(135deg, #fff1f2 0%, #ffe4e6 50%, #fce7f3 100%);
                min-height: 100vh;
                color: var(--text-dark);
                display: flex;
                flex-direction: column;
                align-items: center;
                padding: 2rem 1rem;
            }}
            .container {{
                width: 100%;
                max-width: 900px;
                background: var(--glass-bg);
                backdrop-filter: blur(16px);
                -webkit-backdrop-filter: blur(16px);
                border: 1px solid var(--glass-border);
                border-radius: 24px;
                padding: 3rem;
                box-shadow: 0 20px 40px rgba(244, 63, 94, 0.1);
            }}
            header {{
                text-align: center;
                margin-bottom: 3rem;
            }}
            .logo {{
                font-size: 3.5rem;
                font-weight: 800;
                background: var(--rose-gradient);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 0.5rem;
                letter-spacing: -1px;
            }}
            .subtitle {{
                font-size: 1.1rem;
                color: var(--text-muted);
                font-weight: 400;
            }}
            .status-badge {{
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                background: #f0fdf4;
                border: 1px solid #bbf7d0;
                color: #16a34a;
                padding: 0.5rem 1.2rem;
                border-radius: 9999px;
                font-weight: 600;
                font-size: 0.9rem;
                margin-top: 1rem;
            }}
            .status-dot {{
                width: 10px;
                height: 10px;
                background-color: #16a34a;
                border-radius: 50%;
                animation: pulse 2s infinite;
            }}
            @keyframes pulse {{
                0% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(22, 163, 74, 0.7); }}
                70% {{ transform: scale(1); box-shadow: 0 0 0 10px rgba(22, 163, 74, 0); }}
                100% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(22, 163, 74, 0); }}
            }}
            .links {{
                display: flex;
                justify-content: center;
                gap: 1.5rem;
                margin-bottom: 3rem;
                flex-wrap: wrap;
            }}
            .btn {{
                text-decoration: none;
                padding: 0.8rem 2rem;
                border-radius: 12px;
                font-weight: 600;
                transition: all 0.3s ease;
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
            }}
            .btn-primary {{
                background: var(--rose-gradient);
                color: white;
                box-shadow: 0 4px 15px rgba(244, 63, 94, 0.3);
            }}
            .btn-primary:hover {{
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(244, 63, 94, 0.4);
            }}
            .btn-secondary {{
                background: white;
                color: #e11d48;
                border: 1px solid rgba(225, 29, 72, 0.2);
            }}
            .btn-secondary:hover {{
                background: #fff5f5;
                transform: translateY(-2px);
            }}
            .section-title {{
                font-size: 1.5rem;
                font-weight: 600;
                margin-bottom: 1.5rem;
                border-bottom: 2px solid #ffe4e6;
                padding-bottom: 0.5rem;
                color: #e11d48;
            }}
            .grid {{
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
                gap: 1.5rem;
            }}
            .card {{
                background: white;
                border-radius: 16px;
                padding: 1.5rem;
                border: 1px solid #fecdd3;
                transition: all 0.3s ease;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.02);
            }}
            .card:hover {{
                transform: translateY(-4px);
                box-shadow: 0 12px 20px rgba(244, 63, 94, 0.08);
                border-color: #fda4af;
            }}
            .card-title {{
                font-size: 1.2rem;
                font-weight: 600;
                margin-bottom: 0.5rem;
                color: var(--text-dark);
            }}
            .card-desc {{
                font-size: 0.95rem;
                color: var(--text-muted);
                line-height: 1.5;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <div class="logo">BloomShelf</div>
                <div class="subtitle">Premium Makeup & Skincare Inventory Management API</div>
                <div>
                    <span class="status-badge">
                        <span class="status-dot"></span>
                        Backend connected to Supabase Database
                    </span>
                </div>
            </header>

            <div class="links">
                <a href="/docs" class="btn btn-primary">📖 Open Interactive Swagger UI</a>
                <a href="/api/v1/categories" class="btn btn-secondary">🌐 View raw Categories JSON</a>
            </div>

            <div class="section-title">✨ Active Product Categories</div>
            <div class="grid">
                {"".join([f'''
                <div class="card">
                    <div class="card-title">{cat['name']}</div>
                    <div class="card-desc">{cat['description'] or 'No description provided.'}</div>
                </div>
                ''' for cat in categories])}
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


# ============================================================================
# HELPERS
# ============================================================================
def not_found(entity: str, id: UUID) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{entity} with id '{id}' not found."
    )


# ============================================================================
# SYSTEM ENDPOINTS
# ============================================================================
@app.get("/health", tags=["System"], summary="Health check")
async def health_check():
    """System health check including PostgreSQL database connectivity."""
    db_healthy = await db_manager.check_health()
    if db_healthy:
        return {
            "status": "healthy",
            "database": "connected",
            "message": "Makeup Inventory API is operating normally."
        }
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "status": "unhealthy",
            "database": "disconnected",
            "message": "Database connection is unavailable."
        }
    )


@app.post("/api/v1/db-init", tags=["System"], summary="Initialize database schema")
async def trigger_db_init(
    seed: bool = Query(False, description="Seed the database with makeup & skincare mock data")
):
    """
    Initializes the database tables from schema.sql.
    **WARNING**: This will drop and recreate all tables — all existing data will be lost.
    """
    try:
        await init_db(seed_data=seed)
        return {
            "status": "success",
            "message": "Database schema created successfully.",
            "seeded": seed
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize database: {str(e)}"
        )


# ============================================================================
# CATEGORY ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/categories",
    response_model=List[models.Category],
    tags=["Categories"],
    summary="List all categories"
)
async def get_categories(conn: asyncpg.Connection = Depends(db_manager.get_connection)):
    """Retrieve all product categories (e.g., Skincare, Lip Color, Foundation)."""
    rows = await conn.fetch(
        "SELECT id, name, description, created_at FROM category ORDER BY name"
    )
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/categories",
    response_model=models.Category,
    status_code=status.HTTP_201_CREATED,
    tags=["Categories"],
    summary="Create a category"
)
async def create_category(
    category: models.CategoryCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Create a new product category."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO category (name, description)
            VALUES ($1, $2)
            RETURNING id, name, description, created_at
            """,
            category.name, category.description
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{category.name}' already exists."
        )


@app.get(
    "/api/v1/categories/{category_id}",
    response_model=models.Category,
    tags=["Categories"],
    summary="Get a category by ID"
)
async def get_category(
    category_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single category by its UUID."""
    row = await conn.fetchrow(
        "SELECT id, name, description, created_at FROM category WHERE id = $1",
        category_id
    )
    if not row:
        raise not_found("Category", category_id)
    return dict(row)


@app.put(
    "/api/v1/categories/{category_id}",
    response_model=models.Category,
    tags=["Categories"],
    summary="Update a category"
)
async def update_category(
    category_id: UUID,
    category: models.CategoryUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update one or more fields on an existing category."""
    existing = await conn.fetchrow(
        "SELECT id, name, description, created_at FROM category WHERE id = $1", category_id
    )
    if not existing:
        raise not_found("Category", category_id)

    new_name = category.name if category.name is not None else existing["name"]
    new_desc = category.description if category.description is not None else existing["description"]

    try:
        row = await conn.fetchrow(
            """
            UPDATE category SET name = $1, description = $2
            WHERE id = $3
            RETURNING id, name, description, created_at
            """,
            new_name, new_desc, category_id
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{new_name}' already exists."
        )


@app.delete(
    "/api/v1/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Categories"],
    summary="Delete a category"
)
async def delete_category(
    category_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """
    Delete a category. Will fail if products are currently assigned to it
    (enforced by the database RESTRICT constraint).
    """
    result = await conn.execute(
        "DELETE FROM category WHERE id = $1", category_id
    )
    if result == "DELETE 0":
        raise not_found("Category", category_id)


# ============================================================================
# BRAND ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/brands",
    response_model=List[models.Brand],
    tags=["Brands"],
    summary="List all brands"
)
async def get_brands(conn: asyncpg.Connection = Depends(db_manager.get_connection)):
    """Retrieve all makeup and skincare brands."""
    rows = await conn.fetch(
        "SELECT id, name, contact_email, created_at FROM brand ORDER BY name"
    )
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/brands",
    response_model=models.Brand,
    status_code=status.HTTP_201_CREATED,
    tags=["Brands"],
    summary="Create a brand"
)
async def create_brand(
    brand: models.BrandCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Create a new brand entry (e.g., Fenty Beauty, The Ordinary)."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO brand (name, contact_email)
            VALUES ($1, $2)
            RETURNING id, name, contact_email, created_at
            """,
            brand.name, brand.contact_email
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Brand with name '{brand.name}' already exists."
        )


@app.get(
    "/api/v1/brands/{brand_id}",
    response_model=models.Brand,
    tags=["Brands"],
    summary="Get a brand by ID"
)
async def get_brand(
    brand_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single brand by its UUID."""
    row = await conn.fetchrow(
        "SELECT id, name, contact_email, created_at FROM brand WHERE id = $1", brand_id
    )
    if not row:
        raise not_found("Brand", brand_id)
    return dict(row)


@app.put(
    "/api/v1/brands/{brand_id}",
    response_model=models.Brand,
    tags=["Brands"],
    summary="Update a brand"
)
async def update_brand(
    brand_id: UUID,
    brand: models.BrandUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update one or more fields on an existing brand."""
    existing = await conn.fetchrow(
        "SELECT id, name, contact_email, created_at FROM brand WHERE id = $1", brand_id
    )
    if not existing:
        raise not_found("Brand", brand_id)

    new_name = brand.name if brand.name is not None else existing["name"]
    new_email = brand.contact_email if brand.contact_email is not None else existing["contact_email"]

    try:
        row = await conn.fetchrow(
            """
            UPDATE brand SET name = $1, contact_email = $2
            WHERE id = $3
            RETURNING id, name, contact_email, created_at
            """,
            new_name, new_email, brand_id
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Brand with name '{new_name}' already exists."
        )


@app.delete(
    "/api/v1/brands/{brand_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Brands"],
    summary="Delete a brand"
)
async def delete_brand(
    brand_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Delete a brand. Will fail if products reference it."""
    result = await conn.execute("DELETE FROM brand WHERE id = $1", brand_id)
    if result == "DELETE 0":
        raise not_found("Brand", brand_id)


# ============================================================================
# PRODUCT ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/products",
    response_model=List[models.Product],
    tags=["Products"],
    summary="List all products"
)
async def get_products(
    is_active: Optional[bool] = Query(None, description="Filter by active/discontinued status"),
    category_id: Optional[UUID] = Query(None, description="Filter by category UUID"),
    brand_id: Optional[UUID] = Query(None, description="Filter by brand UUID"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve all products in the makeup & skincare catalog."""
    query = """
        SELECT id, category_id, brand_id, name, description, is_active, created_at
        FROM product WHERE 1=1
    """
    args = []
    idx = 1
    if is_active is not None:
        query += f" AND is_active = ${idx}"
        args.append(is_active)
        idx += 1
    if category_id is not None:
        query += f" AND category_id = ${idx}"
        args.append(category_id)
        idx += 1
    if brand_id is not None:
        query += f" AND brand_id = ${idx}"
        args.append(brand_id)
        idx += 1
    query += " ORDER BY name"
    rows = await conn.fetch(query, *args)
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/products",
    response_model=models.Product,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
    summary="Create a product"
)
async def create_product(
    product: models.ProductCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Create a new product catalog entry."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO product (category_id, brand_id, name, description, is_active)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id, category_id, brand_id, name, description, is_active, created_at
            """,
            product.category_id, product.brand_id, product.name,
            product.description, product.is_active
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category_id or brand_id — referenced record does not exist."
        )
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A product with this name already exists under the selected brand."
        )


@app.get(
    "/api/v1/products/{product_id}",
    response_model=models.Product,
    tags=["Products"],
    summary="Get a product by ID"
)
async def get_product(
    product_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single product by its UUID."""
    row = await conn.fetchrow(
        """
        SELECT id, category_id, brand_id, name, description, is_active, created_at
        FROM product WHERE id = $1
        """,
        product_id
    )
    if not row:
        raise not_found("Product", product_id)
    return dict(row)


@app.put(
    "/api/v1/products/{product_id}",
    response_model=models.Product,
    tags=["Products"],
    summary="Update a product"
)
async def update_product(
    product_id: UUID,
    product: models.ProductUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update one or more fields on an existing product."""
    existing = await conn.fetchrow(
        "SELECT id, category_id, brand_id, name, description, is_active, created_at FROM product WHERE id = $1",
        product_id
    )
    if not existing:
        raise not_found("Product", product_id)

    new_cat   = product.category_id if product.category_id is not None else existing["category_id"]
    new_brand = product.brand_id    if product.brand_id    is not None else existing["brand_id"]
    new_name  = product.name        if product.name        is not None else existing["name"]
    new_desc  = product.description if product.description is not None else existing["description"]
    new_active= product.is_active   if product.is_active   is not None else existing["is_active"]

    try:
        row = await conn.fetchrow(
            """
            UPDATE product
            SET category_id=$1, brand_id=$2, name=$3, description=$4, is_active=$5
            WHERE id=$6
            RETURNING id, category_id, brand_id, name, description, is_active, created_at
            """,
            new_cat, new_brand, new_name, new_desc, new_active, product_id
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category_id or brand_id."
        )
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A product with this name already exists under the selected brand."
        )


@app.delete(
    "/api/v1/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Products"],
    summary="Delete a product"
)
async def delete_product(
    product_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Delete a product. Associated variants will be cascade-deleted."""
    result = await conn.execute("DELETE FROM product WHERE id = $1", product_id)
    if result == "DELETE 0":
        raise not_found("Product", product_id)


# ============================================================================
# VARIANT ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/variants",
    response_model=List[models.Variant],
    tags=["Variants"],
    summary="List all variants"
)
async def get_variants(
    product_id: Optional[UUID] = Query(None, description="Filter by parent product UUID"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve product variants (shade/size combinations with SKUs)."""
    query = """
        SELECT id, product_id, sku, barcode, shade_name, size_volume,
               retail_price, reorder_threshold, created_at
        FROM variant
    """
    args = []
    if product_id is not None:
        query += " WHERE product_id = $1"
        args.append(product_id)
    query += " ORDER BY sku"
    rows = await conn.fetch(query, *args)
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/variants",
    response_model=models.Variant,
    status_code=status.HTTP_201_CREATED,
    tags=["Variants"],
    summary="Create a variant"
)
async def create_variant(
    variant: models.VariantCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Create a new product variant (e.g., a specific shade or bottle size)."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO variant
                (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING id, product_id, sku, barcode, shade_name, size_volume,
                      retail_price, reorder_threshold, created_at
            """,
            variant.product_id, variant.sku, variant.barcode, variant.shade_name,
            variant.size_volume, variant.retail_price, variant.reorder_threshold
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The specified product_id does not exist."
        )
    except asyncpg.UniqueViolationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"SKU or barcode already in use: {str(e)}"
        )


@app.get(
    "/api/v1/variants/{variant_id}",
    response_model=models.Variant,
    tags=["Variants"],
    summary="Get a variant by ID"
)
async def get_variant(
    variant_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single variant by its UUID."""
    row = await conn.fetchrow(
        """
        SELECT id, product_id, sku, barcode, shade_name, size_volume,
               retail_price, reorder_threshold, created_at
        FROM variant WHERE id = $1
        """,
        variant_id
    )
    if not row:
        raise not_found("Variant", variant_id)
    return dict(row)


@app.put(
    "/api/v1/variants/{variant_id}",
    response_model=models.Variant,
    tags=["Variants"],
    summary="Update a variant"
)
async def update_variant(
    variant_id: UUID,
    variant: models.VariantUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update one or more fields on an existing variant."""
    existing = await conn.fetchrow(
        """SELECT id, product_id, sku, barcode, shade_name, size_volume,
                  retail_price, reorder_threshold, created_at
           FROM variant WHERE id = $1""",
        variant_id
    )
    if not existing:
        raise not_found("Variant", variant_id)

    new_product  = variant.product_id       if variant.product_id       is not None else existing["product_id"]
    new_sku      = variant.sku              if variant.sku              is not None else existing["sku"]
    new_barcode  = variant.barcode          if variant.barcode          is not None else existing["barcode"]
    new_shade    = variant.shade_name       if variant.shade_name       is not None else existing["shade_name"]
    new_size     = variant.size_volume      if variant.size_volume      is not None else existing["size_volume"]
    new_price    = variant.retail_price     if variant.retail_price     is not None else existing["retail_price"]
    new_threshold= variant.reorder_threshold if variant.reorder_threshold is not None else existing["reorder_threshold"]

    try:
        row = await conn.fetchrow(
            """
            UPDATE variant
            SET product_id=$1, sku=$2, barcode=$3, shade_name=$4, size_volume=$5,
                retail_price=$6, reorder_threshold=$7
            WHERE id=$8
            RETURNING id, product_id, sku, barcode, shade_name, size_volume,
                      retail_price, reorder_threshold, created_at
            """,
            new_product, new_sku, new_barcode, new_shade, new_size,
            new_price, new_threshold, variant_id
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU or barcode already in use by another variant."
        )


@app.delete(
    "/api/v1/variants/{variant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Variants"],
    summary="Delete a variant"
)
async def delete_variant(
    variant_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Delete a variant. Will fail if active batches reference it."""
    try:
        result = await conn.execute("DELETE FROM variant WHERE id = $1", variant_id)
        if result == "DELETE 0":
            raise not_found("Variant", variant_id)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete variant — it is referenced by existing batches or PO items."
        )


# ============================================================================
# SUPPLIER ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/suppliers",
    response_model=List[models.Supplier],
    tags=["Suppliers"],
    summary="List all suppliers"
)
async def get_suppliers(conn: asyncpg.Connection = Depends(db_manager.get_connection)):
    """Retrieve all beauty product suppliers and distributors."""
    rows = await conn.fetch(
        "SELECT id, name, email, phone, address, created_at FROM supplier ORDER BY name"
    )
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/suppliers",
    response_model=models.Supplier,
    status_code=status.HTTP_201_CREATED,
    tags=["Suppliers"],
    summary="Create a supplier"
)
async def create_supplier(
    supplier: models.SupplierCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Create a new supplier/distributor."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO supplier (name, email, phone, address)
            VALUES ($1, $2, $3, $4)
            RETURNING id, name, email, phone, address, created_at
            """,
            supplier.name, supplier.email, supplier.phone, supplier.address
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Supplier with name '{supplier.name}' already exists."
        )


@app.get(
    "/api/v1/suppliers/{supplier_id}",
    response_model=models.Supplier,
    tags=["Suppliers"],
    summary="Get a supplier by ID"
)
async def get_supplier(
    supplier_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single supplier by its UUID."""
    row = await conn.fetchrow(
        "SELECT id, name, email, phone, address, created_at FROM supplier WHERE id = $1",
        supplier_id
    )
    if not row:
        raise not_found("Supplier", supplier_id)
    return dict(row)


@app.put(
    "/api/v1/suppliers/{supplier_id}",
    response_model=models.Supplier,
    tags=["Suppliers"],
    summary="Update a supplier"
)
async def update_supplier(
    supplier_id: UUID,
    supplier: models.SupplierUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update one or more fields on an existing supplier."""
    existing = await conn.fetchrow(
        "SELECT id, name, email, phone, address, created_at FROM supplier WHERE id = $1",
        supplier_id
    )
    if not existing:
        raise not_found("Supplier", supplier_id)

    new_name    = supplier.name    if supplier.name    is not None else existing["name"]
    new_email   = supplier.email   if supplier.email   is not None else existing["email"]
    new_phone   = supplier.phone   if supplier.phone   is not None else existing["phone"]
    new_address = supplier.address if supplier.address is not None else existing["address"]

    try:
        row = await conn.fetchrow(
            """
            UPDATE supplier SET name=$1, email=$2, phone=$3, address=$4
            WHERE id=$5
            RETURNING id, name, email, phone, address, created_at
            """,
            new_name, new_email, new_phone, new_address, supplier_id
        )
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Supplier with name '{new_name}' already exists."
        )


@app.delete(
    "/api/v1/suppliers/{supplier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Suppliers"],
    summary="Delete a supplier"
)
async def delete_supplier(
    supplier_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Delete a supplier. Will fail if purchase orders reference them."""
    try:
        result = await conn.execute("DELETE FROM supplier WHERE id = $1", supplier_id)
        if result == "DELETE 0":
            raise not_found("Supplier", supplier_id)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete supplier — they have associated purchase orders."
        )


# ============================================================================
# PURCHASE ORDER ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/purchase-orders",
    response_model=List[models.PurchaseOrder],
    tags=["Purchase Orders"],
    summary="List all purchase orders"
)
async def get_purchase_orders(
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status: PENDING, RECEIVED, CANCELLED"),
    supplier_id: Optional[UUID] = Query(None, description="Filter by supplier UUID"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve all purchase orders placed with beauty suppliers."""
    query = """
        SELECT id, supplier_id, status, order_date, expected_delivery, created_at
        FROM purchase_order WHERE 1=1
    """
    args = []
    idx = 1
    if status_filter is not None:
        query += f" AND status = ${idx}"
        args.append(status_filter.upper())
        idx += 1
    if supplier_id is not None:
        query += f" AND supplier_id = ${idx}"
        args.append(supplier_id)
        idx += 1
    query += " ORDER BY order_date DESC"
    rows = await conn.fetch(query, *args)
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/purchase-orders",
    response_model=models.PurchaseOrder,
    status_code=status.HTTP_201_CREATED,
    tags=["Purchase Orders"],
    summary="Create a purchase order"
)
async def create_purchase_order(
    po: models.PurchaseOrderCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Create a new purchase order for a supplier."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO purchase_order (supplier_id, status, order_date, expected_delivery)
            VALUES ($1, $2, $3, $4)
            RETURNING id, supplier_id, status, order_date, expected_delivery, created_at
            """,
            po.supplier_id, po.status, po.order_date, po.expected_delivery
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The specified supplier_id does not exist."
        )


@app.get(
    "/api/v1/purchase-orders/{po_id}",
    response_model=models.PurchaseOrder,
    tags=["Purchase Orders"],
    summary="Get a purchase order by ID"
)
async def get_purchase_order(
    po_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single purchase order by its UUID."""
    row = await conn.fetchrow(
        """
        SELECT id, supplier_id, status, order_date, expected_delivery, created_at
        FROM purchase_order WHERE id = $1
        """,
        po_id
    )
    if not row:
        raise not_found("Purchase Order", po_id)
    return dict(row)


@app.put(
    "/api/v1/purchase-orders/{po_id}",
    response_model=models.PurchaseOrder,
    tags=["Purchase Orders"],
    summary="Update a purchase order"
)
async def update_purchase_order(
    po_id: UUID,
    po: models.PurchaseOrderUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update a purchase order (e.g., mark as RECEIVED or CANCELLED)."""
    existing = await conn.fetchrow(
        "SELECT id, supplier_id, status, order_date, expected_delivery, created_at FROM purchase_order WHERE id = $1",
        po_id
    )
    if not existing:
        raise not_found("Purchase Order", po_id)

    new_supplier  = po.supplier_id       if po.supplier_id       is not None else existing["supplier_id"]
    new_status    = po.status.upper()    if po.status            is not None else existing["status"]
    new_order     = po.order_date        if po.order_date        is not None else existing["order_date"]
    new_delivery  = po.expected_delivery if po.expected_delivery is not None else existing["expected_delivery"]

    try:
        row = await conn.fetchrow(
            """
            UPDATE purchase_order
            SET supplier_id=$1, status=$2, order_date=$3, expected_delivery=$4
            WHERE id=$5
            RETURNING id, supplier_id, status, order_date, expected_delivery, created_at
            """,
            new_supplier, new_status, new_order, new_delivery, po_id
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The specified supplier_id does not exist."
        )


@app.delete(
    "/api/v1/purchase-orders/{po_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Purchase Orders"],
    summary="Delete a purchase order"
)
async def delete_purchase_order(
    po_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Delete a purchase order. Associated PO items will be cascade-deleted."""
    result = await conn.execute("DELETE FROM purchase_order WHERE id = $1", po_id)
    if result == "DELETE 0":
        raise not_found("Purchase Order", po_id)


# ============================================================================
# PO ITEM ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/po-items",
    response_model=List[models.POItem],
    tags=["PO Items"],
    summary="List PO line items"
)
async def get_po_items(
    purchase_order_id: Optional[UUID] = Query(None, description="Filter by purchase order UUID"),
    variant_id: Optional[UUID] = Query(None, description="Filter by variant UUID"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve purchase order line items."""
    query = """
        SELECT id, purchase_order_id, variant_id, quantity_ordered, unit_cost, created_at
        FROM po_item WHERE 1=1
    """
    args = []
    idx = 1
    if purchase_order_id is not None:
        query += f" AND purchase_order_id = ${idx}"
        args.append(purchase_order_id)
        idx += 1
    if variant_id is not None:
        query += f" AND variant_id = ${idx}"
        args.append(variant_id)
        idx += 1
    query += " ORDER BY created_at"
    rows = await conn.fetch(query, *args)
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/po-items",
    response_model=models.POItem,
    status_code=status.HTTP_201_CREATED,
    tags=["PO Items"],
    summary="Add a line item to a purchase order"
)
async def create_po_item(
    item: models.POItemCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Add a variant line item to an existing purchase order."""
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost)
            VALUES ($1, $2, $3, $4)
            RETURNING id, purchase_order_id, variant_id, quantity_ordered, unit_cost, created_at
            """,
            item.purchase_order_id, item.variant_id, item.quantity_ordered, item.unit_cost
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid purchase_order_id or variant_id — referenced record does not exist."
        )
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This variant is already listed on the purchase order."
        )


@app.get(
    "/api/v1/po-items/{item_id}",
    response_model=models.POItem,
    tags=["PO Items"],
    summary="Get a PO line item by ID"
)
async def get_po_item(
    item_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single PO line item by its UUID."""
    row = await conn.fetchrow(
        """
        SELECT id, purchase_order_id, variant_id, quantity_ordered, unit_cost, created_at
        FROM po_item WHERE id = $1
        """,
        item_id
    )
    if not row:
        raise not_found("PO Item", item_id)
    return dict(row)


@app.put(
    "/api/v1/po-items/{item_id}",
    response_model=models.POItem,
    tags=["PO Items"],
    summary="Update a PO line item"
)
async def update_po_item(
    item_id: UUID,
    item: models.POItemUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update quantity or cost on a PO line item."""
    existing = await conn.fetchrow(
        "SELECT id, purchase_order_id, variant_id, quantity_ordered, unit_cost, created_at FROM po_item WHERE id = $1",
        item_id
    )
    if not existing:
        raise not_found("PO Item", item_id)

    new_po       = item.purchase_order_id if item.purchase_order_id is not None else existing["purchase_order_id"]
    new_variant  = item.variant_id        if item.variant_id        is not None else existing["variant_id"]
    new_qty      = item.quantity_ordered  if item.quantity_ordered  is not None else existing["quantity_ordered"]
    new_cost     = item.unit_cost         if item.unit_cost         is not None else existing["unit_cost"]

    row = await conn.fetchrow(
        """
        UPDATE po_item
        SET purchase_order_id=$1, variant_id=$2, quantity_ordered=$3, unit_cost=$4
        WHERE id=$5
        RETURNING id, purchase_order_id, variant_id, quantity_ordered, unit_cost, created_at
        """,
        new_po, new_variant, new_qty, new_cost, item_id
    )
    return dict(row)


@app.delete(
    "/api/v1/po-items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["PO Items"],
    summary="Delete a PO line item"
)
async def delete_po_item(
    item_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Remove a line item from a purchase order."""
    result = await conn.execute("DELETE FROM po_item WHERE id = $1", item_id)
    if result == "DELETE 0":
        raise not_found("PO Item", item_id)


# ============================================================================
# BATCH ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/batches",
    response_model=List[models.Batch],
    tags=["Batches"],
    summary="List stock batches"
)
async def get_batches(
    variant_id: Optional[UUID] = Query(None, description="Filter by variant UUID"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve all stock batches (production lots) across the inventory."""
    query = """
        SELECT id, variant_id, lot_number, expiry_date, current_stock, received_at
        FROM batch
    """
    args = []
    if variant_id is not None:
        query += " WHERE variant_id = $1"
        args.append(variant_id)
    query += " ORDER BY received_at DESC"
    rows = await conn.fetch(query, *args)
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/batches",
    response_model=models.Batch,
    status_code=status.HTTP_201_CREATED,
    tags=["Batches"],
    summary="Receive a new stock batch"
)
async def create_batch(
    batch: models.BatchCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """
    Register a newly received production lot into inventory.
    Record the expiry date carefully — this is critical for skincare formulations.
    """
    try:
        row = await conn.fetchrow(
            """
            INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id, variant_id, lot_number, expiry_date, current_stock, received_at
            """,
            batch.variant_id, batch.lot_number, batch.expiry_date,
            batch.current_stock, batch.received_at
        )
        return dict(row)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The specified variant_id does not exist."
        )


@app.get(
    "/api/v1/batches/{batch_id}",
    response_model=models.Batch,
    tags=["Batches"],
    summary="Get a batch by ID"
)
async def get_batch(
    batch_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve a single batch by its UUID."""
    row = await conn.fetchrow(
        """
        SELECT id, variant_id, lot_number, expiry_date, current_stock, received_at
        FROM batch WHERE id = $1
        """,
        batch_id
    )
    if not row:
        raise not_found("Batch", batch_id)
    return dict(row)


@app.put(
    "/api/v1/batches/{batch_id}",
    response_model=models.Batch,
    tags=["Batches"],
    summary="Update a batch"
)
async def update_batch(
    batch_id: UUID,
    batch: models.BatchUpdate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Update batch details (e.g., correct an expiry date or adjust current stock manually)."""
    existing = await conn.fetchrow(
        "SELECT id, variant_id, lot_number, expiry_date, current_stock, received_at FROM batch WHERE id = $1",
        batch_id
    )
    if not existing:
        raise not_found("Batch", batch_id)

    new_variant  = batch.variant_id    if batch.variant_id    is not None else existing["variant_id"]
    new_lot      = batch.lot_number    if batch.lot_number    is not None else existing["lot_number"]
    new_expiry   = batch.expiry_date   if batch.expiry_date   is not None else existing["expiry_date"]
    new_stock    = batch.current_stock if batch.current_stock is not None else existing["current_stock"]
    new_received = batch.received_at   if batch.received_at   is not None else existing["received_at"]

    row = await conn.fetchrow(
        """
        UPDATE batch
        SET variant_id=$1, lot_number=$2, expiry_date=$3, current_stock=$4, received_at=$5
        WHERE id=$6
        RETURNING id, variant_id, lot_number, expiry_date, current_stock, received_at
        """,
        new_variant, new_lot, new_expiry, new_stock, new_received, batch_id
    )
    return dict(row)


@app.delete(
    "/api/v1/batches/{batch_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Batches"],
    summary="Delete a batch"
)
async def delete_batch(
    batch_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Delete a batch record. Will fail if transactions reference this batch."""
    try:
        result = await conn.execute("DELETE FROM batch WHERE id = $1", batch_id)
        if result == "DELETE 0":
            raise not_found("Batch", batch_id)
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete batch — it has associated inventory transactions."
        )


# ============================================================================
# INVENTORY TRANSACTION ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/inventory/transactions",
    response_model=List[models.InventoryTransaction],
    tags=["Inventory Transactions"],
    summary="List all inventory transactions"
)
async def get_transactions(
    batch_id: Optional[UUID] = Query(None, description="Filter by batch UUID"),
    type_filter: Optional[str] = Query(None, alias="type", description="Filter by type: SALE, RESTOCK, DAMAGE, EXPIRED"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """Retrieve the full audit log of all stock movements."""
    query = """
        SELECT id, batch_id, type, quantity, notes, created_at
        FROM inventory_transaction WHERE 1=1
    """
    args = []
    idx = 1
    if batch_id is not None:
        query += f" AND batch_id = ${idx}"
        args.append(batch_id)
        idx += 1
    if type_filter is not None:
        query += f" AND type = ${idx}"
        args.append(type_filter.upper())
        idx += 1
    query += " ORDER BY created_at DESC"
    rows = await conn.fetch(query, *args)
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/inventory/transactions",
    response_model=models.InventoryTransaction,
    status_code=status.HTTP_201_CREATED,
    tags=["Inventory Transactions"],
    summary="Record an inventory transaction"
)
async def create_transaction(
    transaction: models.InventoryTransactionCreate,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """
    Record a stock movement and automatically update the batch's `current_stock`.

    - **RESTOCK**: Use a positive quantity.
    - **SALE / DAMAGE / EXPIRED**: Use a negative quantity.

    The batch's `current_stock` is updated atomically within the same transaction.
    Stock cannot go below zero.
    """
    async with conn.transaction():
        # Fetch current batch stock
        batch = await conn.fetchrow(
            "SELECT id, current_stock FROM batch WHERE id = $1 FOR UPDATE",
            transaction.batch_id
        )
        if not batch:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Batch with id '{transaction.batch_id}' not found."
            )

        new_stock = batch["current_stock"] + transaction.quantity
        if new_stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Transaction would result in negative stock. "
                    f"Current stock: {batch['current_stock']}, "
                    f"Requested delta: {transaction.quantity}."
                )
            )

        # Update batch current_stock
        await conn.execute(
            "UPDATE batch SET current_stock = $1 WHERE id = $2",
            new_stock, transaction.batch_id
        )

        # Record the transaction
        row = await conn.fetchrow(
            """
            INSERT INTO inventory_transaction (batch_id, type, quantity, notes)
            VALUES ($1, $2, $3, $4)
            RETURNING id, batch_id, type, quantity, notes, created_at
            """,
            transaction.batch_id, transaction.type,
            transaction.quantity, transaction.notes
        )

    return dict(row)


# ============================================================================
# BUSINESS INTELLIGENCE ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/inventory/low-stock",
    response_model=List[models.LowStockAlert],
    tags=["Inventory Intelligence"],
    summary="Get low-stock alerts"
)
async def get_low_stock_alerts(
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """
    Returns all variants where the **total current stock** (across all batches)
    falls at or below the variant's `reorder_threshold`.

    Use this to prioritise reorder decisions.
    """
    rows = await conn.fetch(
        """
        SELECT
            v.id            AS variant_id,
            v.sku,
            v.shade_name,
            v.size_volume,
            p.name          AS product_name,
            b_brand.name    AS brand_name,
            v.reorder_threshold,
            COALESCE(SUM(b.current_stock), 0) AS total_current_stock
        FROM variant v
        JOIN product p ON p.id = v.product_id
        JOIN brand b_brand ON b_brand.id = p.brand_id
        LEFT JOIN batch b ON b.variant_id = v.id
        GROUP BY v.id, v.sku, v.shade_name, v.size_volume,
                 p.name, b_brand.name, v.reorder_threshold
        HAVING COALESCE(SUM(b.current_stock), 0) <= v.reorder_threshold
        ORDER BY total_current_stock ASC
        """
    )
    return [dict(row) for row in rows]


@app.get(
    "/api/v1/inventory/expiring-soon",
    response_model=List[models.ExpiringBatch],
    tags=["Inventory Intelligence"],
    summary="Get batches expiring soon"
)
async def get_expiring_batches(
    days: int = Query(90, ge=1, le=365, description="Alert window in days (default: 90)"),
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """
    Returns all batches with an expiry date within the specified number of days.

    Defaults to **90 days** — essential for skincare products like serums, retinoids,
    acids, and SPF formulations which degrade quickly after their best-before date.
    """
    rows = await conn.fetch(
        """
        SELECT
            bt.id           AS batch_id,
            bt.lot_number,
            bt.expiry_date,
            bt.current_stock,
            (bt.expiry_date - CURRENT_DATE)::int AS days_until_expiry,
            v.sku           AS variant_sku,
            v.shade_name,
            p.name          AS product_name,
            br.name         AS brand_name
        FROM batch bt
        JOIN variant v ON v.id = bt.variant_id
        JOIN product p ON p.id = v.product_id
        JOIN brand br ON br.id = p.brand_id
        WHERE bt.expiry_date IS NOT NULL
          AND bt.expiry_date <= CURRENT_DATE + $1::int * INTERVAL '1 day'
          AND bt.current_stock > 0
        ORDER BY bt.expiry_date ASC
        """,
        days
    )
    return [dict(row) for row in rows]


@app.get(
    "/api/v1/inventory/stock-summary/{variant_id}",
    response_model=models.StockSummary,
    tags=["Inventory Intelligence"],
    summary="Get stock summary for a variant"
)
async def get_stock_summary(
    variant_id: UUID,
    conn: asyncpg.Connection = Depends(db_manager.get_connection)
):
    """
    Returns an aggregated stock summary for a specific variant:
    total units across all batches, number of active batches, and
    whether the variant is currently below its reorder threshold.
    """
    row = await conn.fetchrow(
        """
        SELECT
            v.id            AS variant_id,
            v.sku,
            v.shade_name,
            v.size_volume,
            p.name          AS product_name,
            br.name         AS brand_name,
            v.retail_price,
            v.reorder_threshold,
            COALESCE(SUM(b.current_stock), 0)   AS total_stock,
            COUNT(b.id)                          AS batch_count,
            COALESCE(SUM(b.current_stock), 0) <= v.reorder_threshold AS is_low_stock
        FROM variant v
        JOIN product p  ON p.id  = v.product_id
        JOIN brand br   ON br.id = p.brand_id
        LEFT JOIN batch b ON b.variant_id = v.id
        WHERE v.id = $1
        GROUP BY v.id, v.sku, v.shade_name, v.size_volume,
                 p.name, br.name, v.retail_price, v.reorder_threshold
        """,
        variant_id
    )
    if not row:
        raise not_found("Variant", variant_id)
    return dict(row)


# ============================================================================
# MAIN ENTRYPOINT (FOR DEVELOPMENT RUNS)
# ============================================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
