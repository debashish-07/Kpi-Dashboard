"""ERP Backend - Full-fledged system with database, auth, and CRUD endpoints."""
from flask import Flask, jsonify, request, send_from_directory, abort
import os
import csv
import json
import secrets
import bcrypt
from datetime import datetime
from models import db, User, UserRole, Product, StockLevel, WorkOrder, Delivery, Budget, AuditLog

app = Flask(__name__)

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///erp.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
POWERBI_DIR = os.path.join(REPORTS_DIR, 'powerbi_export')
CONFIG_DIR = os.path.join(BASE_DIR, 'config')

# Enable CORS
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Mock data for dashboard
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not all([username, email, password]):
        return jsonify({'error': 'Missing fields'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username exists'}), 400
    
    user = User(
        username=username,
        email=email,
        password_hash=bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode(),
        role=UserRole.OPERATOR.value
    )
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created', 'user': user.to_dict()}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username, is_active=True).first()
    if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = secrets.token_hex(32)
    return jsonify({'token': token, 'user': user.to_dict()}), 200

# ========== USERS ENDPOINTS ==========
@app.route('/api/users', methods=['GET'])
def list_users():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)
    users = User.query.paginate(page=page, per_page=limit)
    return jsonify({
        'total': users.total,
        'page': page,
        'pages': users.pages,
        'rows': [u.to_dict() for u in users.items]
    })

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    
    if 'role' in data:
        user.role = data['role']
    if 'is_active' in data:
        user.is_active = data['is_active']
    
    db.session.commit()
    return jsonify(user.to_dict())

# ========== PRODUCTS ENDPOINTS ==========
@app.route('/api/products', methods=['GET'])
def list_products():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)
    search = request.args.get('search', '')
    
    query = Product.query
    if search:
        query = query.filter((Product.sku.ilike(f'%{search}%')) | (Product.name.ilike(f'%{search}%')))
    
    products = query.paginate(page=page, per_page=limit)
    return jsonify({
        'total': products.total,
        'page': page,
        'pages': products.pages,
        'rows': [p.to_dict() for p in products.items]
    })

