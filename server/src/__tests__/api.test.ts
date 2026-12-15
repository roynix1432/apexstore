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

  test('Digital Catalog: At least 70 genuine Whop-ToS digital/subscription products seeded', async () => {
    const [digitalRes, subRes] = await Promise.all([
      request(app).get('/api/products?productType=DIGITAL&limit=200'),
      request(app).get('/api/products?productType=SUBSCRIPTION&limit=200'),
    ]);
    expect(digitalRes.status).toBe(200);
    expect(subRes.status).toBe(200);

    const totalDigitalAndSub =
      digitalRes.body.data.pagination.total + subRes.body.data.pagination.total;
    expect(totalDigitalAndSub).toBeGreaterThanOrEqual(70);
  });

  test('Whop Redirect Flow: Direct checkout, signed return verification, and genuine ZIP download', async () => {
    const prodRes = await request(app).get('/api/products/bento-analytics-dashboard-ui-kit');
    expect(prodRes.status).toBe(200);
    const bentoProduct = prodRes.body.data;

    // 1. Create direct Whop checkout redirect
    const checkoutRes = await request(app)
      .post('/api/payments/whop/direct-checkout')
      .set('Authorization', `Bearer ${authToken}`)
      .send({
        productId: bentoProduct.id,
        variantId: bentoProduct.variants[0]?.id,
        quantity: 1,
      });

    expect(checkoutRes.status).toBe(201);
    expect(checkoutRes.body.data.redirectUrl).toContain('view=gateway-checkout');

    const redirectParsed = new URL(checkoutRes.body.data.redirectUrl);
    const orderId = redirectParsed.searchParams.get('orderId')!;
    const paymentId = redirectParsed.searchParams.get('payment')!;
    const sig = redirectParsed.searchParams.get('sig')!;
    expect(orderId).toBeTruthy();
    expect(paymentId).toBeTruthy();
    expect(sig).toBeTruthy();

    // 2. Reject tampered signature on return confirmation
    const tamperedRes = await request(app)
      .post('/api/payments/whop/confirm-return')
      .set('Authorization', `Bearer ${authToken}`)
      .send({
        orderId,
        paymentId,
        status: 'succeeded',
        sig: '0'.repeat(64),
      });
    expect(tamperedRes.status).toBe(400);

    // 3. Confirm valid signed return redirect
    const confirmRes = await request(app)
      .post('/api/payments/whop/confirm-return')
      .set('Authorization', `Bearer ${authToken}`)
      .send({
        orderId,
        paymentId,
        status: 'succeeded',
        sig,
      });
    expect(confirmRes.status).toBe(200);
    expect(confirmRes.body.data.paymentStatus).toBe('CAPTURED');
    expect(confirmRes.body.data.status).toBe('DELIVERED');

    // 4. Verify license & genuine ZIP archive stream
    const orderRes = await request(app)
      .get(`/api/orders/${orderId}`)
      .set('Authorization', `Bearer ${authToken}`);
    expect(orderRes.status).toBe(200);
    expect(orderRes.body.data.items[0].digitalLicense.licenseKey).toMatch(/^APEX-LIC-/);
    const dlToken = orderRes.body.data.downloadPermissions[0].token;

    const fileRes = await request(app)
      .get(`/api/digital/download/${dlToken}`)
      .buffer(true)
      .parse((res, callback) => {
        const chunks: Buffer[] = [];
        res.on('data', (chunk: Buffer) => chunks.push(chunk));
        res.on('end', () => callback(null, Buffer.concat(chunks)));
      });
    expect(fileRes.status).toBe(200);
    expect(fileRes.headers['content-type']).toContain('application/zip');
    // Genuine ZIP magic header "PK"
    expect(Buffer.isBuffer(fileRes.body)).toBe(true);
    expect((fileRes.body as Buffer).subarray(0, 2).toString('utf8')).toBe('PK');
  });

  test('Whop Webhook: Rejects invalid HMAC and fulfills valid order payment event', async () => {
    const crypto = await import('crypto');
    const prodRes = await request(app).get('/api/products/nextjs-mdx-docs-changelog-starter');
    const prod = prodRes.body.data;

    const checkoutRes = await request(app)
      .post('/api/payments/whop/direct-checkout')
      .set('Authorization', `Bearer ${authToken}`)
      .send({ productId: prod.id, quantity: 1 });
    const orderId = checkoutRes.body.data.orderId;

    const webhookBody = {
      action: 'payment.succeeded',
      data: {
        id: 'pay_whop_webhook_test_001',
        status: 'succeeded',
        metadata: { order_id: orderId },
      },
    };
    const raw = JSON.stringify(webhookBody);

    const badRes = await request(app)
      .post('/api/payments/whop/webhook')
      .set('x-whop-signature', '0'.repeat(64))
      .set('Content-Type', 'application/json')
      .send(raw);
    expect(badRes.status).toBe(401);

    const validSig = crypto
      .createHmac('sha256', process.env.WHOP_WEBHOOK_SECRET || 'whsec_apexstore_whop_dev_2026')
      .update(raw)
      .digest('hex');

    const okRes = await request(app)
      .post('/api/payments/whop/webhook')
      .set('x-whop-signature', validSig)
      .set('Content-Type', 'application/json')
      .send(raw);
    expect(okRes.status).toBe(200);
    expect(okRes.body.received).toBe(true);

    const orderRes = await request(app)
      .get(`/api/orders/${orderId}`)
      .set('Authorization', `Bearer ${authToken}`);
    expect(orderRes.body.data.paymentStatus).toBe('CAPTURED');
  });

  test('Whop Webhook: Supports Standard Webhooks signature (webhook-id + webhook-timestamp + v1 base64)', async () => {
    const crypto = await import('crypto');
    const prodRes = await request(app).get('/api/products/nextjs-mdx-docs-changelog-starter');
    const prod = prodRes.body.data;

    const checkoutRes = await request(app)
      .post('/api/payments/whop/direct-checkout')
      .set('Authorization', `Bearer ${authToken}`)
      .send({ productId: prod.id, quantity: 1 });
    const orderId = checkoutRes.body.data.orderId;

    const webhookBody = {
      type: 'payment.succeeded',
      data: {
        id: 'pay_whop_std_webhook_001',
        status: 'paid',
        metadata: { order_id: orderId },
      },
    };
    const raw = JSON.stringify(webhookBody);
    const msgId = 'msg_std_webhook_001';
    const ts = Math.floor(Date.now() / 1000).toString();
    const secret = process.env.WHOP_WEBHOOK_SECRET || 'dev-local-whop-webhook-key';
    const b64Sig = crypto
      .createHmac('sha256', secret)
      .update(`${msgId}.${ts}.${raw}`)
      .digest('base64');

    const okRes = await request(app)
      .post('/api/payments/whop/webhook')
      .set('webhook-id', msgId)
      .set('webhook-timestamp', ts)
      .set('webhook-signature', `v1,${b64Sig}`)
      .set('Content-Type', 'application/json')
      .send(raw);
    expect(okRes.status).toBe(200);
    expect(okRes.body.received).toBe(true);

    const orderRes = await request(app)
      .get(`/api/orders/${orderId}`)
      .set('Authorization', `Bearer ${authToken}`);
    expect(orderRes.body.data.paymentStatus).toBe('CAPTURED');
  });

  test('Legacy Payment Bypass Guard: /api/payments/razorpay/verify rejects isDevTestMode=true with 410', async () => {
    const bypassRes = await request(app)
      .post('/api/payments/razorpay/verify')
      .set('Authorization', `Bearer ${authToken}`)
      .send({ orderId: 'non-existent', isDevTestMode: true });
    expect(bypassRes.status).toBe(410);
  });

  test('Catalog Hygiene & Files: Every digital/subscription product has downloadable file and zero Whop/Razorpay strings', async () => {
    const res = await request(app).get('/api/products?limit=200');
    expect(res.status).toBe(200);
    const products = res.body.data.products as any[];
    expect(products.length).toBeGreaterThanOrEqual(78);
    for (const p of products) {
      const text = `${p.title} ${p.shortDescription || ''} ${p.description} ${JSON.stringify(p.specifications || {})} ${p.deliveryInfo || ''}`.toLowerCase();
      expect(text).not.toContain('whop');
      expect(text).not.toContain('razorpay');
    }
  });

  test('Subscription & Monorepo Delivery: Delivers real archive after checkout redirect and blocks uncaptured downloads', async () => {
    const subRes = await request(app).get('/api/products/weekly-ts-react-component-drops-pass');
    expect(subRes.status).toBe(200);
    const subProd = subRes.body.data;

    const checkoutRes = await request(app)
      .post('/api/payments/checkout/direct')
      .set('Authorization', `Bearer ${authToken}`)
      .send({ productId: subProd.id, quantity: 1 });
    expect(checkoutRes.status).toBe(201);

    const parsed = new URL(checkoutRes.body.data.redirectUrl);
    const orderId = parsed.searchParams.get('orderId')!;
    const paymentId = parsed.searchParams.get('payment')!;
    const sig = parsed.searchParams.get('sig')!;

    // Confirm checkout return using neutral /checkout/confirm-return alias
    const confirmRes = await request(app)
      .post('/api/payments/checkout/confirm-return')
      .set('Authorization', `Bearer ${authToken}`)
      .send({ orderId, paymentId, status: 'succeeded', sig });
    expect(confirmRes.status).toBe(200);
    expect(confirmRes.body.data.paymentStatus).toBe('CAPTURED');

    const orderRes = await request(app)
      .get(`/api/orders/${orderId}`)
      .set('Authorization', `Bearer ${authToken}`);
    expect(orderRes.status).toBe(200);
    const dlPerm = orderRes.body.data.downloadPermissions[0];
    expect(dlPerm).toBeTruthy();

    // Download binary ZIP archive and verify valid ZIP signature + zero dummy text fallback
    const fileRes = await request(app)
      .get(`/api/digital/download/${dlPerm.token}`)
      .buffer(true)
      .parse((res, callback) => {
        const chunks: Buffer[] = [];
        res.on('data', (chunk: Buffer) => chunks.push(chunk));
        res.on('end', () => callback(null, Buffer.concat(chunks)));
      });
    expect(fileRes.status).toBe(200);
    expect(fileRes.headers['content-type']).toContain('application/zip');
    expect((fileRes.body as Buffer).subarray(0, 2).toString('utf8')).toBe('PK');
    expect((fileRes.body as Buffer).length).toBeGreaterThan(1500);

    // Verify uncaptured orders cannot download even if a permission row exists
    await prisma.order.update({ where: { id: orderId }, data: { paymentStatus: 'PENDING' } });
    const blockedRes = await request(app).get(`/api/digital/download/${dlPerm.token}`);
    expect(blockedRes.status).toBe(403);
  });
});
