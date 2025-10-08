from flask import Blueprint, request, jsonify, send_from_directory
import os
import uuid
import requests
from werkzeug.utils import secure_filename
from PIL import Image
import io

images_bp = Blueprint('images', __name__)

# Configurações
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
THUMBNAIL_SIZE = (300, 300)

# Criar pasta de uploads se não existir
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_unique_filename(original_filename):
    """Gera nome único para arquivo"""
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'jpg'
    return f"{uuid.uuid4().hex}.{ext}"

def create_thumbnail(image_path, thumbnail_path):
    """Cria miniatura da imagem"""
    try:
        with Image.open(image_path) as img:
            # Converter para RGB se necessário
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            # Criar thumbnail mantendo proporção
            img.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
            img.save(thumbnail_path, 'JPEG', quality=85, optimize=True)
            return True
    except Exception as e:
        print(f"Erro ao criar thumbnail: {e}")
        return False

@images_bp.route('/api/images/upload', methods=['POST'])
def upload_image():
    """Upload de imagem local"""
    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Tipo de arquivo não permitido'}), 400
    
    # Verificar tamanho
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_FILE_SIZE:
        return jsonify({'error': 'Arquivo muito grande (máximo 10MB)'}), 400
    
    # Salvar arquivo
    filename = generate_unique_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    # Criar thumbnail
    thumbnail_filename = f"thumb_{filename}"
    thumbnail_path = os.path.join(UPLOAD_FOLDER, thumbnail_filename)
    create_thumbnail(filepath, thumbnail_path)
    
    return jsonify({
        'success': True,
        'filename': filename,
        'thumbnail': thumbnail_filename,
        'url': f'/api/images/{filename}',
        'thumbnail_url': f'/api/images/{thumbnail_filename}'
    }), 201

@images_bp.route('/api/images/download-from-url', methods=['POST'])
def download_from_url():
    """Baixar imagem de URL externa (ex: Mercado Livre, AliExpress)"""
    data = request.json
    
    if not data or not data.get('url'):
        return jsonify({'error': 'URL é obrigatória'}), 400
    
    url = data['url']
    
    try:
        # Baixar imagem
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10, stream=True)
        response.raise_for_status()
        
        # Verificar tipo de conteúdo
        content_type = response.headers.get('content-type', '')
        if not content_type.startswith('image/'):
            return jsonify({'error': 'URL não aponta para uma imagem'}), 400
        
        # Determinar extensão
        ext = content_type.split('/')[-1]
        if ext not in ALLOWED_EXTENSIONS:
            ext = 'jpg'
        
        # Salvar arquivo
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # Criar thumbnail
        thumbnail_filename = f"thumb_{filename}"
        thumbnail_path = os.path.join(UPLOAD_FOLDER, thumbnail_filename)
        create_thumbnail(filepath, thumbnail_path)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'thumbnail': thumbnail_filename,
            'url': f'/api/images/{filename}',
            'thumbnail_url': f'/api/images/{thumbnail_filename}',
            'original_url': url
        }), 201
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Erro ao baixar imagem: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Erro ao processar imagem: {str(e)}'}), 500

@images_bp.route('/api/images/<filename>', methods=['GET'])
def get_image(filename):
    """Servir imagem"""
    return send_from_directory(UPLOAD_FOLDER, filename)

@images_bp.route('/api/images/<filename>', methods=['DELETE'])
def delete_image(filename):
    """Deletar imagem"""
    try:
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        thumbnail_path = os.path.join(UPLOAD_FOLDER, f"thumb_{filename}")
        
        if os.path.exists(filepath):
            os.remove(filepath)
        
        if os.path.exists(thumbnail_path):
            os.remove(thumbnail_path)
        
        return jsonify({'success': True, 'message': 'Imagem deletada'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@images_bp.route('/api/images/component/<int:component_id>', methods=['GET'])
def get_component_images(component_id):
    """Obter todas as imagens de um componente"""
    import sqlite3
    
    db_path = os.path.join(os.path.dirname(__file__), '..', 'inventory.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM component_images 
        WHERE component_id = ?
        ORDER BY is_primary DESC, created_at DESC
    ''', (component_id,))
    
    images = []
    for row in cursor.fetchall():
        images.append({
            'id': row['id'],
            'filename': row['filename'],
            'thumbnail': row['thumbnail'],
            'url': f"/api/images/{row['filename']}",
            'thumbnail_url': f"/api/images/{row['thumbnail']}",
            'is_primary': bool(row['is_primary']),
            'source': row['source'],
            'original_url': row['original_url']
        })
    
    conn.close()
    return jsonify(images)

@images_bp.route('/api/images/component/<int:component_id>', methods=['POST'])
def add_component_image(component_id):
    """Adicionar imagem a um componente"""
    import sqlite3
    data = request.json
    
    if not data or not data.get('filename'):
        return jsonify({'error': 'Filename é obrigatório'}), 400
    
    db_path = os.path.join(os.path.dirname(__file__), '..', 'inventory.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Se for imagem primária, desmarcar outras
    if data.get('is_primary'):
        cursor.execute('''
            UPDATE component_images 
            SET is_primary = 0 
            WHERE component_id = ?
        ''', (component_id,))
    
    cursor.execute('''
        INSERT INTO component_images 
        (component_id, filename, thumbnail, is_primary, source, original_url)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        component_id,
        data['filename'],
        data.get('thumbnail', f"thumb_{data['filename']}"),
        1 if data.get('is_primary') else 0,
        data.get('source', 'upload'),
        data.get('original_url')
    ))
    
    image_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'id': image_id,
        'component_id': component_id,
        'filename': data['filename'],
        'url': f"/api/images/{data['filename']}"
    }), 201

@images_bp.route('/api/images/component/<int:component_id>/<int:image_id>/primary', methods=['PUT'])
def set_primary_image(component_id, image_id):
    """Definir imagem como primária"""
    import sqlite3
    
    db_path = os.path.join(os.path.dirname(__file__), '..', 'inventory.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Desmarcar todas como primárias
    cursor.execute('''
        UPDATE component_images 
        SET is_primary = 0 
        WHERE component_id = ?
    ''', (component_id,))
    
    # Marcar a selecionada como primária
    cursor.execute('''
        UPDATE component_images 
        SET is_primary = 1 
        WHERE id = ? AND component_id = ?
    ''', (image_id, component_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@images_bp.route('/api/images/component/<int:component_id>/<int:image_id>', methods=['DELETE'])
def delete_component_image(component_id, image_id):
    """Remover imagem de um componente"""
    import sqlite3
    
    db_path = os.path.join(os.path.dirname(__file__), '..', 'inventory.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Obter informações da imagem
    cursor.execute('SELECT * FROM component_images WHERE id = ? AND component_id = ?', 
                   (image_id, component_id))
    image = cursor.fetchone()
    
    if not image:
        conn.close()
        return jsonify({'error': 'Imagem não encontrada'}), 404
    
    # Deletar arquivos físicos
    try:
        filepath = os.path.join(UPLOAD_FOLDER, image['filename'])
        thumbnail_path = os.path.join(UPLOAD_FOLDER, image['thumbnail'])
        
        if os.path.exists(filepath):
            os.remove(filepath)
        if os.path.exists(thumbnail_path):
            os.remove(thumbnail_path)
    except Exception as e:
        print(f"Erro ao deletar arquivos: {e}")
    
    # Deletar do banco
    cursor.execute('DELETE FROM component_images WHERE id = ?', (image_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})
