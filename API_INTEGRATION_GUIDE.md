# Guia de Integração com APIs - Mercado Livre e AliExpress

## Visão Geral

Este documento contém todas as informações necessárias para integrar o sistema de estoque de componentes eletrônicos com as APIs do Mercado Livre e AliExpress.

---

## 1. Mercado Livre API

### 1.1 Autenticação OAuth 2.0

O Mercado Livre utiliza o protocolo OAuth 2.0 para autenticação e autorização.

#### Passo 1: Criar Aplicação no Mercado Livre

1. Acesse: https://developers.mercadolivre.com.br
2. Faça login com sua conta do Mercado Livre
3. Vá em "Criar uma aplicação"
4. Preencha os dados da aplicação:
   - **Nome**: Sistema de Estoque de Componentes Eletrônicos
   - **Descrição**: Aplicação para gerenciar estoque pessoal
   - **Redirect URI**: `http://localhost:5000/callback/mercadolivre` (para desenvolvimento local)
   - **Scopes**: `read`, `write`, `offline_access`

5. Após criar, você receberá:
   - **APP_ID** (Client ID)
   - **SECRET_KEY** (Client Secret)

#### Passo 2: Fluxo de Autorização

**URL de Autorização:**
```
https://auth.mercadolibre.com.br/authorization?response_type=code&client_id={APP_ID}&redirect_uri={REDIRECT_URI}&state={RANDOM_STATE}
```

**Parâmetros:**
- `response_type`: `code`
- `client_id`: Seu APP_ID
- `redirect_uri`: URL configurada na aplicação (deve ser exata)
- `state`: Identificador único para segurança (opcional mas recomendado)

**Exemplo de implementação em Python:**

```python
import secrets
import requests
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = 'sua-secret-key-aqui'

MERCADOLIVRE_APP_ID = 'seu-app-id'
MERCADOLIVRE_SECRET = 'seu-secret-key'
REDIRECT_URI = 'http://localhost:5000/callback/mercadolivre'

@app.route('/auth/mercadolivre')
def auth_mercadolivre():
    state = secrets.token_urlsafe(16)
    session['oauth_state'] = state
    
    auth_url = (
        f"https://auth.mercadolibre.com.br/authorization"
        f"?response_type=code"
        f"&client_id={MERCADOLIVRE_APP_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&state={state}"
    )
    return redirect(auth_url)

@app.route('/callback/mercadolivre')
def callback_mercadolivre():
    code = request.args.get('code')
    state = request.args.get('state')
    
    # Verificar state
    if state != session.get('oauth_state'):
        return "Erro de segurança", 400
    
    # Trocar code por access_token
    token_url = 'https://api.mercadolibre.com/oauth/token'
    data = {
        'grant_type': 'authorization_code',
        'client_id': MERCADOLIVRE_APP_ID,
        'client_secret': MERCADOLIVRE_SECRET,
        'code': code,
        'redirect_uri': REDIRECT_URI
    }
    
    response = requests.post(token_url, data=data)
    token_data = response.json()
    
    # Salvar tokens no banco de dados
    access_token = token_data['access_token']
    refresh_token = token_data['refresh_token']
    expires_in = token_data['expires_in']  # 21600 segundos (6 horas)
    user_id = token_data['user_id']
    
    # Armazenar no banco de dados
    save_tokens('mercadolivre', user_id, access_token, refresh_token, expires_in)
    
    return "Autorização concluída com sucesso!"
```

#### Passo 3: Refresh Token

O `access_token` expira em 6 horas. Use o `refresh_token` para obter um novo token:

```python
def refresh_mercadolivre_token(refresh_token):
    token_url = 'https://api.mercadolibre.com/oauth/token'
    data = {
        'grant_type': 'refresh_token',
        'client_id': MERCADOLIVRE_APP_ID,
        'client_secret': MERCADOLIVRE_SECRET,
        'refresh_token': refresh_token
    }
    
    response = requests.post(token_url, data=data)
    token_data = response.json()
    
    return token_data
```

