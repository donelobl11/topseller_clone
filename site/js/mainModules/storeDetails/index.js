import { renderApiTab } from './apiTab.js';
import { renderProductsTab } from './productsTab.js';
import { renderOrdersTab } from './ordersTab.js';
import { initStoreAutosave } from './autosave.js';
import { initTabs } from './tabs.js';

export function renderStoreRightPanel(store) {
    const rightPanel = document.querySelector('.store-right');
    if (!rightPanel) return;

    rightPanel.innerHTML = `
        <div class="store-top-menu">
            <div class="store-top-menu-left">
                <a class="store-tab" data-tab="instruction">ИНСТРУКЦИЯ</a>
                <a class="store-tab active" data-tab="api">API</a>
                <a class="store-tab" data-tab="products">ТОВАРЫ</a>
                <a class="store-tab" data-tab="orders">ЗАКАЗЫ</a>
                <a class="store-tab" data-tab="znak">ЧЕСТНЫЙ ЗНАК</a>
                <a class="store-tab" data-tab="commission">КОМИССИЯ</a>
                <a class="store-tab" data-tab="print">ПЕЧАТАТЬ</a>
                <a class="store-tab" data-tab="console">КОНСОЛЬ</a>
            </div>
        </div>

        <div class="store-content">
            <div class="tab-content" data-tab-content="api">
                <!-- Сюда рендерится форма API -->
            </div>

            <div class="tab-content" data-tab-content="instruction" style="display:none;">
                <p>Контент инструкции для магазина "${store.name}"</p>
            </div>

            <div class="tab-content" data-tab-content="products" style="display:none;">
                <p>Контент товаров</p>
            </div>

            <div class="tab-content" data-tab-content="orders" style="display:none;">
                <p>Контент заказов</p>
            </div>

            <div class="tab-content" data-tab-content="znak" style="display:none;">
                <p>Контент честного знака</p>
            </div>

            <div class="tab-content" data-tab-content="commission" style="display:none;">
                <p>Контент комиссии</p>
            </div>

            <div class="tab-content" data-tab-content="print" style="display:none;">
                <p>Контент печати</p>
            </div>

            <div class="tab-content" data-tab-content="console" style="display:none;">
                <p>Контент консоли</p>
            </div>
        </div>
    `;

    // render pieces
    renderApiTab(store);
    initStoreAutosave(store);
    initTabs(rightPanel, store, {
        renderProductsTab, renderOrdersTab
    });
}
