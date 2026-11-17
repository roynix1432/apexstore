import { Request, Response, NextFunction } from 'express';
import { z } from 'zod';
import { prisma } from '../config/db';
import { AppError } from '../middleware/errorHandler';
import { OrderStatus, PaymentStatus, CouponType } from '@prisma/client';

export async function getAdminMetrics(req: Request, res: Response, next: NextFunction) {
  try {
    const [
      totalOrders,
      totalCustomers,
      totalProducts,
      ordersAggregate,
      pendingOrders,
      paidOrders,
      shippedOrders,
      deliveredOrders,
      lowStockVariants,
      recentOrders,
      topSellingProducts,
    ] = await Promise.all([
      prisma.order.count(),
      prisma.user.count({ where: { role: 'CUSTOMER' } }),
      prisma.product.count(),
      prisma.order.aggregate({
        where: { paymentStatus: PaymentStatus.CAPTURED },
        _sum: { totalAmount: true },
      }),
      prisma.order.count({ where: { status: OrderStatus.PENDING } }),
      prisma.order.count({ where: { status: OrderStatus.PAID } }),
      prisma.order.count({ where: { status: OrderStatus.SHIPPED } }),
      prisma.order.count({ where: { status: OrderStatus.DELIVERED } }),
      prisma.inventory.findMany({
        where: {
          quantity: { lte: 5 },
          trackInventory: true,
        },
        include: {
          variant: {
            include: { product: { select: { title: true, slug: true } } },
          },
        },
        take: 6,
      }),
      prisma.order.findMany({
        include: {
          user: { select: { email: true, firstName: true, lastName: true } },
          items: true,
        },
        orderBy: { createdAt: 'desc' },
        take: 5,
      }),
      prisma.product.findMany({
        orderBy: { salesCount: 'desc' },
        select: {
          id: true,
          title: true,
          slug: true,
          basePrice: true,
          salesCount: true,
          ratingAvg: true,
          productType: true,
          images: { where: { isThumbnail: true }, select: { url: true }, take: 1 },
        },
        take: 5,
      }),
    ]);

    const totalRevenue = ordersAggregate._sum.totalAmount || 0;

    res.json({
      success: true,
      data: {
        metrics: {
          totalRevenue,
          totalOrders,
          totalCustomers,
          totalProducts,
          pendingOrders,
          paidOrders,
          shippedOrders,
          deliveredOrders,
        },
        lowStockItems: lowStockVariants.map((inv) => ({
          id: inv.id,
          productTitle: inv.variant.product.title,
          variantTitle: inv.variant.title,
          sku: inv.variant.sku,
          quantity: inv.quantity,
          threshold: inv.lowStockThreshold,
        })),
        recentOrders,
        topSellingProducts: topSellingProducts.map((p) => ({
          ...p,
          thumbnail: p.images[0]?.url || null,
        })),
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function getAdminOrders(req: Request, res: Response, next: NextFunction) {
  try {
    const { status, page = '1', limit = '15', search } = req.query;
    const pageNum = Math.max(1, parseInt(page as string, 10));
    const pageSize = Math.min(50, parseInt(limit as string, 10));
    const skip = (pageNum - 1) * pageSize;

    const where: any = {};
    if (status && Object.values(OrderStatus).includes(status as OrderStatus)) {
      where.status = status as OrderStatus;
    }
    if (search) {
      const q = (search as string).trim();
      where.OR = [
        { orderNumber: { contains: q, mode: 'insensitive' } },
        { customerName: { contains: q, mode: 'insensitive' } },
        { customerEmail: { contains: q, mode: 'insensitive' } },
      ];
    }

    const [orders, total] = await Promise.all([
      prisma.order.findMany({
        where,
        include: {
          items: true,
          shipments: true,
          payments: true,
        },
        orderBy: { createdAt: 'desc' },
        skip,
        take: pageSize,
      }),
      prisma.order.count({ where }),
    ]);

    res.json({
      success: true,
      data: {
        orders,
        pagination: {
          page: pageNum,
          limit: pageSize,
          total,
          totalPages: Math.ceil(total / pageSize),
        },
      },
    });
  } catch (error) {
    next(error);
  }
}

const updateOrderStatusSchema = z.object({
  status: z.nativeEnum(OrderStatus),
  carrier: z.string().optional(),
  trackingNumber: z.string().optional(),
  trackingUrl: z.string().optional(),
});

export async function updateOrderStatus(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;
    const { status, carrier, trackingNumber, trackingUrl } = updateOrderStatusSchema.parse(req.body);

    const order = await prisma.order.findUnique({
      where: { id },
      include: { shipments: true },
    });

    if (!order) {
      return next(new AppError('Order not found', 404));
    }

    await prisma.$transaction(async (tx) => {
      await tx.order.update({
        where: { id },
        data: { status },
      });

      // If status changed to SHIPPED and tracking provided, update or create shipment
      if (status === OrderStatus.SHIPPED && trackingNumber) {
        if (order.shipments.length > 0) {
          await tx.shipment.update({
            where: { id: order.shipments[0].id },
            data: {
              carrier: carrier || 'BlueDart Express',
              trackingNumber,
              trackingUrl: trackingUrl || null,
              status: 'SHIPPED',
            },
          });
        } else {
          await tx.shipment.create({
            data: {
              orderId: order.id,
              carrier: carrier || 'BlueDart Express',
              trackingNumber,
              trackingUrl: trackingUrl || null,
              status: 'SHIPPED',
            },
          });
        }
      }
    });

    const updated = await prisma.order.findUnique({
      where: { id },
      include: { shipments: true, payments: true, items: true },
    });

    res.json({
      success: true,
      message: `Order status transitioned to ${status}`,
      data: updated,
    });
  } catch (error) {
    next(error);
  }
}

export async function getAdminCustomers(req: Request, res: Response, next: NextFunction) {
  try {
    const customers = await prisma.user.findMany({
      where: { role: 'CUSTOMER' },
      select: {
        id: true,
        email: true,
        firstName: true,
        lastName: true,
        avatar: true,
        createdAt: true,
        customerProfile: true,
        _count: {
          select: { orders: true },
        },
        orders: {
          select: { totalAmount: true, paymentStatus: true },
        },
      },
      orderBy: { createdAt: 'desc' },
    });

    const formatted = customers.map((c) => {
      const totalSpent = c.orders
        .filter((o) => o.paymentStatus === PaymentStatus.CAPTURED)
        .reduce((sum, o) => sum + o.totalAmount, 0);

      return {
        id: c.id,
        name: `${c.firstName} ${c.lastName}`,
        email: c.email,
        phone: c.customerProfile?.phone || null,
        totalOrders: c._count.orders,
        totalSpent: parseFloat(totalSpent.toFixed(2)),
        joinedAt: c.createdAt,
      };
    });

    res.json({
      success: true,
      data: formatted,
    });
  } catch (error) {
    next(error);
  }
}

const couponCreateSchema = z.object({
  code: z.string().min(2),
  description: z.string().optional(),
  discountType: z.nativeEnum(CouponType).default(CouponType.PERCENTAGE),
  discountValue: z.number().positive(),
  minOrderAmount: z.number().min(0).default(0),
  maxDiscountAmount: z.number().optional().nullable(),
  usageLimit: z.number().int().positive().optional().nullable(),
  expiresAt: z.string().datetime().optional().nullable(),
  isActive: z.boolean().default(true),
});

export async function getAdminCoupons(req: Request, res: Response, next: NextFunction) {
  try {
    const coupons = await prisma.coupon.findMany({
      orderBy: { createdAt: 'desc' },
      include: { _count: { select: { usages: true } } },
    });
    res.json({ success: true, data: coupons });
  } catch (error) {
    next(error);
  }
}

export async function createCoupon(req: Request, res: Response, next: NextFunction) {
  try {
    const data = couponCreateSchema.parse(req.body);

    const coupon = await prisma.coupon.create({
      data: {
        ...data,
        code: data.code.toUpperCase().trim(),
        expiresAt: data.expiresAt ? new Date(data.expiresAt) : null,
      },
    });

    res.status(201).json({ success: true, message: 'Coupon created successfully', data: coupon });
  } catch (error) {
    next(error);
  }
}

export async function deleteCoupon(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;
    await prisma.coupon.delete({ where: { id } });
    res.json({ success: true, message: 'Coupon deleted successfully' });
  } catch (error) {
    next(error);
  }
}

export async function getStoreSettings(req: Request, res: Response, next: NextFunction) {
  try {
    const settings = await prisma.storeSetting.findMany();
    const settingsMap = settings.reduce((acc: any, s) => {
      acc[s.key] = s.value;
      return acc;
    }, {});

    res.json({ success: true, data: settingsMap });
  } catch (error) {
    next(error);
  }
}

export async function updateStoreSettings(req: Request, res: Response, next: NextFunction) {
  try {
    const entries = Object.entries(req.body);
    for (const [key, value] of entries) {
      await prisma.storeSetting.upsert({
        where: { key },
        create: { key, value: String(value) },
        update: { value: String(value) },
      });
    }

    res.json({ success: true, message: 'Store settings updated successfully' });
  } catch (error) {
    next(error);
  }
}
