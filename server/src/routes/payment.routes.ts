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

router.post('/razorpay/create-order', optionalAuth, createRazorpayOrder);
router.post('/razorpay/verify', optionalAuth, verifyPayment);

router.post('/whop/create-checkout', optionalAuth, createWhopCheckout);
router.post('/whop/direct-checkout', optionalAuth, directWhopCheckout);
router.post('/whop/confirm-return', optionalAuth, confirmWhopReturn);
router.post('/whop/webhook', handleWhopWebhook);

export default router;
