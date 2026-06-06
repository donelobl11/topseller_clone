// ===== Авторизация через backend =====
import api from '../utils/api.js';
import {storage} from '../utils/storage.js';

const loginInput = document.getElementById('login');
const passwordInput = document.getElementById('password');
const loginButton = document.getElementById('loginButton');
loginButton.addEventListener('click', async (e) => {
    e.preventDefault();

    const login = loginInput.value.trim();
    const password = passwordInput.value;

    if (!login || !password) {
        console.warn('Логин или пароль не заполнены');
        return;
    }

    try {
        const res = await api.login({ login, password });

        // Сохраняем токены в localStorage через storage
        storage.set('access_token', res.token);
        storage.set('moySklad_token', res.moyskladtoken);

        // Перенаправляем на главную страницу
        window.location.href = 'main.html';

    } catch (e) {
        console.error("Ошибка входа:", e);
    }
});
