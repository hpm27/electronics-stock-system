import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.component import db
from src.routes.components import components_bp
from src.routes.purchases import purchases_bp
from src.routes.categories import categories_bp
from src.routes.uploads import uploads_bp
from src.routes.locations import locations_bp
from src.routes.images import images_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'electronics_inventory_secret_key_2024'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size

# Enable CORS for development
CORS(app)

# Register blueprints
app.register_blueprint(components_bp, url_prefix='/api')
app.register_blueprint(purchases_bp, url_prefix='/api')
app.register_blueprint(categories_bp, url_prefix='/api')
app.register_blueprint(uploads_bp, url_prefix='/api')
app.register_blueprint(locations_bp)
app.register_blueprint(images_bp)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()
    
    # Seed default categories if empty
    from src.models.component import Category
    if Category.query.count() == 0:
        default_categories = [
            {'name': 'Resistores', 'icon': 'zap'},
            {'name': 'Capacitores', 'icon': 'battery'},
            {'name': 'Indutores', 'icon': 'coil'},
            {'name': 'Diodos', 'icon': 'arrow-right'},
            {'name': 'LEDs', 'icon': 'lightbulb'},
            {'name': 'Transistores', 'icon': 'cpu'},
            {'name': 'Circuitos Integrados', 'icon': 'chip'},
            {'name': 'Microcontroladores', 'icon': 'microchip'},
            {'name': 'Sensores', 'icon': 'radio'},
            {'name': 'Módulos', 'icon': 'box'},
            {'name': 'Displays', 'icon': 'monitor'},
            {'name': 'Conectores', 'icon': 'plug'},
            {'name': 'Cabos', 'icon': 'cable'},
            {'name': 'Motores', 'icon': 'fan'},
            {'name': 'Fontes e Reguladores', 'icon': 'power'},
            {'name': 'Ferramentas', 'icon': 'wrench'},
            {'name': 'Placas', 'icon': 'circuit-board'},
            {'name': 'Componentes SMD', 'icon': 'grid'},
            {'name': 'Protoboards e PCBs', 'icon': 'layout'},
            {'name': 'Outros', 'icon': 'package'}
        ]
        
        for cat_data in default_categories:
            category = Category(**cat_data)
            db.session.add(category)
        
        db.session.commit()
        print("✓ Categorias padrão criadas")

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
