import { Request, Response, NextFunction } from 'express';
import { z } from 'zod';
import { prisma } from '../config/db';
import { AppError } from '../middleware/errorHandler';
import { OrderStatus, PaymentStatus, ProductType, CouponType } from '@prisma/client';
import crypto from 'crypto';

const createOrderSchema = z.object({
  customerName: z.string().min(1, 'Name is required'),
  customerEmail: z.string().email('Valid email is required'),
  customerPhone: z.string().min(8, 'Phone number is required'),
  customerNotes: z.string().optional(),
  shippingAddress: z
    .object({
      fullName: z.string().min(1),
      phone: z.string().min(1),
      addressLine1: z.string().min(1),
      addressLine2: z.string().optional(),
      city: z.string().min(1),
      state: z.string().min(1),
      postalCode: z.string().min(1),
      country: z.string().default('India'),
    })
    .optional()
    .nullable(),
  billingAddress: z
    .object({
      fullName: z.string().min(1),
      phone: z.string().min(1),
      addressLine1: z.string().min(1),
      addressLine2: z.string().optional(),
      city: z.string().min(1),
      state: z.string().min(1),
      postalCode: z.string().min(1),
      country: z.string().default('India'),
    })
    .optional()
    .nullable(),
  paymentProvider: z.enum(['RAZORPAY', 'SANDBOX', 'STRIPE', 'WHOP']).default('RAZORPAY'),
  paymentMethod: z.string().default('UPI'),
  couponCode: z.string().optional().nullable(),
});

function generateOrderNumber() {
  const dateStr = new Date().toISOString().slice(0, 10).replace(/-/g, '');
  const randomStr = crypto.randomBytes(3).toString('hex').toUpperCase();
  return `APX-${dateStr}-${randomStr}`;
}

