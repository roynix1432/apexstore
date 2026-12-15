import dotenv from 'dotenv';
import fs from 'fs';
import path from 'path';

dotenv.config({ path: path.resolve(__dirname, '../../.env') });

if (!process.env.DATABASE_URL && process.env.NETLIFY_DB_URL) {
  process.env.DATABASE_URL = process.env.NETLIFY_DB_URL;
}

function resolveUploadDir(): string {
  const configured = process.env.UPLOAD_DIR?.trim();
  const candidates = [
    ...(configured ? [path.resolve(configured), configured] : []),
    path.resolve(__dirname, '../../uploads'),
    path.resolve(__dirname, '../server/uploads'),
    path.resolve(process.cwd(), 'server/uploads'),
    path.resolve(process.cwd(), 'uploads'),
    '/var/task/server/uploads',
  ];

  for (const dir of candidates) {
    if (fs.existsSync(path.join(dir, 'digital-vault'))) {
      return dir;
    }
  }

  return configured || candidates[0];
}

function resolveClientUrl(): string {
  const raw = process.env.CLIENT_URL?.trim();
  if (raw && !raw.includes('your-site-name')) {
    return raw;
  }
  return process.env.URL || process.env.DEPLOY_PRIME_URL || 'http://localhost:5173';
}

export const env = {
  PORT: parseInt(process.env.PORT || '5000', 10),
  NODE_ENV: process.env.NODE_ENV || 'development',
  DATABASE_URL: process.env.DATABASE_URL || 'postgresql://postgres:postgres@localhost:5442/universal_shop?schema=public',
  JWT_SECRET: process.env.JWT_SECRET || (process.env.NODE_ENV === 'production' ? '' : 'dev-local-jwt-key'),
  JWT_EXPIRES_IN: process.env.JWT_EXPIRES_IN || '7d',
  CLIENT_URL: resolveClientUrl(),
  RAZORPAY_KEY_ID: process.env.RAZORPAY_KEY_ID || '',
  RAZORPAY_KEY_SECRET: process.env.RAZORPAY_KEY_SECRET || '',
  WHOP_API_KEY: process.env.WHOP_API_KEY || '',
  WHOP_COMPANY_ID: process.env.WHOP_COMPANY_ID || '',
  WHOP_WEBHOOK_SECRET:
    process.env.WHOP_WEBHOOK_SECRET || (process.env.NODE_ENV === 'production' ? '' : 'dev-local-whop-webhook-key'),
  WHOP_CHECKOUT_SANDBOX: process.env.WHOP_CHECKOUT_SANDBOX !== 'false',
  WHOP_CURRENCY: process.env.WHOP_CURRENCY || 'usd',
  WHOP_INR_PER_USD: parseFloat(process.env.WHOP_INR_PER_USD || '85'),
  UPLOAD_DIR: resolveUploadDir(),
};
