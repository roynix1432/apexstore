import { Router } from 'express';
import { getMyDownloads, downloadFileByToken } from '../controllers/digital.controller';
import { requireAuth } from '../middleware/auth';

const router = Router();

router.get('/my-downloads', requireAuth, getMyDownloads);
router.get('/download/:token', downloadFileByToken);

export default router;