### 1.2 API de Pedidos/Compras

#### Endpoint: Buscar Pedidos do Usuário

**Nota Importante:** A API do Mercado Livre é focada em **vendedores**. Para acessar suas **compras como comprador**, você precisa usar o endpoint de pedidos com filtros específicos.

**URL:** `GET https://api.mercadolibre.com/orders/search`

**Parâmetros:**
- `buyer`: ID do usuário comprador (seu user_id)
- `sort`: `date_desc` (mais recentes primeiro)
- `offset`: Para paginação (padrão: 0)
- `limit`: Quantidade de resultados (máximo: 50)

**Headers:**
```
Authorization: Bearer {ACCESS_TOKEN}
```

**Exemplo de requisição:**

```python
def get_mercadolivre_purchases(access_token, user_id, offset=0, limit=50):
    url = 'https://api.mercadolibre.com/orders/search'
    headers = {
        'Authorization': f'Bearer {access_token}'
    }
    params = {
        'buyer': user_id,
        'sort': 'date_desc',
        'offset': offset,
        'limit': limit
    }
    
    response = requests.get(url, headers=headers, params=params)
    return response.json()
```

#### Estrutura da Resposta:

```json
{
  "paging": {
    "total": 150,
    "offset": 0,
    "limit": 50
  },
  "results": [
    {
      "id": 2000003456789,
      "date_created": "2025-10-01T10:30:00.000-03:00",
      "date_closed": "2025-10-01T10:35:00.000-03:00",
      "last_updated": "2025-10-02T14:20:00.000-03:00",
      "total_amount": 125.50,
      "currency_id": "BRL",
      "status": "paid",
      "order_items": [
        {
          "item": {
            "id": "MLB123456789",
            "title": "Arduino Uno R3 + Cabo USB",
            "category_id": "MLB1234",
            "variation_id": null,
            "seller_custom_field": null,
            "variation_attributes": [],
            "warranty": "Garantia do vendedor: 90 dias"
          },
          "quantity": 2,
          "unit_price": 45.00,
          "full_unit_price": 45.00,
          "currency_id": "BRL",
          "manufacturing_days": null,
          "sale_fee": 0
        },
        {
          "item": {
            "id": "MLB987654321",
            "title": "Kit 100 Resistores Sortidos 1/4W",
            "category_id": "MLB1234"
          },
          "quantity": 1,
          "unit_price": 35.50,
          "full_unit_price": 35.50,
          "currency_id": "BRL"
        }
      ],
      "buyer": {
        "id": 123456789,
        "nickname": "USUARIO123",
        "email": "usuario@email.com",
        "first_name": "João",
        "last_name": "Silva"
      },
      "seller": {
        "id": 987654321,
        "nickname": "LOJA_ELETRONICA"
      },
      "payments": [
        {
          "id": 12345678901,
          "transaction_amount": 125.50,
          "currency_id": "BRL",
          "status": "approved",
          "date_approved": "2025-10-01T10:35:00.000-03:00",
          "payment_method_id": "pix",
          "payment_type": "credit_card"
        }
      ],
      "shipping": {
        "id": 40123456789,
        "shipment_type": "shipping",
        "status": "delivered",
        "date_created": "2025-10-01T10:35:00.000-03:00",
        "receiver_address": {
          "address_line": "Rua Exemplo 123",
          "zip_code": "12345-678",
          "city": {
            "name": "São Paulo"
          },
          "state": {
            "name": "São Paulo"
          },
          "country": {
            "name": "Brasil"
          }
        }
      },
      "tags": [
        "paid",
        "delivered"
      ]
    }
  ]
}
```

#### Detalhes de um Pedido Específico

**URL:** `GET https://api.mercadolibre.com/orders/{ORDER_ID}`

