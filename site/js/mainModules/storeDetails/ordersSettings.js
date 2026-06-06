import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';




export async function renderOrdersSettings(container, store) {

    const settings = await getOrdersSettings(store);
    const statuses = await getStatusesWh(store);

    container.innerHTML = `
        <div class="orders-settings-container">
            <div class="orders-settings-section">
                <h2 class="orders-settings-section-title">1. Важные настройки</h2>

                <div class="orders-settings-subsection">
                <div class="orders-settings-subsection-title">Обязательные поля</div>
                <div class="orders-settings-subsection-text">
                    Для заказа и документа, таких как Отгрузка, важными полями и другие ОБЯЗАТЕЛЬНЫЕ поля являются Организация, Склад и Контрагент. Если их не заполнить, то заказ или документ не будет создан.
                </div>

                <div class="orders-settings-grid orders-settings-grid-3">
                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Организация</label>
                    <input class="orders-settings-input orders-settings-input_organization" data-organizationHref="${settings.organizationHref}" type="text" name="organization" value="${escapeHtml(settings.organization)}" autocomplete="off">
                    <div class="autocomplete-list_input-organization"></div>
                    <div class="orders-settings-hint">Ваше юридическое лицо. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Контрагент</label>
                    <input class="orders-settings-input orders-settings-input_counterparty" type="text" name="counterparty" data-counterpartyHref="${settings.counterpartyHref}" value="${escapeHtml(settings.counterparty)}" autocomplete="off">
                    <div class="orders-settings-hint">Контрагент по умолчанию. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Склад отгрузки по умолчанию</label>
                    <input class="orders-settings-input orders-settings-input_default_shipment_warehouse" type="text" name="default_shipment_warehouse" data-warehouseHref="${settings.default_shipment_warehouseHref}" value="${escapeHtml(settings.default_shipment_warehouse)}" autocomplete="off">
                    <div class="orders-settings-hint">Склад, с которого будут списываться остатки. Выберите из списка.</div>
                    </div>
                </div>

                <label class="orders-settings-check">
                    <input type="checkbox" name="new_counterparty_new_buyer" ${settings.new_counterparty_new_buyer ? 'checked' : ''}>
                    <span>Новый покупатель — новый контрагент</span>
                </label>
                <div class="orders-settings-hint orders-settings-check-hint">
                    Контрагент будет создан на основе заказа в Ozon, если его нет в базе.
                </div>
                </div>

                <div class="orders-settings-subsection">
                <div class="orders-settings-subsection-title">Необязательные поля</div>

                <div class="orders-settings-grid orders-settings-grid-3">
                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Проект</label>
                    <input class="orders-settings-input orders-settings-input_project" type="text" data-projectHref="${settings.projectHref}" name="project" value="${escapeHtml(settings.project)}" autocomplete="off">
                    <div class="orders-settings-hint">Проект для заказа. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Канал продаж</label>
                    <input class="orders-settings-input orders-settings-input_sales-channel" type="text" name="sales_channel" data-sales_channelHref="${settings.sales_channelHref}" value="${escapeHtml(settings.sales_channel)}" autocomplete="off">
                    <div class="orders-settings-hint">Канал продаж для заказа. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Договор купли-продажи</label>
                    <input class="orders-settings-input" type="text" name="purchase_and_sale_agreement" value="${settings.purchase_and_sale_agreement}">
                    <div class="orders-settings-hint">Договор купли-продажи для заказа. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Счет организации</label>
                    <input class="orders-settings-input" type="text" name="organization_account" value="${settings.organization_account}">
                    <div class="orders-settings-hint">Счет вашего юридического лица. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Счет контрагента</label>
                    <input class="orders-settings-input" type="text" name="counterparty_account" value="${settings.counterparty_account}">
                    <div class="orders-settings-hint">Счет контрагента или маркетплейса. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Сотрудник</label>
                    <input class="orders-settings-input" type="text" name="employee" value="${settings.employee}">
                    <div class="orders-settings-hint">Ответственный сотрудник. Выберите из списка.</div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Отдел сотрудника</label>
                    <input class="orders-settings-input" type="text" name="employee_department" value="${settings.employee_department}">
                    <div class="orders-settings-hint">Отдел сотрудника. Выберите из списка.</div>
                    </div>
                </div>

                <div class="orders-settings-grid orders-settings-grid-2 orders-settings-grid-spaced">
                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Нумерация в заказе покупателя</label>
                    <select id="orderNumbering" name="numbering_in_the_customer_order" class="orders-settings-select">
                        <option value="marketplace">Номер отправления из маркетплейса</option>
                        <option value="moysklad">Сквозная нумерация МоегоСклада</option>
                    </select>
                    <div class="orders-settings-hint">
                        По умолчанию будет создаваться запись с таким номером, как у отправления.
                    </div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Нумерация в документах</label>
                    <select id="orderNumbering2" name="numbering_in_documents" class="orders-settings-select">
                        <option value="marketplace">Номер отправления из маркетплейса</option>
                        <option value="moysklad">Сквозная нумерация МоегоСклада</option>
                    </select>
                    <div class="orders-settings-hint">
                        По умолчанию будет создаваться запись с таким номером, как у отправления.
                    </div>
                    </div>
                </div>

                <div class="orders-settings-grid orders-settings-grid-2 orders-settings-grid-spaced">
                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Цена товаров в заказе покупателя</label>
                    <select id="priceOfGoodsInTheCustomersOrder" name="price_of_goods_in_the_customers_order" class="orders-settings-select">
                        <option value="ozon_seller_price">Цена из заказа Озона (цена продавца)</option>
                        <option value="ozon_selling_price">Цена из заказа Озона (цена реализации)</option>
                        <option value="moysklad1">Цена из МоегоСклада: 1</option>
                        <option value="moysklad2">Цена из МоегоСклада: 2</option>
                        <option value="moysklad3">Цена из МоегоСклада: 3</option>
                        <option value="moysklad4">Цена из МоегоСклада: 4</option>
                    </select>
                    <div class="orders-settings-hint">
                        Цена товаров будет браться из заказа покупателя.
                    </div>
                    </div>

                    <div class="orders-settings-field">
                    <label class="orders-settings-label">Цена товаров в заказе поставщику</label>
                    <select id="priceOfGoodsInThePurchaseOrder" name="price_of_goods_in_the_purchase_order" class="orders-settings-select">
                        <option value="ozon_seller_price">Цена из заказа Озона (цена продавца)</option>
                        <option value="ozon_selling_price">Цена из заказа Озона (цена реализации)</option>
                        <option value="moysklad1">Цена из МоегоСклада: 1</option>
                        <option value="moysklad2">Цена из МоегоСклада: 2</option>
                        <option value="moysklad3">Цена из МоегоСклада: 3</option>
                        <option value="moysklad4">Цена из МоегоСклада: 4</option>
                    </select>
                    <div class="orders-settings-hint">
                        Цена товаров будет браться из заказа поставщику.
                    </div>
                    </div>

                    <div class="orders-settings-price-link-wrap">
                    <a href="#" class="orders-settings-price-link">Обновить список цен</a>
                    </div>
                </div>
                </div>
            </div>

            <div class="orders-settings-section">
                <h2 class="orders-settings-section-title">2. Соответствие статусов заказов между Озоном и МоимСкладом</h2>

                <div class="orders-settings-status-list">
                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Ожидает сборки</div>
                    <div class="orders-settings-status-hint">Посылка еще не собрана на складе.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_awaiting_assembly" value="${settings.ozon_awaiting_assembly}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Ожидает доставки</div>
                    <div class="orders-settings-status-hint">Вы собираете заказ и передаете его на доставку.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_awaiting_delivery" value="${settings.ozon_awaiting_delivery}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Доставляется</div>
                    <div class="orders-settings-status-hint">На пути к заказчику.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_being_delivered" value="${settings.ozon_being_delivered}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Доставлен</div>
                    <div class="orders-settings-status-hint">Заказ доставлен.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_delivered" value="${settings.ozon_delivered}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Спорный</div>
                    <div class="orders-settings-status-hint">Может превратиться в спорный арбитражный случай.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_controversial" value="${settings.ozon_controversial}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Арбитраж</div>
                    <div class="orders-settings-status-hint">Заказ попал в спор.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_arbitration" value="${settings.ozon_arbitration}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Клиентский арбитраж доставки</div>
                    <div class="orders-settings-status-hint">Заказ не был доставлен и отправлен в арбитраж после доставки.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_customer_delivery_arbitrage" value="${settings.ozon_customer_delivery_arbitrage}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Отменён</div>
                    <div class="orders-settings-status-hint">Соответствует отмененному заказу.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_canceled" value="${settings.ozon_canceled}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Отмена в процессе</div>
                    <div class="orders-settings-status-hint">Соответствует отмене заказа до его отгрузки.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_cancelled_in_progress" value="${settings.ozon_cancelled_in_progress}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Отмена / компенсация</div>
                    <div class="orders-settings-status-hint">Соответствует отмененному заказу с компенсацией.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_cancelled_or_compensated" value="${settings.ozon_cancelled_or_compensated}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Возврат</div>
                    <div class="orders-settings-status-hint">Будет привязан как заказ в Озоне в статусе возврат.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_return" value="${settings.ozon_return}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Возвращен</div>
                    <div class="orders-settings-status-hint">Будет привязан как возврат, вернувшийся в точке Озона.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_returned" value="${settings.ozon_returned}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Возвращен для перепродажи на FBO</div>
                    <div class="orders-settings-status-hint">Будет присвоен когда заказу в Озоне будет присвоен статус Возвращен для перепродажи.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_returned_for_resale_to_FBO" value="${settings.ozon_returned_for_resale_to_FBO}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Утилизирован</div>
                    <div class="orders-settings-status-hint">Будет привязан к статусу, если возврат на складе уничтожен.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_disposed_of" value="${settings.ozon_disposed_of}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Возврат после отмены в процессе</div>
                    <div class="orders-settings-status-hint">Будет привязан как заказ к возврату после отмены в процессе.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_returned_after_cancellation_in_progress" value="${settings.ozon_returned_after_cancellation_in_progress}">
                </div>

                <div class="orders-settings-status-row">
                    <div class="orders-settings-status-left">
                    <div class="orders-settings-status-title">Озон. Частичный возврат</div>
                    <div class="orders-settings-status-hint">Будет привязан как заказ с частичным возвратом.</div>
                    </div>
                    <input class="orders-settings-status-input orders-settings-status-input_ozon-status" type="text" name="ozon_partial_refund" value="${settings.ozon_partial_refund}">
                </div>
                </div>
            </div>

            <div class="orders-settings-section">
                <h2 class="orders-settings-section-title">3. Кастомизация складов для отгрузки</h2>

                <div class="orders-settings-subsection-text orders-settings-warehouse-text">
                Если все же не устраивает присвоение всех заказов одного склада по дефолту, то настройте на каждый нужный склад Озона свой МойСклад. Важно! Если заказ поступил со склада, которому не настроен склад, то система будет считать его со склада указанного по дефолту.
                </div>

                <div class="orders-settings-warehouse-actions">
                <button class="orders-settings-warehouse-button">Добавить склад отгрузки</button>
                <a href="#" class="orders-settings-warehouse-link">Получить список складов с Озона</a>
                </div>
            </div>

            <div class="orders-settings-section">
                <h2 class="orders-settings-section-title">4. Специфические настройки</h2>

                <div class="orders-settings-grid orders-settings-grid-4">
                <div class="orders-settings-field">
                    <label class="orders-settings-label">+ часов к дате отгрузки</label>
                    <input class="orders-settings-input" type="text" name="plus_hours_to_the_shipment_date" value="${settings.plus_hours_to_the_shipment_date}">
                    <div class="orders-settings-hint">Добавим часы к дате отгрузки из апи.</div>
                </div>

                <div class="orders-settings-field">
                    <label class="orders-settings-label">Время на сборку</label>
                    <input class="orders-settings-input" type="text" name="assembly_time"  value="${settings.assembly_time}">
                    <div class="orders-settings-hint">Кол-во часов, расчитаем дату отгрузки.</div>
                </div>

                <div class="orders-settings-field">
                    <label class="orders-settings-label">Как поступать с копейками</label>
                    <select name="what_to_do_with_kopecks" class="orders-settings-select">
                    <option >${settings.what_to_do_with_kopecks}</option>
                    </select>
                    <div class="orders-settings-hint">Действует на заказы и документы.</div>
                </div>

                <div class="orders-settings-field">
                    <label class="orders-settings-label">Валюта заказов и документов</label>
                    <select name="currency_of_orders_and_documents" class="orders-settings-select">
                    <option >${settings.currency_of_orders_and_documents}</option>
                    </select>
                    <div class="orders-settings-hint">
                    Если вам нужна валюта, отличная от рубля.
                    </div>
                    <a href="#" class="orders-settings-small-link">Обновить список валют</a>
                </div>
                </div>

                <div class="orders-settings-option-block">
                <div class="orders-settings-option-title">Резерв</div>
                <label class="orders-settings-check">
                    <input type="checkbox" name="reserve" ${settings.reserve ? 'checked' : ''}>
                    <span>Резервировать товар в заказе сразу</span>
                </label>
                <div class="orders-settings-option-text">
                    В заказе будет зарезервировано количество товара, которое не попадет в историю остатков.
                </div>
                </div>

                <div class="orders-settings-option-block">
                <div class="orders-settings-option-title">НДС</div>
                <label class="orders-settings-check">
                    <input type="checkbox" name="VAT" ${settings.VAT ? 'checked' : ''}>
                    <span>Учитывать НДС в заказах</span>
                </label>
                <label class="orders-settings-check orders-settings-check-ml">
                    <input type="checkbox" name="take_VAT_marketplace" ${settings.take_VAT_marketplace ? 'checked' : ''}>
                    <span>Брать НДС из маркетплейса, а не из МоегоСклада</span>
                </label>
                <div class="orders-settings-option-text">
                    Сработает при учитывании НДС для товаров, импорт товаров после сохранения НДС в карточке товара.
                </div>
                </div>

                <div class="orders-settings-option-block">
                <div class="orders-settings-option-title">Учет изменений в заказе</div>
                <label class="orders-settings-check">
                    <input type="checkbox" name="accounting_for_changes_in_order" ${settings.accounting_for_changes_in_order ? 'checked' : ''}>
                    <span>При сохранении документов учитывать изменения заказов в МоемСкладе, внесенные вручную</span>
                </label>
                <div class="orders-settings-option-text">
                    Например, если в заказе в МоемСкладе был изменен товар или склад, то в последующем документ отгрузки и выходной документ будут созданы на основе последних изменений.
                </div>
                </div>

                <div class="orders-settings-option-block">
                <div class="orders-settings-option-title">Серийные номера</div>
                <label class="orders-settings-check">
                    <input type="checkbox" name="serial_numbers" ${settings.serial_numbers ? 'checked' : ''}>
                    <span>Ставить для товаров в отгрузке номер заказа вместо серийных номеров</span>
                </label>
                </div>

                <div class="orders-settings-option-block">
                <div class="orders-settings-option-title">Отфильтровать заказы из выборки</div>
                <label class="orders-settings-check">
                    <input type="checkbox" name="filter_orders_from_the_selection" ${settings.filter_orders_from_the_selection ? 'checked' : ''}>
                    <span>Отфильтровать заказы по складам</span>
                </label>
                <div class="orders-settings-option-text">
                    Если вы хотите добавлять в МойСклад не все заказы из Озона, то можете отфильтровать их по складам у точек заказов со склада напротив которых указаны галочки не будут выгружены в МойСклад.
                </div>
                </div>

                <div class="orders-settings-option-block">
                <div class="orders-settings-option-title">Самовыкупы</div>
                <label class="orders-settings-check">
                    <input type="checkbox" name="self_purchases" ${settings.self_purchases ? 'checked' : ''}>
                    <span>Обрабатывать самовыкупы</span>
                </label>
                <div class="orders-settings-option-text">
                    Заказы созданные с указанными контактными данными и номерами мы пометим как самовыкупы.
                </div>
                </div>
            </div>
        </div>
        <div class="orders-save-bar hidden">
            <button class="orders-save-btn">Сохранить изменения</button>
            <button class="orders-cancel-btn">Отмена</button>
        </div>
    `;

    let select;
    select = document.getElementById('orderNumbering');
    select.value = settings.numbering_in_the_customer_order;
    select = document.getElementById('orderNumbering2');
    select.value = settings.numbering_in_documents;
    select = document.getElementById('priceOfGoodsInTheCustomersOrder');
    select.value = settings.price_of_goods_in_the_customers_order;
    select = document.getElementById('priceOfGoodsInThePurchaseOrder');
    select.value = settings.price_of_goods_in_the_purchase_order;




    const saveBar = container.querySelector('.orders-save-bar');

    function collectCurrentSettings() {
        const inputs = container.querySelectorAll('input, select');
        const newSettings = {};

        inputs.forEach(input => {
            if (input.type === 'checkbox') {
                newSettings[input.name] = input.checked;
            } else if (input.name === 'organization') {
                newSettings.organization = input.value;
                newSettings.organizationHref = input.dataset.organizationHref;
            } else if (input.name === 'counterparty') {
                newSettings.counterparty = input.value;
                newSettings.counterpartyHref = input.dataset.counterpartyHref;
            } else if (input.name === 'default_shipment_warehouse') {
                newSettings.default_shipment_warehouse = input.value;
                newSettings.default_shipment_warehouseHref = input.dataset.warehouseHref;
            } else if (input.name === 'project') {
                newSettings.project = input.value;
                newSettings.projectHref = input.dataset.projectHref;
            } else if (input.name === 'sales_channel') {
                newSettings.sales_channel = input.value;
                newSettings.sales_channelHref = input.dataset.sales_channelHref;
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
        await api.updateOrdersSettings(storage.get('access_token'), store.id, data);
        saveBar.classList.add('hidden');
    });

    saveBar.querySelector('.orders-cancel-btn').addEventListener('click', () => {
        renderOrdersSettings(container, store);
    });
    // ========== АВТОКОМПЛИТ ДЛЯ SALES_CHANNEL ==========
    //<input class="orders-settings-input orders-settings-input_sales-channel" type="text" name="sales_channel" data-sales_channelHref="${settings.sales_channelHref}" value="${escapeHtml(settings.sales_channel)}" autocomplete="off">
    const inputSalesChannel= container.querySelector('.orders-settings-input_sales-channel');
    let sales_channels = [];
    let currentSalesChannelAutocompleteList = null;

    inputSalesChannel.addEventListener('focus', async () => {
        if (sales_channels.length) return;

        try {
            const response = await api.getAllSalesChannels(storage.get('access_token'));
            sales_channels = response.rows;
            showSalesChannelAutocompleteList(inputSalesChannel, sales_channels.slice(0, 5));
        } catch (error) {
            console.error('Ошибка загрузки организаций:', error);
        }
    });

    function showSalesChannelAutocompleteList(input, sales_channelsToShow) {
        const oldList = input.parentNode.querySelector('.autocomplete-list');
        if (oldList) oldList.remove();
        
        if (!sales_channelsToShow || !sales_channelsToShow.length) return;
        
        const list = document.createElement('div');
        list.className = 'autocomplete-list';
        input.parentNode.appendChild(list);
        currentSalesChannelAutocompleteList = list;
        
        sales_channelsToShow.forEach(sales_channel => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.textContent = sales_channel.name;
            
            item.addEventListener('mousedown', (e) => {
                e.preventDefault();
                input.value = sales_channel.name;
                input.dataset.sales_channelHref = sales_channel.meta.href;
                
                const changeEvent = new Event('change', { bubbles: true });
                input.dispatchEvent(changeEvent);
                
                if (list && list.parentNode) list.remove();
                currentSalesChannelAutocompleteList = null;
            });
            
            list.appendChild(item);
        });
    }

    function updateSalesChannelAutocomplete(input) {
        const value = input.value.trim().toLowerCase();
        
        if (!sales_channels.length) return;
        
        if (!value) {
            showSalesChannelAutocompleteList(input, sales_channels.slice(0, 5));
            return;
        }
        
        const filtered = sales_channels
            .filter(sales_channel => sales_channel.name.toLowerCase().includes(value))
            .slice(0, 5);
        
        showSalesChannelAutocompleteList(input, filtered);
    }

    inputSalesChannel.addEventListener('input', function() {
        updateSalesChannelAutocomplete(this);
    });

    inputSalesChannel.addEventListener('blur', () => {
        setTimeout(() => {
            if (currentSalesChannelAutocompleteList) {
                currentSalesChannelAutocompleteList.remove();
                currentSalesChannelAutocompleteList = null;
            }
        }, 200);
    });
    // ========== АВТОКОМПЛИТ ДЛЯ PROJECT ==========
    const inputProject= container.querySelector('.orders-settings-input_project');
    let projects = [];
    let currentProjectAutocompleteList = null;

    inputProject.addEventListener('focus', async () => {
        if (projects.length) return;

        try {
            const response = await api.getAllProjects(storage.get('access_token'));
            projects = response.rows;
            showProjectAutocompleteList(inputProject, projects.slice(0, 5));
        } catch (error) {
            console.error('Ошибка загрузки организаций:', error);
        }
    });

    function showProjectAutocompleteList(input, projectsToShow) {
        const oldList = input.parentNode.querySelector('.autocomplete-list');
        if (oldList) oldList.remove();
        
        if (!projectsToShow || !projectsToShow.length) return;
        
        const list = document.createElement('div');
        list.className = 'autocomplete-list';
        input.parentNode.appendChild(list);
        currentProjectAutocompleteList = list;
        
        projectsToShow.forEach(project => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.textContent = project.name;
            
            item.addEventListener('mousedown', (e) => {
                e.preventDefault();
                input.value = project.name;
                input.dataset.projectHref = project.meta.href;
                
                const changeEvent = new Event('change', { bubbles: true });
                input.dispatchEvent(changeEvent);
                
                if (list && list.parentNode) list.remove();
                currentProjectAutocompleteList = null;
            });
            
            list.appendChild(item);
        });
    }

    function updateProjectAutocomplete(input) {
        const value = input.value.trim().toLowerCase();
        
        if (!projects.length) return;
        
        if (!value) {
            showProjectAutocompleteList(input, projects.slice(0, 5));
            return;
        }
        
        const filtered = projects
            .filter(project => project.name.toLowerCase().includes(value))
            .slice(0, 5);
        
        showProjectAutocompleteList(input, filtered);
    }

    inputProject.addEventListener('input', function() {
        updateProjectAutocomplete(this);
    });

    inputProject.addEventListener('blur', () => {
        setTimeout(() => {
            if (currentProjectAutocompleteList) {
                currentProjectAutocompleteList.remove();
                currentProjectAutocompleteList = null;
            }
        }, 200);
    });

    // ========== АВТОКОМПЛИТ ДЛЯ ОРГАНИЗАЦИИ ==========
    const inputOrganization = container.querySelector('.orders-settings-input_organization');
    let organizations = [];
    let currentOrganizationAutocompleteList = null;

    inputOrganization.addEventListener('focus', async () => {
        if (organizations.length) return;

        try {
            const response = await api.getAllOrganizations(storage.get('access_token'));
            organizations = response.rows;
            showOrganizationAutocompleteList(inputOrganization, organizations.slice(0, 5));
        } catch (error) {
            console.error('Ошибка загрузки организаций:', error);
        }
    });

    function showOrganizationAutocompleteList(input, organizationsToShow) {
        const oldList = input.parentNode.querySelector('.autocomplete-list');
        if (oldList) oldList.remove();
        
        if (!organizationsToShow || !organizationsToShow.length) return;
        
        const list = document.createElement('div');
        list.className = 'autocomplete-list';
        input.parentNode.appendChild(list);
        currentOrganizationAutocompleteList = list;
        
        organizationsToShow.forEach(organization => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.textContent = organization.name;
            
            item.addEventListener('mousedown', (e) => {
                e.preventDefault();
                input.value = organization.name;
                input.dataset.organizationHref = organization.meta.href;
                
                const changeEvent = new Event('change', { bubbles: true });
                input.dispatchEvent(changeEvent);
                
                if (list && list.parentNode) list.remove();
                currentOrganizationAutocompleteList = null;
            });
            
            list.appendChild(item);
        });
    }

    function updateOrganizationAutocomplete(input) {
        const value = input.value.trim().toLowerCase();
        
        if (!organizations.length) return;
        
        if (!value) {
            showOrganizationAutocompleteList(input, organizations.slice(0, 5));
            return;
        }
        
        const filtered = organizations
            .filter(organization => organization.name.toLowerCase().includes(value))
            .slice(0, 5);
        
        showOrganizationAutocompleteList(input, filtered);
    }

    inputOrganization.addEventListener('input', function() {
        updateOrganizationAutocomplete(this);
    });

    inputOrganization.addEventListener('blur', () => {
        setTimeout(() => {
            if (currentOrganizationAutocompleteList) {
                currentOrganizationAutocompleteList.remove();
                currentOrganizationAutocompleteList = null;
            }
        }, 200);
    });

    // ========== АВТОКОМПЛИТ ДЛЯ СКЛАДА ==========
    const inputDefaultWarehouse = container.querySelector('.orders-settings-input_default_shipment_warehouse');
    let warehouses = [];
    let currentWarehouseAutocompleteList = null;

    inputDefaultWarehouse.addEventListener('focus', async () => {
        if (warehouses.length) return;

        try {
            const response = await api.getAllWarehouses(storage.get('access_token'));
            warehouses = response.rows;
            showWarehouseAutocompleteList(inputDefaultWarehouse, warehouses.slice(0, 5));
        } catch (error) {
            console.error('Ошибка загрузки складов:', error);
        }
    });

    function showWarehouseAutocompleteList(input, warehousesToShow) {
        const oldList = input.parentNode.querySelector('.autocomplete-list');
        if (oldList) oldList.remove();
        
        if (!warehousesToShow || !warehousesToShow.length) return;
        
        const list = document.createElement('div');
        list.className = 'autocomplete-list';
        input.parentNode.appendChild(list);
        currentWarehouseAutocompleteList = list;
        
        warehousesToShow.forEach(warehouse => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.textContent = warehouse.name;
            
            item.addEventListener('mousedown', (e) => {
                e.preventDefault();
                input.value = warehouse.name;
                input.dataset.warehouseHref = warehouse.meta.href;
                
                const changeEvent = new Event('change', { bubbles: true });
                input.dispatchEvent(changeEvent);
                
                if (list && list.parentNode) list.remove();
                currentWarehouseAutocompleteList = null;
            });
            
            list.appendChild(item);
        });
    }

    function updateWarehouseAutocomplete(input) {
        const value = input.value.trim().toLowerCase();
        
        if (!warehouses.length) return;
        
        if (!value) {
            showWarehouseAutocompleteList(input, warehouses.slice(0, 5));
            return;
        }
        
        const filtered = warehouses
            .filter(warehouse => warehouse.name.toLowerCase().includes(value))
            .slice(0, 5);
        
        showWarehouseAutocompleteList(input, filtered);
    }

    inputDefaultWarehouse.addEventListener('input', function() {
        updateWarehouseAutocomplete(this);
    });

    inputDefaultWarehouse.addEventListener('blur', () => {
        setTimeout(() => {
            if (currentWarehouseAutocompleteList) {
                currentWarehouseAutocompleteList.remove();
                currentWarehouseAutocompleteList = null;
            }
        }, 200);
    });

    // ========== АВТОКОМПЛИТ ДЛЯ КОНТРАГЕНТА ==========
    const inputCounterparty = container.querySelector('.orders-settings-input_counterparty');
    let counterpartyDebounceTimeout;
    let currentCounterpartyAutocompleteList = null;

    function removeCounterpartyAutocompleteList() {
        if (currentCounterpartyAutocompleteList) {
            currentCounterpartyAutocompleteList.remove();
            currentCounterpartyAutocompleteList = null;
        }
    }

    function showCounterpartyAutocompleteList(input, counterparties) {
        removeCounterpartyAutocompleteList();
        
        if (!counterparties || !counterparties.length) return;
        
        const list = document.createElement('div');
        list.className = 'autocomplete-list';
        input.parentNode.appendChild(list);
        currentCounterpartyAutocompleteList = list;
        
        counterparties.forEach(counterparty => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.textContent = counterparty.name;
            
            item.addEventListener('mousedown', (e) => {
                e.preventDefault();
                input.value = counterparty.name;
                input.dataset.counterpartyHref = counterparty.meta.href;
                
                const changeEvent = new Event('change', { bubbles: true });
                input.dispatchEvent(changeEvent);
                
                removeCounterpartyAutocompleteList();
            });
            
            list.appendChild(item);
        });
    }

    async function searchCounterparties(searchValue) {
        const data = { name: searchValue };
        const token = storage.get('access_token');
        
        try {
            const result = await api.getAgents(token, data);
            return result.rows || result;
        } catch (error) {
            console.error('Ошибка получения контрагентов:', error);
            return [];
        }
    }

    inputCounterparty.addEventListener('input', (event) => {
        const value = event.target.value.trim();
        
        clearTimeout(counterpartyDebounceTimeout);
        
        if (!value) {
            removeCounterpartyAutocompleteList();
            return;
        }
        
        counterpartyDebounceTimeout = setTimeout(async () => {
            const counterparties = await searchCounterparties(value);
            showCounterpartyAutocompleteList(inputCounterparty, counterparties);
        }, 300);
    });

    inputCounterparty.addEventListener('blur', () => {
        setTimeout(removeCounterpartyAutocompleteList, 200);
    });

    // ========== ГЛОБАЛЬНЫЙ ОБРАБОТЧИК ДЛЯ ЗАКРЫТИЯ ВСЕХ СПИСКОВ ==========
    document.addEventListener('click', (event) => {
        // Закрываем список контрагента
        if (!inputCounterparty.contains(event.target) && 
            !currentCounterpartyAutocompleteList?.contains(event.target)) {
            removeCounterpartyAutocompleteList();
        }
        
        // Закрываем список организации
        if (!inputOrganization.contains(event.target) && 
            !currentOrganizationAutocompleteList?.contains(event.target)) {
            if (currentOrganizationAutocompleteList) {
                currentOrganizationAutocompleteList.remove();
                currentOrganizationAutocompleteList = null;
            }
        }
        
        // Закрываем список склада
        if (!inputDefaultWarehouse.contains(event.target) && 
            !currentWarehouseAutocompleteList?.contains(event.target)) {
            if (currentWarehouseAutocompleteList) {
                currentWarehouseAutocompleteList.remove();
                currentWarehouseAutocompleteList = null;
            }
        }

        // Закрываем список project
        if (!inputProject.contains(event.target) && 
            !currentProjectAutocompleteList?.contains(event.target)) {
            if (currentProjectAutocompleteList) {
                currentProjectAutocompleteList.remove();
                currentProjectAutocompleteList = null;
            }
        }

        // Закрываем список sales_channel
        if (!inputSalesChannel.contains(event.target) && 
            !currentSalesChannelAutocompleteList?.contains(event.target)) {
            if (currentSalesChannelAutocompleteList) {
                currentSalesChannelAutocompleteList.remove();
                currentSalesChannelAutocompleteList = null;
            }
        }
    });

    const statusInputs = container.querySelectorAll('.orders-settings-status-input_ozon-status');
    // ========== АВТОКОМПЛИТ ДЛЯ СТАТУСОВ ==========
    let currentStatusAutocompleteList = null;

    function removeStatusAutocompleteList() {
        if (currentStatusAutocompleteList) {
            currentStatusAutocompleteList.remove();
            currentStatusAutocompleteList = null;
        }
    }
    
    function showStatusAutocompleteList(input, statusesToShow) {
        removeStatusAutocompleteList();

        if (!statusesToShow.length) return;

        const list = document.createElement('div');
        list.className = 'autocomplete-list-status';
        input.parentNode.appendChild(list);
        currentStatusAutocompleteList = list;

        statusesToShow.forEach(status => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item-status';
            item.textContent = status.name;

            item.addEventListener('mousedown', (e) => {
                e.preventDefault();
                input.value = status.name;

                const changeEvent = new Event('change', { bubbles: true });
                input.dispatchEvent(changeEvent);

                removeStatusAutocompleteList();
            });

            list.appendChild(item);
        });
    }

    function updateStatusAutocomplete(input) {
        const value = input.value.toLowerCase();

        const filtered = !value
            ? statuses.slice(0, 5)
            : statuses
                .filter(s => s.name.toLowerCase().includes(value))
                .slice(0, 5);

        showStatusAutocompleteList(input, filtered);
    }

    // навешиваем на все инпуты
    statusInputs.forEach(input => {
        input.addEventListener('focus', () => {
            showStatusAutocompleteList(input, statuses.slice(0, 5));
        });

        input.addEventListener('input', function () {
            updateStatusAutocomplete(this);
        });

    });

    document.addEventListener('click', (event) => {
        const target = event.target;

        // если нет списка — ничего не делаем
        if (!currentStatusAutocompleteList) return;

        const isClickInsideInput = [...statusInputs].some(input => input.contains(target));
        const isClickInsideList = currentStatusAutocompleteList.contains(target);

        if (!isClickInsideInput && !isClickInsideList) {
            removeStatusAutocompleteList();
        }
    });

}

async function getOrdersSettings(store) {
    const token = storage.get('access_token');
    try {
        const result = await api.getOrdersSettings(token, store.id);
        return result;
    } catch (error) {
        console.error('Ошибка получения настроек:', error);
        alert('Ошибка получения настроек.');
        return {};
    }
}


async function getStatusesWh() {
    const token = storage.get('access_token');
    try {
        const result = await api.getStatusesWh(token);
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