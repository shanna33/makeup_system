from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, field_validator

# Regular expression for email validation matching database check constraint
EMAIL_PATTERN = r"^[A-Za-z0-9._%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,4}$"

# ============================================================================
# CATEGORY SCHEMAS
# ============================================================================
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Category name (e.g., Skincare, Lip Color, Face, Eye, Foundation, Fragrance)")
    description: Optional[str] = Field(None, description="Detailed category description")

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None

class Category(CategoryBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# BRAND SCHEMAS
# ============================================================================
class BrandBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Brand name (e.g., Fenty Beauty, The Ordinary, Charlotte Tilbury, NYX Professional)")
    contact_email: Optional[str] = Field(None, pattern=EMAIL_PATTERN, description="Optional brand wholesale/B2B contact email")

class BrandCreate(BrandBase):
    pass

class BrandUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    contact_email: Optional[str] = Field(None, pattern=EMAIL_PATTERN)

class Brand(BrandBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# PRODUCT SCHEMAS
# ============================================================================
class ProductBase(BaseModel):
    category_id: UUID = Field(..., description="Foreign key referencing category")
    brand_id: UUID = Field(..., description="Foreign key referencing brand")
    name: str = Field(..., min_length=1, max_length=255, description="Product catalog name (e.g., Pro Filt'r Soft Matte Foundation, Hyaluronic Acid 2% + B5)")
    description: Optional[str] = Field(None, description="Product details, formulation notes, or key ingredients")
    is_active: bool = Field(True, description="Soft toggle — False means product is discontinued or delisted")

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    category_id: Optional[UUID] = None
    brand_id: Optional[UUID] = None
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    is_active: Optional[bool] = None

class Product(ProductBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# VARIANT SCHEMAS
# ============================================================================
class VariantBase(BaseModel):
    product_id: UUID = Field(..., description="Foreign key referencing the parent product")
    sku: str = Field(..., min_length=1, max_length=100, description="Unique Stock Keeping Unit code (e.g., FNT-FND-100W-30ML)")
    barcode: Optional[str] = Field(None, max_length=100, description="EAN/UPC barcode for scanning at point of sale")
    shade_name: Optional[str] = Field(None, max_length=100, description="Shade or color name (e.g., Ivory, Sand, Crimson, Dusty Rose, Amber)")
    size_volume: Optional[str] = Field(None, max_length=50, description="Product size or volume (e.g., 30ml, 1.5g, 50ml, Full Size, Travel Size)")
    retail_price: Decimal = Field(..., ge=0.00, decimal_places=2, description="Retail selling price per unit")
    reorder_threshold: int = Field(0, ge=0, description="Low-stock alert level — triggers warning when total batch stock falls below this")

class VariantCreate(VariantBase):
    pass

class VariantUpdate(BaseModel):
    product_id: Optional[UUID] = None
    sku: Optional[str] = Field(None, min_length=1, max_length=100)
    barcode: Optional[str] = Field(None, max_length=100)
    shade_name: Optional[str] = Field(None, max_length=100)
    size_volume: Optional[str] = Field(None, max_length=50)
    retail_price: Optional[Decimal] = Field(None, ge=0.00, decimal_places=2)
    reorder_threshold: Optional[int] = Field(None, ge=0)

class Variant(VariantBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# SUPPLIER SCHEMAS
# ============================================================================
class SupplierBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Supplier/distributor name (e.g., Beauty Alliance UK, Cosmetics Wholesale Co.)")
    email: Optional[str] = Field(None, pattern=EMAIL_PATTERN, description="Supplier contact or orders email")
    phone: Optional[str] = Field(None, max_length=50, description="Supplier phone number")
    address: Optional[str] = Field(None, description="Supplier warehouse or office address")

class SupplierCreate(SupplierBase):
    pass

class SupplierUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[str] = Field(None, pattern=EMAIL_PATTERN)
    phone: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = None

class Supplier(SupplierBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# PURCHASE ORDER SCHEMAS
# ============================================================================
class PurchaseOrderBase(BaseModel):
    supplier_id: UUID = Field(..., description="Foreign key referencing supplier")
    status: str = Field("PENDING", description="Order status: PENDING, RECEIVED, CANCELLED")
    order_date: date = Field(default_factory=date.today, description="Date the purchase order was raised")
    expected_delivery: Optional[date] = Field(None, description="Expected delivery date from the supplier")

    @field_validator("status")
    def validate_status(cls, val):
        allowed = {"PENDING", "RECEIVED", "CANCELLED"}
        if val.upper() not in allowed:
            raise ValueError(f"Status must be one of: {allowed}")
        return val.upper()

    @field_validator("expected_delivery")
    def validate_delivery_date(cls, expected, info):
        order_date_val = info.data.get("order_date")
        if expected and order_date_val and expected < order_date_val:
            raise ValueError("Expected delivery date must be on or after order date")
        return expected

class PurchaseOrderCreate(PurchaseOrderBase):
    pass

class PurchaseOrderUpdate(BaseModel):
    supplier_id: Optional[UUID] = None
    status: Optional[str] = None
    order_date: Optional[date] = None
    expected_delivery: Optional[date] = None

    @field_validator("status")
    def validate_status(cls, val):
        if val is not None:
            allowed = {"PENDING", "RECEIVED", "CANCELLED"}
            if val.upper() not in allowed:
                raise ValueError(f"Status must be one of: {allowed}")
            return val.upper()
        return val

class PurchaseOrder(PurchaseOrderBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# PO ITEM SCHEMAS
# ============================================================================
class POItemBase(BaseModel):
    purchase_order_id: UUID = Field(..., description="Foreign key referencing the purchase order")
    variant_id: UUID = Field(..., description="Foreign key referencing the product variant being ordered")
    quantity_ordered: int = Field(..., gt=0, description="Number of units ordered")
    unit_cost: Decimal = Field(..., ge=0.00, decimal_places=2, description="Wholesale cost per unit at time of order")

class POItemCreate(POItemBase):
    pass

class POItemUpdate(BaseModel):
    purchase_order_id: Optional[UUID] = None
    variant_id: Optional[UUID] = None
    quantity_ordered: Optional[int] = Field(None, gt=0)
    unit_cost: Optional[Decimal] = Field(None, ge=0.00, decimal_places=2)

class POItem(POItemBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# BATCH SCHEMAS
# ============================================================================
class BatchBase(BaseModel):
    variant_id: UUID = Field(..., description="Foreign key referencing the product variant")
    lot_number: str = Field(..., min_length=1, max_length=100, description="Manufacturer lot/batch number (e.g., LOT-FNT-2026A)")
    expiry_date: Optional[date] = Field(None, description="Product expiry or best-before date — critical for skincare formulations (serums, acids, SPF)")
    current_stock: int = Field(0, ge=0, description="Current unit count remaining in this batch")
    received_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when this batch was received into inventory")

class BatchCreate(BatchBase):
    pass

class BatchUpdate(BaseModel):
    variant_id: Optional[UUID] = None
    lot_number: Optional[str] = Field(None, min_length=1, max_length=100)
    expiry_date: Optional[date] = None
    current_stock: Optional[int] = Field(None, ge=0)
    received_at: Optional[datetime] = None

class Batch(BatchBase):
    id: UUID

    class Config:
        from_attributes = True


# ============================================================================
# INVENTORY TRANSACTION SCHEMAS
# ============================================================================
class InventoryTransactionBase(BaseModel):
    batch_id: UUID = Field(..., description="Foreign key referencing the specific batch being adjusted")
    type: str = Field(..., description="Transaction type: SALE, RESTOCK, DAMAGE, EXPIRED")
    quantity: int = Field(..., description="Stock delta — positive for RESTOCK, negative for SALE/DAMAGE/EXPIRED")
    notes: Optional[str] = Field(None, description="Reason or context (e.g., 'Customer return', 'Expired batch disposal', 'Shelf damage')")

    @field_validator("type")
    def validate_type(cls, val):
        allowed = {"SALE", "RESTOCK", "DAMAGE", "EXPIRED"}
        if val.upper() not in allowed:
            raise ValueError(f"Transaction type must be one of: {allowed}")
        return val.upper()

class InventoryTransactionCreate(InventoryTransactionBase):
    pass

class InventoryTransaction(InventoryTransactionBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# BUSINESS INTELLIGENCE / REPORTING SCHEMAS
# ============================================================================
class LowStockAlert(BaseModel):
    variant_id: UUID
    sku: str
    shade_name: Optional[str]
    size_volume: Optional[str]
    product_name: str
    brand_name: str
    reorder_threshold: int
    total_current_stock: int

    class Config:
        from_attributes = True

class ExpiringBatch(BaseModel):
    batch_id: UUID
    lot_number: str
    expiry_date: Optional[date]
    current_stock: int
    days_until_expiry: int
    variant_sku: str
    shade_name: Optional[str]
    product_name: str
    brand_name: str

    class Config:
        from_attributes = True

class StockSummary(BaseModel):
    variant_id: UUID
    sku: str
    shade_name: Optional[str]
    size_volume: Optional[str]
    product_name: str
    brand_name: str
    retail_price: Decimal
    reorder_threshold: int
    total_stock: int
    batch_count: int
    is_low_stock: bool

    class Config:
        from_attributes = True
