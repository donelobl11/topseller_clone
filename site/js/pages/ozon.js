import api from '../../utils/api.js';
import { storage } from '../../utils/storage.js';
import { renderStoreRightPanel } from '../mainModules/storeDetails/index.js';

let nodesListContainer = null;
let selectedStoreId = null;

export function renderOzonPage() {
    return `
        <aside class="nodes-panel">
            <div class="nodes-header">
                <div class="nodes-title">
                    НОДЫ <span class="nodes-count">0</span>
                </div>
                <button class="nodes-add">Добавить</button>
            </div>
            <div class="nodes-list"></div>
        </aside>
        <section class="store-right"></section>
    `;
}

export function initOzonPage() {
    nodesListContainer = document.querySelector('.nodes-list');
    const addButton = document.querySelector('.nodes-add');

    if (addButton) {
        addButton.addEventListener('click', handleAddStore);
    }

    loadAllStores();
}

async function loadAllStores() {
    const token = storage.get('access_token');

    try {
        const stores = await api.getAllStores(token);
        renderStores(stores);
    } catch (error) {
        console.error('Ошибка при загрузке магазинов:', error);
    }
}

async function handleAddStore() {
    const token = storage.get('access_token');

    try {
        const newStore = await api.createNewStore(token);
        appendStore(newStore);
    } catch (error) {
        console.error('Ошибка при создании магазина:', error);
    }
}

function renderStores(stores) {
    if (!nodesListContainer) return;

    stores.sort((a, b) => a.id - b.id);
    nodesListContainer.innerHTML = '';

    stores.forEach(store => appendStore(store));
    updateStoresCount();
}

function handleStoreClick(store) {
    selectedStoreId = store.id;

    document.querySelectorAll('.node-card').forEach(card => {
        card.classList.toggle(
            'active',
            Number(card.dataset.id) === store.id
        );
    });

    renderStoreRightPanel(store);
}

function appendStore(store) {
    if (!nodesListContainer) return;

    const nodeCard = document.createElement('div');
    nodeCard.className = 'node-card';
    nodeCard.dataset.id = store.id;

    nodeCard.innerHTML = `
        <div class="node-info">
            <div class="node-name"> ${store.name}</div>
            <div class="node-meta">
                ${store.type_store} / ${store.logistic_model} / комиссия
            </div>
        </div>
        <label class="node-toggle">
            <input type="checkbox" ${store.is_active ? 'checked' : ''}>
            <span></span>
        </label>
    `;

    nodeCard.addEventListener('click', () => handleStoreClick(store));

    const toggle = nodeCard.querySelector('.node-toggle');
    const checkbox = toggle.querySelector('input');

    toggle.addEventListener('click', e => e.stopPropagation());
    checkbox.addEventListener('click', e => e.stopPropagation());

    checkbox.addEventListener('change', async () => {
        const token = storage.get('access_token');
        const newValue = checkbox.checked;

        try {
            await api.toggleStoreActive(token, store.id, newValue);
        } catch (error) {
            console.error('Ошибка обновления активности магазина', error);
            checkbox.checked = !newValue;
        }
    });

    nodesListContainer.appendChild(nodeCard);
    updateStoresCount();
}

function updateStoresCount() {
    const countEl = document.querySelector('.nodes-count');

    if (countEl && nodesListContainer) {
        countEl.textContent = nodesListContainer.children.length;
    }
}
