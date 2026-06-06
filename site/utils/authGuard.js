import { storage } from '../utils/storage.js';
import api from '../utils/api.js';

document.addEventListener('DOMContentLoaded', async () => {
  const token = storage.get('access_token');

  if (!token) {
    window.location.href = 'auth.html';
    return;
  }

  try {
    await api.checkConnection(); // если ок → просто продолжаем

    // Авторизован
    window.location.href = 'main.html';

  } catch (error) {
    if (error.status === 401) {
      // Не авторизован
      window.location.href = 'auth.html';
    } else {
      console.error('Ошибка:', error);
    }
  }
});