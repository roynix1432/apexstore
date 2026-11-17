import { Router } from 'express';
import {
  createOrder,
  getOrderById,
  getCustomerOrders,
  trackOrderByNumber,
} from '../controllers/order.controller';
import { requireAuth, optionalAuth } from '../middleware/auth';

const router = Router();

router.post('/', optionalAuth, createOrder);
router.get('/my-orders', requireAuth, getCustomerOrders);
router.get('/tracking/:orderNumber', trackOrderByNumber);
router.get('/:id', optionalAuth, getOrderById);

export default router;
