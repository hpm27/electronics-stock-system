import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  Search, 
  Plus, 
  Edit, 
  Trash2, 
  Package, 
  MapPin, 
  AlertCircle,
  TrendingUp,
  TrendingDown
} from 'lucide-react';
import { getComponents, deleteComponent, getCategories } from '../services/api';

export default function ComponentList({ onEdit, onAdd, onViewDetails }) {
  const [components, setComponents] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [showLowStock, setShowLowStock] = useState(false);

  useEffect(() => {
    loadCategories();
    loadComponents();
  }, []);

  useEffect(() => {
    loadComponents();
  }, [searchTerm, selectedCategory, showLowStock]);

  const loadCategories = async () => {
    try {
      const data = await getCategories();
      setCategories(data);
    } catch (error) {
      console.error('Erro ao carregar categorias:', error);
    }
  };

  const loadComponents = async () => {
    try {
      setLoading(true);
      const filters = {};
      if (searchTerm) filters.search = searchTerm;
      if (selectedCategory) filters.category = selectedCategory;
      if (showLowStock) filters.low_stock = true;
      
      const data = await getComponents(filters);
      setComponents(data);
    } catch (error) {
      console.error('Erro ao carregar componentes:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('Tem certeza que deseja deletar este componente?')) return;
    
    try {
      await deleteComponent(id);
      loadComponents();
    } catch (error) {
      console.error('Erro ao deletar componente:', error);
      alert('Erro ao deletar componente');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Componentes</h2>
          <p className="text-muted-foreground">Gerencie seu estoque de componentes eletrônicos</p>
        </div>
        <Button onClick={onAdd} className="gap-2">
          <Plus className="h-4 w-4" />
          Adicionar Componente
        </Button>
      </div>

      {/* Filtros */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Buscar componentes..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>
            
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="px-3 py-2 border rounded-md bg-background"
            >
              <option value="">Todas as categorias</option>
              {categories.map((cat) => (
                <option key={cat.id} value={cat.name}>
                  {cat.name}
                </option>
              ))}
            </select>

            <Button
              variant={showLowStock ? 'default' : 'outline'}
              onClick={() => setShowLowStock(!showLowStock)}
              className="gap-2"
            >
              <AlertCircle className="h-4 w-4" />
              Estoque Baixo
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Lista de Componentes */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
        </div>
      ) : components.length === 0 ? (
        <Card>
          <CardContent className="flex flex-col items-center justify-center py-16">
            <Package className="h-16 w-16 text-muted-foreground mb-4" />
            <h3 className="text-lg font-semibold mb-2">Nenhum componente encontrado</h3>
            <p className="text-muted-foreground text-center mb-4">
              Comece adicionando componentes ao seu estoque
            </p>
            <Button onClick={onAdd} className="gap-2">
              <Plus className="h-4 w-4" />
              Adicionar Primeiro Componente
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {components.map((component) => (
            <Card 
              key={component.id} 
              className="hover:shadow-lg transition-shadow cursor-pointer"
              onClick={() => onViewDetails(component)}
            >
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <CardTitle className="text-lg">{component.name}</CardTitle>
                    <CardDescription className="mt-1">
                      {component.category || 'Sem categoria'}
                    </CardDescription>
                  </div>
                  {component.image_url && (
                    <img 
                      src={component.image_url} 
                      alt={component.name}
                      className="w-16 h-16 object-cover rounded-md ml-2"
                    />
                  )}
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {/* Quantidade */}
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">Quantidade:</span>
                    <div className="flex items-center gap-2">
                      <span className="text-lg font-bold">{component.quantity}</span>
                      {component.is_low_stock && (
                        <Badge variant="destructive" className="gap-1">
                          <AlertCircle className="h-3 w-3" />
                          Baixo
                        </Badge>
                      )}
                    </div>
                  </div>

                  {/* Localização */}
                  {component.location && (
                    <div className="flex items-center gap-2 text-sm">
                      <MapPin className="h-4 w-4 text-muted-foreground" />
                      <span className="text-muted-foreground">{component.location}</span>
                    </div>
                  )}

                  {/* Preço */}
                  {component.purchase_price && (
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">Preço unitário:</span>
                      <span className="font-semibold">R$ {component.purchase_price.toFixed(2)}</span>
                    </div>
                  )}

                  {/* Ações */}
                  <div className="flex gap-2 pt-2" onClick={(e) => e.stopPropagation()}>
                    <Button
                      size="sm"
                      variant="outline"
                      className="flex-1 gap-2"
                      onClick={() => onEdit(component)}
                    >
                      <Edit className="h-3 w-3" />
                      Editar
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      className="text-destructive hover:text-destructive"
                      onClick={() => handleDelete(component.id)}
                    >
                      <Trash2 className="h-3 w-3" />
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
