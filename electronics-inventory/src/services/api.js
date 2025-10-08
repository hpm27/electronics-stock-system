import axios from 'axios';

// Base URL da API - usar variável de ambiente ou localhost para desenvolvimento
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ===== COMPONENTES =====

export const getComponents = async (filters = {}) => {
  const params = new URLSearchParams();
  if (filters.category) params.append('category', filters.category);
  if (filters.location) params.append('location', filters.location);
  if (filters.search) params.append('search', filters.search);
  if (filters.low_stock) params.append('low_stock', 'true');
  
  const response = await api.get(`/components?${params.toString()}`);
  return response.data;
};

export const getComponent = async (id) => {
  const response = await api.get(`/components/${id}`);
  return response.data;
};

export const createComponent = async (data) => {
  const response = await api.post('/components', data);
  return response.data;
};

export const updateComponent = async (id, data) => {
  const response = await api.put(`/components/${id}`, data);
  return response.data;
};

export const deleteComponent = async (id) => {
  const response = await api.delete(`/components/${id}`);
  return response.data;
};

export const getComponentMovements = async (id) => {
  const response = await api.get(`/components/${id}/movements`);
  return response.data;
};

export const adjustStock = async (id, data) => {
  const response = await api.post(`/components/${id}/adjust`, data);
  return response.data;
};

export const getStats = async () => {
  const response = await api.get('/stats');
  return response.data;
};

// ===== COMPRAS =====

export const getPurchases = async (filters = {}) => {
  const params = new URLSearchParams();
  if (filters.platform) params.append('platform', filters.platform);
  if (filters.status) params.append('status', filters.status);
  
  const response = await api.get(`/purchases?${params.toString()}`);
  return response.data;
};

export const getPurchase = async (id) => {
  const response = await api.get(`/purchases/${id}`);
  return response.data;
};

export const createPurchase = async (data) => {
  const response = await api.post('/purchases', data);
  return response.data;
};

export const addPurchaseToStock = async (id, data) => {
  const response = await api.post(`/purchases/${id}/add-to-stock`, data);
  return response.data;
};

export const ignorePurchase = async (id) => {
  const response = await api.post(`/purchases/${id}/ignore`);
  return response.data;
};

export const syncPurchases = async (platform) => {
  const response = await api.post(`/purchases/sync/${platform}`);
  return response.data;
};

export const bulkImportPurchases = async (purchases) => {
  const response = await api.post('/purchases/bulk-import', { purchases });
  return response.data;
};

// ===== CATEGORIAS =====

export const getCategories = async () => {
  const response = await api.get('/categories');
  return response.data;
};

export const createCategory = async (data) => {
  const response = await api.post('/categories', data);
  return response.data;
};

export const updateCategory = async (id, data) => {
  const response = await api.put(`/categories/${id}`, data);
  return response.data;
};

export const deleteCategory = async (id) => {
  const response = await api.delete(`/categories/${id}`);
  return response.data;
};

// ===== LOCALIZAÇÕES =====

export const getLocations = async () => {
  const response = await api.get('/locations');
  return response.data;
};

export const createLocation = async (data) => {
  const response = await api.post('/locations', data);
  return response.data;
};

export const updateLocation = async (id, data) => {
  const response = await api.put(`/locations/${id}`, data);
  return response.data;
};

export const deleteLocation = async (id) => {
  const response = await api.delete(`/locations/${id}`);
  return response.data;
};

// ===== UPLOADS =====

export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const uploadFromUrl = async (url) => {
  const response = await api.post('/upload-from-url', { url });
  return response.data;
};

export default api;
