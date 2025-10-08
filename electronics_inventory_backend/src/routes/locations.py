from flask import Blueprint, request, jsonify
import sqlite3
import os

locations_bp = Blueprint('locations', __name__)

def get_db():
    db_path = os.path.join(os.path.dirname(__file__), '..', 'inventory.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@locations_bp.route('/api/locations', methods=['GET'])
def get_locations():
    """Obter todas as localizações físicas"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            l.*,
            COUNT(DISTINCT c.id) as component_count,
            SUM(c.quantity) as total_items
        FROM locations l
        LEFT JOIN components c ON c.location_id = l.id
        GROUP BY l.id
        ORDER BY l.name
    ''')
    
    locations = []
    for row in cursor.fetchall():
        locations.append({
            'id': row['id'],
            'name': row['name'],
            'description': row['description'],
            'type': row['type'],
            'parent_id': row['parent_id'],
            'component_count': row['component_count'],
            'total_items': row['total_items'] or 0
        })
    
    conn.close()
    return jsonify(locations)

@locations_bp.route('/api/locations', methods=['POST'])
def create_location():
    """Criar nova localização física"""
    data = request.json
    
    if not data.get('name'):
        return jsonify({'error': 'Nome é obrigatório'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO locations (name, description, type, parent_id)
        VALUES (?, ?, ?, ?)
    ''', (
        data['name'],
        data.get('description', ''),
        data.get('type', 'box'),
        data.get('parent_id')
    ))
    
    location_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'id': location_id,
        'name': data['name'],
        'description': data.get('description', ''),
        'type': data.get('type', 'box'),
        'parent_id': data.get('parent_id')
    }), 201

@locations_bp.route('/api/locations/<int:location_id>', methods=['PUT'])
def update_location(location_id):
    """Atualizar localização física"""
    data = request.json
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE locations
        SET name = ?, description = ?, type = ?, parent_id = ?
        WHERE id = ?
    ''', (
        data.get('name'),
        data.get('description'),
        data.get('type'),
        data.get('parent_id'),
        location_id
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Localização atualizada com sucesso'})

@locations_bp.route('/api/locations/<int:location_id>', methods=['DELETE'])
def delete_location(location_id):
    """Deletar localização física"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Verificar se há componentes nesta localização
    cursor.execute('SELECT COUNT(*) as count FROM components WHERE location_id = ?', (location_id,))
    result = cursor.fetchone()
    
    if result['count'] > 0:
        conn.close()
        return jsonify({'error': 'Não é possível deletar localização com componentes'}), 400
    
    cursor.execute('DELETE FROM locations WHERE id = ?', (location_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Localização deletada com sucesso'})

@locations_bp.route('/api/locations/hierarchy', methods=['GET'])
def get_locations_hierarchy():
    """Obter hierarquia de localizações"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM locations ORDER BY name')
    all_locations = cursor.fetchall()
    conn.close()
    
    # Construir árvore hierárquica
    locations_dict = {}
    root_locations = []
    
    for row in all_locations:
        location = {
            'id': row['id'],
            'name': row['name'],
            'description': row['description'],
            'type': row['type'],
            'parent_id': row['parent_id'],
            'children': []
        }
        locations_dict[row['id']] = location
        
        if row['parent_id'] is None:
            root_locations.append(location)
    
    # Conectar pais e filhos
    for location in locations_dict.values():
        if location['parent_id'] is not None:
            parent = locations_dict.get(location['parent_id'])
            if parent:
                parent['children'].append(location)
    
    return jsonify(root_locations)

@locations_bp.route('/api/locations/<int:location_id>/components', methods=['GET'])
def get_location_components(location_id):
    """Obter componentes de uma localização específica"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            c.*,
            cat.name as category_name,
            l.name as location_name
        FROM components c
        LEFT JOIN categories cat ON c.category_id = cat.id
        LEFT JOIN locations l ON c.location_id = l.id
        WHERE c.location_id = ?
        ORDER BY c.name
    ''', (location_id,))
    
    components = []
    for row in cursor.fetchall():
        components.append({
            'id': row['id'],
            'name': row['name'],
            'description': row['description'],
            'category': row['category_name'],
            'quantity': row['quantity'],
            'min_quantity': row['min_quantity'],
            'location': row['location_name'],
            'image_url': row['image_url'],
            'datasheet_url': row['datasheet_url'],
            'notes': row['notes']
        })
    
    conn.close()
    return jsonify(components)
