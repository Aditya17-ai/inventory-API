// scripts/inventory_client.js
const axios = require('axios');

const api = axios.create({ baseURL: 'http://127.0.0.1:8000' });

async function main() {
  // 1) Create a product below threshold
  const created = await api.post('/products', {
    name: 'Widget',
    description: 'JS client demo',
    stock_quantity: 2,
    low_stock_threshold: 5,
  });
  console.log('Created:', created.data);

  // 2) Verify it appears in low-stock list
  let low = await api.get('/products/low_stock');
  console.log('Low stock (should include product):', low.data.map(p => p.id));

  // 3) Increase stock by 3 — now equals threshold (5), so not low
  const inc = await api.post(`/products/${created.data.id}/increase_stock`, { amount: 3 });
  console.log('After increase:', inc.data);

  low = await api.get('/products/low_stock');
  console.log('Low stock (should NOT include product):', low.data.map(p => p.id));

  // 4) Try to decrease more than available — expect 400
  try {
    await api.post(`/products/${created.data.id}/decrease_stock`, { amount: 999 });
  } catch (e) {
    console.log('Insufficient stock (expected):', e.response?.status, e.response?.data);
  }

  // 5) Decrease to 0 and confirm low stock again (if threshold > 0)
  const decToZero = await api.post(`/products/${created.data.id}/decrease_stock`, { amount: 5 });
  console.log('After decrease to zero:', decToZero.data);

  low = await api.get('/products/low_stock');
  console.log('Low stock (should include product):', low.data.map(p => p.id));
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
