import { renderOzonPage, initOzonPage } from './ozon.js';

const ROUTES = {
    ozon: renderOzonPage,
    // другие страницы...
};

export function loadPage(page) {
    const container = document.getElementById('appContent');
    if (!container) return;

    const render = ROUTES[page];
    if (!render) {
        container.innerHTML = '<h2>Страница не найдена</h2>';
        return;
    }

    container.innerHTML = render(); // вставка HTML в DOM

    // После вставки инициализируем страницу
    if (page === 'ozon') initOzonPage();
}
