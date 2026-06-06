class API {
    constructor() {
        this.baseUrl = 'http://127.0.0.1:8003';
    }

    /* =========================
       ВНУТРЕННИЙ МЕТОД ЗАПРОСА
       ========================= */
    async _request(endpoint, { method = 'GET', data = null, headers = {} } = {}) {
        const url = `${this.baseUrl}${endpoint.startsWith('/') ? '' : '/'}${endpoint}`;
        const config = {
            method,
            headers: {
                'Content-Type': 'application/json',
                ...headers,
            },
            credentials: 'include',
        };

        if (data) config.body = JSON.stringify(data);

        const response = await fetch(url, config);

        // ===== ОБРАБОТКА 204 =====
        if (response.status === 204) return true; // возвращаем true для успешного удаления

        let body;
        const contentType = response.headers.get('content-type');

        if (contentType && contentType.includes('application/json')) {
            body = await response.json();
        } else {
            body = await response.text();
        }

        if (!response.ok) {
            const message =
                body?.detail ||
                body?.message ||
                body ||
                `HTTP ${response.status}`;
            const error = new Error(message);
            error.status = response.status;
            error.body = body;
            throw error;
        }

        return body;
    }

    /* =========================
       ПУБЛИЧНЫЕ МЕТОДЫ API
       ========================= */

    async checkConnection() {
        return this._request('/api/v1/auth/check-connection', {
            method: 'GET',
        });
    }
    async login({ login, password }) {
        return this._request('/api/v1/auth/login', {
            method: 'POST',
            data: { login, password },
        });
    }
    async getAllStores(token) {
        return this._request('/api/v1/stores/all', {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
    async createNewStore(token) {
        return this._request('/api/v1/stores/create', {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
    async toggleStoreActive(token, shopId, isActive) {
        return this._request(`/api/v1/stores/toggle-active/${shopId}?is_active=${isActive}`, {
            method: 'PATCH',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
    async updateStore(token, shopId, data) {
        return this._request(`/api/v1/stores/${shopId}`, {
            method: 'PATCH',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data   // ✅ вместо body
        });
    }
    async deleteStore(token, shopId) {
        return this._request(`/api/v1/stores/${shopId}`, {
            method: 'DELETE',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    // ORDERS-SETTINGS-API-ROUTES

    async getOrdersSettings(token, shopId) {
        return this._request(`/api/v1/orders/${shopId}/get-orders-settings`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async updateOrdersSettings(token, shopId, data) {
        return this._request(`/api/v1/orders/${shopId}/update-orders-settings`, {
            method: 'PUT',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data // ВАЖНО
        });
    }

    async getOrdersImportSettings(token, shopId) {
        return this._request(`/api/v1/orders/${shopId}/get-orders-import-settings`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async getStocksExportSettings(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/get-settings-export-stocks`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
    async updateExportStocksSettings(token, shopId, data) {
        return this._request(`/api/v1/products_routes/${shopId}/update-settings-export-stocks`, {
            method: 'PUT',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data // ВАЖНО
        });
    }

    async exportStocks(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/export-stocks`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
        });
    }

    async getAllWh(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/all-wh`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
        });
    }

    async getPricesExportSettings(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/get-settings-export-prices`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async updateExportPricesSettings(token, shopId,  data) {
        return this._request(`/api/v1/products_routes/${shopId}/update-settings-export-prices`, {
            method: 'PUT',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data // ВАЖНО
        });
    }

    async exportPrices(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/export-prices`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
        });
    }

    async getConnectionsSettings(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/get-settings-connections`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async updateConnectionsSettings(token, shopId,  data) {
        return this._request(`/api/v1/products_routes/${shopId}/update-settings-connections`, {
            method: 'PUT',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data // ВАЖНО
        });
    }

    async recreateTable(token, shopId) {
        return this._request(`/api/v1/products_routes/${shopId}/recreate-connections-table`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
        });
    }

    async getAllOrganizations(token) {
        return this._request(`/api/v1/orders/get-all-organizations`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async getAllWarehouses(token) {
        return this._request(`/api/v1/orders/get-all-warehouses`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async getAllProjects(token) {
        return this._request(`/api/v1/orders/get-all-projects`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }

    async getAllSalesChannels(token) {
        return this._request(`/api/v1/orders/get-all-sales_channels`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
    
    async getStatusesWh(token) {
        return this._request(`/api/v1/orders/get-all-statuses`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
    async getAgents(token, data) {
        return this._request(`/api/v1/orders/get-all-counterparties`, {
            method: 'POST',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data
        });
    }

    async updateOrdersImportSettings(token, shopId, data) {
        return this._request(`/api/v1/orders/${shopId}/update-orders-import-settings`, {
            method: 'PUT',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data // ВАЖНО
        });
    }

    async startImport(token, shopId, data){
        return this._request(`/api/v1/orders/${shopId}/start-orders-import`, {
            method: 'POST',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            data: data // ВАЖНО
        });
    }

    async startUpdateStatusesOrders(token, shopId){
        return this._request(`/api/v1/orders/${shopId}/start-update-statuses-orders`, {
            method: 'GET',
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
    }
}

/* =========================
   ЭКСПОРТИРУЕМ ГОТОВЫЙ ЭКЗЕМПЛЯР
   ========================= */

const api = new API();
export default api;
