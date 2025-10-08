import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from './ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from './ui/select';
import { Plus, Edit2, Trash2, MapPin, Box, Archive, Folder } from 'lucide-react';
import api from '../services/api';

const LOCATION_TYPES = [
  { value: 'room', label: 'Sala/Ambiente', icon: MapPin },
  { value: 'shelf', label: 'Prateleira', icon: Archive },
  { value: 'drawer', label: 'Gaveta', icon: Folder },
  { value: 'box', label: 'Caixa', icon: Box },
  { value: 'other', label: 'Outro', icon: Box }
];

export default function LocationManager() {
  const [locations, setLocations] = useState([]);
  const [hierarchy, setHierarchy] = useState([]);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingLocation, setEditingLocation] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    type: 'box',
    parent_id: null
  });

  useEffect(() => {
    loadLocations();
    loadHierarchy();
  }, []);

  const loadLocations = async () => {
    try {
      const response = await api.get('/api/locations');
      setLocations(response.data);
    } catch (error) {
      console.error('Erro ao carregar localizações:', error);
    }
  };

  const loadHierarchy = async () => {
    try {
      const response = await api.get('/api/locations/hierarchy');
      setHierarchy(response.data);
    } catch (error) {
      console.error('Erro ao carregar hierarquia:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      if (editingLocation) {
        await api.put(`/api/locations/${editingLocation.id}`, formData);
      } else {
        await api.post('/api/locations', formData);
      }
      
      setIsDialogOpen(false);
      resetForm();
      loadLocations();
      loadHierarchy();
    } catch (error) {
      console.error('Erro ao salvar localização:', error);
      alert('Erro ao salvar localização');
    }
  };

  const handleEdit = (location) => {
    setEditingLocation(location);
    setFormData({
      name: location.name,
      description: location.description || '',
      type: location.type,
      parent_id: location.parent_id
    });
    setIsDialogOpen(true);
  };

  const handleDelete = async (locationId) => {
    if (!confirm('Tem certeza que deseja deletar esta localização?')) {
      return;
    }

    try {
      await api.delete(`/api/locations/${locationId}`);
      loadLocations();
      loadHierarchy();
    } catch (error) {
      console.error('Erro ao deletar localização:', error);
      alert(error.response?.data?.error || 'Erro ao deletar localização');
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      description: '',
      type: 'box',
      parent_id: null
    });
    setEditingLocation(null);
  };

  const getLocationIcon = (type) => {
    const locationType = LOCATION_TYPES.find(t => t.value === type);
    const Icon = locationType ? locationType.icon : Box;
    return <Icon className="w-4 h-4" />;
  };

  const renderLocationTree = (locations, level = 0) => {
    return locations.map(location => (
      <div key={location.id} style={{ marginLeft: `${level * 20}px` }}>
        <div className="flex items-center justify-between p-3 border rounded-lg mb-2 hover:bg-gray-50">
          <div className="flex items-center gap-3">
            {getLocationIcon(location.type)}
            <div>
              <h4 className="font-medium">{location.name}</h4>
              {location.description && (
                <p className="text-sm text-gray-600">{location.description}</p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => handleEdit(location)}
            >
              <Edit2 className="w-4 h-4" />
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => handleDelete(location.id)}
            >
              <Trash2 className="w-4 h-4 text-red-500" />
            </Button>
          </div>
        </div>
        {location.children && location.children.length > 0 && (
          <div className="ml-4">
            {renderLocationTree(location.children, level + 1)}
          </div>
        )}
      </div>
    ));
  };

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Localizações Físicas</CardTitle>
          <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
            <DialogTrigger asChild>
              <Button onClick={resetForm}>
                <Plus className="w-4 h-4 mr-2" />
                Nova Localização
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>
                  {editingLocation ? 'Editar Localização' : 'Nova Localização'}
                </DialogTitle>
                <DialogDescription>
                  Organize seus componentes por localização física
                </DialogDescription>
              </DialogHeader>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <Label htmlFor="name">Nome *</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="Ex: Gaveta 1, Caixa Azul, Prateleira Superior"
                    required
                  />
                </div>

                <div>
                  <Label htmlFor="type">Tipo</Label>
                  <Select
                    value={formData.type}
                    onValueChange={(value) => setFormData({ ...formData, type: value })}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {LOCATION_TYPES.map(type => (
                        <SelectItem key={type.value} value={type.value}>
                          <div className="flex items-center gap-2">
                            <type.icon className="w-4 h-4" />
                            {type.label}
                          </div>
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label htmlFor="parent">Localização Pai (opcional)</Label>
                  <Select
                    value={formData.parent_id?.toString() || ''}
                    onValueChange={(value) => setFormData({ 
                      ...formData, 
                      parent_id: value ? parseInt(value) : null 
                    })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Nenhuma (raiz)" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="">Nenhuma (raiz)</SelectItem>
                      {locations
                        .filter(loc => !editingLocation || loc.id !== editingLocation.id)
                        .map(location => (
                          <SelectItem key={location.id} value={location.id.toString()}>
                            {location.name}
                          </SelectItem>
                        ))}
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label htmlFor="description">Descrição</Label>
                  <Input
                    id="description"
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    placeholder="Descrição adicional (opcional)"
                  />
                </div>

                <div className="flex justify-end gap-2">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => {
                      setIsDialogOpen(false);
                      resetForm();
                    }}
                  >
                    Cancelar
                  </Button>
                  <Button type="submit">
                    {editingLocation ? 'Atualizar' : 'Criar'}
                  </Button>
                </div>
              </form>
            </DialogContent>
          </Dialog>
        </CardHeader>
        <CardContent>
          {hierarchy.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <MapPin className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>Nenhuma localização cadastrada</p>
              <p className="text-sm">Crie localizações para organizar seus componentes</p>
            </div>
          ) : (
            <div className="space-y-2">
              {renderLocationTree(hierarchy)}
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Resumo</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 bg-blue-50 rounded-lg">
              <p className="text-sm text-gray-600">Total de Localizações</p>
              <p className="text-2xl font-bold text-blue-600">{locations.length}</p>
            </div>
            <div className="p-4 bg-green-50 rounded-lg">
              <p className="text-sm text-gray-600">Componentes Armazenados</p>
              <p className="text-2xl font-bold text-green-600">
                {locations.reduce((sum, loc) => sum + (loc.component_count || 0), 0)}
              </p>
            </div>
            <div className="p-4 bg-purple-50 rounded-lg">
              <p className="text-sm text-gray-600">Total de Itens</p>
              <p className="text-2xl font-bold text-purple-600">
                {locations.reduce((sum, loc) => sum + (loc.total_items || 0), 0)}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
