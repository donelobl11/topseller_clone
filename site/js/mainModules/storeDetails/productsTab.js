import { renderProductsExportPrice } from './exportPricesTab.js';
import { renderProductsLinks } from './connectionsProductsTab.js';
import { renderProductsExportStock } from './exportStocksTab.js';
import { renderProductsTable } from './tableTab.js';

export function renderProductsTab(store) {
    const productsContent = document.querySelector(
        '.tab-content[data-tab-content="products"]'
    );
    if (!productsContent) return;

    productsContent.innerHTML = `
        <div class="products-top-menu">
            <div class="products-left">
                <button class="product-tab" data-subtab="table">
                    <span class="icon">📊</span> Таблица
                </button>
                <button class="product-tab active" data-subtab="links">
                    <span class="icon">🔗</span> Связи
                </button>
                <button class="product-tab" data-subtab="cards">
                    <span class="icon">📝</span> Поля карточки
                </button>
            </div>

            <div class="products-center"></div>

            <div class="products-right">
                <button class="product-tab" data-subtab="import">⬆️ Импорт</button>
                <button class="product-tab" data-subtab="import-stock">📥 Импорт остатков</button>
                <button class="product-tab" data-subtab="export-price">💲 Экспорт цен</button>
                <button class="product-tab" data-subtab="export-stock">📤 Экспорт остатков</button>
            </div>
        </div>

        <div class="products-content"></div>
    `;

    productsContent.querySelectorAll('.product-tab').forEach(btn => {
        btn.addEventListener('click', async () => {
            const subtab = btn.dataset.subtab;

            productsContent
                .querySelectorAll('.product-tab')
                .forEach(b => b.classList.remove('active'));

            btn.classList.add('active');

            await renderProductSubtab(subtab, store);
        });
    });

    // рендер по умолчанию
    renderProductSubtab('links', store);
}


function renderProductsCards(container, store) {
    container.innerHTML = `<div>Поля карточки товара</div>`;
}

function renderProductsImport(container, store) {
    container.innerHTML = `<div>Импорт товаров</div>`;
}

function renderProductsImportStock(container, store) {
    container.innerHTML = `<div>Импорт остатков</div>`;
}



async function renderProductSubtab(subtab, store) {
    const content = document.querySelector('.products-content');
    if (!content) return;

    switch (subtab) {
        case 'table':
            renderProductsTable(content, store);
            break;

        case 'links':
            await renderProductsLinks(content, store);
            break;

        case 'cards':
            renderProductsCards(content, store);
            break;

        case 'import':
            renderProductsImport(content, store);
            break;

        case 'import-stock':
            renderProductsImportStock(content, store);
            break;

        case 'export-price':
            await renderProductsExportPrice(content, store);
            break;

        case 'export-stock':
            await renderProductsExportStock(content, store);
            break;

        default:
            content.innerHTML = '<div>Неизвестный раздел</div>';
    }
}