```python
def get_order_details(access_token, order_id):
    url = f'https://api.mercadolibre.com/orders/{order_id}'
    headers = {
        'Authorization': f'Bearer {access_token}',
        'x-format-new': 'true'
    }
    
    response = requests.get(url, headers=headers)
    return response.json()
```

#### Obter Detalhes do Item (Produto)

Para obter mais informações sobre o produto, incluindo imagens:

**URL:** `GET https://api.mercadolibre.com/items/{ITEM_ID}`

```python
def get_item_details(item_id):
    url = f'https://api.mercadolibre.com/items/{item_id}'
    response = requests.get(url)
    return response.json()
```

**Resposta inclui:**
```json
{
  "id": "MLB123456789",
  "title": "Arduino Uno R3 + Cabo USB",
  "category_id": "MLB1234",
  "price": 45.00,
  "currency_id": "BRL",
  "pictures": [
    {
      "id": "123456-MLA",
      "url": "http://http2.mlstatic.com/D_123456-MLA.jpg",
      "secure_url": "https://http2.mlstatic.com/D_123456-MLA.jpg",
      "size": "500x500",
      "max_size": "1200x1200"
    }
  ],
  "attributes": [
    {
      "id": "BRAND",
      "name": "Marca",
      "value_name": "Arduino"
    }
  ],
  "description": "Arduino Uno R3 original com cabo USB..."
}
```

---

## 2. AliExpress API

### 2.1 Autenticação

O AliExpress utiliza um sistema de autenticação baseado em OAuth 2.0 através do AliExpress Open Platform.

#### Passo 1: Registrar como Desenvolvedor

1. Acesse: https://openservice.aliexpress.com/
2. Clique em "Sign in" e faça login com sua conta AliExpress
3. Vá para "App Console" → "Create Application"
4. Preencha os dados:
   - **Application Name**: Electronics Stock System
   - **Application Type**: Web Application
   - **Redirect URI**: `http://localhost:5000/callback/aliexpress`
   - **Description**: Personal electronics inventory management

5. Após aprovação, você receberá:
   - **App Key**
   - **App Secret**

#### Passo 2: Solicitar Permissões de API

No console da aplicação, você precisa solicitar permissão para usar as seguintes APIs:
- **Order APIs**: Para acessar pedidos
- **Product APIs**: Para detalhes de produtos

#### Passo 3: Fluxo de Autorização

**URL de Autorização:**
```
https://oauth.aliexpress.com/authorize?response_type=code&client_id={APP_KEY}&redirect_uri={REDIRECT_URI}&state={STATE}&sp=ae
```

**Implementação em Python:**

```python
import hashlib
import hmac
import time
import requests

ALIEXPRESS_APP_KEY = 'seu-app-key'
ALIEXPRESS_APP_SECRET = 'seu-app-secret'
ALIEXPRESS_REDIRECT_URI = 'http://localhost:5000/callback/aliexpress'

@app.route('/auth/aliexpress')
def auth_aliexpress():
    state = secrets.token_urlsafe(16)
    session['oauth_state_ae'] = state
    
    auth_url = (
        f"https://oauth.aliexpress.com/authorize"
        f"?response_type=code"
        f"&client_id={ALIEXPRESS_APP_KEY}"
        f"&redirect_uri={ALIEXPRESS_REDIRECT_URI}"
        f"&state={state}"
        f"&sp=ae"
    )
    return redirect(auth_url)

@app.route('/callback/aliexpress')
def callback_aliexpress():
    code = request.args.get('code')
    state = request.args.get('state')
    
    if state != session.get('oauth_state_ae'):
        return "Erro de segurança", 400
    
    # Gerar access_token
    token_data = generate_aliexpress_token(code)
    
    # Salvar tokens
    access_token = token_data['access_token']
    refresh_token = token_data['refresh_token']
    expires_in = token_data['expires_in']
    user_id = token_data['user_id']
    
    save_tokens('aliexpress', user_id, access_token, refresh_token, expires_in)
    
    return "Autorização AliExpress concluída!"

def generate_aliexpress_token(code):
    """Gera access token usando o código de autorização"""
    url = 'https://api-sg.aliexpress.com/rest'
    
    timestamp = str(int(time.time() * 1000))
    
    params = {
        'method': 'aliexpress.system.oauth.token.generate',
        'app_key': ALIEXPRESS_APP_KEY,
        'timestamp': timestamp,
        'sign_method': 'sha256',
        'format': 'json',
        'v': '2.0',
        'code': code
    }
    
    # Gerar assinatura
    sign = generate_sign(params, ALIEXPRESS_APP_SECRET)
    params['sign'] = sign
    
    response = requests.post(url, data=params)
    return response.json()

def generate_sign(params, secret):
    """Gera assinatura para requisições AliExpress"""
    # Ordenar parâmetros
    sorted_params = sorted(params.items())
    
    # Concatenar
    sign_string = secret
    for key, value in sorted_params:
        sign_string += f"{key}{value}"
    sign_string += secret
    
    # Hash SHA-256
    return hmac.new(
        secret.encode('utf-8'),
        sign_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest().upper()
```

