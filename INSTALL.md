# Guia de Instalação - Sistema de Estoque de Componentes Eletrônicos

## Requisitos

### Sistema Operacional
- Linux (Ubuntu 20.04+, Debian 11+)
- macOS 11+
- Windows 10/11 (com WSL2 recomendado)

### Software Necessário
- **Python 3.9+**
- **Node.js 18+**
- **pnpm** (gerenciador de pacotes)
- **Git**

---

## Instalação

### 1. Clonar o Repositório

```bash
git clone https://github.com/hpm27/electronics-stock-system.git
cd electronics-stock-system
```

### 2. Configurar Backend (Flask)

#### 2.1. Navegar para o diretório do backend

```bash
cd electronics_inventory_backend
```

#### 2.2. Criar ambiente virtual Python

```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

#### 2.3. Instalar dependências

```bash
pip install -r requirements.txt
```

#### 2.4. Inicializar banco de dados

```bash
python3 init_db.py
```

Você deverá ver:
```
✓ Tabelas criadas com sucesso
✓ 20 categorias inseridas
✓ 3 localizações inseridas
✅ Banco de dados inicializado com sucesso!
```

#### 2.5. Criar diretório de uploads

```bash
mkdir -p uploads
```

### 3. Configurar Frontend (React)

#### 3.1. Navegar para o diretório do frontend

```bash
cd ../frontend
```

#### 3.2. Instalar dependências

```bash
pnpm install
```

Se não tiver o pnpm instalado:
```bash
npm install -g pnpm
pnpm install
```

---

## Executar a Aplicação

### Modo Desenvolvimento

Você precisará de **dois terminais** abertos:

#### Terminal 1: Backend

```bash
cd electronics_inventory_backend
source venv/bin/activate  # No Windows: venv\Scripts\activate
python3 src/main.py
```

O backend estará rodando em: **http://localhost:5000**

#### Terminal 2: Frontend

```bash
cd frontend
pnpm dev
```

O frontend estará rodando em: **http://localhost:5173**

Acesse a aplicação em seu navegador: **http://localhost:5173**

---

## Configuração de APIs (Opcional)

Para usar a integração com Mercado Livre e AliExpress, você precisará configurar as credenciais das APIs.

### 1. Criar arquivo de configuração

```bash
cd electronics_inventory_backend
cp .env.example .env
```

### 2. Editar o arquivo `.env`

```bash
nano .env  # ou use seu editor preferido
```

Adicione suas credenciais:

```env
# Mercado Livre
MERCADOLIVRE_APP_ID=seu_app_id_aqui
MERCADOLIVRE_SECRET=seu_secret_key_aqui
MERCADOLIVRE_REDIRECT_URI=http://localhost:5000/callback/mercadolivre

# AliExpress
ALIEXPRESS_APP_KEY=seu_app_key_aqui
ALIEXPRESS_APP_SECRET=seu_app_secret_aqui
ALIEXPRESS_REDIRECT_URI=http://localhost:5000/callback/aliexpress

