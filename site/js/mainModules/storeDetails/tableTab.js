import api from '../../../utils/api.js';
import { storage } from '../../../utils/storage.js';

export async function renderProductsTable(container, store) {

    container.innerHTML = `
        <h2 class="export-stocks__title">
            Экспортировать остатки из МоегоСклада в Ozon
        </h2>
    `
}