### 2.2 API de Pedidos

#### Endpoint: Buscar Lista de Pedidos

**Método:** `aliexpress.solution.order.get`

**URL Base:** `https://api-sg.aliexpress.com/rest`

**Parâmetros:**
- `method`: `aliexpress.solution.order.get`
- `app_key`: Seu App Key
- `session`: Access Token
- `timestamp`: Timestamp em milissegundos
- `sign_method`: `sha256`
- `format`: `json`
- `v`: `2.0`
- `create_date_start`: Data inicial (formato: yyyy-MM-dd HH:mm:ss)
- `create_date_end`: Data final
- `order_status`: Status do pedido (opcional)
- `page`: Número da página (padrão: 1)
- `page_size`: Itens por página (máximo: 50)

**Implementação:**

```python
def get_aliexpress_orders(access_token, start_date, end_date, page=1, page_size=50):
    """
    Busca pedidos do AliExpress
    
    Args:
        access_token: Token de acesso
        start_date: Data inicial (formato: 'YYYY-MM-DD HH:MM:SS')
        end_date: Data final
        page: Número da página
        page_size: Itens por página
    """
    url = 'https://api-sg.aliexpress.com/rest'
    
    timestamp = str(int(time.time() * 1000))
    
    params = {
        'method': 'aliexpress.solution.order.get',
        'app_key': ALIEXPRESS_APP_KEY,
        'session': access_token,
        'timestamp': timestamp,
        'sign_method': 'sha256',
        'format': 'json',
        'v': '2.0',
        'create_date_start': start_date,
        'create_date_end': end_date,
        'page': str(page),
        'page_size': str(page_size)
    }
    
    # Gerar assinatura
    sign = generate_sign(params, ALIEXPRESS_APP_SECRET)
    params['sign'] = sign
    
    response = requests.post(url, data=params)
    return response.json()
```

#### Estrutura da Resposta:

```json
{
  "aliexpress_solution_order_get_response": {
    "result": {
      "target_list": {
        "order_dto": [
          {
            "order_id": 8123456789012345,
            "order_status": "FINISH",
            "gmt_create": "2025-10-01 10:30:00",
            "gmt_pay_time": "2025-10-01 10:35:00",
            "order_amount": {
              "amount": "125.50",
              "currency_code": "USD"
            },
            "product_list": {
              "order_product_dto": [
                {
                  "product_id": 1234567890,
                  "product_name": "Arduino Uno R3 ATmega328P Development Board",
                  "product_count": 2,
                  "product_price": {
                    "amount": "12.50",
                    "currency_code": "USD"
                  },
                  "sku_code": "SKU123456",
                  "product_img_url": "https://ae01.alicdn.com/kf/H123456.jpg",
                  "show_status": "1"
                },
                {
                  "product_id": 9876543210,
                  "product_name": "100pcs 1/4W Resistor Kit Assorted",
                  "product_count": 1,
                  "product_price": {
                    "amount": "5.50",
                    "currency_code": "USD"
                  },
                  "product_img_url": "https://ae01.alicdn.com/kf/H654321.jpg"
                }
              ]
            },
            "buyer_info": {
              "buyer_id": "ae_buyer_123456"
            },
            "logistics_info_list": {
              "order_logistics_info_dto": [
                {
                  "logistics_no": "YT1234567890BR",
                  "logistics_service": "YANWEN_JYT",
                  "logistics_status": "DELIVERED"
                }
              ]
            }
          }
        ]
      },
      "total_count": 150,
      "current_page": 1,
      "page_size": 50
    },
    "request_id": "abc123def456"
  }
}
```

