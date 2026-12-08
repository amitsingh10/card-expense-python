/**
 * API client for interacting with the Expense Tracker Flask backend
 */
const API = {
  async request(url, options = {}) {
    const defaultHeaders = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };

    const config = {
      ...options,
      headers: {
        ...defaultHeaders,
        ...options.headers,
      },
    };

    try {
      const response = await fetch(url, config);
      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        const errorMsg = data.error || data.message || `Request failed (${response.status})`;
        const error = new Error(errorMsg);
        error.status = response.status;
        error.data = data;
        throw error;
      }

      return data;
    } catch (err) {
      console.error(`API Error [${url}]:`, err);
      throw err;
    }
  },

  auth: {
    async register(name, email, password, initialBalance = 0.0) {
      return API.request('/api/auth/register', {
        method: 'POST',
        body: JSON.stringify({ name, email, password, initial_balance: initialBalance }),
      });
    },

    async login(email, password) {
      return API.request('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
    },

    async logout() {
      return API.request('/api/auth/logout', {
        method: 'POST',
      });
    },

    async me() {
      return API.request('/api/auth/me', {
        method: 'GET',
      });
    },

    async updateInitialBalance(initialBalance) {
      return API.request('/api/auth/initial-balance', {
        method: 'PATCH',
        body: JSON.stringify({ initial_balance: initialBalance }),
      });
    },
  },

  categories: {
    async list(type = null) {
      const query = type ? `?type=${encodeURIComponent(type)}` : '';
      return API.request(`/api/categories${query}`, { method: 'GET' });
    },

    async create(categoryData) {
      return API.request('/api/categories', {
        method: 'POST',
        body: JSON.stringify(categoryData),
      });
    },
  },

  transactions: {
    async list(filters = {}) {
      const params = new URLSearchParams();
      if (filters.type) params.append('type', filters.type);
      if (filters.category_id) params.append('category_id', filters.category_id);
      if (filters.card_id) params.append('card_id', filters.card_id);
      if (filters.start_date) params.append('start_date', filters.start_date);
      if (filters.end_date) params.append('end_date', filters.end_date);
      if (filters.search) params.append('search', filters.search);

      const qs = params.toString() ? `?${params.toString()}` : '';
      return API.request(`/api/transactions${qs}`, { method: 'GET' });
    },

    async create(txData) {
      return API.request('/api/transactions', {
        method: 'POST',
        body: JSON.stringify(txData),
      });
    },

    async delete(id) {
      return API.request(`/api/transactions/${id}`, {
        method: 'DELETE',
      });
    },
  },

  cards: {
    async list() {
      return API.request('/api/cards', { method: 'GET' });
    },
    async create(cardData) {
      return API.request('/api/cards', {
        method: 'POST',
        body: JSON.stringify(cardData),
      });
    },
    async get(id) {
      return API.request(`/api/cards/${id}`, { method: 'GET' });
    },
    async delete(id) {
      return API.request(`/api/cards/${id}`, { method: 'DELETE' });
    },
    async cashAdvance(cardId, data) {
      return API.request(`/api/cards/${cardId}/cash-advance`, {
        method: 'POST',
        body: JSON.stringify(data),
      });
    },
  },

  settings: {
    async getTheme() {
      return API.request('/api/settings/theme', { method: 'GET' });
    },
    async adminUpdateTheme(data) {
      return API.request('/api/admin/settings/theme', {
        method: 'PATCH',
        body: JSON.stringify(data),
      });
    },
  },

  summary: {
    async get(period = 'month', startDate = null, endDate = null) {
      const params = new URLSearchParams({ period });
      if (startDate) params.append('start_date', startDate);
      if (endDate) params.append('end_date', endDate);

      return API.request(`/api/summary?${params.toString()}`, { method: 'GET' });
    },
  },

  admin: {
    async metrics() {
      return API.request('/api/admin/metrics', { method: 'GET' });
    },
    async users() {
      return API.request('/api/admin/users', { method: 'GET' });
    },
    async deleteUser(userId) {
      return API.request(`/api/admin/users/${userId}`, { method: 'DELETE' });
    },
    async toggleRole(userId) {
      return API.request(`/api/admin/users/${userId}/role`, { method: 'PATCH' });
    },
  },
};