export async function createOrder(req: Request, res: Response, next: NextFunction) {
  try {
    const data = createOrderSchema.parse(req.body);
    const userId = req.user?.id || null;
    const sessionId = req.sessionId;

    // Fetch current cart
    const cart = await prisma.cart.findFirst({
      where: userId ? { userId } : { sessionId },
      include: {
        items: {
          include: {
            product: {
              include: {
                files: true,
                variants: { include: { inventory: true } },
              },
            },
            variant: { include: { inventory: true } },
          },
        },
      },
    });

    if (!cart || cart.items.length === 0) {
      return next(new AppError('Your cart is empty. Please add items before checking out.', 400));
    }

    // Check if purely digital
    const isDigitalOnly = cart.items.every(
      (item) => item.product.productType === ProductType.DIGITAL || item.product.productType === ProductType.SUBSCRIPTION
    );

    if (!isDigitalOnly && !data.shippingAddress) {
      return next(new AppError('Shipping address is required for physical goods delivery.', 400));
    }

    // Verify inventory and calculate subtotal
    let subtotal = 0;
    for (const item of cart.items) {
      const price = item.variant?.price ?? item.product.basePrice;
      subtotal += price * item.quantity;

      if (item.product.productType === ProductType.PHYSICAL && item.variant?.inventory) {
        if (item.variant.inventory.quantity < item.quantity) {
          return next(
            new AppError(
              `Item "${item.product.title} (${item.variant.title})" has only ${item.variant.inventory.quantity} units left in stock.`,
              400
            )
          );
        }
      }
    }

    // Coupon discount calculation
    let discountAmount = 0;
    const appliedCode = data.couponCode || cart.couponCode;
    let couponRecord = null;

    if (appliedCode) {
      couponRecord = await prisma.coupon.findUnique({
        where: { code: appliedCode.toUpperCase().trim() },
      });

      if (couponRecord && couponRecord.isActive && (!couponRecord.expiresAt || new Date() <= couponRecord.expiresAt)) {
        if (subtotal >= couponRecord.minOrderAmount) {
          if (couponRecord.discountType === CouponType.PERCENTAGE) {
            discountAmount = (subtotal * couponRecord.discountValue) / 100;
            if (couponRecord.maxDiscountAmount && discountAmount > couponRecord.maxDiscountAmount) {
              discountAmount = couponRecord.maxDiscountAmount;
            }
          } else if (couponRecord.discountType === CouponType.FIXED_AMOUNT) {
            discountAmount = Math.min(couponRecord.discountValue, subtotal);
          }
        }
      }
    }

    const taxableAmount = Math.max(0, subtotal - discountAmount);
    const taxAmount = parseFloat((taxableAmount * 0.18).toFixed(2));
    const shippingAmount = isDigitalOnly || taxableAmount >= 999 ? 0 : 99;
    const totalAmount = parseFloat((taxableAmount + taxAmount + shippingAmount).toFixed(2));

    const orderNumber = generateOrderNumber();

    // Execute atomic creation & inventory decrement
    const result = await prisma.$transaction(async (tx) => {
      // 1. Decrement inventory for physical goods
      for (const item of cart.items) {
        if (item.product.productType === ProductType.PHYSICAL && item.variantId) {
          await tx.inventory.updateMany({
            where: { variantId: item.variantId },
            data: { quantity: { decrement: item.quantity } },
          });
        }
        // Increment product sales count
        await tx.product.update({
          where: { id: item.productId },
          data: { salesCount: { increment: item.quantity } },
        });
      }

      // 2. Create the Order
      const order = await tx.order.create({
        data: {
          orderNumber,
          userId,
          customerName: data.customerName,
          customerEmail: data.customerEmail,
          customerPhone: data.customerPhone,
          customerNotes: data.customerNotes || null,
          status: OrderStatus.PENDING,
          paymentStatus: PaymentStatus.PENDING,
          subtotal,
          discountAmount,
          taxAmount,
          shippingAmount,
          totalAmount,
          currency: 'INR',
          isDigitalOnly,
          shippingAddressSnapshot: data.shippingAddress ? (data.shippingAddress as any) : undefined,
          billingAddressSnapshot: data.billingAddress
            ? (data.billingAddress as any)
            : data.shippingAddress
            ? (data.shippingAddress as any)
            : undefined,
          items: {
            create: cart.items.map((item) => ({
              productId: item.productId,
              variantId: item.variantId,
              title: item.product.title,
              variantTitle: item.variant?.title || 'Standard',
              sku: item.variant?.sku || item.product.sku || 'SKU-UNKNOWN',
              price: item.variant?.price ?? item.product.basePrice,
              quantity: item.quantity,
              total: (item.variant?.price ?? item.product.basePrice) * item.quantity,
              isDigital:
                item.product.productType === ProductType.DIGITAL ||
                item.product.productType === ProductType.SUBSCRIPTION,
            })),
          },
          payments: {
            create: {
              provider: data.paymentProvider,
              paymentMethod: data.paymentMethod,
              amount: totalAmount,
              currency: 'INR',
              status: PaymentStatus.PENDING,
            },
          },
        },
        include: {
          items: {
            include: {
              product: {
                include: {
                  files: true,
                },
              },
            },
          },
          payments: true,
        },
      });

      // 3. Record coupon usage if applied
      if (couponRecord) {
        await tx.couponUsage.create({
          data: {
            couponId: couponRecord.id,
            userId,
            orderId: order.id,
            discountAmount,
          },
        });
        await tx.coupon.update({
          where: { id: couponRecord.id },
          data: { usageCount: { increment: 1 } },
        });
      }

      // 4. Empty the cart
      await tx.cartItem.deleteMany({ where: { cartId: cart.id } });
      await tx.cart.update({
        where: { id: cart.id },
        data: { couponCode: null, discountTotal: 0 },
      });

      return order;
    });

    res.status(201).json({
      success: true,
      message: 'Order created successfully. Ready for payment capture.',
      data: {
        order: result,
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function getOrderById(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;

    const order = await prisma.order.findUnique({
      where: { id },
      include: {
        items: {
          include: {
            product: {
              include: {
                images: { where: { isThumbnail: true } },
              },
            },
            digitalLicense: true,
          },
        },
        payments: true,
        shipments: true,
        downloadPermissions: {
          include: {
            productFile: true,
          },
        },
      },
    });

    if (!order) {
      return next(new AppError('Order not found', 404));
    }

    // Security check: If order has userId, verify caller owns it or is admin
    if (order.userId && req.user && req.user.role !== 'ADMIN' && order.userId !== req.user.id) {
      return next(new AppError('Unauthorized access to this order', 403));
    }

    res.json({
      success: true,
      data: order,
    });
  } catch (error) {
    next(error);
  }
}

export async function getCustomerOrders(req: Request, res: Response, next: NextFunction) {
  try {
    const orders = await prisma.order.findMany({
      where: { userId: req.user!.id },
      include: {
        items: {
          include: {
            product: {
              include: { images: { where: { isThumbnail: true } } },
            },
          },
        },
        payments: true,
        shipments: true,
      },
      orderBy: { createdAt: 'desc' },
    });

    res.json({
      success: true,
      data: orders,
    });
  } catch (error) {
    next(error);
  }
}

export async function trackOrderByNumber(req: Request, res: Response, next: NextFunction) {
  try {
    const orderNumber = req.params.orderNumber as string;

    const order = await prisma.order.findUnique({
      where: { orderNumber: orderNumber.trim() },
      select: {
        id: true,
        orderNumber: true,
        customerName: true,
        status: true,
        paymentStatus: true,
        isDigitalOnly: true,
        createdAt: true,
        totalAmount: true,
        shippingAddressSnapshot: true,
        shipments: true,
        items: {
          select: {
            id: true,
            title: true,
            variantTitle: true,
            quantity: true,
            price: true,
            isDigital: true,
          },
        },
      },
    });

    if (!order) {
      return next(new AppError('No order found matching the provided order number.', 404));
    }

    res.json({
      success: true,
      data: order,
    });
  } catch (error) {
    next(error);
  }
}
