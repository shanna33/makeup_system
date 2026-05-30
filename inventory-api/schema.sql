-- Enable uuid-ossp extension for UUID generation (also uses built-in gen_random_uuid() for modern PG)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- 1. CATEGORY TABLE
-- ============================================================================
CREATE TABLE category (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE category IS 'Product classifications for the makeup & skincare catalog (e.g., Skincare, Lip Color, Face, Eye, Foundation)';
COMMENT ON COLUMN category.name IS 'Unique category name such as Skincare, Lips, Face, Eye, Fragrance';

-- ============================================================================
-- 2. BRAND TABLE
-- ============================================================================
CREATE TABLE brand (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    contact_email VARCHAR(255) CHECK (contact_email IS NULL OR contact_email ~* '^[A-Za-z0-9._%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,4}$'),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE brand IS 'Makeup and skincare brand manufacturers (e.g., Fenty Beauty, The Ordinary, Charlotte Tilbury, NYX)';
COMMENT ON COLUMN brand.contact_email IS 'Optional brand wholesale/B2B contact email with basic pattern verification';

-- ============================================================================
-- 3. PRODUCT TABLE
-- ============================================================================
CREATE TABLE product (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    category_id UUID NOT NULL REFERENCES category(id) ON DELETE RESTRICT,
    brand_id UUID NOT NULL REFERENCES brand(id) ON DELETE RESTRICT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Prevent duplicate products under the exact same brand
    CONSTRAINT uq_brand_product_name UNIQUE (brand_id, name)
);

CREATE INDEX idx_product_category ON product(category_id);
CREATE INDEX idx_product_brand ON product(brand_id);

COMMENT ON TABLE product IS 'Makeup & skincare product catalog entries (e.g., Pro Filt''r Soft Matte Foundation, Hyaluronic Acid 2% + B5 Serum)';
COMMENT ON COLUMN product.is_active IS 'Soft toggle to flag if the product is currently sold or discontinued';

-- ============================================================================
-- 4. VARIANT TABLE
-- ============================================================================
CREATE TABLE variant (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES product(id) ON DELETE CASCADE,
    sku VARCHAR(100) NOT NULL UNIQUE,
    barcode VARCHAR(100) UNIQUE,
    shade_name VARCHAR(100),
    size_volume VARCHAR(50),
    retail_price NUMERIC(12, 2) NOT NULL CHECK (retail_price >= 0.00),
    reorder_threshold INTEGER NOT NULL DEFAULT 0 CHECK (reorder_threshold >= 0),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_variant_product ON variant(product_id);
CREATE INDEX idx_variant_sku ON variant(sku);
CREATE INDEX idx_variant_barcode ON variant(barcode);

COMMENT ON TABLE variant IS 'Specific product variations identified by shade, volume, or formula (e.g., Ivory 100W 30ml, Crimson Red 1.5g)';
COMMENT ON COLUMN variant.sku IS 'Unique Stock Keeping Unit code for inventory tracking';
COMMENT ON COLUMN variant.shade_name IS 'Color or shade name (e.g., Ivory, Sand, Crimson, Dusty Rose, Amber)';
COMMENT ON COLUMN variant.size_volume IS 'Product size or volume (e.g., 30ml, 1.5g, 50ml, Full Size)';
COMMENT ON COLUMN variant.retail_price IS 'Retail selling price per unit';
COMMENT ON COLUMN variant.reorder_threshold IS 'Low-stock alert level. Triggers notification when total batch stock falls below this quantity';

-- ============================================================================
-- 5. SUPPLIER TABLE
-- ============================================================================
CREATE TABLE supplier (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) CHECK (email IS NULL OR email ~* '^[A-Za-z0-9._%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,4}$'),
    phone VARCHAR(50),
    address TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE supplier IS 'Third-party beauty distributors and wholesale vendors who fulfill inventory purchase orders';

-- ============================================================================
-- 6. PURCHASE_ORDER TABLE
-- ============================================================================
CREATE TABLE purchase_order (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    supplier_id UUID NOT NULL REFERENCES supplier(id) ON DELETE RESTRICT,
    status VARCHAR(50) NOT NULL CHECK (status IN ('PENDING', 'RECEIVED', 'CANCELLED')) DEFAULT 'PENDING',
    order_date DATE NOT NULL DEFAULT CURRENT_DATE,
    expected_delivery DATE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_delivery_date CHECK (expected_delivery IS NULL OR expected_delivery >= order_date)
);

CREATE INDEX idx_purchase_order_supplier ON purchase_order(supplier_id);
CREATE INDEX idx_purchase_order_status ON purchase_order(status);

COMMENT ON TABLE purchase_order IS 'Purchase orders placed with beauty suppliers to restock makeup and skincare inventory';

-- ============================================================================
-- 7. PO_ITEM TABLE
-- ============================================================================
CREATE TABLE po_item (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    purchase_order_id UUID NOT NULL REFERENCES purchase_order(id) ON DELETE CASCADE,
    variant_id UUID NOT NULL REFERENCES variant(id) ON DELETE RESTRICT,
    quantity_ordered INTEGER NOT NULL CHECK (quantity_ordered > 0),
    unit_cost NUMERIC(12, 2) NOT NULL CHECK (unit_cost >= 0.00),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Ensure each variant is added only once per purchase order
    CONSTRAINT uq_po_variant UNIQUE (purchase_order_id, variant_id)
);

CREATE INDEX idx_po_item_po ON po_item(purchase_order_id);
CREATE INDEX idx_po_item_variant ON po_item(variant_id);

COMMENT ON TABLE po_item IS 'Individual line items on a purchase order, specifying variant quantities and unit wholesale costs';

-- ============================================================================
-- 8. BATCH TABLE
-- ============================================================================
CREATE TABLE batch (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    variant_id UUID NOT NULL REFERENCES variant(id) ON DELETE RESTRICT,
    lot_number VARCHAR(100) NOT NULL,
    expiry_date DATE,
    current_stock INTEGER NOT NULL DEFAULT 0 CHECK (current_stock >= 0),
    received_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_batch_variant ON batch(variant_id);
CREATE INDEX idx_batch_expiry ON batch(expiry_date);

COMMENT ON TABLE batch IS 'Manufacturer lot/batch records tracking specific production runs of product variants';
COMMENT ON COLUMN batch.expiry_date IS 'Product expiry or best-before date — CRITICAL for skincare formulations (serums, acids, SPF products)';
COMMENT ON COLUMN batch.current_stock IS 'Real-time unit count remaining within this specific production lot';

-- ============================================================================
-- 9. INVENTORY_TRANSACTION TABLE
-- ============================================================================
CREATE TABLE inventory_transaction (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id UUID NOT NULL REFERENCES batch(id) ON DELETE RESTRICT,
    type VARCHAR(50) NOT NULL CHECK (type IN ('SALE', 'RESTOCK', 'DAMAGE', 'EXPIRED')),
    quantity INTEGER NOT NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_inventory_transaction_batch ON inventory_transaction(batch_id);
CREATE INDEX idx_inventory_transaction_type ON inventory_transaction(type);
CREATE INDEX idx_inventory_transaction_created ON inventory_transaction(created_at);

COMMENT ON TABLE inventory_transaction IS 'Full audit log of every stock movement: sales, restocks, damage write-offs, and expired product removals';
COMMENT ON COLUMN inventory_transaction.quantity IS 'Stock delta. Positive for RESTOCK, negative for SALE/DAMAGE/EXPIRED';
COMMENT ON COLUMN inventory_transaction.notes IS 'Context or reason for the adjustment (e.g., "Customer return", "Expired batch disposal", "Shelf damage")';
