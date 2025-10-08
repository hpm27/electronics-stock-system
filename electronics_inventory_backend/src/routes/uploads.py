from flask import Blueprint, request, jsonify, send_from_directory
import os
from werkzeug.utils import secure_filename
from PIL import Image
import uuid

uploads_bp = Blueprint('uploads', __name__)

# Configurações
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Criar pasta de uploads se não existir
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Verificar se o arquivo tem extensão permitida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def create_thumbnail(image_path, thumbnail_path, size=(300, 300)):
    """Criar thumbnail da imagem"""
    try:
        with Image.open(image_path) as img:
            img.thumbnail(size, Image.Resampling.LANCZOS)
            img.save(thumbnail_path, optimize=True, quality=85)
        return True
    except Exception as e:
        print(f"Erro ao criar thumbnail: {e}")
        return False


@uploads_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload de arquivo de imagem"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Nenhum arquivo enviado'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'Nome de arquivo vazio'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Tipo de arquivo não permitido'}), 400
        
        # Gerar nome único para o arquivo
        file_ext = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # Salvar arquivo
        file.save(file_path)
        
        # Criar thumbnail
        thumbnail_filename = f"thumb_{unique_filename}"
        thumbnail_path = os.path.join(UPLOAD_FOLDER, thumbnail_filename)
        create_thumbnail(file_path, thumbnail_path)
        
        return jsonify({
            'message': 'Arquivo enviado com sucesso',
            'filename': unique_filename,
            'url': f'/api/uploads/{unique_filename}',
            'thumbnail_url': f'/api/uploads/{thumbnail_filename}'
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@uploads_bp.route('/uploads/<filename>', methods=['GET'])
def get_uploaded_file(filename):
    """Servir arquivo de upload"""
    try:
        return send_from_directory(UPLOAD_FOLDER, filename)
    except Exception as e:
        return jsonify({'error': 'Arquivo não encontrado'}), 404


@uploads_bp.route('/upload-from-url', methods=['POST'])
def upload_from_url():
    """Baixar imagem de URL e salvar localmente"""
    try:
        import requests
        from io import BytesIO
        
        data = request.get_json()
        image_url = data.get('url')
        
        if not image_url:
            return jsonify({'error': 'URL não fornecida'}), 400
        
        # Baixar imagem
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        # Detectar extensão
        content_type = response.headers.get('content-type', '')
        if 'image/jpeg' in content_type or 'image/jpg' in content_type:
            file_ext = 'jpg'
        elif 'image/png' in content_type:
            file_ext = 'png'
        elif 'image/gif' in content_type:
            file_ext = 'gif'
        elif 'image/webp' in content_type:
            file_ext = 'webp'
        else:
            file_ext = 'jpg'  # padrão
        
        # Gerar nome único
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # Salvar imagem
        with open(file_path, 'wb') as f:
            f.write(response.content)
        
        # Criar thumbnail
        thumbnail_filename = f"thumb_{unique_filename}"
        thumbnail_path = os.path.join(UPLOAD_FOLDER, thumbnail_filename)
        create_thumbnail(file_path, thumbnail_path)
        
        return jsonify({
            'message': 'Imagem baixada com sucesso',
            'filename': unique_filename,
            'url': f'/api/uploads/{unique_filename}',
            'thumbnail_url': f'/api/uploads/{thumbnail_filename}'
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
