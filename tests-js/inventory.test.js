const axios = require('axios');

const api = axios.create({ baseURL: 'http://127.0.0.1:8000' });

async function createProduct({ name = 'Widget', description = null, stock = 0, threshold = 0 } = {}) {
  const resp = await api.post('/products', {
    name,
    description,
    stock_quantity: stock,
    low_stock_threshold: threshold,
  });
  expect(resp.status).toBe(201);
  return resp.data;
}

describe('Inventory (JS)', () => {
  test('increase stock and boundary removes from low-stock', async () => {
    const product = await createProduct({ stock: 2, threshold: 5 });

    // Initially low
    let low = await api.get('/products/low_stock');
    expect(low.status).toBe(200);
    expect(low.data.some(p => p.id === product.id)).toBe(true);

    // Increase to exactly threshold (no longer low)
    const inc = await api.post(`/products/${product.id}/increase_stock`, { amount: 3 });
    expect(inc.status).toBe(200);
    expect(inc.data.stock_quantity).toBe(5);

    low = await api.get('/products/low_stock');
    expect(low.status).toBe(200);
    expect(low.data.some(p => p.id === product.id)).toBe(false);
  });

  test('decrease more than available -> 400', async () => {
    const product = await createProduct({ stock: 2, threshold: 1 });
    await expect(
      api.post(`/products/${product.id}/decrease_stock`, { amount: 5 })
    ).rejects.toMatchObject({ response: { status: 400 } });
  });

  test('decrease to zero shows in low-stock', async () => {
    const product = await createProduct({ stock: 2, threshold: 1 });
    const dec = await api.post(`/products/${product.id}/decrease_stock`, { amount: 2 });
    expect(dec.status).toBe(200);
    expect(dec.data.stock_quantity).toBe(0);

    const low = await api.get('/products/low_stock');
    expect(low.status).toBe(200);
    expect(low.data.some(p => p.id === product.id)).toBe(true);
  });
});