# Flask
SECRET_KEY=sua_secret_key_aleatoria_aqui
```

### 3. Como obter as credenciais

Consulte o arquivo **`API_INTEGRATION_GUIDE.md`** para instruções detalhadas sobre como:
- Criar aplicação no Mercado Livre Developers
- Registrar-se no AliExpress Open Platform
- Configurar OAuth 2.0

---

## Estrutura do Projeto

```
electronics-stock-system/
├── electronics_inventory_backend/     # Backend Flask
│   ├── src/
│   │   ├── main.py                   # Aplicação principal
│   │   ├── models/                   # Modelos do banco de dados
│   │   ├── routes/                   # Rotas da API
│   │   │   ├── components.py         # CRUD de componentes
│   │   │   ├── categories.py         # Gerenciamento de categorias
│   │   │   ├── locations.py          # Localizações físicas
│   │   │   ├── images.py             # Upload e gerenciamento de imagens
│   │   │   ├── purchases.py          # Integração com APIs
│   │   │   └── uploads.py            # Upload de arquivos
│   │   └── inventory.db              # Banco de dados SQLite
│   ├── uploads/                      # Imagens dos componentes
│   ├── init_db.py                    # Script de inicialização do DB
│   └── requirements.txt              # Dependências Python
│
├── frontend/                         # Frontend React
│   ├── src/
│   │   ├── components/               # Componentes React
│   │   │   ├── Dashboard.jsx         # Dashboard principal
│   │   │   ├── ComponentList.jsx     # Lista de componentes
│   │   │   ├── ComponentForm.jsx     # Formulário de componentes
│   │   │   ├── LocationManager.jsx   # Gerenciador de localizações
│   │   │   ├── ImageGallery.jsx      # Galeria de imagens
│   │   │   └── ui/                   # Componentes UI (shadcn)
│   │   ├── services/
│   │   │   └── api.js                # Cliente API
│   │   ├── App.jsx                   # Componente principal
│   │   └── main.jsx                  # Entry point
│   ├── package.json
│   └── vite.config.js
│
├── API_INTEGRATION_GUIDE.md          # Guia de integração com APIs
├── README.md                         # Documentação principal
└── INSTALL.md                        # Este arquivo
```

---

## Funcionalidades

### ✅ Implementadas

1. **Gerenciamento de Componentes**
   - Adicionar, editar, remover componentes
   - Categorização automática
   - Controle de quantidade e estoque mínimo
   - Alertas de estoque baixo

2. **Localizações Físicas**
   - Hierarquia de localizações (sala → prateleira → gaveta → caixa)
   - Organização visual
   - Busca por localização

3. **Gerenciamento de Imagens**
   - Upload de múltiplas imagens por componente
   - Importação de imagens de URLs externas
   - Thumbnails automáticos
   - Definir imagem primária

4. **Dashboard**
   - Estatísticas de estoque
   - Componentes com estoque baixo
   - Resumo por categoria

### 🔄 Em Desenvolvimento

5. **Integração com Mercado Livre**
   - Autenticação OAuth 2.0
   - Sincronização automática de compras
   - Filtro de componentes eletrônicos

6. **Integração com AliExpress**
   - Autenticação OAuth 2.0
   - Importação de pedidos
   - Download automático de imagens

---

## Solução de Problemas

### Erro: "ModuleNotFoundError: No module named 'flask'"

**Solução:** Ative o ambiente virtual e instale as dependências:
```bash
cd electronics_inventory_backend
source venv/bin/activate
pip install -r requirements.txt
```

### Erro: "Port 5000 already in use"

**Solução:** Altere a porta no arquivo `src/main.py`:
```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)  # Altere para 5001
```

E atualize o arquivo `frontend/src/services/api.js`:
```javascript
const api = axios.create({
  baseURL: 'http://localhost:5001'  // Altere para 5001
});
```

### Erro: "CORS policy"

**Solução:** Certifique-se de que o backend está rodando e que o CORS está habilitado em `src/main.py`.

### Banco de dados corrompido

**Solução:** Reinicialize o banco de dados:
```bash
cd electronics_inventory_backend
rm src/inventory.db
python3 init_db.py
```

⚠️ **Atenção:** Isso apagará todos os dados!

---

## Backup e Restauração

### Fazer Backup

```bash
# Backup do banco de dados
cp electronics_inventory_backend/src/inventory.db backup_$(date +%Y%m%d).db

# Backup das imagens
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz electronics_inventory_backend/uploads/
```

### Restaurar Backup

```bash
# Restaurar banco de dados
cp backup_20251008.db electronics_inventory_backend/src/inventory.db

# Restaurar imagens
tar -xzf uploads_backup_20251008.tar.gz
```

---

## Atualizações

Para atualizar o sistema:

```bash
git pull origin master
cd electronics_inventory_backend
source venv/bin/activate
pip install -r requirements.txt
cd ../frontend
pnpm install
```

---

## Suporte

- **Documentação:** Consulte `README.md` e `API_INTEGRATION_GUIDE.md`
- **Issues:** https://github.com/hpm27/electronics-stock-system/issues
- **Repositório:** https://github.com/hpm27/electronics-stock-system

---

## Licença

Este projeto é de código aberto. Consulte o arquivo LICENSE para mais detalhes.

---

**Desenvolvido com ❤️ para makers e entusiastas de eletrônica**