#### Status de Pedidos AliExpress:

- `PLACE_ORDER_SUCCESS`: Pedido criado
- `IN_CANCEL`: Em cancelamento
- `WAIT_SELLER_SEND_GOODS`: Aguardando envio
- `SELLER_PART_SEND_GOODS`: Envio parcial
- `WAIT_BUYER_ACCEPT_GOODS`: Aguardando recebimento
- `FUND_PROCESSING`: Processando pagamento
- `IN_ISSUE`: Em disputa
- `IN_FROZEN`: Congelado
- `WAIT_SELLER_EXAMINE_MONEY`: Aguardando verificação
- `RISK_CONTROL`: Controle de risco
- `FINISH`: Finalizado

---

## 3. Implementação no Sistema

### 3.1 Estrutura do Banco de Dados

Adicionar tabelas para armazenar tokens e sincronização:

```sql
-- Tabela para armazenar tokens OAuth
CREATE TABLE oauth_tokens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,  -- 'mercadolivre' ou 'aliexpress'
    user_id TEXT NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Tabela para rastrear sincronizações
CREATE TABLE sync_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,
    sync_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    orders_processed INTEGER DEFAULT 0,
    items_added INTEGER DEFAULT 0,
    status TEXT DEFAULT 'success',  -- 'success', 'error', 'partial'
    error_message TEXT
);

-- Tabela para mapear pedidos importados
CREATE TABLE imported_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,
    order_id TEXT NOT NULL,
    order_date DATETIME,
    total_amount REAL,
    currency TEXT,
    status TEXT,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(platform, order_id)
);

-- Tabela para mapear itens importados aos componentes
CREATE TABLE imported_items (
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
);
```

### 3.2 Filtro de Componentes Eletrônicos

Criar função para identificar se um produto é um componente eletrônico:

