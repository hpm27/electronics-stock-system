#!/usr/bin/env python3
"""
Script para inicializar o banco de dados SQLite
"""
import sqlite3
import os

# Caminho do banco de dados
DB_PATH = os.path.join(os.path.dirname(__file__), 'src', 'inventory.db')

def init_database():
    """Inicializa o banco de dados com todas as tabelas necessárias"""
    
    # Criar diretório se não existir
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Conectar ao banco
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("Criando tabelas...")
    
    # Tabela de categorias
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            icon TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de localizações físicas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            type TEXT DEFAULT 'box',
            parent_id INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES locations(id)
        )
    ''')
    
    # Tabela de componentes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS components (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            category_id INTEGER,
            quantity INTEGER DEFAULT 0,
            min_quantity INTEGER DEFAULT 0,
            location_id INTEGER,
            image_url TEXT,
            datasheet_url TEXT,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (location_id) REFERENCES locations(id)
        )
    ''')
    
    # Tabela de imagens de componentes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS component_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            thumbnail TEXT,
            is_primary INTEGER DEFAULT 0,
            source TEXT DEFAULT 'upload',
            original_url TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (component_id) REFERENCES components(id) ON DELETE CASCADE
        )
    ''')
    
    # Tabela de tokens OAuth
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS oauth_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            user_id TEXT NOT NULL,
            access_token TEXT NOT NULL,
            refresh_token TEXT,
            expires_at DATETIME NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de histórico de sincronização
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sync_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            sync_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            orders_processed INTEGER DEFAULT 0,
            items_added INTEGER DEFAULT 0,
            status TEXT DEFAULT 'success',
            error_message TEXT
        )
    ''')
    
    # Tabela de pedidos importados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS imported_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            order_id TEXT NOT NULL,
            order_date DATETIME,
            total_amount REAL,
            currency TEXT,
            status TEXT,
            imported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(platform, order_id)
        )
    ''')
    
    # Tabela de itens importados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS imported_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            imported_order_id INTEGER,
            component_id INTEGER,
            platform_item_id TEXT,
            product_name TEXT,
            quantity INTEGER,
            unit_price REAL,
            image_url TEXT,
            FOREIGN KEY (imported_order_id) REFERENCES imported_orders(id),
            FOREIGN KEY (component_id) REFERENCES components(id)
        )
    ''')
    
    print("✓ Tabelas criadas com sucesso")
    
    # Inserir categorias padrão
    print("\nInserindo categorias padrão...")
    
    default_categories = [
        ('Resistores', 'Resistores de diversos valores e potências', 'zap'),
        ('Capacitores', 'Capacitores eletrolíticos, cerâmicos, etc', 'battery'),
        ('Indutores', 'Indutores e bobinas', 'coil'),
        ('Diodos', 'Diodos retificadores, zener, schottky', 'arrow-right'),
        ('LEDs', 'LEDs de diversas cores e tamanhos', 'lightbulb'),
        ('Transistores', 'Transistores BJT, MOSFET, etc', 'cpu'),
        ('Circuitos Integrados', 'CIs diversos', 'chip'),
        ('Microcontroladores', 'Arduino, ESP32, STM32, etc', 'microchip'),
        ('Sensores', 'Sensores de temperatura, umidade, distância, etc', 'radio'),
        ('Módulos', 'Módulos diversos', 'box'),
        ('Displays', 'LCDs, OLEDs, displays de 7 segmentos', 'monitor'),
        ('Conectores', 'Conectores, headers, terminais', 'plug'),
        ('Cabos', 'Cabos jumper, USB, etc', 'cable'),
        ('Motores', 'Motores DC, servo, stepper', 'fan'),
        ('Fontes e Reguladores', 'Fontes de alimentação e reguladores de tensão', 'power'),
        ('Ferramentas', 'Ferramentas para eletrônica', 'wrench'),
        ('Placas', 'Placas de desenvolvimento', 'circuit-board'),
        ('Componentes SMD', 'Componentes de montagem superficial', 'grid'),
        ('Protoboards e PCBs', 'Protoboards e placas de circuito impresso', 'layout'),
        ('Outros', 'Outros componentes', 'package')
    ]
    
    for name, description, icon in default_categories:
        cursor.execute('''
            INSERT OR IGNORE INTO categories (name, description, icon)
            VALUES (?, ?, ?)
        ''', (name, description, icon))
    
    print(f"✓ {len(default_categories)} categorias inseridas")
    
    # Inserir localizações de exemplo
    print("\nInserindo localizações de exemplo...")
    
    default_locations = [
        ('Bancada Principal', 'Bancada de trabalho principal', 'room', None),
        ('Estante 1', 'Primeira estante', 'shelf', None),
        ('Gaveta 1', 'Primeira gaveta da bancada', 'drawer', None),
    ]
    
    for name, description, type_, parent_id in default_locations:
        cursor.execute('''
            INSERT OR IGNORE INTO locations (name, description, type, parent_id)
            VALUES (?, ?, ?, ?)
        ''', (name, description, type_, parent_id))
    
    print(f"✓ {len(default_locations)} localizações inseridas")
    
    # Commit e fechar
    conn.commit()
    conn.close()
    
    print(f"\n✅ Banco de dados inicializado com sucesso!")
    print(f"📁 Localização: {DB_PATH}")

if __name__ == '__main__':
    init_database()