@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.get_json()
    product = Product(
        sku=data.get('sku'),
        name=data.get('name'),
        description=data.get('description'),
        category=data.get('category'),
        unit_price=float(data.get('unit_price', 0)),
        cost_price=float(data.get('cost_price', 0)),
        uom=data.get('uom', 'UNIT')
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    
    for field in ['name', 'description', 'category', 'unit_price', 'cost_price', 'uom', 'is_active']:
        if field in data:
            setattr(product, field, data[field])
    
    db.session.commit()
    return jsonify(product.to_dict())

# ========== WORK ORDERS ENDPOINTS ==========
@app.route('/api/work-orders', methods=['GET'])
def list_work_orders():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    
    query = WorkOrder.query
    if status:
        query = query.filter_by(status=status)
    if search:
        query = query.filter(WorkOrder.wo_number.ilike(f'%{search}%'))
    
    query = query.order_by(WorkOrder.created_at.desc())
    orders = query.paginate(page=page, per_page=limit)
    
    return jsonify({
        'total': orders.total,
        'page': page,
        'pages': orders.pages,
        'rows': [o.to_dict() for o in orders.items]
    })

@app.route('/api/work-orders', methods=['POST'])
def create_work_order():
    data = request.get_json()
    wo = WorkOrder(
        wo_number=f"WO-{secrets.token_hex(4).upper()}",
        status=data.get('status', 'OPEN'),
        priority=data.get('priority', 'MEDIUM'),
        description=data.get('description'),
        product_id=data.get('product_id'),
        quantity=float(data.get('quantity', 0)),
        assigned_to=data.get('assigned_to'),
        due_date=datetime.fromisoformat(data['due_date']) if 'due_date' in data else None,
        created_by=1
    )
    db.session.add(wo)
    db.session.commit()
    return jsonify(wo.to_dict()), 201

@app.route('/api/work-orders/<int:wo_id>', methods=['GET'])
def get_work_order(wo_id):
    wo = WorkOrder.query.get_or_404(wo_id)
    return jsonify(wo.to_dict())

@app.route('/api/work-orders/<int:wo_id>', methods=['PUT'])
def update_work_order(wo_id):
    wo = WorkOrder.query.get_or_404(wo_id)
    data = request.get_json()
    
    for field in ['status', 'priority', 'description', 'quantity', 'assigned_to']:
        if field in data:
            setattr(wo, field, data[field])
    
    if 'due_date' in data:
        wo.due_date = datetime.fromisoformat(data['due_date'])
    
    db.session.commit()
    return jsonify(wo.to_dict())

# ========== DELIVERIES ENDPOINTS ==========
@app.route('/api/deliveries', methods=['GET'])
def list_deliveries():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    
    query = Delivery.query
    if status:
        query = query.filter_by(status=status)
    if search:
        query = query.filter(Delivery.delivery_number.ilike(f'%{search}%'))
    
    query = query.order_by(Delivery.created_at.desc())
    deliveries = query.paginate(page=page, per_page=limit)
    
    return jsonify({
        'total': deliveries.total,
        'page': page,
        'pages': deliveries.pages,
        'rows': [d.to_dict() for d in deliveries.items]
    })

@app.route('/api/deliveries', methods=['POST'])
def create_delivery():
    data = request.get_json()
    delivery = Delivery(
        delivery_number=f"DEL-{secrets.token_hex(4).upper()}",
        work_order_id=data.get('work_order_id'),
        status=data.get('status', 'PENDING'),
        customer_name=data.get('customer_name'),
        delivery_address=data.get('delivery_address'),
        quantity=float(data.get('quantity', 0)),
        notes=data.get('notes'),
        scheduled_date=datetime.fromisoformat(data['scheduled_date']) if 'scheduled_date' in data else None,
    )
    db.session.add(delivery)
    db.session.commit()
    return jsonify(delivery.to_dict()), 201

@app.route('/api/deliveries/<int:delivery_id>', methods=['GET'])
def get_delivery(delivery_id):
    delivery = Delivery.query.get_or_404(delivery_id)
    return jsonify(delivery.to_dict())

@app.route('/api/deliveries/<int:delivery_id>', methods=['PUT'])
def update_delivery(delivery_id):
    delivery = Delivery.query.get_or_404(delivery_id)
    data = request.get_json()
    
    for field in ['status', 'customer_name', 'delivery_address', 'quantity', 'notes']:
        if field in data:
            setattr(delivery, field, data[field])
    
    if 'scheduled_date' in data:
        delivery.scheduled_date = datetime.fromisoformat(data['scheduled_date'])
    
    db.session.commit()
    return jsonify(delivery.to_dict())

# ========== STOCK ENDPOINTS ==========
@app.route('/api/stock', methods=['GET'])
def list_stock():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)
    warehouse = request.args.get('warehouse', '')
    
    query = StockLevel.query
    if warehouse:
        query = query.filter_by(warehouse=warehouse)
    
    stock = query.paginate(page=page, per_page=limit)
    return jsonify({
        'total': stock.total,
        'page': page,
        'pages': stock.pages,
        'rows': [s.to_dict() for s in stock.items]
    })

@app.route('/api/stock', methods=['POST'])
def create_stock():
    data = request.get_json()
    stock = StockLevel(
        product_id=data.get('product_id'),
        warehouse=data.get('warehouse', 'Main'),
        quantity_on_hand=float(data.get('quantity_on_hand', 0)),
        reorder_point=float(data.get('reorder_point', 0))
    )
    db.session.add(stock)
    db.session.commit()
    return jsonify(stock.to_dict()), 201

# ========== BUDGET ENDPOINTS ==========
@app.route('/api/budgets', methods=['GET'])
def list_budgets():
    period = request.args.get('period', '')
    query = Budget.query
    if period:
        query = query.filter_by(period=period)
    
    budgets = query.all()
    return jsonify({'rows': [b.to_dict() for b in budgets]})

@app.route('/api/budgets', methods=['POST'])
def create_budget():
    data = request.get_json()
    budget = Budget(
        cost_center=data.get('cost_center'),
        period=data.get('period'),
        budget_amount=float(data.get('budget_amount', 0)),
        currency=data.get('currency', 'USD')
    )
    db.session.add(budget)
    db.session.commit()
    return jsonify(budget.to_dict()), 201

# ========== AUDIT ENDPOINTS ==========
@app.route('/api/audit-logs', methods=['GET'])
def list_audit_logs():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 50, type=int)
    entity_type = request.args.get('entity_type', '')
    
    query = AuditLog.query
    if entity_type:
        query = query.filter_by(entity_type=entity_type)
    
    query = query.order_by(AuditLog.created_at.desc())
    logs = query.paginate(page=page, per_page=limit)
    
    return jsonify({
        'total': logs.total,
        'page': page,
        'pages': logs.pages,
        'rows': [l.to_dict() for l in logs.items]
    })