```python
import re

# Palavras-chave para identificar componentes eletrônicos
ELECTRONIC_KEYWORDS = [
    # Componentes básicos
    'resistor', 'capacitor', 'indutor', 'diodo', 'led', 'transistor',
    'potenciômetro', 'potenciometer', 'trimpot',
    
    # Microcontroladores e placas
    'arduino', 'raspberry', 'esp32', 'esp8266', 'stm32', 'pic', 'atmega',
    'nodemcu', 'wemos', 'teensy',
    
    # Sensores
    'sensor', 'dht11', 'dht22', 'bmp180', 'bmp280', 'mpu6050', 'hc-sr04',
    'ultrasonic', 'temperature', 'humidity', 'pressure', 'accelerometer',
    'gyroscope', 'pir', 'ldr', 'fotoresistor',
    
    # Módulos
    'module', 'módulo', 'shield', 'breakout', 'board', 'placa',
    'display', 'lcd', 'oled', 'tft', 'nextion',
    
    # Conectores e cabos
    'jumper', 'wire', 'cabo', 'conector', 'connector', 'header', 'pin',
    'dupont', 'protoboard', 'breadboard',
    
    # Fontes e energia
    'power supply', 'fonte', 'battery', 'bateria', 'carregador', 'charger',
    'regulador', 'regulator', 'buck', 'boost', 'lm7805', 'lm317',
    
    # Comunicação
    'bluetooth', 'wifi', 'rf', 'nrf24', 'lora', 'zigbee', 'uart', 'i2c',
    'spi', 'rs232', 'rs485', 'usb',
    
    # Motores e atuadores
    'motor', 'servo', 'stepper', 'driver', 'relay', 'relé', 'solenoid',
    
    # Ferramentas
    'multimeter', 'multímetro', 'oscilloscope', 'osciloscópio',
    'soldering', 'soldador', 'ferro de solda', 'estação de solda',
    'protoboard', 'pcb', 'placa de circuito',
    
    # Outros
    'ic', 'chip', 'circuito', 'circuit', 'eletronic', 'eletrônico',
    'component', 'componente'
]

# Categorias do Mercado Livre relacionadas a eletrônica
ML_ELECTRONIC_CATEGORIES = [
    'MLB1000',  # Eletrônicos, Áudio e Vídeo
    'MLB1051',  # Celulares e Telefones
    'MLB1144',  # Câmeras e Acessórios
    'MLB1648',  # Computação
    'MLB1039',  # Câmeras e Acessórios
    'MLB1499',  # Indústria e Comércio
    'MLB1276',  # Eletrônica, Áudio e Vídeo
]

def is_electronic_component(title, category_id=None, description=''):
    """
    Verifica se um produto é um componente eletrônico
    
    Args:
        title: Título do produto
        category_id: ID da categoria (opcional)
        description: Descrição do produto (opcional)
    
    Returns:
        bool: True se for componente eletrônico
    """
    # Normalizar texto
    text = f"{title} {description}".lower()
    
    # Verificar palavras-chave
    for keyword in ELECTRONIC_KEYWORDS:
        if keyword.lower() in text:
            return True
    
    # Verificar categoria (Mercado Livre)
    if category_id and category_id in ML_ELECTRONIC_CATEGORIES:
        return True
    
    return False

def categorize_component(title, description=''):
    """
    Categoriza o componente eletrônico
    
    Returns:
        str: Categoria do componente
    """
    text = f"{title} {description}".lower()
    
    categories = {
        'Resistores': ['resistor', 'resistência'],
        'Capacitores': ['capacitor', 'capacitância'],
        'Indutores': ['indutor', 'bobina'],
        'Diodos': ['diodo', 'led', 'zener'],
        'Transistores': ['transistor', 'mosfet', 'bjt', 'fet'],
        'Microcontroladores': ['arduino', 'raspberry', 'esp32', 'esp8266', 'stm32', 'pic', 'atmega'],
        'Sensores': ['sensor', 'dht', 'bmp', 'mpu', 'ultrasonic', 'pir', 'ldr'],
        'Displays': ['display', 'lcd', 'oled', 'tft', 'nextion', '7 segment'],
        'Módulos': ['module', 'módulo', 'shield', 'breakout'],
        'Conectores': ['conector', 'connector', 'header', 'jumper', 'dupont'],
        'Ferramentas': ['multimeter', 'multímetro', 'oscilloscope', 'soldador', 'soldering'],
        'Fontes': ['power supply', 'fonte', 'regulador', 'regulator', 'charger'],
        'Motores': ['motor', 'servo', 'stepper'],
        'Comunicação': ['bluetooth', 'wifi', 'rf', 'nrf24', 'lora'],
        'Outros': []
    }
    
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in text:
                return category
    
    return 'Outros'
```

### 3.3 Rotas Flask para Integração

Adicionar ao arquivo `purchases.py`:

