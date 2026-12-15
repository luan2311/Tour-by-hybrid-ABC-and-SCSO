import axios from 'axios';

const BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: BASE_URL,
});

api.interceptors.request.use((config) => {
  const userInfo = localStorage.getItem('userInfo');
  if (userInfo) {
    const token = JSON.parse(userInfo).token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

export const tourService = {
  getTours: async () => { const res = await api.get('/tours'); return res.data; },
  getTourById: async (id) => { const res = await api.get(`/tours/${id}`); return res.data; },
  getProvinces: async () => { const res = await api.get('/tours/provinces'); return res.data; },
  generateTour: async (data) => { const res = await api.post('/tours/generate', data); return res.data; },
  deleteTour: async (id) => { const res = await api.delete(`/tours/${id}`); return res.data; },
  predictTour: async (destination, days) => { const res = await api.post('/predict', { destination, days }); return res.data; }
};

export const authService = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  register: (name, email, password) => api.post('/auth/register', { name, email, password }),
  me: () => api.get('/auth/me'),
};

export const abcToursService = {
  getAll: async () => {
    const res = await api.get('/bsco-tours');
    return res.data;
  },
  getById: async (id) => {
    const res = await api.get(`/bsco-tours/${id}`);
    return res.data;
  },
  getHotels: async (destination) => {
    const res = await api.get('/hotels', { params: { destination } });
    return res.data;
  },
  generate: async (destination, numDays, tourType, requiredPlace, theme, hotelId, hotelName, heroImage) => {
    const normalizedRequiredPlace = Array.isArray(requiredPlace)
      ? requiredPlace
      : (requiredPlace ? [requiredPlace] : []);
    const res = await api.post('/bsco-tours/generate', {
      destination,
      num_days: numDays,
      tourType,
      requiredPlace: normalizedRequiredPlace,
      theme: theme || 'all',
      hotelId: hotelId || null,
      hotelName: hotelName || null,
      hero_image: heroImage || null
    });
    return res.data;
  },
  deleteTour: async (id) => {
    const res = await api.delete(`/bsco-tours/${id}`);
    return res.data;
  },
  getPois: async (destination, theme, query) => {
    const res = await api.get('/pois', { params: { destination, theme, q: query } });
    return res.data;
  },
};

export const bscoToursService = abcToursService;

export default api;
