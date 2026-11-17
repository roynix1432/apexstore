import { Router } from 'express';
import {
  getAdminMetrics,
  getAdminOrders,
  updateOrderStatus,
  getAdminCustomers,
  getAdminCoupons,
  createCoupon,
  deleteCoupon,
  getStoreSettings,
  updateStoreSettings,
} from '../controllers/admin.controller';
import { requireAuth, requireAdmin } from '../middleware/auth';

const router = Router();

router.use(requireAuth, requireAdmin);

router.get('/metrics', getAdminMetrics);
router.get('/orders', getAdminOrders);
router.put('/orders/:id/status', updateOrderStatus);
router.get('/customers', getAdminCustomers);
router.get('/coupons', getAdminCoupons);
router.post('/coupons', createCoupon);
router.delete('/coupons/:id', deleteCoupon);
router.get('/settings', getStoreSettings);
router.put('/settings', updateStoreSettings);

export default router;