```python
from flask import Blueprint, request, jsonify, session, redirect
import requests
from datetime import datetime, timedelta
from .models import db, OAuthToken, SyncHistory, ImportedOrder, ImportedItem, Component

purchases_bp = Blueprint('purchases', __name__)

# Configurações (mover para arquivo de configuração)
MERCADOLIVRE_APP_ID = 'seu-app-id'
MERCADOLIVRE_SECRET = 'seu-secret'
ALIEXPRESS_APP_KEY = 'seu-app-key'
ALIEXPRESS_APP_SECRET = 'seu-app-secret'

@purchases_bp.route('/auth/mercadolivre', methods=['GET'])
def auth_mercadolivre():
    """Inicia autenticação com Mercado Livre"""
    # Implementação conforme seção 1.2
    pass

@purchases_bp.route('/auth/aliexpress', methods=['GET'])
def auth_aliexpress():
    """Inicia autenticação com AliExpress"""
    # Implementação conforme seção 2.2
    pass

@purchases_bp.route('/sync/mercadolivre', methods=['POST'])
def sync_mercadolivre():
    """Sincroniza compras do Mercado Livre"""
    try:
        # Obter token válido
        token = get_valid_token('mercadolivre')
        if not token:
            return jsonify({'error': 'Token não encontrado. Faça autenticação primeiro.'}), 401
        
        # Buscar pedidos
        orders = get_mercadolivre_purchases(token.access_token, token.user_id)
        
        items_added = 0
        orders_processed = 0
        
        for order in orders['results']:
            # Verificar se já foi importado
            existing = ImportedOrder.query.filter_by(
                platform='mercadolivre',
                order_id=str(order['id'])
            ).first()
            
            if existing:
                continue
            
            # Criar registro do pedido
            imported_order = ImportedOrder(
                platform='mercadolivre',
                order_id=str(order['id']),
                order_date=datetime.fromisoformat(order['date_created'].replace('Z', '+00:00')),
                total_amount=order['total_amount'],
                currency=order['currency_id'],
                status=order['status']
            )
            db.session.add(imported_order)
            db.session.flush()
            
            # Processar itens
            for item in order['order_items']:
                item_data = item['item']
                
                # Verificar se é componente eletrônico
                if not is_electronic_component(item_data['title'], item_data.get('category_id')):
                    continue
                
                # Obter detalhes do item (incluindo imagem)
                item_details = get_item_details(item_data['id'])
                image_url = item_details['pictures'][0]['secure_url'] if item_details.get('pictures') else None
                
                # Criar ou encontrar componente
                component = create_or_find_component(
                    name=item_data['title'],
                    category=categorize_component(item_data['title']),
                    quantity=item['quantity'],
                    image_url=image_url
                )
                
                # Criar registro de item importado
                imported_item = ImportedItem(
                    imported_order_id=imported_order.id,
                    component_id=component.id,
                    platform_item_id=item_data['id'],
                    product_name=item_data['title'],
                    quantity=item['quantity'],
                    unit_price=item['unit_price'],
                    image_url=image_url
                )
                db.session.add(imported_item)
                items_added += 1
            
            orders_processed += 1
        
        # Salvar histórico de sincronização
        sync = SyncHistory(
            platform='mercadolivre',
            orders_processed=orders_processed,
            items_added=items_added,
            status='success'
        )
        db.session.add(sync)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'orders_processed': orders_processed,
            'items_added': items_added
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@purchases_bp.route('/sync/aliexpress', methods=['POST'])
def sync_aliexpress():
    """Sincroniza compras do AliExpress"""
    # Implementação similar ao Mercado Livre
    pass

def create_or_find_component(name, category, quantity, image_url=None):
    """Cria ou encontra um componente no estoque"""
    # Buscar componente similar
    component = Component.query.filter(
        Component.name.ilike(f'%{name[:20]}%')
    ).first()
    
    if component:
        # Atualizar quantidade
        component.quantity += quantity
    else:
        # Criar novo componente
        component = Component(
            name=name,
            category=category,
            quantity=quantity,
            image_url=image_url,
            location='A classificar',
            min_quantity=1
        )
        db.session.add(component)
    
    db.session.flush()
    return component
```

---

## 4. Interface do Usuário

### 4.1 Tela de Configuração de APIs

Criar componente React para gerenciar autenticações:

