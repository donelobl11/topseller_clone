import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';

export async function renderProductsExportPrice(container, store) {

    const settings = await getPricesExportSettings(store);

    container.innerHTML = `
        <div class="export-prices">

            <h2 class="export-prices__title">
                Экспортировать цены из МоегоСклада в Ozon
            </h2>

            <p class="export-prices__description">
                Если вам нужно выгрузить цены на все товары разом — используйте экспорт.
                Если хотите постоянно держать цены в норме, включите автоматические дельта-обновления.
            </p>


            <div class="export-prices__form">

                <div class="export-prices__row">

                    <div class="export-prices__field">
                        <label class="export-prices__label">Цена с учетом скидок</label>
                        <input class="export-prices__input" type="text" name="price_including_discounts" value="${escapeHtml(settings.price_including_discounts)}">
                        <span class="export-prices__hint">
                            Если на товар нет скидок — укажите цену до скидок
                        </span>
                    </div>

                    <div class="export-prices__field">
                        <label class="export-prices__label">Изменить цену</label>
                        <input class="export-prices__input" type="text" name="change_price_price_including_discounts" value="${escapeHtml(settings.change_price_price_including_discounts)}">
                        <span class="export-prices__hint">учитывается — %</span>
                    </div>

                </div>


                <div class="export-prices__row">

                    <div class="export-prices__field">
                        <label class="export-prices__label">Цена до скидок</label>
                        <input class="export-prices__input" type="text" name="price_before_discounts" value="${escapeHtml(settings.price_before_discounts)}">
                        <span class="export-prices__hint">
                            Будет зачеркнута на карточке товара
                        </span>
                    </div>

                    <div class="export-prices__field">
                        <label class="export-prices__label">Изменить цену</label>
                        <input class="export-prices__input" type="text" name="change_price_price_before_discounts" value="${escapeHtml(settings.change_price_price_before_discounts)}">
                        <span class="export-prices__hint">учитывается — %</span>
                    </div>

                </div>


                <div class="export-prices__row">

                    <div class="export-prices__field">
                        <label class="export-prices__label">Цена минимальная</label>
                        <input class="export-prices__input" type="text" name="minimum_price" value="${escapeHtml(settings.minimum_price)}">
                        <span class="export-prices__hint">
                            Минимальная цена товара после применения акций
                        </span>
                    </div>

                    <div class="export-prices__field">
                        <label class="export-prices__label">Изменить цену</label>
                        <input class="export-prices__input" type="text" name="change_price_minimum_price" value="${escapeHtml(settings.change_price_minimum_price)}">
                        <span class="export-prices__hint">учитывается — %</span>
                    </div>

                </div>


                <label class="export-prices__checkbox">
                    <input type="checkbox" name="consider_the_minimum_price_when_adding_to_promotions" ${settings.consider_the_minimum_price_when_adding_to_promotions ? 'checked' : ''}>
                    Учитывать минимальную цену при добавлении в акции
                </label>

                <button id="exportPrices" class="export-prices__button">
                    Экспортировать
                </button>

            </div>



            <div class="export-prices__settings">

                <h3 class="export-prices__settings-title">
                    Настройки для экспорта
                </h3>

                <div class="export-prices__select-field">
                    <label class="export-prices__label">Валюта цен</label>

                    <select name="currency_of_prices" id="currency" class="export-prices__select">
                        <option>—</option>
                        <option>RUB</option>
                        <option>USD</option>
                    </select>

                    <span class="export-prices__hint">
                        Какое значение подставить
                    </span>
                </div>

            </div>



            <div class="export-prices-auto-update">

                <div class="export-prices-auto-update__header">

                    <div class="export-prices-auto-update__toggle">

                        <label class="export-prices__switch">
                            <input type="checkbox" name="automatic_price_updates_for_products" ${settings.automatic_price_updates_for_products ? 'checked' : ''}>
                            <span></span>
                        </label>

                        <span class="export-prices-auto-update__title">
                            Автоматические дельта-обновления цен
                        </span>

                    </div>

                    <p class="export-prices-auto-update__description">
                        Автоматическое обновление цен для товаров
                    </p>

                    <p class="export-prices-auto-update__hint">
                        В течении дня выгружаются только конкретные товары,
                        у которых изменилась цена в МоемСкладе.
                    </p>

                </div>



                <div class="export-prices-auto-update__form">

                    <div class="export-prices__row">

                        <div class="export-prices__field">
                            <label class="export-prices__label">Цена с учетом скидок</label>
                            <input class="export-prices__input" name="automatic_price_including_discounts" value="${escapeHtml(settings.automatic_price_including_discounts)}">
                        </div>

                        <div class="export-prices__field">
                            <label class="export-prices__label">Изменить цену</label>
                            <input class="export-prices__input" name="automatic_change_price_price_including_discounts" value="${escapeHtml(settings.automatic_change_price_price_including_discounts)}">
                            <span class="export-prices__hint">учитывается — %</span>
                        </div>

                    </div>



                    <div class="export-prices__row">

                        <div class="export-prices__field">
                            <label class="export-prices__label">Цена до скидок</label>
                            <input class="export-prices__input" name="automatic_price_before_discounts" value="${escapeHtml(settings.automatic_price_before_discounts)}">
                        </div>

                        <div class="export-prices__field">
                            <label class="export-prices__label">Изменить цену</label>
                            <input class="export-prices__input" name="automatic_change_price_price_before_discounts" value="${escapeHtml(settings.automatic_change_price_price_before_discounts)}">
                            <span class="export-prices__hint">учитывается — %</span>
                        </div>

                    </div>



                    <div class="export-prices__row">

                        <div class="export-prices__field">
                            <label class="export-prices__label">Цена минимальная</label>
                            <input class="export-prices__input" name="automatic_minimum_price" value="${escapeHtml(settings.automatic_minimum_price)}">

                            <span class="export-prices__hint">
                                Минимальная цена товара после применения акций
                            </span>
                        </div>

                        <div class="export-prices__field">
                            <label class="export-prices__label">Изменить цену</label>
                            <input class="export-prices__input" name="automatic_change_price_minimum_price" value="${escapeHtml(settings.automatic_change_price_minimum_price)}">
                            <span class="export-prices__hint">учитывается — %</span>
                        </div>

                    </div>


                    <label class="export-prices__checkbox">
                        <input type="checkbox" name="automatic_consider_the_minimum_price_when_adding_to_promotions" ${settings.automatic_consider_the_minimum_price_when_adding_to_promotions ? 'checked' : ''}>
                        Учитывать минимальную цену при добавлении в акции
                    </label>

                </div>

            </div>


        </div>
        <div class="orders-save-bar hidden">
            <button class="orders-save-btn">Сохранить изменения</button>
            <button class="orders-cancel-btn">Отмена</button>
        </div>
    `;

    let select;
    select = document.getElementById('currency');
    select.value = settings.currency_of_prices;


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
        await api.updateExportPricesSettings(storage.get('access_token'), store.id, data);
        saveBar.classList.add('hidden');
    });

    saveBar.querySelector('.orders-cancel-btn').addEventListener('click', () => {
        renderProductsExportPrice(container, store);
    });

    const exportPricesBtn = document.getElementById('exportPrices');
    exportPricesBtn.addEventListener('click', async () => {
        exportPricesBtn.disabled = true;

        try {
            await exportPrices(store);
        } finally {
            exportPricesBtn.disabled = false;
        }
    });
}



async function getPricesExportSettings(store) {
    const token = storage.get('access_token');
    try {
        const result = await api.getPricesExportSettings(token, store.id);
        return result;
    } catch (error) {
        console.error('Ошибка получения настроек:', error);
        alert('Ошибка получения настроек.');
        return {};
    }
}

function escapeHtml(text) {
    if (!text) return '';
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

async function exportPrices(store) {
    const token = storage.get('access_token');
    try {
        const result = await api.exportPrices(token, store.id);
        return result;
    } catch (error) {
        console.error('Ошибка получения настроек:', error);
        alert('Ошибка получения настроек.');
        return {};
    }
}