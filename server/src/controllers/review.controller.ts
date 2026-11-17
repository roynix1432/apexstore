import { Request, Response, NextFunction } from 'express';
import { z } from 'zod';
import { prisma } from '../config/db';
import { AppError } from '../middleware/errorHandler';

const reviewSchema = z.object({
  productId: z.string().min(1),
  rating: z.number().int().min(1).max(5),
  title: z.string().min(1, 'Review title is required'),
  comment: z.string().min(5, 'Review comment must be at least 5 characters'),
  images: z.array(z.string().url()).optional(),
});

export async function createReview(req: Request, res: Response, next: NextFunction) {
  try {
    const data = reviewSchema.parse(req.body);
    const userId = req.user!.id;

    // Check if user previously purchased this product in a verified order
    const verifiedOrder = await prisma.order.findFirst({
      where: {
        userId,
        status: { in: ['PAID', 'PROCESSING', 'PACKED', 'SHIPPED', 'DELIVERED'] },
        items: {
          some: { productId: data.productId },
        },
      },
    });

    const isVerifiedPurchase = Boolean(verifiedOrder);

    const review = await prisma.review.create({
      data: {
        productId: data.productId,
        userId,
        rating: data.rating,
        title: data.title,
        comment: data.comment,
        isVerifiedPurchase,
        images: data.images || [],
      },
    });

    // Recalculate average rating for product
    const aggregate = await prisma.review.aggregate({
      where: { productId: data.productId, isApproved: true },
      _avg: { rating: true },
      _count: { rating: true },
    });

    await prisma.product.update({
      where: { id: data.productId },
      data: {
        ratingAvg: parseFloat((aggregate._avg.rating || 0).toFixed(1)),
        ratingCount: aggregate._count.rating || 0,
      },
    });

    res.status(201).json({
      success: true,
      message: 'Review posted successfully',
      data: review,
    });
  } catch (error) {
    next(error);
  }
}
