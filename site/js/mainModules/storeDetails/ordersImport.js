import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';



export async function renderOrdersImport(container, store) {


    const settings = await getOrdersImportSettings(store);


    container.innerHTML = `
        <div class="orders-import-container">

            <div class="orders-import-section">
                <h2 class="orders-import-title">Работа с заказами</h2>

                <div class="orders-import-row">
                    <div class="orders-import-field">
                        <label>Дата с которой начнем</label>
                        <input type="date" class="orders-import-input orders-import-input-yesterday" name="none_api">
                    </div>

                    <div class="orders-import-field">
                        <label>Дата на которой закончим</label>
                        <input type="date" class="orders-import-input orders-import-input-today" name="none_api">
                    </div>
                </div>

                <div class="orders-import-checkbox">
                    <input type="checkbox" class="extra-options-input" id="extra-options" name="none_api">
                    <label for="extra-options">Посмотреть дополнительные опции запуска</label>
                </div>

                <button class="orders-import-button orders-import-button_start-import">
                    ЗАПУСТИТЬ ИМПОРТ НОВЫХ ЗАКАЗОВ
                </button>
                
                <p class="orders-import-description">
                    Будут проверены и импортированы новые заказы и создана соответствующие записи.
                    Если вам нужны другие опции — посмотрите дополнительные опции запуска.
                </p>
            </div>

            <div class="orders-import-divider"></div>
            <button class="orders-import-button orders-import-button_start-update">
                ЗАПУСТИТЬ ОБНОВЛЕНИЕ СТАТУСОВ ЗАКАЗОВ (ПОКА НЕ РАБОТАЕТ)
            </button>
            <p class="orders-import-description">
                Будет проведена сверка статусов за выбранный период и при изменении обновлены.
                Если вам нужны другие опции — посмотрите дополнительные опции запуска.
            </p>
            <div class="orders-import-divider"></div>
            <div class="orders-import-toggle-block">
                <div class="orders-import-toggle">
                    <input type="checkbox" name="automatically_import_orders" id="auto-import" ${settings.automatically_import_orders ? 'checked' : ''}>
                    <label for="auto-import">Автоматически импортировать заказы</label>
                </div>
                <span class="orders-import-subtext">
                    Обновление раз в 10 минут, если настроены push-уведомления то около минуты
                </span>
            </div>

            <div class="orders-import-toggle-block orders-import-highlight">
                <div class="orders-import-toggle">
                    <input type="checkbox" name="automatically_update_order_statuses" id="auto-status" ${settings.automatically_update_order_statuses ? 'checked' : ''}>
                    <label for="auto-status">Автоматически обновлять статусы заказов</label>
                </div>
                <span class="orders-import-subtext">
                    Обновление раз в 10 минут, если настроены push-уведомления то около минуты
                </span>
            </div>

            <div class="orders-import-toggle-block">
                <div class="orders-import-toggle">
                    <input type="checkbox" name="change_the_order_shipment_date" id="change-date" ${settings.change_the_order_shipment_date ? 'checked' : ''}>
                    <label for="change-date">
                        Менять дату отгрузки заказа в МоемСкладе при изменении в Ozone
                    </label>
                </div>
                <span class="orders-import-subtext">
                    Обновление раз в 30 минут
                </span>
            </div>

            <div class="orders-import-toggle-block orders-import-highlight">
                <div class="orders-import-toggle">
                    <input type="checkbox" name="change_order_contents_and_split_orders" id="change-date" ${settings.change_order_contents_and_split_orders ? 'checked' : ''}>
                    <label for="change-date">
                        Менять содержимое заказа и разделять заказы в МоемСкладе при изменениях в Озоне
                    </label>
                </div>
                <span class="orders-import-subtext">
                    Обновление раз в 30 минут
                </span>
            </div>

        </div>
        <div class="orders-save-bar hidden">
            <button class="orders-save-btn">Сохранить изменения</button>
            <button class="orders-cancel-btn">Отмена</button>
        </div>
        <div id="ordersMessage" class="export-stocks__message hidden">
            <p class="export-stocks__message-text"></p>
        </div>
    `;
    const inputToday = document.querySelector('.orders-import-input-today');
    const inputYesterday = document.querySelector('.orders-import-input-yesterday');

    const today = new Date();
    const yesterday = new Date();
    yesterday.setDate(today.getDate() - 1);

    function formatDate(date) {
        return date.toISOString().split('T')[0];
    }

    inputYesterday.value = formatDate(yesterday);
    inputToday.value = formatDate(today);

    const saveBar = container.querySelector('.orders-save-bar');

    function collectCurrentSettings() {
        const inputs = container.querySelectorAll('input, select');
        const newSettings = {};

        inputs.forEach(input => {
            if (input.name === 'none_api') return;
            if (input.type === 'checkbox') {
                newSettings[input.name] = input.checked;
            } else {
                newSettings[input.name] = input.value;
            }
        });

        return newSettings;
    }

    const originalSettings = JSON.stringify(collectCurrentSettings());

    function checkChanges() {
        const current = JSON.stringify(collectCurrentSettings());

        if (current !== originalSettings) {
            saveBar.classList.remove('hidden');
        } else {
            saveBar.classList.add('hidden');
        }
    }

    container.addEventListener('input', checkChanges);
    container.addEventListener('change', checkChanges);

    saveBar.querySelector('.orders-save-btn').addEventListener('click', async () => {
        const data = collectCurrentSettings();
        await api.updateOrdersImportSettings(storage.get('access_token'), store.id, data);
        saveBar.classList.add('hidden');
    });

    saveBar.querySelector('.orders-cancel-btn').addEventListener('click', () => {
        renderOrdersImport(container, store);
    });

    
    const btnImport = document.querySelector('.orders-import-button_start-import');
    btnImport.addEventListener('click', async () => {
        btnImport.disabled = true;

        try {
            const result = await startImport(store);
            showOrdersMessage(`Успешно создано ${result.quantity} заказов`);
        } catch (error) {
            showOrdersMessage('Ошибка запуска импорта заказов', 'error');
        } finally {
            btnImport.disabled = false;
        }
    });

    const btnUpdateStatuses = document.querySelector('.orders-import-button_start-update');
    btnUpdateStatuses.addEventListener('click', async () => {
        btnUpdateStatuses.disabled = true;

        try {
            const result = await startUpdateStatusesOrders(store);
            showOrdersMessage(`Успешно создана заявка на обновление статусов у заказов.`);
        } catch (error) {
            showOrdersMessage('Ошибка запуска импорта заказов', 'error');
        } finally {
            btnUpdateStatuses.disabled = false;
        }
    });
}


