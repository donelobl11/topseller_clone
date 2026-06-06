
import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';

export async function renderProductsLinks(container, store) {

    const settings = await getConnectionsSettings(store);

    container.innerHTML = `
        <div class="products-links">

            <h3 class="links-title">
                Товары, которые видит приложение
            </h3>

            <p class="links-description">
                Только если товар есть в таблице и связан с товаром МойСклад,
                по нему выгружаются остатки, цены и заказы с его участием будут
                добавлены в МойСклад.
            </p>

            <p class="links-description">
                Пересоздавать только по необходимости — если добавили товары
                вручную в МойСклад и нужно их связать с Ozon.
            </p>

            <div class="links-options">
                <label class="checkbox">
                    <input type="checkbox" name="get_product_data_from_ozon" ${settings.get_product_data_from_ozon ? 'checked' : ''}>
                    <span>Получить данные о товарах из Ozon</span>
                </label>

                <label class="checkbox">
                    <input type="checkbox" name="link_recreate_only_specific_products" ${settings.link_recreate_only_specific_products ? 'checked' : ''}>
                    <span>Связать/пересоздать только конкретные товары</span>
                </label>

                <label class="checkbox">
                    <input type="checkbox" name="check_only_new_products" ${settings.check_only_new_products ? 'checked' : ''}>
                    <span>Проверить только новые товары</span>
                </label>
            </div>

            <button id="recreateTable" class="btn btn-primary">
                ПЕРЕСОЗДАТЬ ТАБЛИЦУ
            </button>

            <div class="links-warning">
                <label class="checkbox">
                    <input type="checkbox" name="dont_want_to_use_product_links" ${settings.dont_want_to_use_product_links ? 'checked' : ''}>
                    <span>Не хочу использовать связи товаров</span>
                </label>

                <p class="warning-text">
                    Без связей у вас не будут работать экспорт/импорт остатков,
                    экспорт цен, глобальный импорт/обновление товаров.
                </p>
            </div>

            <div class="links-settings">
                <h4>Настройки для связи товаров</h4>

                <div class="settings-row">
                    <div class="settings-col">
                        <label>Ozon</label>
                        <select name="settings_for_linking_products_ozon" id="ozonConnAtr">
                            <option>УеАртикул</option>
                            <option>Артикул</option>
                        </select>
                    </div>

                    <div class="settings-col">
                        <label>МойСклад</label>
                        <select name="settings_for_linking_products_ms" id="msConnAtr">
                            <option>УеКод</option>
                            <option>Код</option>
                        </select>
                    </div>
                </div>

                <div class="settings-options">
                    <label class="checkbox">
                        <input type="checkbox" name="i_use_product_sets" ${settings.i_use_product_sets ? 'checked' : ''}>
                        <span>Я использую комплекты товаров</span>
                    </label>

                    <label class="checkbox">
                        <input type="checkbox" name="i_use_packaging_in_products" ${settings.i_use_packaging_in_products ? 'checked' : ''}>
                        <span>Я использую упаковки в товарах</span>
                    </label>

                    <label class="checkbox">
                        <input type="checkbox" name="add_archived_products_to_the_link_table" ${settings.add_archived_products_to_the_link_table ? 'checked' : ''}>
                        <span>Добавлять в таблицу связи архивные товары</span>
                    </label>
                </div>
            </div>

            <div class="links-extra">
                <h4>Нарушение связей</h4>
                <label class="checkbox">
                    <input type="checkbox" name="do_not_link_products" ${settings.do_not_link_products ? 'checked' : ''}>
                    <span>Не связывать товары</span>
                </label>
            </div>

            <div class="links-extra">
                <h4>Множественность артикулов</h4>
                <label class="checkbox">
                    <input type="checkbox" name="use_multiple_articles" ${settings.use_multiple_articles ? 'checked' : ''}>
                    <span>Использовать множественность артикулов</span>
                </label>
            </div>

        </div>
        <div class="orders-save-bar hidden">
            <button class="orders-save-btn">Сохранить изменения</button>
            <button class="orders-cancel-btn">Отмена</button>
        </div>
    `;

    let select;
    select = document.getElementById('msConnAtr');
    select.value = settings.settings_for_linking_products_ms;
    select = document.getElementById('ozonConnAtr');
    select.value = settings.settings_for_linking_products_ozon;

    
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
        await api.updateConnectionsSettings(storage.get('access_token'), store.id, data);
        saveBar.classList.add('hidden');
    });

    saveBar.querySelector('.orders-cancel-btn').addEventListener('click', () => {
        renderProductsLinks(container, store);
    });
    const recreateTableBtn = document.getElementById('recreateTable');
    recreateTableBtn.addEventListener('click', () => {
        recreateTable(store);
    });
}


async function getConnectionsSettings(store) {
    const token = storage.get('access_token');
    try {
        const result = await api.getConnectionsSettings(token, store.id);
        return result;
    } catch (error) {
        console.error('Ошибка получения настроек:', error);
        alert('Ошибка получения настроек.');
        return {};
    }
}

async function recreateTable(store) {
    const token = storage.get('access_token');
    try {
        const result = await api.recreateTable(token, store.id);
        return result;
    } catch (error) {
        console.error('Ошибка получения настроек:', error);
        alert('Ошибка получения настроек.');
        return {};
    }
}