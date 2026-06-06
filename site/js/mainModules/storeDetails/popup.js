export function showDeletePopup(store, onConfirm) {
    const overlay = document.createElement('div');
    overlay.className = 'popup-overlay';

    const popup = document.createElement('div');
    popup.className = 'popup';
    popup.innerHTML = `
        <h3>Удалить магазин</h3>
        <p>
            Вы уверены, что хотите удалить магазин
            "<strong>${store.name}</strong>"?
        </p>
        <div class="popup-buttons">
            <button class="popup-confirm">Да</button>
            <button class="popup-cancel">Нет</button>
        </div>
    `;

    overlay.appendChild(popup);
    document.body.appendChild(overlay);

    const style = document.createElement('style');
    style.textContent = `
        .popup-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 9999;
        }

        .popup {
            background: white;
            padding: 20px;
            border-radius: 8px;
            min-width: 300px;
            max-width: 90%;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            text-align: center;
        }

        .popup h3 {
            margin-top: 0;
        }

        .popup-buttons {
            margin-top: 20px;
            display: flex;
            justify-content: space-around;
        }

        .popup-buttons button {
            padding: 8px 16px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }

        .popup-confirm {
            background: #e74c3c;
            color: white;
        }

        .popup-cancel {
            background: #bdc3c7;
            color: white;
        }
    `;
    document.head.appendChild(style);

    popup.querySelector('.popup-confirm').addEventListener('click', () => {
        onConfirm();
        document.body.removeChild(overlay);
    });

    popup.querySelector('.popup-cancel').addEventListener('click', () => {
        document.body.removeChild(overlay);
    });
}
