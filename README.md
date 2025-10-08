# 📦 Sistema de Gerenciamento de Estoque de Componentes Eletrônicos

Sistema completo para gerenciar seu estoque pessoal de componentes eletrônicos, com integração automática ao Mercado Livre e AliExpress.

![Status](https://img.shields.io/badge/status-active-success.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![React](https://img.shields.io/badge/react-18+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

---

## 🎯 Características

### ✨ Funcionalidades Principais

- **Gerenciamento Completo de Componentes**
  - Adicionar, editar e remover componentes
  - Categorização automática (20+ categorias pré-configuradas)
  - Controle de quantidade e alertas de estoque mínimo
  - Busca e filtros avançados

- **Localização Física Hierárquica**
  - Organize componentes por sala, prateleira, gaveta e caixa
  - Visualização em árvore
  - Estatísticas por localização

- **Gerenciamento de Imagens**
  - Upload de múltiplas imagens por componente
  - Importação de imagens de URLs (ideal para produtos comprados online)
  - Geração automática de thumbnails
  - Definir imagem primária

- **Integração com Marketplaces** 🔄
  - Sincronização automática com Mercado Livre
  - Importação de pedidos do AliExpress
  - Filtro inteligente de componentes eletrônicos
  - Download automático de imagens dos produtos

- **Dashboard Intuitivo**
  - Estatísticas em tempo real
  - Componentes com estoque baixo
  - Resumo por categoria e localização
  - Gráficos e visualizações

---

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.9+
- Node.js 18+
- pnpm (ou npm)
- Git

### Instalação Rápida

```bash
# 1. Clonar repositório
git clone https://github.com/hpm27/electronics-stock-system.git
cd electronics-stock-system

# 2. Backend
cd electronics_inventory_backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 init_db.py
mkdir uploads

# 3. Frontend
cd ../frontend
pnpm install

# 4. Executar (2 terminais)
# Terminal 1 - Backend
cd electronics_inventory_backend
source venv/bin/activate
python3 src/main.py

# Terminal 2 - Frontend
cd frontend
pnpm dev
```

Acesse: **http://localhost:5173**

📖 **Guia completo:** Consulte [INSTALL.md](INSTALL.md)

---

## 📚 Documentação

- **[INSTALL.md](INSTALL.md)** - Guia completo de instalação e configuração
- **[API_INTEGRATION_GUIDE.md](API_INTEGRATION_GUIDE.md)** - Integração com Mercado Livre e AliExpress
- **[architecture-plan.md](architecture-plan.md)** - Arquitetura do sistema

---

## 🛠️ Tecnologias

### Backend
- **Flask** - Framework web Python
- **SQLite** - Banco de dados
- **Pillow** - Processamento de imagens
- **Requests** - Cliente HTTP para APIs

### Frontend
- **React 18** - Framework JavaScript
- **Vite** - Build tool
- **Tailwind CSS** - Framework CSS
- **shadcn/ui** - Componentes UI
- **Lucide Icons** - Ícones
- **Recharts** - Gráficos

---

## 📁 Estrutura do Projeto

```
electronics-stock-system/
├── electronics_inventory_backend/    # Backend Flask
│   ├── src/
│   │   ├── main.py                  # Aplicação principal
│   │   ├── models/                  # Modelos do banco
│   │   ├── routes/                  # Rotas da API
│   │   │   ├── components.py        # CRUD de componentes
│   │   │   ├── categories.py        # Categorias
│   │   │   ├── locations.py         # Localizações físicas
│   │   │   ├── images.py            # Gerenciamento de imagens
│   │   │   └── purchases.py         # Integração com APIs
│   │   └── inventory.db             # Banco de dados
│   ├── uploads/                     # Imagens
│   ├── init_db.py                   # Inicialização do DB
│   └── requirements.txt             # Dependências Python
│
├── frontend/                        # Frontend React
│   ├── src/
│   │   ├── components/              # Componentes React
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ComponentList.jsx
│   │   │   ├── ComponentForm.jsx
│   │   │   ├── LocationManager.jsx
│   │   │   ├── ImageGallery.jsx
│   │   │   └── ui/                  # Componentes UI
│   │   ├── services/
│   │   │   └── api.js               # Cliente API
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
│
├── API_INTEGRATION_GUIDE.md         # Guia de APIs
├── INSTALL.md                       # Guia de instalação
└── README.md                        # Este arquivo
```

---

## 🔌 Integração com APIs

### Mercado Livre

1. Crie uma aplicação em [developers.mercadolivre.com.br](https://developers.mercadolivre.com.br)
2. Configure as credenciais no arquivo `.env`
3. Autentique-se na interface da aplicação
4. Sincronize suas compras automaticamente

### AliExpress

1. Registre-se em [openservice.aliexpress.com](https://openservice.aliexpress.com)
2. Crie uma aplicação e obtenha as credenciais
3. Configure no arquivo `.env`
4. Importe seus pedidos

📖 **Guia detalhado:** [API_INTEGRATION_GUIDE.md](API_INTEGRATION_GUIDE.md)

---

## 🎨 Categorias Pré-configuradas

- Resistores
- Capacitores
- Indutores
- Diodos
- LEDs
- Transistores
- Circuitos Integrados
- Microcontroladores (Arduino, ESP32, STM32, etc)
- Sensores
- Módulos
- Displays (LCD, OLED, TFT)
- Conectores
- Cabos
- Motores
- Fontes e Reguladores
- Ferramentas
- Placas de Desenvolvimento
- Componentes SMD
- Protoboards e PCBs
- Outros

---

## 📊 API Endpoints

### Componentes
- `GET /api/components` - Listar todos os componentes
- `POST /api/components` - Criar novo componente
- `PUT /api/components/:id` - Atualizar componente
- `DELETE /api/components/:id` - Deletar componente

### Categorias
- `GET /api/categories` - Listar categorias
- `POST /api/categories` - Criar categoria

### Localizações
- `GET /api/locations` - Listar localizações
- `GET /api/locations/hierarchy` - Hierarquia de localizações
- `POST /api/locations` - Criar localização
- `PUT /api/locations/:id` - Atualizar localização
- `DELETE /api/locations/:id` - Deletar localização

### Imagens
- `POST /api/images/upload` - Upload de imagem
- `POST /api/images/download-from-url` - Importar de URL
- `GET /api/images/:filename` - Obter imagem
- `GET /api/images/component/:id` - Imagens do componente
- `DELETE /api/images/:filename` - Deletar imagem

### Sincronização
- `GET /api/auth/mercadolivre` - Autenticar Mercado Livre
- `GET /api/auth/aliexpress` - Autenticar AliExpress
- `POST /api/sync/mercadolivre` - Sincronizar compras ML
- `POST /api/sync/aliexpress` - Sincronizar pedidos AE

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 🐛 Reportar Bugs

Encontrou um bug? Abra uma [issue](https://github.com/hpm27/electronics-stock-system/issues) com:

- Descrição do problema
- Passos para reproduzir
- Comportamento esperado vs atual
- Screenshots (se aplicável)
- Ambiente (SO, versão Python, Node.js)

---

## 📝 Roadmap

### Versão 1.0 (Atual)
- [x] CRUD de componentes
- [x] Categorização
- [x] Localizações físicas
- [x] Upload de imagens
- [x] Dashboard básico

### Versão 1.1 (Em Desenvolvimento)
- [ ] Integração completa Mercado Livre
- [ ] Integração completa AliExpress
- [ ] Sincronização automática

### Versão 2.0 (Planejado)
- [ ] Histórico de movimentações
- [ ] Projetos e BOM (Bill of Materials)
- [ ] Etiquetas e QR Codes
- [ ] Relatórios avançados
- [ ] Exportação para Excel/PDF
- [ ] Modo multi-usuário
- [ ] App mobile

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 👤 Autor

**hpm27**

- GitHub: [@hpm27](https://github.com/hpm27)
- Repositório: [electronics-stock-system](https://github.com/hpm27/electronics-stock-system)

---

## ⭐ Mostre seu Apoio

Se este projeto foi útil para você, considere dar uma ⭐ no repositório!

---

## 📮 Contato

Tem dúvidas ou sugestões? Abra uma [issue](https://github.com/hpm27/electronics-stock-system/issues) ou entre em contato!

---

**Desenvolvido com ❤️ para makers e entusiastas de eletrônica**

---

## 🙏 Agradecimentos

- [Flask](https://flask.palletsprojects.com/)
- [React](https://react.dev/)
- [shadcn/ui](https://ui.shadcn.com/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Lucide Icons](https://lucide.dev/)
- Mercado Livre Developers
- AliExpress Open Platform

---

*Última atualização: 08/10/2025*