async function startImport(store) {
    const extraOptionsValue = document.querySelector(".extra-options-input").checked;
    const extraOptions = {};

    extraOptions["extra_options_value"] = extraOptionsValue;

    const inputToday = document.querySelector('.orders-import-input-today');
    const inputYesterday = document.querySelector('.orders-import-input-yesterday');

    extraOptions["start_to"] = inputYesterday.value;
    extraOptions["end_to"] = inputToday.value;

    const token = storage.get('access_token');

    return await api.startImport(token, store.id, extraOptions);
}

async function startUpdateStatusesOrders(store) {
    const token = storage.get('access_token');

    return await api.startUpdateStatusesOrders(token, store.id);
}

function showOrdersMessage(text, type = 'success') {
    const message = document.getElementById('ordersMessage');

    message.querySelector('.export-stocks__message-text').textContent = text;

    message.className = `export-stocks__message export-stocks__message--${type}`;
    message.classList.remove('hidden');

    setTimeout(() => {
        message.classList.add('show');
    }, 10);

    setTimeout(() => {
        message.classList.remove('show');

        setTimeout(() => {
            message.classList.add('hidden');
        }, 300);
    }, 3000);
}

async function getOrdersImportSettings(store){
    const token = storage.get('access_token');
    try {
        const result = await api.getOrdersImportSettings(token, store.id);
        return result
    } catch (error) {
        alert('Ошибка получения настроек.', error);
    }
}
