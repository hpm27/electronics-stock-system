import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { 
  LayoutDashboard, 
  Package, 
  ShoppingCart, 
  MapPin, 
  Settings,
  Menu,
  X
} from 'lucide-react';
import Dashboard from './components/Dashboard';
import ComponentList from './components/ComponentList';
import ComponentForm from './components/ComponentForm';
import './App.css';

function App() {
  const [currentView, setCurrentView] = useState('dashboard');
  const [selectedComponent, setSelectedComponent] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const navigation = [
    { id: 'dashboard', name: 'Dashboard', icon: LayoutDashboard },
    { id: 'components', name: 'Componentes', icon: Package },
    { id: 'purchases', name: 'Compras', icon: ShoppingCart },
    { id: 'locations', name: 'Localizações', icon: MapPin },
    { id: 'settings', name: 'Configurações', icon: Settings },
  ];

  const handleAddComponent = () => {
    setSelectedComponent(null);
    setShowForm(true);
  };

  const handleEditComponent = (component) => {
    setSelectedComponent(component);
    setShowForm(true);
  };

  const handleFormSuccess = () => {
    setShowForm(false);
    setSelectedComponent(null);
    // Recarregar a view atual
    setCurrentView('components');
  };

  const handleFormCancel = () => {
    setShowForm(false);
    setSelectedComponent(null);
  };

  const handleViewDetails = (component) => {
    setSelectedComponent(component);
    // Implementar modal de detalhes no futuro
    console.log('Ver detalhes:', component);
  };

  const renderContent = () => {
    if (showForm) {
      return (
        <ComponentForm
          component={selectedComponent}
          onSuccess={handleFormSuccess}
          onCancel={handleFormCancel}
        />
      );
    }

    switch (currentView) {
      case 'dashboard':
        return <Dashboard />;
      case 'components':
        return (
          <ComponentList
            onAdd={handleAddComponent}
            onEdit={handleEditComponent}
            onViewDetails={handleViewDetails}
          />
        );
      case 'purchases':
        return (
          <div className="text-center py-16">
            <ShoppingCart className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">Sincronização de Compras</h3>
            <p className="text-muted-foreground">
              Em breve: Integração com Mercado Livre e AliExpress
            </p>
          </div>
        );
      case 'locations':
        return (
          <div className="text-center py-16">
            <MapPin className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">Gerenciamento de Localizações</h3>
            <p className="text-muted-foreground">
              Em breve: Sistema de organização física dos componentes
            </p>
          </div>
        );
      case 'settings':
        return (
          <div className="text-center py-16">
            <Settings className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">Configurações</h3>
            <p className="text-muted-foreground">
              Em breve: Configurações do sistema
            </p>
          </div>
        );
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container flex h-16 items-center px-4">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="mr-4"
          >
            {sidebarOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </Button>
          
          <div className="flex items-center gap-2">
            <Package className="h-6 w-6 text-primary" />
            <h1 className="text-xl font-bold">Estoque de Componentes</h1>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar */}
        {sidebarOpen && (
          <aside className="w-64 border-r min-h-[calc(100vh-4rem)] bg-card">
            <nav className="space-y-1 p-4">
              {navigation.map((item) => {
                const Icon = item.icon;
                const isActive = currentView === item.id;
                
                return (
                  <button
                    key={item.id}
                    onClick={() => {
                      setCurrentView(item.id);
                      setShowForm(false);
                    }}
                    className={`
                      w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors
                      ${isActive 
                        ? 'bg-primary text-primary-foreground' 
                        : 'hover:bg-accent text-muted-foreground hover:text-foreground'
                      }
                    `}
                  >
                    <Icon className="h-5 w-5" />
                    <span className="font-medium">{item.name}</span>
                  </button>
                );
              })}
            </nav>
          </aside>
        )}

        {/* Main Content */}
        <main className="flex-1 p-6">
          <div className="container max-w-7xl mx-auto">
            {renderContent()}
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
