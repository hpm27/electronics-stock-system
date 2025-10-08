# 🚀 Guia de Início Rápido

Este guia vai te ajudar a ter o sistema rodando em menos de 5 minutos!

---

## Pré-requisitos

Antes de começar, certifique-se de ter instalado:

- **Python 3.9 ou superior** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18 ou superior** - [Download Node.js](https://nodejs.org/)
- **Git** - [Download Git](https://git-scm.com/downloads/)

### Verificar instalação:

```bash
python3 --version  # Deve mostrar 3.9+
node --version     # Deve mostrar 18+
git --version      # Qualquer versão recente
```

---

## Instalação em 4 Passos

### 1️⃣ Clonar o Repositório

```bash
git clone https://github.com/hpm27/electronics-stock-system.git
cd electronics-stock-system
```

### 2️⃣ Configurar Backend

```bash
cd electronics_inventory_backend

# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente virtual
# No Linux/Mac:
source venv/bin/activate
# No Windows:
# venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt

# Inicializar banco de dados
python3 init_db.py

# Criar pasta de uploads
mkdir uploads
```

### 3️⃣ Configurar Frontend

```bash
cd ../frontend

# Instalar pnpm (se não tiver)
npm install -g pnpm

# Instalar dependências
pnpm install
```

### 4️⃣ Executar a Aplicação

Você precisa de **2 terminais** abertos:

#### Terminal 1 - Backend:

```bash
cd electronics_inventory_backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python3 src/main.py
```

Você verá:
```
 * Running on http://0.0.0.0:5000
```

#### Terminal 2 - Frontend:

```bash
cd frontend
pnpm dev
```

Você verá:
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:5173/
```

---

## ✅ Pronto!

Abra seu navegador e acesse: **http://localhost:5173**

Você verá o dashboard do sistema de estoque!

---

## 🎯 Primeiros Passos no Sistema

### 1. Adicionar uma Localização

1. Clique em **"Localizações"** no menu
2. Clique em **"Nova Localização"**
3. Preencha:
   - Nome: "Bancada Principal"
   - Tipo: "Sala/Ambiente"
4. Clique em **"Criar"**

### 2. Adicionar um Componente

1. Clique em **"Componentes"** no menu
2. Clique em **"Novo Componente"**
3. Preencha:
   - Nome: "Arduino Uno R3"
   - Categoria: "Microcontroladores"
   - Quantidade: 2
   - Localização: "Bancada Principal"
4. (Opcional) Adicione uma imagem
5. Clique em **"Salvar"**

### 3. Ver Dashboard

1. Clique em **"Dashboard"** no menu
2. Veja as estatísticas do seu estoque!

---

## 🔧 Solução Rápida de Problemas

### Backend não inicia

**Erro:** `ModuleNotFoundError: No module named 'flask'`

**Solução:**
```bash
cd electronics_inventory_backend
source venv/bin/activate  # Certifique-se de ativar o venv!
pip install -r requirements.txt
```

### Frontend não inicia

**Erro:** `command not found: pnpm`

**Solução:**
```bash
npm install -g pnpm
cd frontend
pnpm install
```

### Porta 5000 em uso

**Solução:** Altere a porta no arquivo `electronics_inventory_backend/src/main.py`:

```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)  # Mude para 5001
```

E no arquivo `frontend/src/services/api.js`:

```javascript
const api = axios.create({
  baseURL: 'http://localhost:5001'  # Mude para 5001
});
```

### Banco de dados corrompido

**Solução:**
```bash
cd electronics_inventory_backend
rm src/inventory.db
python3 init_db.py
```

---

## 📚 Próximos Passos

Agora que o sistema está rodando:

1. **Explore as funcionalidades:**
   - Adicione mais componentes
   - Crie localizações hierárquicas
   - Faça upload de imagens

2. **Configure as integrações (opcional):**
   - Leia o [API_INTEGRATION_GUIDE.md](API_INTEGRATION_GUIDE.md)
   - Configure Mercado Livre e AliExpress

3. **Personalize:**
   - Adicione suas próprias categorias
   - Crie sua estrutura de localizações
   - Organize seu estoque!

---

## 💡 Dicas

- **Backup:** Faça backup regular do arquivo `electronics_inventory_backend/src/inventory.db`
- **Imagens:** As imagens ficam em `electronics_inventory_backend/uploads/`
- **Desenvolvimento:** Deixe ambos os terminais abertos enquanto usa o sistema

---

## 📖 Documentação Completa

- [INSTALL.md](INSTALL.md) - Guia detalhado de instalação
- [README.md](README.md) - Visão geral do projeto
- [API_INTEGRATION_GUIDE.md](API_INTEGRATION_GUIDE.md) - Integração com APIs

---

## 🆘 Precisa de Ajuda?

- Abra uma [issue no GitHub](https://github.com/hpm27/electronics-stock-system/issues)
- Consulte a documentação completa
- Verifique se seguiu todos os passos

---

**Bom uso! 🎉**
