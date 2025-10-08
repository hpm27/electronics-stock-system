import React, { useState, useEffect } from 'react';
import { Card, CardContent } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from './ui/dialog';
import { Upload, Link as LinkIcon, X, Star, Image as ImageIcon } from 'lucide-react';
import api from '../services/api';

export default function ImageGallery({ componentId, onImagesChange }) {
  const [images, setImages] = useState([]);
  const [isUploadDialogOpen, setIsUploadDialogOpen] = useState(false);
  const [isUrlDialogOpen, setIsUrlDialogOpen] = useState(false);
  const [imageUrl, setImageUrl] = useState('');
  const [uploading, setUploading] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);

  useEffect(() => {
    if (componentId) {
      loadImages();
    }
  }, [componentId]);

  const loadImages = async () => {
    try {
      const response = await api.get(`/api/images/component/${componentId}`);
      setImages(response.data);
      if (onImagesChange) {
        onImagesChange(response.data);
      }
    } catch (error) {
      console.error('Erro ao carregar imagens:', error);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    // Validar tamanho (10MB)
    if (file.size > 10 * 1024 * 1024) {
      alert('Arquivo muito grande. Máximo 10MB.');
      return;
    }

    // Validar tipo
    if (!file.type.startsWith('image/')) {
      alert('Por favor, selecione uma imagem válida.');
      return;
    }

    setUploading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const uploadResponse = await api.post('/api/images/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      // Adicionar imagem ao componente
      await api.post(`/api/images/component/${componentId}`, {
        filename: uploadResponse.data.filename,
        thumbnail: uploadResponse.data.thumbnail,
        is_primary: images.length === 0, // Primeira imagem é primária
        source: 'upload',
      });

      setIsUploadDialogOpen(false);
      loadImages();
    } catch (error) {
      console.error('Erro ao fazer upload:', error);
      alert('Erro ao fazer upload da imagem');
    } finally {
      setUploading(false);
    }
  };

  const handleUrlSubmit = async (e) => {
    e.preventDefault();
    setUploading(true);

    try {
      // Baixar imagem da URL
      const downloadResponse = await api.post('/api/images/download-from-url', {
        url: imageUrl,
      });

      // Adicionar imagem ao componente
      await api.post(`/api/images/component/${componentId}`, {
        filename: downloadResponse.data.filename,
        thumbnail: downloadResponse.data.thumbnail,
        is_primary: images.length === 0,
        source: 'url',
        original_url: imageUrl,
      });

      setIsUrlDialogOpen(false);
      setImageUrl('');
      loadImages();
    } catch (error) {
      console.error('Erro ao baixar imagem:', error);
      alert(error.response?.data?.error || 'Erro ao baixar imagem da URL');
    } finally {
      setUploading(false);
    }
  };

  const handleSetPrimary = async (imageId) => {
    try {
      await api.put(`/api/images/component/${componentId}/${imageId}/primary`);
      loadImages();
    } catch (error) {
      console.error('Erro ao definir imagem primária:', error);
    }
  };

  const handleDelete = async (imageId) => {
    if (!confirm('Tem certeza que deseja deletar esta imagem?')) {
      return;
    }

    try {
      await api.delete(`/api/images/component/${componentId}/${imageId}`);
      loadImages();
    } catch (error) {
      console.error('Erro ao deletar imagem:', error);
      alert('Erro ao deletar imagem');
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        <Dialog open={isUploadDialogOpen} onOpenChange={setIsUploadDialogOpen}>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsUploadDialogOpen(true)}
          >
            <Upload className="w-4 h-4 mr-2" />
            Upload de Imagem
          </Button>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Upload de Imagem</DialogTitle>
              <DialogDescription>
                Selecione uma imagem do seu computador (máximo 10MB)
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div>
                <Label htmlFor="file-upload">Selecionar Arquivo</Label>
                <Input
                  id="file-upload"
                  type="file"
                  accept="image/*"
                  onChange={handleFileUpload}
                  disabled={uploading}
                />
              </div>
              {uploading && (
                <div className="text-center text-sm text-gray-600">
                  Fazendo upload...
                </div>
              )}
            </div>
          </DialogContent>
        </Dialog>

        <Dialog open={isUrlDialogOpen} onOpenChange={setIsUrlDialogOpen}>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsUrlDialogOpen(true)}
          >
            <LinkIcon className="w-4 h-4 mr-2" />
            Importar de URL
          </Button>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Importar Imagem de URL</DialogTitle>
              <DialogDescription>
                Cole a URL da imagem (ex: da página de compra)
              </DialogDescription>
            </DialogHeader>
            <form onSubmit={handleUrlSubmit} className="space-y-4">
              <div>
                <Label htmlFor="image-url">URL da Imagem</Label>
                <Input
                  id="image-url"
                  type="url"
                  value={imageUrl}
                  onChange={(e) => setImageUrl(e.target.value)}
                  placeholder="https://exemplo.com/imagem.jpg"
                  required
                  disabled={uploading}
                />
              </div>
              <div className="flex justify-end gap-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setIsUrlDialogOpen(false);
                    setImageUrl('');
                  }}
                  disabled={uploading}
                >
                  Cancelar
                </Button>
                <Button type="submit" disabled={uploading}>
                  {uploading ? 'Baixando...' : 'Importar'}
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {images.length === 0 ? (
        <Card>
          <CardContent className="py-8">
            <div className="text-center text-gray-500">
              <ImageIcon className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>Nenhuma imagem adicionada</p>
              <p className="text-sm">Adicione imagens para identificar melhor o componente</p>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {images.map((image) => (
            <Card key={image.id} className="overflow-hidden">
              <div className="relative group">
                <img
                  src={image.thumbnail_url}
                  alt="Componente"
                  className="w-full h-48 object-cover cursor-pointer"
                  onClick={() => setSelectedImage(image)}
                />
                <div className="absolute top-2 right-2 flex gap-1">
                  {image.is_primary && (
                    <div className="bg-yellow-500 text-white p-1 rounded">
                      <Star className="w-4 h-4 fill-current" />
                    </div>
                  )}
                </div>
                <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-all flex items-center justify-center gap-2 opacity-0 group-hover:opacity-100">
                  {!image.is_primary && (
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => handleSetPrimary(image.id)}
                    >
                      <Star className="w-4 h-4" />
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="destructive"
                    onClick={() => handleDelete(image.id)}
                  >
                    <X className="w-4 h-4" />
                  </Button>
                </div>
              </div>
              {image.source === 'url' && (
                <div className="p-2 text-xs text-gray-500 truncate">
                  <LinkIcon className="w-3 h-3 inline mr-1" />
                  Importada
                </div>
              )}
            </Card>
          ))}
        </div>
      )}

      {/* Modal de visualização de imagem */}
      {selectedImage && (
        <Dialog open={!!selectedImage} onOpenChange={() => setSelectedImage(null)}>
          <DialogContent className="max-w-4xl">
            <DialogHeader>
              <DialogTitle>Visualizar Imagem</DialogTitle>
            </DialogHeader>
            <div className="flex items-center justify-center">
              <img
                src={selectedImage.url}
                alt="Componente"
                className="max-w-full max-h-[70vh] object-contain"
              />
            </div>
            {selectedImage.original_url && (
              <div className="text-sm text-gray-600">
                <a
                  href={selectedImage.original_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:underline"
                >
                  Ver imagem original
                </a>
              </div>
            )}
          </DialogContent>
        </Dialog>
      )}
    </div>
  );
}
