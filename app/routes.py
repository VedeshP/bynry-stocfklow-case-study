# Preference framework is flask due to past experience
from flask import request, jsonify, Blueprint
from sqlalchemy.exc import IntegrityError
from models import Product, Inventory, Warehouse, Supplier # Assumed ORM models
from utils import get_daily_sales_velocity, get_type_threshold # Assumed helpers

# Assuming app and db are defined - and dummyu models are imported

api = Blueprint('api', __name__)
# Using blueprint to manage our APIs and template here for better modularity - helps in organisation and scalability of the codebase as it grows.

# but for task 1 i am using app only as it is mentioned as app in the code
@app.route('/api/products', methods=['POST'])
def create_product():
    """_summary_

    Returns:
        _type_: _description_
    """
    # Always generate docstring for better development experience
    """
    Some documentation developer can do
    """
    data = request.json
    
    # 1. Input Validation
    required_fields = ['name', 'sku'] # Assuming warehouse_id & initial_quantity are handled carefully
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    try:
        # 2. Fix Business Logic: Remove warehouse_id from the Product model
        # 3. Handle optional fields using .get() - for example we assume here that price can be optional
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=data.get('price', 0.0) # Price is decimal, defaults to 0.0 if optional
        )
        db.session.add(product)
        
        # 4. Transaction Atomicity: We flush instead of commit. 
        # This gets the product.id without permanently saving yet.
        db.session.flush() 

        # Only create inventory if warehouse info is provided
        warehouse_id = data.get('warehouse_id')
        initial_quantity = data.get('initial_quantity')
        
        if warehouse_id and initial_quantity is not None:
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=warehouse_id,
                quantity=initial_quantity
            )
            db.session.add(inventory)

        # 5. Single commit for atomicity
        db.session.commit()
        # Use correct http codes - 201 created for this case
        # reference - https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/201
        return jsonify({"message": "Product created", "product_id": product.id}), 201

    except IntegrityError:
        # Handle duplicate SKUs
        # Always rollback on exceptions to maintain database integrity
        db.session.rollback()
        # 409 Conflict This response is sent when a request conflicts with the current state of the server.
        # reference - https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/409
        return jsonify({"error": "A product with this SKU already exists."}), 409
    except Exception as e:
        db.session.rollback()
        # 500 Internal Server Error - we all know - general message - we use this to avoid exposing internal details in production
        return jsonify({"error": "An unexpected error occurred."}), 500
    
    


@api.route('/api/companies/<uuid:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
    alerts = []
    
    # 1. Fetch all inventory for this company's warehouses
    # Joining necessary tables to get product, warehouse, and supplier data
    inventory_records = db.session.query(Inventory, Product, Warehouse, Supplier)\
        .join(Product, Inventory.product_id == Product.id)\
        .join(Warehouse, Inventory.warehouse_id == Warehouse.id)\
        .outerjoin(Supplier, Product.supplier_id == Supplier.id)\
        .filter(Warehouse.company_id == company_id).all()

    for inv, prod, wh, supp in inventory_records:
        # Rule: Threshold varies by product type
        threshold = get_type_threshold(prod.product_type)
        
        # Check if it meets the low stock criteria
        if inv.quantity <= threshold:
            
            # Calculate sales velocity to check for "recent sales activity"
            daily_velocity = get_daily_sales_velocity(prod.id)
            
            # Rule: Only alert for products with recent sales activity
            if daily_velocity > 0:
                # Calculate days until stockout (safely avoiding DivisionByZero)
                days_until = int(inv.quantity / daily_velocity)
                
                alert_data = {
                    "product_id": prod.id,
                    "product_name": prod.name,
                    "sku": prod.sku,
                    "warehouse_id": wh.id,
                    "warehouse_name": wh.name,
                    "current_stock": inv.quantity,
                    "threshold": threshold,
                    "days_until_stockout": days_until,
                    "supplier": {
                        "id": supp.id,
                        "name": supp.name,
                        "contact_email": supp.contact_email
                    } if supp else None # Edge case: Handle missing supplier
                }
                alerts.append(alert_data)

    return jsonify({
        "alerts": alerts,
        "total_alerts": len(alerts)
    }), 200