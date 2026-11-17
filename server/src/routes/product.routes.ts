import { Router } from 'express';
import {
  getProducts,
  getFeaturedProducts,
  searchAutocomplete,
  getProductBySlug,
  createProduct,
  updateProduct,
  deleteProduct,
} from '../controllers/product.controller';
import { requireAuth, requireAdmin } from '../middleware/auth';

const router = Router();

router.get('/', getProducts);
router.get('/featured', getFeaturedProducts);
router.get('/search/autocomplete', searchAutocomplete);
router.get('/:slug', getProductBySlug);
router.post('/', requireAuth, requireAdmin, createProduct);
router.put('/:id', requireAuth, requireAdmin, updateProduct);
router.delete('/:id', requireAuth, requireAdmin, deleteProduct);

export default router;
