import { Request, Response, NextFunction } from 'express';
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

    // Increment download count
    await prisma.downloadPermission.update({
      where: { id: permission.id },
      data: { downloadsCount: { increment: 1 } },
    });

    // Locate target file securely inside uploads/digital-vault
    const baseDir = path.join(env.UPLOAD_DIR, 'digital-vault');
    const filename = path.basename(permission.productFile.fileUrl);
    const targetPath = path.join(baseDir, filename);

    if (fs.existsSync(targetPath)) {
      res.setHeader('Content-Disposition', `attachment; filename="${permission.productFile.title || filename}"`);
      res.setHeader('Content-Type', permission.productFile.fileType || 'application/octet-stream');
      const stats = await fs.promises.stat(targetPath);
      if (stats.size <= 5 * 1024 * 1024) {
        const buffer = await fs.promises.readFile(targetPath);
        return res.status(200).send(buffer);
      }
      const fileStream = fs.createReadStream(targetPath);
      return fileStream.pipe(res);
    }

    // Fallback stream for generated demo digital assets
    res.setHeader(
      'Content-Disposition',
      `attachment; filename="${permission.productFile.title.replace(/[^a-zA-Z0-9.-]/g, '_')}.txt"`
    );
    res.setHeader('Content-Type', 'text/plain');
    res.send(
      `ApexStore Digital Product Delivery\nAsset: ${permission.productFile.title}\nVersion: ${permission.productFile.version}\nOrder: ${permission.order.orderNumber}\nLicensed to user: ${permission.userId}\nDelivery Token: ${permission.token}\n`
    );
  } catch (error) {
    next(error);
  }
}
