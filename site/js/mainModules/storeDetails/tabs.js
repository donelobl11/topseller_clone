export function initTabs(rightPanel, store, { renderProductsTab, renderOrdersTab }) {
    if (!rightPanel) return;

    rightPanel.querySelectorAll('.store-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            rightPanel
                .querySelectorAll('.store-tab')
                .forEach(t => t.classList.remove('active'));

            tab.classList.add('active');

            const selectedTab = tab.dataset.tab;

            rightPanel.querySelectorAll('.tab-content').forEach(content => {
                content.style.display =
                    content.dataset.tabContent === selectedTab
                        ? 'block'
                        : 'none';
            });
            if (selectedTab === 'products') {
                renderProductsTab(store);
            }
            if (selectedTab === 'orders') {
                renderOrdersTab(store);
            }
            
        });
    });
}
