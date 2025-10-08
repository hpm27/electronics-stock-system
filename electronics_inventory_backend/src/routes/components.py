from flask import Blueprint, request, jsonify
from src.models.component import db, Component, StockMovement
from datetime import datetime

components_bp = Blueprint('components', __name__)


@components_bp.route('/components', methods=['GET'])
def get_components():
    """Listar todos os componentes com filtros opcionais"""
    try:
        # Parâmetros de filtro
        category = request.args.get('category')
        location = request.args.get('location')
        search = request.args.get('search')
        low_stock = request.args.get('low_stock')
        
        query = Component.query
        
        if category:
            query = query.filter(Component.category == category)
        
        if location:
            query = query.filter(Component.location.like(f'%{location}%'))
        
        if search:
            query = query.filter(
                db.or_(
                    Component.name.like(f'%{search}%'),
                    Component.description.like(f'%{search}%')
                )
            )
        
        if low_stock == 'true':
            query = query.filter(Component.quantity <= Component.min_quantity)
        
        components = query.order_by(Component.name).all()
        return jsonify([c.to_dict() for c in components]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@components_bp.route('/components/<int:component_id>', methods=['GET'])
def get_component(component_id):
    """Obter detalhes de um componente específico"""
    try:
        component = Component.query.get_or_404(component_id)
        return jsonify(component.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 404


@components_bp.route('/components', methods=['POST'])
def create_component():
    """Criar novo componente"""
    try:
        data = request.get_json()
        
        component = Component(
            name=data.get('name'),
            description=data.get('description'),
            category=data.get('category'),
            quantity=data.get('quantity', 0),
            min_quantity=data.get('min_quantity', 0),
            location=data.get('location'),
            image_url=data.get('image_url'),
            datasheet_url=data.get('datasheet_url'),
            purchase_price=data.get('purchase_price'),
            supplier=data.get('supplier'),
            notes=data.get('notes')
        )
        
        db.session.add(component)
        db.session.commit()
        
        # Criar movimento de entrada se quantidade > 0
        if component.quantity > 0:
            movement = StockMovement(
                component_id=component.id,
                movement_type='in',
                quantity=component.quantity,
                reason='Estoque inicial'
            )
            db.session.add(movement)
            db.session.commit()
        
        return jsonify(component.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@components_bp.route('/components/<int:component_id>', methods=['PUT'])
def update_component(component_id):
    """Atualizar componente existente"""
    try:
        component = Component.query.get_or_404(component_id)
        data = request.get_json()
        
        old_quantity = component.quantity
        
        # Atualizar campos
        if 'name' in data:
            component.name = data['name']
        if 'description' in data:
            component.description = data['description']
        if 'category' in data:
            component.category = data['category']
        if 'quantity' in data:
            component.quantity = data['quantity']
        if 'min_quantity' in data:
            component.min_quantity = data['min_quantity']
        if 'location' in data:
            component.location = data['location']
        if 'image_url' in data:
            component.image_url = data['image_url']
        if 'datasheet_url' in data:
            component.datasheet_url = data['datasheet_url']
        if 'purchase_price' in data:
            component.purchase_price = data['purchase_price']
        if 'supplier' in data:
            component.supplier = data['supplier']
        if 'notes' in data:
            component.notes = data['notes']
        
        component.updated_at = datetime.utcnow()
        
        # Registrar movimento se quantidade mudou
        if 'quantity' in data and old_quantity != component.quantity:
            diff = component.quantity - old_quantity
            movement = StockMovement(
                component_id=component.id,
                movement_type='adjustment',
                quantity=abs(diff),
                reason=f'Ajuste manual: {old_quantity} → {component.quantity}'
            )
            db.session.add(movement)
        
        db.session.commit()
        return jsonify(component.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@components_bp.route('/components/<int:component_id>', methods=['DELETE'])
def delete_component(component_id):
    """Deletar componente"""
    try:
        component = Component.query.get_or_404(component_id)
        db.session.delete(component)
        db.session.commit()
        return jsonify({'message': 'Componente deletado com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@components_bp.route('/components/<int:component_id>/movements', methods=['GET'])
def get_component_movements(component_id):
    """Obter histórico de movimentações de um componente"""
    try:
        component = Component.query.get_or_404(component_id)
        movements = StockMovement.query.filter_by(component_id=component_id).order_by(StockMovement.created_at.desc()).all()
        return jsonify([m.to_dict() for m in movements]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@components_bp.route('/components/<int:component_id>/adjust', methods=['POST'])
def adjust_stock(component_id):
    """Ajustar estoque (entrada ou saída)"""
    try:
        component = Component.query.get_or_404(component_id)
        data = request.get_json()
        
        movement_type = data.get('movement_type')  # 'in' ou 'out'
        quantity = data.get('quantity', 0)
        reason = data.get('reason', '')
        
        if movement_type not in ['in', 'out']:
            return jsonify({'error': 'Tipo de movimento inválido'}), 400
        
        if quantity <= 0:
            return jsonify({'error': 'Quantidade deve ser maior que zero'}), 400
        
        # Ajustar quantidade
        if movement_type == 'in':
            component.quantity += quantity
        else:
            if component.quantity < quantity:
                return jsonify({'error': 'Quantidade insuficiente em estoque'}), 400
            component.quantity -= quantity
        
        # Registrar movimento
        movement = StockMovement(
            component_id=component.id,
            movement_type=movement_type,
            quantity=quantity,
            reason=reason
        )
        
        db.session.add(movement)
        component.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(component.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@components_bp.route('/stats', methods=['GET'])
def get_stats():
    """Obter estatísticas do estoque"""
    try:
        total_components = Component.query.count()
        total_items = db.session.query(db.func.sum(Component.quantity)).scalar() or 0
        low_stock_count = Component.query.filter(Component.quantity <= Component.min_quantity).filter(Component.min_quantity > 0).count()
        
        # Valor total do estoque
        total_value = db.session.query(
            db.func.sum(Component.quantity * Component.purchase_price)
        ).filter(Component.purchase_price.isnot(None)).scalar() or 0
        
        # Componentes por categoria
        categories = db.session.query(
            Component.category,
            db.func.count(Component.id).label('count')
        ).group_by(Component.category).all()
        
        category_stats = [{'category': cat or 'Sem categoria', 'count': count} for cat, count in categories]
        
        return jsonify({
            'total_components': total_components,
            'total_items': int(total_items),
            'low_stock_count': low_stock_count,
            'total_value': float(total_value),
            'categories': category_stats
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
