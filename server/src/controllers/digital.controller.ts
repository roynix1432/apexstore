import { Request, Response, NextFunction } from 'express';
import { PaymentStatus } from '@prisma/client';
import { prisma } from '../config/db';
import { AppError } from '../middleware/errorHandler';
import path from 'path';
import fs from 'fs';
import { env } from '../config/env';

export async function getMyDownloads(req: Request, res: Response, next: NextFunction) {
  try {
    const userId = req.user!.id;

    const [licenses, downloadPermissions] = await Promise.all([
      prisma.digitalLicense.findMany({
        where: { userId },
        include: {
          product: {
            select: { id: true, title: true, slug: true, images: { where: { isThumbnail: true } } },
          },
          order: {
            select: { orderNumber: true, createdAt: true },
          },
        },
        orderBy: { createdAt: 'desc' },
      }),
      prisma.downloadPermission.findMany({
        where: { userId },
        include: {
          productFile: {
            include: {
              product: {
                select: { id: true, title: true, slug: true },
              },
            },
          },
          order: {
            select: { orderNumber: true },
          },
        },
        orderBy: { createdAt: 'desc' },
      }),
    ]);

    res.json({
      success: true,
      data: {
        licenses,
        downloads: downloadPermissions.map((perm) => ({
          id: perm.id,
          title: perm.productFile.title,
          productTitle: perm.productFile.product.title,
          orderNumber: perm.order.orderNumber,
          version: perm.productFile.version,
          fileSize: perm.productFile.fileSize,
          token: perm.token,
          downloadsCount: perm.downloadsCount,
          maxDownloads: perm.maxDownloads,
          expiresAt: perm.expiresAt,
          isExpired: new Date() > perm.expiresAt,
          isLimitReached: perm.downloadsCount >= perm.maxDownloads,
          downloadUrl: `/api/digital/download/${perm.token}`,
        })),
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function downloadFileByToken(req: Request, res: Response, next: NextFunction) {
  try {
    const token = req.params.token as string;

    const permission = await prisma.downloadPermission.findUnique({
      where: { token },
      include: {
        productFile: true,
        order: true,
      },
    });

    if (!permission) {
      return next(new AppError('Invalid or expired download link.', 404));
    }

    if (permission.order.paymentStatus !== PaymentStatus.CAPTURED) {
      return next(new AppError('Order payment has not been captured yet.', 403));
    }

    if (new Date() > permission.expiresAt) {
      return next(new AppError('This download link has expired. Please contact support.', 403));
    }

    if (permission.downloadsCount >= permission.maxDownloads) {
      return next(
        new AppError(
          `Maximum download limit of ${permission.maxDownloads} downloads has been reached for this asset.`,
          403
        )
      );
    }

    // Locate target file securely inside uploads/digital-vault before incrementing download count
    const baseDir = path.join(env.UPLOAD_DIR, 'digital-vault');
    const filename = path.basename(permission.productFile.fileUrl);
    const targetPath = path.join(baseDir, filename);

    if (!fs.existsSync(targetPath)) {
      console.error('Digital vault archive missing on disk:', { targetPath, uploadDir: env.UPLOAD_DIR, filename });
      return next(new AppError('Digital product archive unavailable on delivery storage. Please contact support.', 404));
    }

    await prisma.downloadPermission.update({
      where: { id: permission.id },
      data: { downloadsCount: { increment: 1 } },
    });

    const rawName = (permission.productFile.title || filename).replace(/[^a-zA-Z0-9._-]/g, '_');
    const downloadName = rawName.endsWith('.zip') || rawName.endsWith('.tar.gz') ? rawName : filename;
    const contentType = filename.endsWith('.tar.gz')
      ? 'application/gzip'
      : filename.endsWith('.zip')
      ? 'application/zip'
      : permission.productFile.fileType || 'application/octet-stream';

    res.setHeader('Content-Disposition', `attachment; filename="${downloadName}"`);
    res.setHeader('Content-Type', contentType);
    res.setHeader('Cache-Control', 'private, no-store');

    const stats = await fs.promises.stat(targetPath);
    if (stats.size <= 5 * 1024 * 1024) {
      const buffer = await fs.promises.readFile(targetPath);
      return res.status(200).send(buffer);
    }
    const fileStream = fs.createReadStream(targetPath);
    return fileStream.pipe(res);
  } catch (error) {
    next(error);
  }
}
