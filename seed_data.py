"""Seed database with sample data for FY 2025-26"""
from backend_simple import app, db
from models import User, Product, WorkOrder, Delivery, StockLevel, Budget, UserRole
from datetime import datetime, timedelta
import random

def seed_database():
    with app.app_context():
        print("🌱 Seeding database with sample data...")
        
        # Check if admin exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("❌ Admin user not found. Please run backend first.")
            return
        
        # Create sample users
        users = []
        user_data = [
            ('john.manager', 'john@erp.local', UserRole.MANAGER.value),
            ('sarah.operator', 'sarah@erp.local', UserRole.OPERATOR.value),
            ('mike.viewer', 'mike@erp.local', UserRole.VIEWER.value),
        ]
        
        for username, email, role in user_data:
            if not User.query.filter_by(username=username).first():
                user = User(username=username, email=email, password_hash='$2b$12$dummy', role=role)
                db.session.add(user)
                users.append(user)
        
        db.session.commit()
        print(f"✓ Created {len(users)} users")
        
        # Create sample products
        products = []
        product_data = [
            ('PROD-001', 'Widget A', 'Standard widget component', 'Widgets', 1500.00, 900.00, 'UNIT'),
            ('PROD-002', 'Widget B Premium', 'Premium grade widget', 'Widgets', 2500.00, 1500.00, 'UNIT'),
            ('PROD-003', 'Gear Assembly', 'Industrial gear set', 'Components', 3200.00, 2000.00, 'SET'),
            ('PROD-004', 'Control Panel', 'Electronic control unit', 'Electronics', 5500.00, 3500.00, 'UNIT'),
            ('PROD-005', 'Hydraulic Pump', 'Heavy-duty pump system', 'Machinery', 8900.00, 5500.00, 'UNIT'),
            ('PROD-006', 'Sensor Module', 'IoT sensor package', 'Electronics', 1200.00, 700.00, 'UNIT'),
        ]
        
        for sku, name, desc, cat, unit_p, cost_p, uom in product_data:
            if not Product.query.filter_by(sku=sku).first():
                prod = Product(sku=sku, name=name, description=desc, category=cat, 
                             unit_price=unit_p, cost_price=cost_p, uom=uom)
                db.session.add(prod)
                products.append(prod)
        
        db.session.commit()
        print(f"✓ Created {len(products)} products")
        
        # Create stock levels
        warehouses = ['Main', 'North', 'South']
        stock_count = 0
        for prod in Product.query.all():
            for wh in warehouses:
                if not StockLevel.query.filter_by(product_id=prod.id, warehouse=wh).first():
                    qty = random.randint(50, 500)
                    stock = StockLevel(
                        product_id=prod.id,
                        warehouse=wh,
                        quantity_on_hand=qty,
                        quantity_reserved=random.randint(0, qty//4),
                        reorder_point=50
                    )
                    db.session.add(stock)
                    stock_count += 1
        
        db.session.commit()
        print(f"✓ Created {stock_count} stock records")
        
        # Create work orders for FY 2025-26 (Jan-Jun 2025)
        wo_count = 0
        existing_wo_count = WorkOrder.query.count()
        if existing_wo_count > 0:
            print(f"⚠ Skipping work orders - {existing_wo_count} already exist")
        else:
            statuses = ['OPEN', 'IN_PROGRESS', 'COMPLETED', 'COMPLETED']  # More completed
            priorities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
            
            start_date = datetime(2025, 1, 1)
            for i in range(120):  # 120 work orders over 6 months
                day_offset = random.randint(0, 180)
                created = start_date + timedelta(days=day_offset)
                due = created + timedelta(days=random.randint(3, 21))
                
                prod = random.choice(Product.query.all())
                wo = WorkOrder(
                wo_number=f"WO-2025{i+1:04d}",
                status=random.choice(statuses),
                priority=random.choice(priorities),
                description=f"Manufacturing order for {prod.name}",
                product_id=prod.id,
                quantity=random.randint(10, 100),
                assigned_to=random.choice([1, 2, 3]),
                due_date=due,
                created_by=1,
                created_at=created,
                updated_at=created
            )
            db.session.add(wo)
            wo_count += 1
        
            db.session.commit()
            print(f"✓ Created {wo_count} work orders")
        
        # Create deliveries
        delivery_count = 0
        existing_del_count = Delivery.query.count()
        if existing_del_count > 0:
            print(f"⚠ Skipping deliveries - {existing_del_count} already exist")
        else:
            delivery_statuses = ['PENDING', 'IN_TRANSIT', 'DELIVERED', 'DELIVERED']
        customers = ['Acme Corp', 'Global Industries', 'Tech Solutions', 'Manufacturing Co', 'Delta Enterprises']
        addresses = ['123 Main St, Mumbai', '456 Park Ave, Delhi', '789 Tech Blvd, Bangalore', '321 Industrial Rd, Chennai']
        
        completed_wos = WorkOrder.query.filter_by(status='COMPLETED').all()
        for wo in completed_wos[:80]:  # Create deliveries for 80 completed orders
            sched = wo.created_at + timedelta(days=random.randint(5, 15))
            delivery = Delivery(
                delivery_number=f"DEL-2025{delivery_count+1:04d}",
                work_order_id=wo.id,
                status=random.choice(delivery_statuses),
                customer_name=random.choice(customers),
                delivery_address=random.choice(addresses),
                quantity=wo.quantity,
                scheduled_date=sched,
                actual_date=sched + timedelta(days=random.randint(-2, 3)) if random.random() > 0.3 else None,
                notes=f"Delivery for {wo.wo_number}",
                created_at=wo.created_at + timedelta(days=2)
            )
            db.session.add(delivery)
            delivery_count += 1
        
            db.session.commit()
            print(f"✓ Created {delivery_count} deliveries")
        
        # Create budget records
        budgets = [
            ('Production', '2025-Q1', 500000, 342500),
            ('Production', '2025-Q2', 550000, 298000),
            ('Logistics', '2025-Q1', 150000, 98500),
            ('Logistics', '2025-Q2', 160000, 78000),
            ('Operations', '2025-Q1', 250000, 187500),
            ('Operations', '2025-Q2', 275000, 142000),
        ]
        
        budget_count = 0
        for cost_center, period, budget_amt, spent in budgets:
            if not Budget.query.filter_by(cost_center=cost_center, period=period).first():
                b = Budget(
                    cost_center=cost_center,
                    period=period,
                    budget_amount=budget_amt,
                    spent_amount=spent,
                    currency='INR'
                )
                db.session.add(b)
                budget_count += 1
        
        db.session.commit()
        print(f"✓ Created {budget_count} budget records")
        
        # Print summary
        print("\n📊 Database Summary:")
        print(f"   Users: {User.query.count()}")
        print(f"   Products: {Product.query.count()}")
        print(f"   Work Orders: {WorkOrder.query.count()}")
        print(f"   Deliveries: {Delivery.query.count()}")
        print(f"   Stock Levels: {StockLevel.query.count()}")
        print(f"   Budgets: {Budget.query.count()}")
        print("\n✅ Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
