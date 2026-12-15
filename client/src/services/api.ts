import axios from 'axios';

// Get or generate persistent guest session ID
function getSessionId(): string {
  let sessionId = localStorage.getItem('apex_session_id');
  if (!sessionId) {
    sessionId = 'guest_' + Math.random().toString(36).substring(2, 15) + Date.now().toString(36);
    localStorage.setItem('apex_session_id', sessionId);
  }
  return sessionId;
}

export const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('apex_auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  config.headers['x-session-id'] = getSessionId();
  return config;
});

// Auth API
export const authApi = {
  login: (data: { email: string; password: string }) => api.post('/auth/login', data),
  register: (data: any) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
  updateProfile: (data: any) => api.put('/auth/profile', data),
  addAddress: (data: any) => api.post('/auth/addresses', data),
  deleteAddress: (id: string) => api.delete(`/auth/addresses/${id}`),
};

// Categories API
export const categoryApi = {
  getCategories: () => api.get('/categories'),
  getAllAdmin: () => api.get('/categories/admin/all'),
  getBySlug: (slug: string) => api.get(`/categories/${slug}`),
  create: (data: any) => api.post('/categories', data),
  update: (id: string, data: any) => api.put(`/categories/${id}`, data),
  delete: (id: string) => api.delete(`/categories/${id}`),
};

// Products API
export const productApi = {
  getProducts: (params?: Record<string, any>) => api.get('/products', { params }),
  getFeatured: () => api.get('/products/featured'),
  getBySlug: (slug: string) => api.get(`/products/${slug}`),
  searchAutocomplete: (query: string) => api.get('/products/search/autocomplete', { params: { q: query } }),
  create: (data: any) => api.post('/products', data),
  update: (id: string, data: any) => api.put(`/products/${id}`, data),
  delete: (id: string) => api.delete(`/products/${id}`),
};

// Cart API
export const cartApi = {
  getCart: () => api.get('/cart'),
  addToCart: (data: { productId: string; variantId?: string | null; quantity: number }) =>
    api.post('/cart/items', data),
  updateQuantity: (id: string, quantity: number) => api.put(`/cart/items/${id}`, { quantity }),
  removeItem: (id: string) => api.delete(`/cart/items/${id}`),
  applyCoupon: (code: string) => api.post('/cart/coupon', { code }),
  removeCoupon: () => api.delete('/cart/coupon'),
};

// Orders API
export const orderApi = {
  createOrder: (data: any) => api.post('/orders', data),
  getMyOrders: () => api.get('/orders/my-orders'),
  getById: (id: string) => api.get(`/orders/${id}`),
  trackByNumber: (orderNumber: string) => api.get(`/orders/tracking/${orderNumber}`),
};

// Payment API
export const paymentApi = {
  createRazorpayOrder: (orderId: string) =>
    api.post('/payments/razorpay/create-order', { orderId }),
  verifyPayment: (data: {
    orderId: string;
    razorpay_order_id?: string;
    razorpay_payment_id?: string;
    razorpay_signature?: string;
    isDevTestMode?: boolean;
  }) => api.post('/payments/razorpay/verify', data),
  whopCreateCheckout: (orderId: string) =>
    api.post('/payments/whop/create-checkout', { orderId }),
  whopDirectCheckout: (data: {
    productId: string;
    variantId?: string | null;
    quantity?: number;
    customerName?: string;
    customerEmail?: string;
    customerPhone?: string;
  }) => api.post('/payments/whop/direct-checkout', data),
  whopConfirmReturn: (data: {
    orderId: string;
    paymentId?: string;
    status: 'succeeded' | 'failed' | 'canceled';
    sig?: string;
  }) => api.post('/payments/whop/confirm-return', data),
};

// Digital Delivery API
export const digitalApi = {
  getMyDownloads: () => api.get('/digital/my-downloads'),
};

// Reviews API
export const reviewApi = {
  createReview: (data: any) => api.post('/reviews', data),
};

// Admin API
export const adminApi = {
  getMetrics: () => api.get('/admin/metrics'),
  getOrders: (params?: Record<string, any>) => api.get('/admin/orders', { params }),
  updateOrderStatus: (id: string, data: any) => api.put(`/admin/orders/${id}/status`, data),
  getCustomers: () => api.get('/admin/customers'),
  getCoupons: () => api.get('/admin/coupons'),
  createCoupon: (data: any) => api.post('/admin/coupons', data),
  deleteCoupon: (id: string) => api.delete(`/admin/coupons/${id}`),
  getSettings: () => api.get('/admin/settings'),
  updateSettings: (data: any) => api.put('/admin/settings', data),
};
