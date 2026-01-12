"""SQLAlchemy models for ERP system."""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from enum import Enum
import secrets

db = SQLAlchemy()


class UserRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    OPERATOR = "operator"
    VIEWER = "viewer"


class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=UserRole.VIEWER.value, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
        }


class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(100), unique=True, nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))
    unit_price = db.Column(db.Float, default=0.0)
    cost_price = db.Column(db.Float, default=0.0)
    uom = db.Column(db.String(20), default='UNIT')  # Unit of measure
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'sku': self.sku,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'unit_price': self.unit_price,
            'cost_price': self.cost_price,
            'uom': self.uom,
            'is_active': self.is_active,
        }


class StockLevel(db.Model):
    __tablename__ = 'stock_levels'
    
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    warehouse = db.Column(db.String(100), default='Main')
    quantity_on_hand = db.Column(db.Float, default=0.0)
    quantity_reserved = db.Column(db.Float, default=0.0)
    quantity_available = db.Column(db.Float, default=0.0)
    reorder_point = db.Column(db.Float, default=0.0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    product = db.relationship('Product', backref='stock_levels')
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_sku': self.product.sku if self.product else None,
            'product_name': self.product.name if self.product else None,
            'warehouse': self.warehouse,
            'quantity_on_hand': self.quantity_on_hand,
            'quantity_reserved': self.quantity_reserved,
            'quantity_available': self.quantity_available,
            'reorder_point': self.reorder_point,
        }


class WorkOrder(db.Model):
    __tablename__ = 'work_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    wo_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    status = db.Column(db.String(50), default='OPEN', nullable=False)  # OPEN, IN_PROGRESS, COMPLETED, CANCELLED
    priority = db.Column(db.String(20), default='MEDIUM')  # HIGH, MEDIUM, LOW
    description = db.Column(db.Text)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    quantity = db.Column(db.Float, default=0.0)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'))
    start_date = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    completed_date = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    product = db.relationship('Product')
    assigned_user = db.relationship('User', foreign_keys=[assigned_to])
    creator = db.relationship('User', foreign_keys=[created_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'wo_number': self.wo_number,
            'status': self.status,
            'priority': self.priority,
            'description': self.description,
            'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'quantity': self.quantity,
            'assigned_to': self.assigned_to,
            'assigned_user': self.assigned_user.username if self.assigned_user else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'completed_date': self.completed_date.isoformat() if self.completed_date else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }


class Delivery(db.Model):
    __tablename__ = 'deliveries'
    
    id = db.Column(db.Integer, primary_key=True)
    delivery_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'))
    status = db.Column(db.String(50), default='PENDING', nullable=False)  # PENDING, IN_TRANSIT, DELIVERED, CANCELLED
    customer_name = db.Column(db.String(255))
    delivery_address = db.Column(db.Text)
    scheduled_date = db.Column(db.DateTime)
    actual_date = db.Column(db.DateTime)
    quantity = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    work_order = db.relationship('WorkOrder')
    
    def to_dict(self):
        return {
            'id': self.id,
            'delivery_number': self.delivery_number,
            'work_order_id': self.work_order_id,
            'work_order_number': self.work_order.wo_number if self.work_order else None,
            'status': self.status,
            'customer_name': self.customer_name,
            'delivery_address': self.delivery_address,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'actual_date': self.actual_date.isoformat() if self.actual_date else None,
            'quantity': self.quantity,
            'notes': self.notes,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }


class Budget(db.Model):
    __tablename__ = 'budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    cost_center = db.Column(db.String(100), nullable=False, index=True)
    period = db.Column(db.String(50), nullable=False)  # e.g., '2026-Q1'
    budget_amount = db.Column(db.Float, default=0.0)
    spent_amount = db.Column(db.Float, default=0.0)
    currency = db.Column(db.String(10), default='USD')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'cost_center': self.cost_center,
            'period': self.period,
            'budget_amount': self.budget_amount,
            'spent_amount': self.spent_amount,
            'remaining': self.budget_amount - self.spent_amount,
            'utilization_pct': (self.spent_amount / self.budget_amount * 100) if self.budget_amount > 0 else 0,
            'currency': self.currency,
        }


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    entity_type = db.Column(db.String(100), nullable=False)  # e.g., 'WorkOrder', 'Delivery'
    entity_id = db.Column(db.Integer, nullable=False)
    action = db.Column(db.String(50), nullable=False)  # CREATE, UPDATE, DELETE
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    changes = db.Column(db.Text)  # JSON of what changed
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    user = db.relationship('User')
    
    def to_dict(self):
        return {
            'id': self.id,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'action': self.action,
            'user_id': self.user_id,
            'username': self.user.username if self.user else 'System',
            'changes': self.changes,
            'created_at': self.created_at.isoformat(),
        }