# Mock data for dashboard
@app.route('/api/dashboard/summary', methods=['GET'])
def dashboard_summary():
    return jsonify({
        'kpis': {
            'orders_mtd': 200,
            'on_time_delivery_pct': 95.2,
            'work_order_ageing_days': 2.1,
            'revenue_mtd': 138100000
        },
        'budget': {
            'status': 'Healthy',
            'spent': '$1.2k',
            'limit': '$5k'
        },
        'cache': {
            'status': 'active',
            'entries': 142
        },
        'downloads': [
            {'label': 'Dashboard PDF', 'type': 'PDF', 'href': '/downloads/dashboard.pdf'},
            {'label': 'KPI CSV', 'type': 'CSV', 'href': '/downloads/kpi.csv'},
            {'label': 'Report JSON', 'type': 'JSON', 'href': '/downloads/report.json'}
        ],
        'runs': [
            {'label': 'Full pipeline', 'status': 'Success', 'time': '2m 14s', 'timestamp': datetime.now().isoformat()},
            {'label': 'Validation', 'status': 'Success', 'time': '1m 05s', 'timestamp': datetime.now().isoformat()}
        ],
        'alerts': [
            {'tone': 'success', 'text': 'All systems healthy'}
        ]
    })

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'KPI Dashboard API'})

@app.route('/api/data/work-orders', methods=['GET'])
def data_work_orders():
    path = os.path.join(DATA_DIR, 'work_orders.csv')
    if not os.path.exists(path):
        return jsonify({'error': 'work_orders.csv not found'}), 404
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return jsonify({'rows': rows, 'count': len(rows)})

@app.route('/api/data/deliveries', methods=['GET'])
def data_deliveries():
    path = os.path.join(DATA_DIR, 'deliveries.csv')
    if not os.path.exists(path):
        return jsonify({'error': 'deliveries.csv not found'}), 404
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return jsonify({'rows': rows, 'count': len(rows)})

@app.route('/api/config/kpi', methods=['GET'])
def config_kpi():
    path = os.path.join(CONFIG_DIR, 'kpi_config.json')
    if not os.path.exists(path):
        return jsonify({'error': 'kpi_config.json not found'}), 404
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    return jsonify(data)

@app.route('/api/budget/status', methods=['GET'])
def budget_status():
    # Basic example budget status; extend with real logs later
    sample = {
        'status': 'Healthy',
        'limit': 5000,
        'spent': 1234.56,
        'currency': 'USD',
        'updated_at': datetime.utcnow().isoformat() + 'Z'
    }
    return jsonify(sample)

@app.route('/api/reports/list', methods=['GET'])
def reports_list():
    if not os.path.exists(POWERBI_DIR):
        return jsonify({'files': []})
    files = []
    for name in os.listdir(POWERBI_DIR):
        full = os.path.join(POWERBI_DIR, name)
        if os.path.isfile(full):
            stat = os.stat(full)
            files.append({
                'name': name,
                'size': stat.st_size,
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    return jsonify({'files': files})

@app.route('/api/reports/download/<path:filename>', methods=['GET'])
def reports_download(filename):
    # Prevent directory traversal by only serving from POWERBI_DIR
    safe_path = os.path.normpath(os.path.join(POWERBI_DIR, filename))
    if not safe_path.startswith(POWERBI_DIR):
        abort(403)
    if not os.path.exists(safe_path):
        abort(404)
    return send_from_directory(POWERBI_DIR, os.path.basename(safe_path), as_attachment=True)

@app.route('/', methods=['GET'])
def index():
    return jsonify({'message': 'KPI Dashboard Backend API', 'version': '1.0'})

if __name__ == '__main__':
    def init_db():
        """Initialize database with default data."""
        with app.app_context():
            db.create_all()
            # Create default admin if not exists
            if not User.query.filter_by(username='admin').first():
                admin = User(
                    username='admin',
                    email='admin@erp.local',
                    password_hash=bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode(),
                    role=UserRole.ADMIN.value
                )
                db.session.add(admin)
                db.session.commit()
                print("✓ Default admin user created (admin/admin123)")
    
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=False)
