import { loadPage } from '../pages/pageRouter.js';
// ===== DATA =====
const MAIN_MENU = [
    {
        id: 'topseller',
        title: 'TopsellerPRO',
        subtitle: 'НАСТРОЙКИ | ОПЛАТА',
        className: 'main-menu-link_topseller'
    },
    {
        id: 'pimsys',
        title: 'PIM-система',
        subtitle: 'РАБОТА С ТОВАРАМИ',
        className: 'main-menu-link_pimsys'
    },
    {
        id: 'protools',
        title: 'PROTOOLS',
        subtitle: 'РАСЧЕТ ЦЕН И АКЦИЙ',
        className: 'main-menu-link_protools'
    },
    {
        id: 'ozon',
        title: 'OZON SELLER',
        subtitle: 'ИНТЕГРАЦИЯ',
        className: 'main-menu-link_ozon'
    },
    {
        id: 'wb',
        title: 'WILDBERRIES',
        subtitle: 'ИНТЕГРАЦИЯ',
        className: 'main-menu-link_wb'
    },
    {
        id: 'yandexmarket',
        title: 'YANDEX MARKET',
        subtitle: 'ИНТЕГРАЦИЯ',
        className: 'main-menu-link_yandexmarket'
    },
    {
        id: 'megamarket',
        title: 'MEGA MARKET',
        subtitle: 'ИНТЕГРАЦИЯ',
        className: 'main-menu-link_megamarket'
    },
    {
        id: 'exit',
        title: 'Выйти из кабинета',
        subtitle: '------------------------------------',
        className: 'main-menu-link_exit'
    }
];

// ===== RENDER =====
export function renderMainNavigation() {
    const renderMainMenu = document.getElementById('renderMainMenu');
    if (!renderMainMenu) return;

    renderMainMenu.innerHTML = `
        <nav class="main-menu">
            ${MAIN_MENU.map(item => `
                <a href="#${item.id}"
                   class="main-menu-link ${item.className}"
                   data-page="${item.id}">
                    ${item.title}
                    <span>${item.subtitle}</span>
                </a>
            `).join('')}
        </nav>
    `;
}

// ===== INIT =====
export function initMainNavigation() {
    const renderMainMenu = document.getElementById('renderMainMenu');
    if (!renderMainMenu) return;

    renderMainMenu.addEventListener('click', handleMainNavigationClick);
    window.addEventListener('hashchange', handleHashChange);

    initMainNavigationState();
}

// ===== STATE =====
function initMainNavigationState() {
    const pageFromHash = getPageFromHash() || MAIN_MENU[0].id;

    if (!location.hash) {
        location.hash = pageFromHash; // первый заход
        return;
    }

    setActiveMainMenuLink(pageFromHash);
    loadPage(pageFromHash);
}

function handleHashChange() {
    const page = getPageFromHash();
    if (!page) return;

    setActiveMainMenuLink(page);
    loadPage(page);
}

function getPageFromHash() {
    return location.hash.replace('#', '');
}

// ===== ACTIVE =====
function setActiveMainMenuLink(page) {
    document.querySelectorAll('.main-menu-link').forEach(link => {
        link.classList.toggle('active', link.dataset.page === page);
    });
}

// ===== EVENTS =====
function handleMainNavigationClick(e) {
    const link = e.target.closest('.main-menu-link');
    if (!link) return;

    e.preventDefault();

    const page = link.dataset.page;

    if (page === 'exit') {
        logout();
        return;
    }

    if (getPageFromHash() !== page) {
        location.hash = page;
    }
}


function logout() {
    // --- очистка localStorage ---
    localStorage.removeItem('access_token');

    // --- редирект ---
    window.location.href = '/auth.html'; // нужная страница
}