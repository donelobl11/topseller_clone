
import { initMainNavigation, renderMainNavigation } from './mainModules/mainMenu.js';


async function initApp() {
    renderMainNavigation();   // ← СОЗДАЁМ DOM
    initMainNavigation();     // ← ВЕШАЕМ СОБЫТИЯ + STATE
}

document.addEventListener('DOMContentLoaded', initApp);