

import { renderOrdersSettings } from './ordersSettings.js';
import { renderOrdersImport } from './ordersImport.js';


export function renderOrdersTab(store) {
    const ordersContent = document.querySelector(
        '.tab-content[data-tab-content="orders"]'
    );
    if (!ordersContent) return;

    ordersContent.innerHTML = `
        <div class="orders-top-menu">
            <div class="orders-left">
                <button class="order-tab active" data-subtab="settings">
                    <span class="icon">📊</span> Настройки
                </button>
                <button class="order-tab" data-subtab="cards">
                    <span class="icon">📝</span> Поля карточки
                </button>
                <button class="order-tab" data-subtab="trigers">
                    <span class="icon">📝</span> Триггеры
                </button>
            </div>

            <div class="orders-center"></div>

            <div class="orders-right">
                <button class="order-tab" data-subtab="import">⬆️ Импорт</button>
                <button class="order-tab" data-subtab="returns">Возвраты</button>
            </div>
        </div>

        <div class="orders-content"></div>
    `;

    ordersContent.querySelectorAll('.order-tab').forEach(btn => {
        btn.addEventListener('click', async () => {
            const subtab = btn.dataset.subtab;

            ordersContent
                .querySelectorAll('.order-tab')
                .forEach(b => b.classList.remove('active'));

            btn.classList.add('active');

            await renderOrdersSubtab(subtab, store);
        });
    });

    // рендер по умолчанию
    renderOrdersSubtab('nothing', store);
}



function renderOrdersCards(container, store) {
    container.innerHTML = `<div>Таблица товаров (${store.name})</div>`;
}


function renderOrdersTrigers(container, store) {
    container.innerHTML = `<div>Поля карточки товара</div>`;
}


function renderOrdersReturns(container, store) {
    container.innerHTML = `<div>Импорт остатков</div>`;
}


async function renderOrdersSubtab(subtab, store) {
    const content = document.querySelector('.orders-content');
    if (!content) return;

    switch (subtab) {
        case 'settings':
            await renderOrdersSettings(content, store);
            break;

        case 'cards':
            renderOrdersCards(content, store);
            break;

        case 'trigers':
            renderOrdersTrigers(content, store);
            break;

        case 'import':
            renderOrdersImport(content, store);
            break;

        case 'returns':
            renderOrdersReturns(content, store);
            break;
        case 'nothing':
            content.innerHTML = '<div></div>';
            break;
            
        default:
            content.innerHTML = '<div>Неизвестный раздел</div>';
    }
}