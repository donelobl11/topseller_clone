import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';

export async function renderProductsExportStock(container, store) {
    let warehousesCache = null;
    const settings = await getStocksExportSettings(store);

    container.innerHTML = `
        <div class="export-stocks">
            <h2 class="export-stocks__title">
                Экспортировать остатки из МоегоСклада в Ozon
            </h2>
            <p class="export-stocks__description">
                Вернуть остатки взад-назад не получится, если у вас не корректные остатки в МоемСкладе, то точно такие же будут в Озоне.
                Чтобы выгрузить остаток больше какого то числа, укажите его в Больше чем, меньше этого числа остатки зануляться. Если занулять не нужно, просто не указывайте число.
            </p>
            <div class="export-stocks__form">
                <div class="export-stocks__field">
                    <label class="export-stocks__label">Выгружать больше чем</label>
                    <input type="text" class="export-stocks_input">
                </div>
                <label><input type="checkbox" name="filter_remaining_stock_by_price" ${settings.filter_remaining_stock_by_price ? 'checked' : ''}> Отфильтровывать остатки по цене</label>
                <button id="exportStocks" class="export-stocks__button">
                    Экспортировать
                </button>

            </div>
            <div class="export-stocks-settings">

                <h3 class="export-stocks-settings__title">
                    Настройки для экспорта
                </h3>
                <p class="export-stocks__description">
                    Настройки действительны и для ручной и для автоматической выгрузки.
                </p>
                <div class="export-stocks-settings__grid">

                    <div class="export-stocks__field">
                        <label class="export-stocks__label">
                            Выгружать как остаток
                        </label>

                        <select  name="unload_as_remainder" id="unload_as_remainder" class="export-stocks__select">
                            <option>Доступно (quantity) учитывает резерв и ожидания</option>
                            <option>2Доступно (quantity) учитывает резерв и ожидания</option>
                            <option>3Доступно (quantity) учитывает резерв и ожидания</option>
                        </select>
                        <p>
                            Какое значение из МоегоСклада брать.
                        </p>
                        
                    </div>

                    <div class="export-stocks__field">
                        <label class="export-stocks__label">
                            Если товар не привязан
                        </label>

                        <select name="if_the_product_is_not_linked" id="if_the_product_is_not_linked" class="export-stocks__select">
                            <option>Ставить ноль таким товарам в расчетах</option>
                            <option>2Доступно (quantity) учитывает резерв и ожидания</option>
                            <option>3Доступно (quantity) учитывает резерв и ожидания</option>
                        </select>

                        <p>
                            Если товара нет в МоемСкладе, но есть в Озоне.
                        </p>
                    </div>

                    <div class="export-stocks__field">
                        <label class="export-stocks__label">
                            Если у товара остаток ноль
                        </label>

                        <select name="if_the_product_has_zero_remaining_stock" id="if_the_product_has_zero_remaining_stock" class="export-stocks__select">
                            <option>Пусть выгрузится нулевой остаток на Озон</option>
                            <option>Всегда</option>
                            <option>2Доступно (quantity) учитывает резерв и ожидания</option>
                            <option>3Доступно (quantity) учитывает резерв и ожидания</option>
                        </select>

                    </div>

                </div>

            </div>



            <div class="export-stocks-warehouses">

                <div class="export-stocks-warehouses__header">

                    <h3 class="export-stocks-warehouses__title">
                        Настройки складов
                    </h3>
                    <p class="export-stocks__description">
                        Вернуть остатки взад-назад не получится, если у вас не корректные остатки в МоемСкладе, то точно такие же будут в Озоне.
                        Чтобы выгрузить остаток больше какого то числа, укажите его в Больше чем, меньше этого числа остатки зануляться. Если занулять не нужно, просто не указывайте число.
                    </p>
                    <button id="addNewWarehouseBtn" class="export-stocks-warehouses__button">
                        Добавить новый склад
                    </button>

                </div>



                <div class="export-stocks-table">

                    <div class="export-stocks-table__header">

                        <div>Склад МойСклад</div>
                        <div>Склад Ozon</div>
                        <div>Дни</div>
                        <div></div>

                    </div>


                    <div class="export-stocks-table__row">

                        <div>
                            <input class="export-stocks__input ozon_wh" type="text">
                        </div>

                        <div>
                            <input class="export-stocks__input ms_wh" type="text" >
                        </div>

                        <div class="export-stocks-table__days" >

                            <label><input type="checkbox" class="weekday"> Пн</label>
                            <label><input type="checkbox" class="weekday"> Вт</label>
                            <label><input type="checkbox" class="weekday"> Ср</label>
                            <label><input type="checkbox" class="weekday"> Чт</label>
                            <label><input type="checkbox" class="weekday"> Пт</label>
                            <label><input type="checkbox" class="weekday"> Сб</label>
                            <label><input type="checkbox" class="weekday"> Вс</label>

                        </div>

                        <div>
                            <button class="export-stocks-table__delete">
                                ✕
                            </button>
                        </div>

                    </div>
                    
                    
                </div>

            </div>



            <div class="export-stocks-auto">

                <h3 class="export-stocks-auto__title">
                    Автоматическое дельта-обновление остатков
                </h3>
                <p class="export-stocks-auto__description">
                    Если вам требуется постоянно выгружать свежие остатки в Озон.
                </p>

                <label class="export-stocks__switch">
                    <input type="checkbox"  name="automatically_export_inventory_balances_for_products" ${settings.automatically_export_inventory_balances_for_products ? 'checked' : ''}>
                    <span></span>
                    <p>
                        Автоматически экспортировать остатки для товаров
                    </p> 
                </label>

                <p class="export-stocks-auto__description">
                    В течение дня выгружаются только те товары,
                    у которых изменился остаток.
                </p>

                <div class="export-stocks-auto__form">

                    <div class="export-stocks__field">

                        <label class="export-stocks__label">
                            Выгружать больше чем
                        </label>

                        <input class="export-stocks__input" type="text">
                        <p class="export-stocks-auto__description">
                            Выгрузить если остаток больше числа.
                        </p>
                    </div>

                    <div class="export-stocks__field">

                        <label class="export-stocks__label">
                            Защита от парсеров
                        </label>

                        <input class="export-stocks__input" type="text">
                        <p class="export-stocks-auto__description">
                            Проставьте пороги для значений остатков через запятую. 2,5,10
                        </p>
                    </div>
                    
                </div>
                <label><input type="checkbox"> Отфильтровывать остатки по цене</label>
            </div>
        </div>
        <div class="orders-save-bar hidden">
            <button class="orders-save-btn">Сохранить изменения</button>
            <button class="orders-cancel-btn">Отмена</button>
        </div>
        <div id="exportMessage" class="export-stocks__message hidden">
            <p class="export-stocks__message-text"></p>
        </div>
    `;

    let select;
    select = document.getElementById('unload_as_remainder');
    select.value = settings.unload_as_remainder;
    select = document.getElementById('if_the_product_is_not_linked');
    select.value = settings.if_the_product_is_not_linked;
    select = document.getElementById('if_the_product_has_zero_remaining_stock');
    select.value = settings.if_the_product_has_zero_remaining_stock;

    const saveBar = container.querySelector('.orders-save-bar');
    function collectCurrentSettings() {
        const inputs = container.querySelectorAll('input, select');
        const newSettings = {};

        inputs.forEach(input => {

            if (!input.name) return;

            if (input.type === 'checkbox') {
                newSettings[input.name] = input.checked;
            } else {
                newSettings[input.name] = input.value;
            }
        });
        newSettings.settings_warehouses = collectWarehouses();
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
        await api.updateExportStocksSettings(storage.get('access_token'), store.id, data);
        saveBar.classList.add('hidden');
    });

    saveBar.querySelector('.orders-cancel-btn').addEventListener('click', () => {
        renderProductsExportStock(container, store);
    });

    const exportStocksBtn = document.getElementById('exportStocks');
    exportStocksBtn.addEventListener('click', async () => {
        exportStocksBtn.disabled = true;

        try {
            await exportStocks(store);
            showMessage('Задача на экспорт остатков успешно создана');
        } catch (error) {
            showMessage('Ошибка создания задачи на экспорт', 'error');
        } finally {
            exportStocksBtn.disabled = false;
        }
    });

    const addNewWarehouseBtn = document.getElementById('addNewWarehouseBtn');
    addNewWarehouseBtn.addEventListener('click', () => {
        addNewWarehouseInput();
    });

    const warehouseTable = container.querySelector('.export-stocks-table');
    function renderWarehouses(settingsWarehouses = {}) {
        // очищаем старые строки (кроме header)
        warehouseTable.querySelectorAll('.export-stocks-table__row').forEach(el => el.remove());

        Object.values(settingsWarehouses).forEach(warehouse => {
            addNewWarehouseInput(warehouse);
        });
    }
    renderWarehouses(settings.settings_warehouses);

    function addNewWarehouseInput(data = {}) {
        const html = `
            <div class="export-stocks-table__row">
                <div class="warehouse-autocomplete">
                    <input class="export-stocks__input ozon_wh" type="text" value="${data.ozon_wh || ''}">
                    <div class="warehouse-autocomplete-list"></div>
                </div>
                <div class="warehouse-autocomplete">
                    <input class="export-stocks__input ms_wh" type="text" value="${data.ms_wh || ''}">
                    <div class="warehouse-autocomplete-list"></div>
                </div>
                <div class="export-stocks-table__days">
                    ${[1,2,3,4,5,6,7].map(d => `
                        <label>
                            <input type="checkbox" class="weekday" value="${d}" 
                            ${data.weekdays
                                ? (data.weekdays.includes(d) ? 'checked' : '')
                                : 'checked'}>
                            ${['Пн','Вт','Ср','Чт','Пт','Сб','Вс'][d-1]}
                        </label>
                    `).join('')}
                </div>
                <div>
                    <button class="export-stocks-table__delete">✕</button>
                </div>
            </div>
        `;

        warehouseTable.insertAdjacentHTML('beforeend', html);
    }

    warehouseTable.addEventListener('click', (e) => {
        if (e.target.classList.contains('export-stocks-table__delete')) {
            e.target.closest('.export-stocks-table__row').remove();
            checkChanges();
        }
    });

    warehouseTable.addEventListener('focusin', async (e) => {
        const input = e.target;

        if (
            !input.classList.contains('ozon_wh') &&
            !input.classList.contains('ms_wh')
        ) return;

        if (!warehousesCache) {
            warehousesCache = await loadWarehouses(store);
        }

        const type = input.classList.contains('ozon_wh') ? 'ozon' : 'ms';
        const list = input.parentElement.querySelector('.warehouse-autocomplete-list');

        list.innerHTML = warehousesCache[type]
            .slice(0, 8)
            .map(item => `<div class="warehouse-autocomplete-item">${item}</div>`)
            .join('');
    });

    warehouseTable.addEventListener('focusout', (e) => {
        if (
            e.target.classList.contains('ozon_wh') ||
            e.target.classList.contains('ms_wh')
        ) {
            const list = e.target.parentElement.querySelector('.warehouse-autocomplete-list');

            setTimeout(() => {
                list.innerHTML = '';
            }, 150);
        }
    });

    function collectWarehouses() {
        const rows = container.querySelectorAll('.export-stocks-table__row');
        const result = {};

        rows.forEach((row, index) => {
            const ms_wh = row.querySelector('.ms_wh').value;
            const ozon_wh = row.querySelector('.ozon_wh').value;

            const weekdays = Array.from(row.querySelectorAll('.weekday:checked'))
                .map(cb => Number(cb.value));

            result[`record_${index + 1}`] = {
                ms_wh,
                ozon_wh,
                weekdays
            };
        });

        return result;
    }

    warehouseTable.addEventListener('input', async (e) => {
        const input = e.target;

        if (
            !input.classList.contains('ozon_wh') &&
            !input.classList.contains('ms_wh')
        ) return;

        if (!warehousesCache) {
            warehousesCache = await loadWarehouses(store);
        }

        const data = warehousesCache;

        const type = input.classList.contains('ozon_wh') ? 'ozon' : 'ms';
        const list = input.parentElement.querySelector('.warehouse-autocomplete-list');

        const value = input.value.toLowerCase();

        const filtered = data[type]
            .filter(item => item.toLowerCase().includes(value))
            .slice(0, 8);

        list.innerHTML = filtered.map(item =>
            `<div class="warehouse-autocomplete-item">${item}</div>`
        ).join('');
    });

    warehouseTable.addEventListener('click', (e) => {
        if (e.target.classList.contains('warehouse-autocomplete-item')) {
            const list = e.target.parentElement;
            const input = list.parentElement.querySelector('input');

            input.value = e.target.textContent;
            list.innerHTML = '';
            checkChanges();
        }
    });
}


async function getStocksExportSettings(store) {
    const token = storage.get('access_token');
    try {
        const result = await api.getStocksExportSettings(token, store.id);
        return result;
    } catch (error) {
        console.error('Ошибка получения настроек:', error);
        alert('Ошибка получения настроек.');
        return {};
    }
}

async function exportStocks(store) {
    const token = storage.get('access_token');
    return await api.exportStocks(token, store.id);
}

async function loadWarehouses(store) {
    const token = storage.get('access_token');
    return await api.getAllWh(token, store.id);
}

function showMessage(text, type = 'success') {
    const message = document.getElementById('exportMessage');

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