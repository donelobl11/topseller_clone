import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';
import { showDeletePopup } from './popup.js';

export function initStoreAutosave(store) {
    const token = storage.get('access_token');

    // ===== INPUTS =====
    document
        .querySelectorAll('.store-right input[data-field]')
        .forEach(input => {
            const field = input.dataset.field;

            input.addEventListener('blur', async () => {
                if (input.value === store[field]) return;

                try {
                    await api.updateStore(token, store.id, {
                        [field]: input.value
                    });

                    store[field] = input.value; // локальный синк

                    // обновляем левое меню
                    const nodeCard = document.querySelector(
                        `.node-card[data-id="${store.id}"]`
                    );

                    if (nodeCard) {
                        const nameEl = nodeCard.querySelector('.node-name');
                        if (nameEl) {
                            nameEl.textContent = ` ${store.name}`;
                        }
                    }
                } catch (error) {
                    console.error('Ошибка сохранения', error);
                    input.value = store[field];
                }
            });
        });

    // ===== SELECTS =====
    document
        .querySelectorAll('.store-right select[data-field]')
        .forEach(select => {
            const field = select.dataset.field;

            select.addEventListener('change', async () => {
                if (select.value === store[field]) return;

                try {
                    await api.updateStore(token, store.id, {
                        [field]: select.value
                    });

                    store[field] = select.value;

                    const nodeCard = document.querySelector(
                        `.node-card[data-id="${store.id}"]`
                    );

                    if (nodeCard) {
                        const metaEl = nodeCard.querySelector('.node-meta');
                        if (metaEl) {
                            metaEl.textContent = `${store.type_store} / ${store.logistic_model} / комиссия`;
                        }
                    }
                } catch (error) {
                    console.error('Ошибка сохранения', error);
                    select.value = store[field];
                }
            });
        });

    // ===== DELETE =====
    const deleteButton = document.querySelector('.store-delete');

    if (deleteButton) {
        deleteButton.addEventListener('click', () => {
            showDeletePopup(store, async () => {
                const token = storage.get('access_token');

                try {
                    const result = await api.deleteStore(token, store.id);

                    if (result) {
                        const nodeCard = document.querySelector(
                            `.node-card[data-id="${store.id}"]`
                        );

                        if (nodeCard) {
                            nodeCard.remove();
                        }

                        document.querySelector('.store-right').innerHTML = '';
                    }
                } catch (error) {
                    console.error('Ошибка удаления магазина', error);
                    alert('Не удалось удалить магазин');
                }
            });
        });
    }
}
