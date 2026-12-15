import { Router } from 'express';
import {
  confirmWhopReturn,
  createRazorpayOrder,
  createWhopCheckout,
  directWhopCheckout,
  handleWhopWebhook,
  verifyPayment,
} from '../controllers/payment.controller';
import { optionalAuth } from '../middleware/auth';

const router = Router();

// Neutral public checkout routes (backed exclusively by hosted payment gateway)
router.post('/checkout/create-session', optionalAuth, createWhopCheckout);
router.post('/checkout/direct', optionalAuth, directWhopCheckout);
router.post('/checkout/confirm-return', optionalAuth, confirmWhopReturn);
router.post('/checkout/webhook', handleWhopWebhook);

// Backwards-compatible aliases
router.post('/whop/create-checkout', optionalAuth, createWhopCheckout);
router.post('/whop/direct-checkout', optionalAuth, directWhopCheckout);
router.post('/whop/confirm-return', optionalAuth, confirmWhopReturn);
router.post('/whop/webhook', handleWhopWebhook);

// Disabled legacy Razorpay bypass routes
router.post('/razorpay/create-order', optionalAuth, createRazorpayOrder);
router.post('/razorpay/verify', optionalAuth, verifyPayment);

export default router;
