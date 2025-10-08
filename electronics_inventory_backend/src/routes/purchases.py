from flask import Blueprint, request, jsonify
from src.models.component import db, Purchase, Component, StockMovement
from datetime import datetime

purchases_bp = Blueprint('purchases', __name__)


@purchases_bp.route('/purchases', methods=['GET'])
def get_purchases():
    """Listar todas as compras"""
    try:
        platform = request.args.get('platform')
        status = request.args.get('status')
        
        query = Purchase.query
        
        if platform:
            query = query.filter(Purchase.platform == platform)
        
        if status:
            query = query.filter(Purchase.status == status)
        
        purchases = query.order_by(Purchase.purchase_date.desc()).all()
        return jsonify([p.to_dict() for p in purchases]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@purchases_bp.route('/purchases/<int:purchase_id>', methods=['GET'])
def get_purchase(purchase_id):
    """Obter detalhes de uma compra específica"""
    try:
        purchase = Purchase.query.get_or_404(purchase_id)
        return jsonify(purchase.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 404


@purchases_bp.route('/purchases', methods=['POST'])
def create_purchase():
    """Criar nova compra manualmente"""
    try:
        data = request.get_json()
        
        purchase = Purchase(
            platform=data.get('platform'),
            order_id=data.get('order_id'),
            product_name=data.get('product_name'),
            product_image_url=data.get('product_image_url'),
            quantity=data.get('quantity', 1),
            price=data.get('price'),
            purchase_date=datetime.fromisoformat(data.get('purchase_date')) if data.get('purchase_date') else datetime.utcnow(),
            status=data.get('status', 'pending')
        )
        
        db.session.add(purchase)
        db.session.commit()
        
        return jsonify(purchase.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@purchases_bp.route('/purchases/<int:purchase_id>/add-to-stock', methods=['POST'])
def add_purchase_to_stock(purchase_id):
    """Adicionar compra ao estoque (criar ou atualizar componente)"""
    try:
        purchase = Purchase.query.get_or_404(purchase_id)
        data = request.get_json()
        
        component_id = data.get('component_id')
        
        # Se component_id foi fornecido, atualizar componente existente
        if component_id:
            component = Component.query.get_or_404(component_id)
            component.quantity += purchase.quantity
            component.updated_at = datetime.utcnow()
        else:
            # Criar novo componente
            component = Component(
                name=data.get('name', purchase.product_name),
                description=data.get('description', ''),
                category=data.get('category', ''),
                quantity=purchase.quantity,
                min_quantity=data.get('min_quantity', 0),
                location=data.get('location', ''),
                image_url=data.get('image_url', purchase.product_image_url),
                purchase_price=purchase.price / purchase.quantity if purchase.price else None,
                supplier=purchase.platform,
                notes=f'Importado de {purchase.platform} - Pedido: {purchase.order_id}'
            )
            db.session.add(component)
            db.session.flush()  # Para obter o ID do componente
        
        # Atualizar status da compra
        purchase.status = 'added_to_stock'
        purchase.component_id = component.id
        
        # Registrar movimento de entrada
        movement = StockMovement(
            component_id=component.id,
            movement_type='in',
            quantity=purchase.quantity,
            reason=f'Compra importada de {purchase.platform}',
            purchase_id=purchase.id
        )
        db.session.add(movement)
        
        db.session.commit()
        
        return jsonify({
            'component': component.to_dict(),
            'purchase': purchase.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@purchases_bp.route('/purchases/<int:purchase_id>/ignore', methods=['POST'])
def ignore_purchase(purchase_id):
    """Marcar compra como ignorada"""
    try:
        purchase = Purchase.query.get_or_404(purchase_id)
        purchase.status = 'ignored'
        db.session.commit()
        return jsonify(purchase.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@purchases_bp.route('/purchases/sync/<platform>', methods=['POST'])
def sync_purchases(platform):
    """Sincronizar compras de uma plataforma (placeholder para integração futura)"""
    try:
        if platform not in ['mercadolivre', 'aliexpress']:
            return jsonify({'error': 'Plataforma inválida'}), 400
        
        # Este endpoint será implementado com a integração real das APIs
        # Por enquanto, retorna mensagem informativa
        return jsonify({
            'message': f'Sincronização com {platform} será implementada na próxima fase',
            'platform': platform,
            'status': 'not_implemented'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@purchases_bp.route('/purchases/bulk-import', methods=['POST'])
def bulk_import_purchases():
    """Importar múltiplas compras de uma vez"""
    try:
        data = request.get_json()
        purchases_data = data.get('purchases', [])
        
        created_purchases = []
        for purchase_data in purchases_data:
            purchase = Purchase(
                platform=purchase_data.get('platform'),
                order_id=purchase_data.get('order_id'),
                product_name=purchase_data.get('product_name'),
                product_image_url=purchase_data.get('product_image_url'),
                quantity=purchase_data.get('quantity', 1),
                price=purchase_data.get('price'),
                purchase_date=datetime.fromisoformat(purchase_data.get('purchase_date')) if purchase_data.get('purchase_date') else datetime.utcnow(),
                status='pending'
            )
            db.session.add(purchase)
            created_purchases.append(purchase)
        
        db.session.commit()
        
        return jsonify({
            'message': f'{len(created_purchases)} compras importadas com sucesso',
            'purchases': [p.to_dict() for p in created_purchases]
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
