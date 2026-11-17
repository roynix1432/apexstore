import { Router } from 'express';
import { createRazorpayOrder, verifyPayment } from '../controllers/payment.controller';
import { optionalAuth } from '../middleware/auth';

const router = Router();

router.post('/razorpay/create-order', optionalAuth, createRazorpayOrder);
router.post('/razorpay/verify', optionalAuth, verifyPayment);

export default router;