```jsx
// src/components/APISettings.jsx
import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from './ui/card';
import { Button } from './ui/button';
import api from '../services/api';

export default function APISettings() {
  const [mlStatus, setMlStatus] = useState(null);
  const [aeStatus, setAeStatus] = useState(null);
  const [syncing, setSyncing] = useState(false);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const response = await api.get('/api/auth/status');
      setMlStatus(response.data.mercadolivre);
      setAeStatus(response.data.aliexpress);
    } catch (error) {
      console.error('Erro ao verificar status:', error);
    }
  };

  const handleAuthML = () => {
    window.location.href = '/api/auth/mercadolivre';
  };

  const handleAuthAE = () => {
    window.location.href = '/api/auth/aliexpress';
  };

  const handleSync = async (platform) => {
    setSyncing(true);
    try {
      const response = await api.post(`/api/sync/${platform}`);
      alert(`Sincronização concluída!\nPedidos: ${response.data.orders_processed}\nItens adicionados: ${response.data.items_added}`);
      checkAuthStatus();
    } catch (error) {
      alert('Erro na sincronização: ' + error.message);
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Mercado Livre</CardTitle>
        </CardHeader>
        <CardContent>
          {mlStatus?.authenticated ? (
            <div className="space-y-2">
              <p className="text-green-600">✓ Conectado</p>
              <p className="text-sm text-gray-600">
                Última sincronização: {mlStatus.last_sync || 'Nunca'}
              </p>
              <Button 
                onClick={() => handleSync('mercadolivre')}
                disabled={syncing}
              >
                {syncing ? 'Sincronizando...' : 'Sincronizar Compras'}
              </Button>
            </div>
          ) : (
            <div className="space-y-2">
              <p className="text-red-600">✗ Não conectado</p>
              <Button onClick={handleAuthML}>
                Conectar com Mercado Livre
              </Button>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>AliExpress</CardTitle>
        </CardHeader>
        <CardContent>
          {aeStatus?.authenticated ? (
            <div className="space-y-2">
              <p className="text-green-600">✓ Conectado</p>
              <p className="text-sm text-gray-600">
                Última sincronização: {aeStatus.last_sync || 'Nunca'}
              </p>
              <Button 
                onClick={() => handleSync('aliexpress')}
                disabled={syncing}
              >
                {syncing ? 'Sincronizando...' : 'Sincronizar Compras'}
              </Button>
            </div>
          ) : (
            <div className="space-y-2">
              <p className="text-red-600">✗ Não conectado</p>
              <Button onClick={handleAuthAE}>
                Conectar com AliExpress
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
```

---

## 5. Próximos Passos

### 5.1 Para Começar

1. **Criar aplicações nas plataformas:**
   - Mercado Livre: https://developers.mercadolivre.com.br
   - AliExpress: https://openservice.aliexpress.com/

2. **Configurar credenciais:**
   - Adicionar APP_ID, SECRET_KEY, APP_KEY, APP_SECRET no arquivo `.env`

3. **Implementar rotas de autenticação:**
   - Adicionar rotas no backend Flask
   - Testar fluxo OAuth

4. **Implementar sincronização:**
   - Criar funções para buscar pedidos
   - Implementar filtros de componentes eletrônicos
   - Testar importação de dados

5. **Criar interface:**
   - Adicionar tela de configuração
   - Implementar botões de sincronização
   - Adicionar feedback visual

### 5.2 Melhorias Futuras

- **Sincronização automática:** Agendar sincronização periódica
- **Notificações:** Alertar sobre novos pedidos
- **Mapeamento inteligente:** Usar ML para categorizar componentes
- **Histórico de preços:** Rastrear variações de preço
- **Análise de gastos:** Relatórios de gastos por categoria

---

## 6. Referências

- [Mercado Livre Developers](https://developers.mercadolivre.com.br)
- [AliExpress Open Platform](https://openservice.aliexpress.com/)
- [OAuth 2.0 RFC](https://oauth.net/2/)

---

**Última atualização:** 08/10/2025
