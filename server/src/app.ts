import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import morgan from 'morgan';
import path from 'path';
import { env } from './config/env';
import { errorHandler, notFoundHandler } from './middleware/errorHandler';

// Route imports
import authRoutes from './routes/auth.routes';
import categoryRoutes from './routes/category.routes';
import productRoutes from './routes/product.routes';
import cartRoutes from './routes/cart.routes';
import orderRoutes from './routes/order.routes';
import paymentRoutes from './routes/payment.routes';
import digitalRoutes from './routes/digital.routes';
import adminRoutes from './routes/admin.routes';
import reviewRoutes from './routes/review.routes';
import seoRoutes from './routes/seo.routes';

const app = express();

// Security and utility middleware
app.use(helmet({ crossOriginResourcePolicy: { policy: 'cross-origin' } }));
const allowedOrigins = Array.from(
  new Set(
    [
      env.CLIENT_URL,
      process.env.URL,
      process.env.DEPLOY_PRIME_URL,
      'http://localhost:5173',
      'http://127.0.0.1:5173',
    ].filter((origin): origin is string => Boolean(origin))
  )
);

app.use(
  cors({
    origin: allowedOrigins,
    credentials: true,
  })
);
app.use(morgan('dev'));
app.use(
  express.json({
    limit: '10mb',
    verify: (req: any, _res, buf) => {
      req.rawBody = buf.toString('utf8');
    },
  })
);
app.use(express.urlencoded({ extended: true, limit: '10mb' }));

// Static file serving for public uploads
app.use('/uploads', express.static(path.resolve(env.UPLOAD_DIR)));

// System healthcheck endpoint
app.get('/api/health', (req, res) => {
  res.json({
    status: 'ok',
    service: 'ApexStore Universal Commerce Engine',
    timestamp: new Date().toISOString(),
    environment: env.NODE_ENV,
  });
});

// SEO Routes (Sitemap.xml and Robots.txt)
app.use('/', seoRoutes);

// Primary API Endpoints
app.use('/api/auth', authRoutes);
app.use('/api/categories', categoryRoutes);
app.use('/api/products', productRoutes);
app.use('/api/cart', cartRoutes);
app.use('/api/orders', orderRoutes);
app.use('/api/payments', paymentRoutes);
app.use('/api/digital', digitalRoutes);
app.use('/api/admin', adminRoutes);
app.use('/api/reviews', reviewRoutes);

// Error and fallback handlers
app.use(notFoundHandler);
app.use(errorHandler);

export default app;
