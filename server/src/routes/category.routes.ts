import { Router } from 'express';
import {
  getCategories,
  getAllCategoriesAdmin,
  getCategoryBySlug,
  createCategory,
  updateCategory,
  deleteCategory,
} from '../controllers/category.controller';
import { requireAuth, requireAdmin } from '../middleware/auth';

const router = Router();

router.get('/', getCategories);
router.get('/admin/all', requireAuth, requireAdmin, getAllCategoriesAdmin);
router.get('/:slug', getCategoryBySlug);
router.post('/', requireAuth, requireAdmin, createCategory);
router.put('/:id', requireAuth, requireAdmin, updateCategory);
router.delete('/:id', requireAuth, requireAdmin, deleteCategory);

export default router;
