from flask import Blueprint, request, jsonify
from src.models.component import db, Category, Location

categories_bp = Blueprint('categories', __name__)


# ===== CATEGORIAS =====

@categories_bp.route('/categories', methods=['GET'])
def get_categories():
    """Listar todas as categorias"""
    try:
        categories = Category.query.all()
        return jsonify([c.to_dict() for c in categories]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@categories_bp.route('/categories', methods=['POST'])
def create_category():
    """Criar nova categoria"""
    try:
        data = request.get_json()
        
        category = Category(
            name=data.get('name'),
            parent_id=data.get('parent_id'),
            icon=data.get('icon')
        )
        
        db.session.add(category)
        db.session.commit()
        
        return jsonify(category.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@categories_bp.route('/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    """Atualizar categoria"""
    try:
        category = Category.query.get_or_404(category_id)
        data = request.get_json()
        
        if 'name' in data:
            category.name = data['name']
        if 'parent_id' in data:
            category.parent_id = data['parent_id']
        if 'icon' in data:
            category.icon = data['icon']
        
        db.session.commit()
        return jsonify(category.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@categories_bp.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    """Deletar categoria"""
    try:
        category = Category.query.get_or_404(category_id)
        db.session.delete(category)
        db.session.commit()
        return jsonify({'message': 'Categoria deletada com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ===== LOCALIZAÇÕES =====

@categories_bp.route('/locations', methods=['GET'])
def get_locations():
    """Listar todas as localizações"""
    try:
        locations = Location.query.all()
        return jsonify([l.to_dict() for l in locations]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@categories_bp.route('/locations', methods=['POST'])
def create_location():
    """Criar nova localização"""
    try:
        data = request.get_json()
        
        location = Location(
            name=data.get('name'),
            description=data.get('description'),
            parent_id=data.get('parent_id')
        )
        
        db.session.add(location)
        db.session.commit()
        
        return jsonify(location.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@categories_bp.route('/locations/<int:location_id>', methods=['PUT'])
def update_location(location_id):
    """Atualizar localização"""
    try:
        location = Location.query.get_or_404(location_id)
        data = request.get_json()
        
        if 'name' in data:
            location.name = data['name']
        if 'description' in data:
            location.description = data['description']
        if 'parent_id' in data:
            location.parent_id = data['parent_id']
        
        db.session.commit()
        return jsonify(location.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@categories_bp.route('/locations/<int:location_id>', methods=['DELETE'])
def delete_location(location_id):
    """Deletar localização"""
    try:
        location = Location.query.get_or_404(location_id)
        db.session.delete(location)
        db.session.commit()
        return jsonify({'message': 'Localização deletada com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
