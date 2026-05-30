import asyncio
import os
import argparse
import logging
import asyncpg
from datetime import date, timedelta, datetime
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()

# Setup logging
logger = logging.getLogger("inventory_api.init_db")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/inventory_db"
)

async def init_db(seed_data: bool = False):
    """
    Initializes the database schema by executing schema.sql DDL statements.
    Optionally seeds the database with realistic makeup & skincare mock data.
    """
    # 1. Read schema DDL statements
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    if not os.path.exists(schema_path):
        logger.error(f"Schema file not found at: {schema_path}")
        return

    with open(schema_path, "r", encoding="utf-8") as f:
        schema_ddl = f.read()

    # 2. Connect to PostgreSQL
    logger.info("Connecting to PostgreSQL to run migrations...")
    try:
        conn = await asyncpg.connect(dsn=DATABASE_URL)
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        logger.error("Please make sure your PostgreSQL server is running and the database exists.")
        return

    try:
        # 3. Drop existing tables in reverse dependency order and recreate
        logger.info("Dropping existing tables (if any)...")
        drop_statements = """
        DROP TABLE IF EXISTS inventory_transaction CASCADE;
        DROP TABLE IF EXISTS batch CASCADE;
        DROP TABLE IF EXISTS po_item CASCADE;
        DROP TABLE IF EXISTS purchase_order CASCADE;
        DROP TABLE IF EXISTS supplier CASCADE;
        DROP TABLE IF EXISTS variant CASCADE;
        DROP TABLE IF EXISTS product CASCADE;
        DROP TABLE IF EXISTS brand CASCADE;
        DROP TABLE IF EXISTS category CASCADE;
        """
        async with conn.transaction():
            await conn.execute(drop_statements)
            logger.info("Running schema.sql DDL statements...")
            await conn.execute(schema_ddl)

        logger.info("Database schema initialized successfully!")

        # 4. Optional Seeding — Makeup & Skincare Domain
        if seed_data:
            logger.info("Seeding database with realistic makeup & skincare inventory data...")
            async with conn.transaction():

                # ── CATEGORIES ────────────────────────────────────────────
                cat_skincare = await conn.fetchval(
                    "INSERT INTO category (name, description) VALUES ($1, $2) RETURNING id",
                    "Skincare", "Serums, moisturisers, cleansers, toners, SPF and treatment products for the skin."
                )
                cat_foundation = await conn.fetchval(
                    "INSERT INTO category (name, description) VALUES ($1, $2) RETURNING id",
                    "Foundation & Complexion", "Liquid, powder and serum foundations, concealers, BB and CC creams."
                )
                cat_lips = await conn.fetchval(
                    "INSERT INTO category (name, description) VALUES ($1, $2) RETURNING id",
                    "Lip Color", "Lipsticks, lip liners, lip glosses and long-wear lip creams."
                )
                cat_eyes = await conn.fetchval(
                    "INSERT INTO category (name, description) VALUES ($1, $2) RETURNING id",
                    "Eye", "Eyeshadow palettes, mascaras, eyeliners and brow products."
                )
                cat_face = await conn.fetchval(
                    "INSERT INTO category (name, description) VALUES ($1, $2) RETURNING id",
                    "Face", "Blushes, bronzers, highlighters, setting powders and setting sprays."
                )

                # ── BRANDS ───────────────────────────────────────────────
                brand_fenty = await conn.fetchval(
                    "INSERT INTO brand (name, contact_email) VALUES ($1, $2) RETURNING id",
                    "Fenty Beauty", "wholesale@fentybeauty.com"
                )
                brand_ordinary = await conn.fetchval(
                    "INSERT INTO brand (name, contact_email) VALUES ($1, $2) RETURNING id",
                    "The Ordinary", "trade@theordinary.com"
                )
                brand_charlotte = await conn.fetchval(
                    "INSERT INTO brand (name, contact_email) VALUES ($1, $2) RETURNING id",
                    "Charlotte Tilbury", "b2b@charlottetilbury.com"
                )
                brand_nyx = await conn.fetchval(
                    "INSERT INTO brand (name, contact_email) VALUES ($1, $2) RETURNING id",
                    "NYX Professional Makeup", "trade@nyxcosmetics.com"
                )
                brand_cetaphil = await conn.fetchval(
                    "INSERT INTO brand (name, contact_email) VALUES ($1, $2) RETURNING id",
                    "Cetaphil", "professional@cetaphil.com"
                )

                # ── PRODUCTS ─────────────────────────────────────────────
                prod_fenty_foundation = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_foundation, brand_fenty,
                    "Pro Filt'r Soft Matte Longwear Foundation",
                    "Oil-free, full-coverage liquid foundation with a soft-matte finish. Available in 50 inclusive shades. Transfer-resistant and buildable.",
                    True
                )
                prod_ordinary_ha = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_skincare, brand_ordinary,
                    "Hyaluronic Acid 2% + B5",
                    "Multi-weight hyaluronic acid serum with vitamin B5 for deep surface hydration. Fragrance-free, suitable for all skin types.",
                    True
                )
                prod_ordinary_retinol = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_skincare, brand_ordinary,
                    "Retinol 1% in Squalane",
                    "High-strength retinol in squalane. Targets fine lines, uneven tone and texture. PM use recommended. Not for sensitive skin.",
                    True
                )
                prod_ct_lip_liner = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_lips, brand_charlotte,
                    "Pillow Talk Lip Liner",
                    "Cult-status soft-pink lip liner that defines and fills lips for long-lasting wear. Coordinates with the iconic Pillow Talk lipstick.",
                    True
                )
                prod_nyx_lip_cream = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_lips, brand_nyx,
                    "Soft Matte Lip Cream",
                    "Whipped, lightweight mousse formula delivering intense pigment with a velvety matte finish. Long-wearing and comfortable.",
                    True
                )
                prod_cetaphil_cleanser = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_skincare, brand_cetaphil,
                    "Gentle Skin Cleanser",
                    "Mild, non-irritating formula that cleanses without stripping moisture. Dermatologist-recommended for sensitive and dry skin.",
                    True
                )
                prod_fenty_blush = await conn.fetchval(
                    "INSERT INTO product (category_id, brand_id, name, description, is_active) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    cat_face, brand_fenty,
                    "Cheeks Out Freestyle Cream Blush",
                    "Blendable, buildable cream blush that delivers a dewy, skin-like finish. Melts into skin for a natural flush of color.",
                    True
                )

                # ── VARIANTS ─────────────────────────────────────────────
                # Fenty Foundation variants (shades)
                var_fenty_100n = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_fenty_foundation, "FNT-FND-100N-30ML", "3614272820401", "100N Soft Ivory", "30ml", 36.00, 20
                )
                var_fenty_230n = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_fenty_foundation, "FNT-FND-230N-30ML", "3614272820418", "230N Shell", "30ml", 36.00, 20
                )
                var_fenty_445w = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_fenty_foundation, "FNT-FND-445W-30ML", "3614272820432", "445W Cacao", "30ml", 36.00, 20
                )
                # The Ordinary HA serum — single formula, two sizes
                var_ha_30ml = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_ordinary_ha, "ORD-HA2B5-30ML", "769915196016", None, "30ml", 9.90, 30
                )
                var_ha_60ml = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_ordinary_ha, "ORD-HA2B5-60ML", "769915196023", None, "60ml", 17.90, 15
                )
                # The Ordinary Retinol
                var_retinol = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_ordinary_retinol, "ORD-RET1-30ML", "769915196030", None, "30ml", 11.90, 20
                )
                # Charlotte Tilbury Lip Liner — Pillow Talk classic
                var_ct_pillowtalk = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_ct_lip_liner, "CT-LL-PILLOWTALK", "5056000762948", "Pillow Talk", "1.2g", 27.00, 15
                )
                var_ct_iconic = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_ct_lip_liner, "CT-LL-ICONIC", "5056000762955", "Iconic Nude", "1.2g", 27.00, 10
                )
                # NYX Soft Matte Lip Cream shades
                var_nyx_amsterdam = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_nyx_lip_cream, "NYX-SMLC-AMST", "800897826581", "Amsterdam", "8ml", 8.00, 25
                )
                var_nyx_cannes = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_nyx_lip_cream, "NYX-SMLC-CNNS", "800897826598", "Cannes", "8ml", 8.00, 25
                )
                # Cetaphil Cleanser
                var_cetaphil_250ml = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_cetaphil_cleanser, "CTF-GSC-250ML", "302993912689", None, "250ml", 10.50, 40
                )
                var_cetaphil_500ml = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_cetaphil_cleanser, "CTF-GSC-500ML", "302993912696", None, "500ml", 16.99, 20
                )
                # Fenty Cream Blush
                var_fenty_strawberry = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_fenty_blush, "FNT-CB-STRAWPOP", "3614272820449", "Strawberry Pop", "5g", 29.00, 12
                )
                var_fenty_coral = await conn.fetchval(
                    """INSERT INTO variant (product_id, sku, barcode, shade_name, size_volume, retail_price, reorder_threshold)
                    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id""",
                    prod_fenty_blush, "FNT-CB-CORALSTA", "3614272820456", "Coral Cutie", "5g", 29.00, 12
                )

                # ── SUPPLIERS ────────────────────────────────────────────
                supplier_beautyal = await conn.fetchval(
                    """INSERT INTO supplier (name, email, phone, address)
                    VALUES ($1, $2, $3, $4) RETURNING id""",
                    "Beauty Alliance UK Ltd",
                    "orders@beautyalliance.co.uk",
                    "+44-20-7946-0800",
                    "14 Cosmetics Quarter, Shoreditch, London, E1 6RF, UK"
                )
                supplier_lvmh = await conn.fetchval(
                    """INSERT INTO supplier (name, email, phone, address)
                    VALUES ($1, $2, $3, $4) RETURNING id""",
                    "LVMH Beauty Wholesale",
                    "b2b@lvmhbeauty.com",
                    "+44-20-7946-0900",
                    "LVMH House, 1 George Street, London, W1S 1FT, UK"
                )
                supplier_ordinary_dist = await conn.fetchval(
                    """INSERT INTO supplier (name, email, phone, address)
                    VALUES ($1, $2, $3, $4) RETURNING id""",
                    "DECIEM Trade Distribution",
                    "trade@deciem.com",
                    "+1-416-555-0123",
                    "560 King Street West, Toronto, ON M5V 1M3, Canada"
                )

                # ── PURCHASE ORDERS ──────────────────────────────────────
                po_received = await conn.fetchval(
                    """INSERT INTO purchase_order (supplier_id, status, order_date, expected_delivery)
                    VALUES ($1, $2, $3, $4) RETURNING id""",
                    supplier_beautyal, "RECEIVED",
                    date.today() - timedelta(days=30),
                    date.today() - timedelta(days=22)
                )
                po_pending = await conn.fetchval(
                    """INSERT INTO purchase_order (supplier_id, status, order_date, expected_delivery)
                    VALUES ($1, $2, $3, $4) RETURNING id""",
                    supplier_ordinary_dist, "PENDING",
                    date.today() - timedelta(days=3),
                    date.today() + timedelta(days=7)
                )
                po_lvmh = await conn.fetchval(
                    """INSERT INTO purchase_order (supplier_id, status, order_date, expected_delivery)
                    VALUES ($1, $2, $3, $4) RETURNING id""",
                    supplier_lvmh, "RECEIVED",
                    date.today() - timedelta(days=45),
                    date.today() - timedelta(days=38)
                )

                # ── PO ITEMS ─────────────────────────────────────────────
                # RECEIVED order from Beauty Alliance (Fenty + NYX + Cetaphil)
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_received, var_fenty_100n, 120, 18.00
                )
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_received, var_fenty_230n, 120, 18.00
                )
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_received, var_nyx_amsterdam, 200, 4.00
                )
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_received, var_cetaphil_250ml, 150, 5.25
                )
                # PENDING order from DECIEM (The Ordinary)
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_pending, var_ha_30ml, 300, 4.95
                )
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_pending, var_retinol, 150, 5.95
                )
                # RECEIVED order from LVMH (Charlotte Tilbury)
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_lvmh, var_ct_pillowtalk, 80, 13.50
                )
                await conn.execute(
                    "INSERT INTO po_item (purchase_order_id, variant_id, quantity_ordered, unit_cost) VALUES ($1, $2, $3, $4)",
                    po_lvmh, var_fenty_strawberry, 60, 14.50
                )

                # ── BATCHES ──────────────────────────────────────────────
                # Fenty Foundation batches (expiry ~18 months out — typical for foundation)
                batch_fenty_100n = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_fenty_100n, "LOT-FNT-F100N-2026A",
                    date.today() + timedelta(days=540), 85,
                    datetime.utcnow() - timedelta(days=22)
                )
                batch_fenty_230n = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_fenty_230n, "LOT-FNT-F230N-2026A",
                    date.today() + timedelta(days=540), 110,
                    datetime.utcnow() - timedelta(days=22)
                )
                # Fenty 445W — intentionally low stock to trigger low-stock alert
                batch_fenty_445w = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_fenty_445w, "LOT-FNT-F445W-2025Z",
                    date.today() + timedelta(days=180), 8,   # below reorder_threshold of 20
                    datetime.utcnow() - timedelta(days=90)
                )
                # HA Serum batches — expiry 24 months (serums have shorter shelf life)
                batch_ha_30ml = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_ha_30ml, "LOT-ORD-HA30-2026B",
                    date.today() + timedelta(days=730), 220,
                    datetime.utcnow() - timedelta(days=5)
                )
                # Retinol — near expiry to trigger expiry alert (< 90 days)
                batch_retinol_expiring = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_retinol, "LOT-ORD-RET1-2024X",
                    date.today() + timedelta(days=45),  # expiring in 45 days!
                    28,
                    datetime.utcnow() - timedelta(days=300)
                )
                # Charlotte Tilbury Lip Liner batch
                batch_ct_pillowtalk = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_ct_pillowtalk, "LOT-CT-PTLK-2026C",
                    date.today() + timedelta(days=730), 72,
                    datetime.utcnow() - timedelta(days=38)
                )
                # NYX Amsterdam lip cream batch
                batch_nyx_amsterdam = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_nyx_amsterdam, "LOT-NYX-AMST-2026A",
                    date.today() + timedelta(days=365), 180,
                    datetime.utcnow() - timedelta(days=22)
                )
                # Cetaphil Cleanser 250ml batch
                batch_cetaphil = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_cetaphil_250ml, "LOT-CTF-GSC250-2026D",
                    date.today() + timedelta(days=1095),  # 3-year shelf life for cleansers
                    130,
                    datetime.utcnow() - timedelta(days=22)
                )
                # Fenty Blush — low stock to trigger alert
                batch_fenty_strawberry = await conn.fetchval(
                    """INSERT INTO batch (variant_id, lot_number, expiry_date, current_stock, received_at)
                    VALUES ($1, $2, $3, $4, $5) RETURNING id""",
                    var_fenty_strawberry, "LOT-FNT-CB-STRW-2026",
                    date.today() + timedelta(days=540), 5,  # below reorder_threshold of 12
                    datetime.utcnow() - timedelta(days=38)
                )

                # ── INVENTORY TRANSACTIONS ───────────────────────────────
                # Fenty 100N: initial restock + sales
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_100n, "RESTOCK", 120, "Initial restock from PO — Beauty Alliance UK"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_100n, "SALE", -30, "In-store sales — week 1"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_100n, "SALE", -5, "Online channel dispatch"
                )

                # Fenty 230N: restock + sales + damage
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_230n, "RESTOCK", 120, "Initial restock from PO — Beauty Alliance UK"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_230n, "SALE", -8, "In-store sales"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_230n, "DAMAGE", -2, "Two units dropped and broken during shelf stock"
                )

                # Fenty 445W: restock + heavy sales (explains low stock)
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_445w, "RESTOCK", 60, "Historical restock — older batch"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_445w, "SALE", -52, "Sustained sales over 3 months — popular deep shade"
                )

                # HA Serum 30ml: fresh restock
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_ha_30ml, "RESTOCK", 220, "Restock from DECIEM order — pending PO partially fulfilled"
                )

                # Retinol: old stock nearing expiry
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_retinol_expiring, "RESTOCK", 150, "Original restock — 10 months ago"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_retinol_expiring, "SALE", -100, "Steady sales over 10 months"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_retinol_expiring, "DAMAGE", -22, "Stock damaged from temperature deviation during storage"
                )

                # Charlotte Tilbury lip liner
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_ct_pillowtalk, "RESTOCK", 80, "Restock from LVMH wholesale order"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_ct_pillowtalk, "SALE", -8, "Weekly in-store sales"
                )

                # NYX Amsterdam lip cream
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_nyx_amsterdam, "RESTOCK", 200, "Restock from Beauty Alliance UK"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_nyx_amsterdam, "SALE", -18, "Weekend promotional sales"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_nyx_amsterdam, "DAMAGE", -2, "Damaged packaging — cannot be sold"
                )

                # Cetaphil cleanser
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_cetaphil, "RESTOCK", 150, "Restock from Beauty Alliance UK"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_cetaphil, "SALE", -20, "Skincare essentials — in-store sales"
                )

                # Fenty Strawberry blush (low stock explain)
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_strawberry, "RESTOCK", 60, "Restock from LVMH wholesale order"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_strawberry, "SALE", -50, "Very high demand — sold out fast"
                )
                await conn.execute(
                    "INSERT INTO inventory_transaction (batch_id, type, quantity, notes) VALUES ($1, $2, $3, $4)",
                    batch_fenty_strawberry, "DAMAGE", -5, "Five units cracked during shipment"
                )

            logger.info("Database seeded with realistic makeup & skincare inventory data!")

    except Exception as e:
        logger.error(f"Error during database initialization: {e}")
        raise
    finally:
        await conn.close()
        logger.info("Database connection closed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Initialize PostgreSQL Database for Makeup Inventory API")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Seed the database with realistic makeup & skincare mock data"
    )
    args = parser.parse_args()
    asyncio.run(init_db(seed_data=args.seed))
