import { Router } from 'express';
import {
  getCart,
  addToCart,
  updateCartItemQuantity,
  removeCartItem,
  applyCoupon,
  removeCoupon,
} from '../controllers/cart.controller';
import { optionalAuth } from '../middleware/auth';

const router = Router();

router.use(optionalAuth);

router.get('/', getCart);
router.post('/items', addToCart);
router.put('/items/:id', updateCartItemQuantity);
router.delete('/items/:id', removeCartItem);
router.post('/coupon', applyCoupon);
router.delete('/coupon', removeCoupon);

export default router;
