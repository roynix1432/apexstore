import request from 'supertest';
import app from '../app';
import { prisma } from '../config/db';

describe('ApexStore Core E-Commerce API Endpoints', () => {
  let authToken = '';
  let adminToken = '';
  let sampleProductId = '';
  let sampleVariantId = '';

  beforeAll(async () => {
    // Login with seeded customer
    const customerRes = await request(app)
      .post('/api/auth/login')
      .send({ email: 'customer@apexstore.com', password: 'Customer@123' });
    expect(customerRes.status).toBe(200);
    authToken = customerRes.body.data.token;

    // Login with seeded admin
    const adminRes = await request(app)
      .post('/api/auth/login')
      .send({ email: 'admin@apexstore.com', password: 'Admin@123' });
    expect(adminRes.status).toBe(200);
    adminToken = adminRes.body.data.token;
  });

  afterAll(async () => {
    await prisma.$disconnect();
  });

  test('GET /api/health should return ok', async () => {
    const res = await request(app).get('/api/health');
    expect(res.status).toBe(200);
    expect(res.body.status).toBe('ok');
    expect(res.body.service).toContain('ApexStore');
  });

  test('GET /api/categories should return nested taxonomy with children', async () => {
    const res = await request(app).get('/api/categories');
    expect(res.status).toBe(200);
    expect(res.body.success).toBe(true);
    expect(Array.isArray(res.body.data)).toBe(true);
    expect(res.body.data.length).toBeGreaterThan(0);
    const firstCat = res.body.data[0];
    expect(firstCat).toHaveProperty('children');
  });

  test('GET /api/products should support pagination and filtering', async () => {
    const res = await request(app).get('/api/products?limit=5&page=1');
    expect(res.status).toBe(200);
    expect(res.body.data.products.length).toBeGreaterThan(0);
    expect(res.body.data.pagination).toHaveProperty('totalPages');

    sampleProductId = res.body.data.products[0].id;
    sampleVariantId = res.body.data.products[0].variants[0]?.id;
  });

  test('GET /api/products/search/autocomplete should return matching results', async () => {
    const res = await request(app).get('/api/products/search/autocomplete?q=pro');
    expect(res.status).toBe(200);
    expect(res.body.data).toHaveProperty('products');
    expect(res.body.data).toHaveProperty('categories');
  });

  test('Cart Flow: Add item, get cart, apply coupon', async () => {
    // 1. Add item to cart
    const addRes = await request(app)
      .post('/api/cart/items')
      .set('Authorization', `Bearer ${authToken}`)
      .send({
        productId: sampleProductId,
        variantId: sampleVariantId,
        quantity: 1,
      });
    expect(addRes.status).toBe(200);
    expect(addRes.body.data.cart.items.length).toBeGreaterThan(0);

    // 2. Apply APEX10 coupon
    const couponRes = await request(app)
      .post('/api/cart/coupon')
      .set('Authorization', `Bearer ${authToken}`)
      .send({ code: 'APEX10' });
    expect(couponRes.status).toBe(200);
    expect(couponRes.body.data.cart.couponCode).toBe('APEX10');
    expect(couponRes.body.data.cart.discountTotal).toBeGreaterThan(0);
  });

  test('Admin Flow: Fetch metrics', async () => {
    const res = await request(app)
      .get('/api/admin/metrics')
      .set('Authorization', `Bearer ${adminToken}`);
    expect(res.status).toBe(200);
    expect(res.body.data.metrics).toHaveProperty('totalRevenue');
    expect(res.body.data.metrics).toHaveProperty('totalOrders');
  });
});
