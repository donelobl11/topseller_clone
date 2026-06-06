export function renderApiTab(store) {
    const apiContent = document.querySelector('.tab-content[data-tab-content="api"]');
    if (!apiContent) return;

    apiContent.innerHTML = `
    <div class="store-grid">
        <div class="store-block">
            <label>Название магазина</label>
            <input type="text" value="${store.name}" data-field="name">
        </div>

        <div class="store-block">
            <label>Схема работы маркетплейса</label>
            <select data-field="logistic_model">
                <option value="none" ${store.logistic_model === 'none' ? 'selected' : ''}>
                    Не выбран
                </option>
                <option value="fbs" ${store.logistic_model === 'fbs' ? 'selected' : ''}>
                    FBS Чистый
                </option>
                <option value="fbo" ${store.logistic_model === 'fbo' ? 'selected' : ''}>
                    FBO
                </option>
            </select>
        </div>

        <div class="store-block">
            <label>Финансовая схема</label>
            <select>
                <option>Заказы + отгрузки + комиссия</option>
            </select>
        </div>
    </div>

    <div class="store-grid">
        <div class="store-block">
            <label>OZON API key</label>
            <input type="text" value="${store.api_key || ''}" data-field="api_key">
        </div>

        <div class="store-block">
            <label>OZON Client ID</label>
            <input type="text" value="${store.client_id || ''}" data-field="client_id">
        </div>

        <div class="store-block store-danger">
            <button class="store-delete">
                УДАЛИТЬ НОДУ
            </button>
        </div>
    </div>
    `;
}
