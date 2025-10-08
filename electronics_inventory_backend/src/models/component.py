from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Component(db.Model):
    __tablename__ = 'components'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))
    quantity = db.Column(db.Integer, default=0)
    min_quantity = db.Column(db.Integer, default=0)
    location = db.Column(db.String(200))
    image_url = db.Column(db.String(500))
    datasheet_url = db.Column(db.String(500))
    purchase_price = db.Column(db.Float)
    supplier = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    movements = db.relationship('StockMovement', backref='component', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'quantity': self.quantity,
            'min_quantity': self.min_quantity,
            'location': self.location,
            'image_url': self.image_url,
            'datasheet_url': self.datasheet_url,
            'purchase_price': self.purchase_price,
            'supplier': self.supplier,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_low_stock': self.quantity <= self.min_quantity if self.min_quantity > 0 else False
        }


class Purchase(db.Model):
    __tablename__ = 'purchases'
    
    id = db.Column(db.Integer, primary_key=True)
    platform = db.Column(db.String(50), nullable=False)  # 'mercadolivre' ou 'aliexpress'
    order_id = db.Column(db.String(200))
    product_name = db.Column(db.String(500), nullable=False)
    product_image_url = db.Column(db.String(500))
    quantity = db.Column(db.Integer, default=1)
    price = db.Column(db.Float)
    purchase_date = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='pending')  # 'pending', 'added_to_stock', 'ignored'
    component_id = db.Column(db.Integer, db.ForeignKey('components.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento
    component = db.relationship('Component', backref='purchases')
    
    def to_dict(self):
        return {
            'id': self.id,
            'platform': self.platform,
            'order_id': self.order_id,
            'product_name': self.product_name,
            'product_image_url': self.product_image_url,
            'quantity': self.quantity,
            'price': self.price,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'status': self.status,
            'component_id': self.component_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    component_id = db.Column(db.Integer, db.ForeignKey('components.id'), nullable=False)
    movement_type = db.Column(db.String(50), nullable=False)  # 'in', 'out', 'adjustment'
    quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(500))
    purchase_id = db.Column(db.Integer, db.ForeignKey('purchases.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento
    purchase = db.relationship('Purchase', backref='movements')
    
    def to_dict(self):
        return {
            'id': self.id,
            'component_id': self.component_id,
            'movement_type': self.movement_type,
            'quantity': self.quantity,
            'reason': self.reason,
            'purchase_id': self.purchase_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    icon = db.Column(db.String(50))
    
    # Auto-relacionamento para hierarquia
    children = db.relationship('Category', backref=db.backref('parent', remote_side=[id]))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'icon': self.icon
        }


class Location(db.Model):
    __tablename__ = 'locations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True)
    description = db.Column(db.Text)
    parent_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=True)
    
    # Auto-relacionamento para hierarquia
    children = db.relationship('Location', backref=db.backref('parent', remote_side=[id]))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'parent_id': self.parent_id
        }
