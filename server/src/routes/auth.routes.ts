import { Router } from 'express';
import { register, login, getMe, updateProfile, addAddress, deleteAddress } from '../controllers/auth.controller';
import { requireAuth } from '../middleware/auth';

const router = Router();

router.post('/register', register);
router.post('/login', login);
router.get('/me', requireAuth, getMe);
router.put('/profile', requireAuth, updateProfile);
router.post('/addresses', requireAuth, addAddress);
router.delete('/addresses/:id', requireAuth, deleteAddress);

export default router;
