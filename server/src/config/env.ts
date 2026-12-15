import dotenv from 'dotenv';
import path from 'path';

dotenv.config({ path: path.resolve(__dirname, '../../.env') });

export const env = {
  PORT: parseInt(process.env.PORT || '5000', 10),
  NODE_ENV: process.env.NODE_ENV || 'development',
  DATABASE_URL: process.env.DATABASE_URL || 'postgresql://postgres:postgres@localhost:5442/universal_shop?schema=public',
  JWT_SECRET: process.env.JWT_SECRET || 'super_secret_jwt_key_for_apexstore_prod_2026',
  JWT_EXPIRES_IN: process.env.JWT_EXPIRES_IN || '7d',
  CLIENT_URL: process.env.CLIENT_URL || 'http://localhost:5173',
  RAZORPAY_KEY_ID: process.env.RAZORPAY_KEY_ID || 'rzp_test_ApexStore2026',
  RAZORPAY_KEY_SECRET: process.env.RAZORPAY_KEY_SECRET || 'test_secret_apex_key_998877',
  WHOP_API_KEY: process.env.WHOP_API_KEY || '',
  WHOP_COMPANY_ID: process.env.WHOP_COMPANY_ID || '',
  WHOP_WEBHOOK_SECRET: process.env.WHOP_WEBHOOK_SECRET || 'whsec_apexstore_whop_dev_2026',
  WHOP_CHECKOUT_SANDBOX: process.env.WHOP_CHECKOUT_SANDBOX !== 'false',
  WHOP_CURRENCY: process.env.WHOP_CURRENCY || 'usd',
  WHOP_INR_PER_USD: parseFloat(process.env.WHOP_INR_PER_USD || '85'),
  UPLOAD_DIR: process.env.UPLOAD_DIR || path.resolve(__dirname, '../../uploads'),
};
