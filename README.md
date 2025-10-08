# Sistema de Gerenciamento de Estoque de Componentes Eletrônicos

Sistema completo para gerenciar estoque pessoal de componentes eletrônicos com integração ao Mercado Livre e AliExpress.

## 🚀 Funcionalidades

### Implementadas
- ✅ Dashboard com estatísticas do estoque
- ✅ Gerenciamento completo de componentes (CRUD)
- ✅ Sistema de categorias pré-configurado
- ✅ Controle de quantidade e estoque mínimo
- ✅ Alertas de estoque baixo
- ✅ Upload de imagens dos componentes
- ✅ Histórico de movimentações
- ✅ Busca e filtros avançados
- ✅ Interface moderna e responsiva

### Em Desenvolvimento
- 🔄 Integração com Mercado Livre (OAuth + API)
- 🔄 Integração com AliExpress (OAuth + API)
- 🔄 Sistema de localizações físicas hierárquico
- 🔄 Importação automática de imagens das compras
- 🔄 Filtros inteligentes de componentes eletrônicos

## 📋 Pré-requisitos

- Python 3.11+
- Node.js 22+
- pnpm

## 🛠️ Instalação

### Backend (Flask)

```bash
cd electronics_inventory_backend
source venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

O backend estará rodando em `http://localhost:5000`

### Frontend (React)

```bash
cd electronics-inventory
pnpm install
pnpm run dev
```

O frontend estará rodando em `http://localhost:5173`

## 📁 Estrutura do Projeto

```
.
├── electronics_inventory_backend/  # Backend Flask
│   ├── src/
│   │   ├── models/                # Modelos do banco de dados
│   │   │   └── component.py       # Component, Purchase, StockMovement, etc.
│   │   ├── routes/                # Rotas da API
│   │   │   ├── components.py     # CRUD de componentes
│   │   │   ├── purchases.py      # Gerenciamento de compras
│   │   │   ├── categories.py     # Categorias e localizações
│   │   │   └── uploads.py        # Upload de imagens
│   │   ├── uploads/               # Imagens enviadas
│   │   ├── database/              # Banco SQLite
│   │   └── main.py                # Aplicação principal
│   └── requirements.txt
│
└── electronics-inventory/          # Frontend React
    ├── src/
    │   ├── components/            # Componentes React
    │   │   ├── Dashboard.jsx      # Dashboard com estatísticas
    │   │   ├── ComponentList.jsx  # Lista de componentes
    │   │   └── ComponentForm.jsx  # Formulário de componente
    │   ├── services/
    │   │   └── api.js             # Cliente API
    │   └── App.jsx                # Aplicação principal
    └── package.json
```

## 🗄️ Banco de Dados

O sistema utiliza SQLite com as seguintes tabelas:

- **components**: Componentes do estoque
- **purchases**: Compras importadas
- **stock_movements**: Histórico de movimentações
- **categories**: Categorias de componentes
- **locations**: Localizações físicas

### Categorias Pré-configuradas

- Resistores
- Capacitores
- Indutores
- Diodos
- LEDs
- Transistores
- Circuitos Integrados
- Microcontroladores
- Sensores
- Módulos
- Displays
- Conectores
- Cabos
- Motores
- Fontes e Reguladores
- Ferramentas
- Placas
- Componentes SMD
- Protoboards e PCBs
- Outros

## 🔌 API Endpoints

### Componentes
- `GET /api/components` - Listar componentes (com filtros)
- `GET /api/components/:id` - Obter componente
- `POST /api/components` - Criar componente
- `PUT /api/components/:id` - Atualizar componente
- `DELETE /api/components/:id` - Deletar componente
- `POST /api/components/:id/adjust` - Ajustar estoque
- `GET /api/stats` - Estatísticas do estoque

### Compras
- `GET /api/purchases` - Listar compras
- `POST /api/purchases` - Criar compra
- `POST /api/purchases/:id/add-to-stock` - Adicionar ao estoque
- `POST /api/purchases/:id/ignore` - Ignorar compra
- `POST /api/purchases/bulk-import` - Importar múltiplas compras

### Categorias e Localizações
- `GET /api/categories` - Listar categorias
- `POST /api/categories` - Criar categoria
- `GET /api/locations` - Listar localizações
- `POST /api/locations` - Criar localização

### Upload
- `POST /api/upload` - Upload de arquivo
- `POST /api/upload-from-url` - Baixar imagem de URL

## 🎨 Tecnologias Utilizadas

### Backend
- Flask
- SQLAlchemy
- Flask-CORS
- Pillow (processamento de imagens)
- SQLite

### Frontend
- React 18
- Vite
- TailwindCSS
- shadcn/ui
- Lucide Icons
- Recharts (gráficos)
- Axios

## 📝 Próximas Etapas

1. Implementar integração com Mercado Livre
2. Implementar integração com AliExpress
3. Criar sistema de localizações físicas
4. Adicionar importação automática de imagens
5. Implementar filtros inteligentes de componentes
6. Adicionar sistema de projetos
7. Gerar QR codes para localizações
8. Exportar relatórios em PDF

## 📄 Licença

Este projeto é de uso pessoal.

## 👤 Autor

Desenvolvido para gerenciamento pessoal de componentes eletrônicos.
