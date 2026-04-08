-- Always using uuid - best practice - especially for distributed systems and to avoid issues with auto-incrementing ids in sharded databases

-- Represents the businesses using StockFlow
CREATE TABLE companies (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

-- Warehouses belonging to companies
CREATE TABLE warehouses (
    id UUID PRIMARY KEY,
    company_id UUID REFERENCES companies(id),
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255)
);

-- Suppliers providing products
CREATE TABLE suppliers (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255)
);

-- Products (SKUs unique across platform per requirements)
CREATE TABLE products (
    id UUID PRIMARY KEY,
    company_id UUID REFERENCES companies(id),
    supplier_id UUID REFERENCES suppliers(id),
    sku VARCHAR(100) UNIQUE NOT NULL, -- as mentioned sku should be unique
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2),
    product_type VARCHAR(50), -- Used to calculate low-stock threshold
    is_bundle BOOLEAN DEFAULT FALSE -- must use default in boolean
);

-- Bridge table for Bundles (Self-referencing Many-to-Many)
CREATE TABLE bundle_components (
    bundle_id UUID REFERENCES products(id),
    component_id UUID REFERENCES products(id),
    quantity INTEGER NOT NULL,
    PRIMARY KEY (bundle_id, component_id)
);

-- Inventory (Many-to-Many mapping of Products to Warehouses)
CREATE TABLE inventory (
    id UUID PRIMARY KEY,
    product_id UUID REFERENCES products(id),
    warehouse_id UUID REFERENCES warehouses(id),
    quantity INTEGER DEFAULT 0,
    UNIQUE(product_id, warehouse_id)
);

-- Track when inventory levels change (Audit Log)
CREATE TABLE inventory_transactions (
    id UUID PRIMARY KEY,
    inventory_id UUID REFERENCES inventory(id),
    change_amount INTEGER NOT NULL, -- positive for additions, negative for deductions
    reason VARCHAR(100), -- e.g., 'SALE', 'RESTOCK', 'ADJUSTMENT'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- must use default here too
);