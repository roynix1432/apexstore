import { Request, Response, NextFunction } from 'express';
import { z } from 'zod';
import { prisma } from '../config/db';
import { AppError } from '../middleware/errorHandler';
import { CouponType, ProductType } from '@prisma/client';

const cartItemSchema = z.object({
  productId: z.string().min(1),
  variantId: z.string().optional().nullable(),
  quantity: z.number().int().positive().default(1),
});

const couponSchema = z.object({
  code: z.string().min(1),
});

async function findOrCreateCart(userId?: string, sessionId?: string) {
  if (userId) {
    let cart = await prisma.cart.findFirst({
      where: { userId },
      include: {
        items: {
          include: {
            product: {
              include: {
                images: { where: { isThumbnail: true } },
              },
            },
            variant: {
              include: { inventory: true },
            },
          },
        },
      },
    });

    if (!cart) {
      cart = await prisma.cart.create({
        data: { userId },
        include: {
          items: {
            include: {
              product: {
                include: { images: { where: { isThumbnail: true } } },
              },
              variant: { include: { inventory: true } },
            },
          },
        },
      });
    }
    return cart;
  }

  if (sessionId) {
    let cart = await prisma.cart.findFirst({
      where: { sessionId },
      include: {
        items: {
          include: {
            product: {
              include: {
                images: { where: { isThumbnail: true } },
              },
            },
            variant: {
              include: { inventory: true },
            },
          },
        },
      },
    });

    if (!cart) {
      cart = await prisma.cart.create({
        data: { sessionId },
        include: {
          items: {
            include: {
              product: {
                include: { images: { where: { isThumbnail: true } } },
              },
              variant: { include: { inventory: true } },
            },
          },
        },
      });
    }
    return cart;
  }

  throw new AppError('A valid user session or session ID is required for cart operations', 400);
}

function calculateTotals(items: any[], coupon?: any) {
  let subtotal = 0;
  for (const item of items) {
    subtotal += item.unitPrice * item.quantity;
  }

  let discount = 0;
  if (coupon && coupon.isActive) {
    if (subtotal >= coupon.minOrderAmount) {
      if (coupon.discountType === CouponType.PERCENTAGE) {
        discount = (subtotal * coupon.discountValue) / 100;
        if (coupon.maxDiscountAmount && discount > coupon.maxDiscountAmount) {
          discount = coupon.maxDiscountAmount;
        }
      } else if (coupon.discountType === CouponType.FIXED_AMOUNT) {
        discount = Math.min(coupon.discountValue, subtotal);
      }
    }
  }

  // Check if purely digital
  const isPurelyDigital = items.length > 0 && items.every((i) => i.product.productType === ProductType.DIGITAL || i.product.productType === ProductType.SUBSCRIPTION);

  // Standard GST 18% calculation
  const taxableAmount = Math.max(0, subtotal - discount);
  const tax = parseFloat((taxableAmount * 0.18).toFixed(2));
  const shipping = isPurelyDigital || taxableAmount >= 999 ? 0 : (items.length > 0 ? 99 : 0);
  const total = parseFloat((taxableAmount + tax + shipping).toFixed(2));

  return {
    subtotal: parseFloat(subtotal.toFixed(2)),
    discountTotal: parseFloat(discount.toFixed(2)),
    taxTotal: tax,
    shippingTotal: shipping,
    total,
    isPurelyDigital,
  };
}

export async function getCart(req: Request, res: Response, next: NextFunction) {
  try {
    const cart = await findOrCreateCart(req.user?.id, req.sessionId);

    let coupon = null;
    if (cart.couponCode) {
      coupon = await prisma.coupon.findUnique({
        where: { code: cart.couponCode },
      });
    }

    const totals = calculateTotals(cart.items, coupon);

    res.json({
      success: true,
      data: {
        cart: {
          id: cart.id,
          couponCode: cart.couponCode,
          items: cart.items.map((item) => ({
            id: item.id,
            productId: item.productId,
            variantId: item.variantId,
            title: item.product.title,
            variantTitle: item.variant?.title || 'Standard',
            sku: item.variant?.sku || item.product.sku,
            thumbnail: item.product.images[0]?.url || null,
            productType: item.product.productType,
            unitPrice: item.unitPrice,
            quantity: item.quantity,
            total: item.unitPrice * item.quantity,
            stockQuantity: item.variant?.inventory?.quantity ?? 999,
          })),
          ...totals,
          coupon: coupon
            ? {
                code: coupon.code,
                description: coupon.description,
                discountValue: coupon.discountValue,
                discountType: coupon.discountType,
              }
            : null,
        },
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function addToCart(req: Request, res: Response, next: NextFunction) {
  try {
    const { productId, variantId, quantity } = cartItemSchema.parse(req.body);
    const cart = await findOrCreateCart(req.user?.id, req.sessionId);

    const product = await prisma.product.findUnique({
      where: { id: productId },
      include: {
        variants: { include: { inventory: true } },
      },
    });

    if (!product) {
      return next(new AppError('Product not found', 404));
    }

    // Determine variant
    const selectedVariant = variantId
      ? product.variants.find((v) => v.id === variantId)
      : product.variants.find((v) => v.isDefault) || product.variants[0];

    const price = selectedVariant?.price ?? product.basePrice;

    // Check inventory if physical product
    if (product.productType === ProductType.PHYSICAL && selectedVariant?.inventory) {
      const available = selectedVariant.inventory.quantity;
      if (available < quantity) {
        return next(new AppError(`Only ${available} units available in stock.`, 400));
      }
    }

    // Check if item already in cart
    const existingItem = await prisma.cartItem.findFirst({
      where: {
        cartId: cart.id,
        productId,
        variantId: selectedVariant?.id || null,
      },
    });

    if (existingItem) {
      const newQty = existingItem.quantity + quantity;
      if (
        product.productType === ProductType.PHYSICAL &&
        selectedVariant?.inventory &&
        selectedVariant.inventory.quantity < newQty
      ) {
        return next(
          new AppError(
            `Cannot add ${quantity} more units. You already have ${existingItem.quantity} in cart and only ${selectedVariant.inventory.quantity} exist in stock.`,
            400
          )
        );
      }

      await prisma.cartItem.update({
        where: { id: existingItem.id },
        data: { quantity: newQty },
      });
    } else {
      await prisma.cartItem.create({
        data: {
          cartId: cart.id,
          productId,
          variantId: selectedVariant?.id || null,
          quantity,
          unitPrice: price,
        },
      });
    }

    // Return updated cart
    return getCart(req, res, next);
  } catch (error) {
    next(error);
  }
}

export async function updateCartItemQuantity(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;
    const { quantity } = z.object({ quantity: z.number().int().min(1) }).parse(req.body);

    const item = await prisma.cartItem.findUnique({
      where: { id },
      include: {
        product: true,
        variant: { include: { inventory: true } },
      },
    });

    if (!item) {
      return next(new AppError('Cart item not found', 404));
    }

    if (item.product.productType === ProductType.PHYSICAL && item.variant?.inventory) {
      if (item.variant.inventory.quantity < quantity) {
        return next(new AppError(`Only ${item.variant.inventory.quantity} units available.`, 400));
      }
    }

    await prisma.cartItem.update({
      where: { id },
      data: { quantity },
    });

    return getCart(req, res, next);
  } catch (error) {
    next(error);
  }
}

export async function removeCartItem(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;
    await prisma.cartItem.deleteMany({
      where: { id },
    });

    return getCart(req, res, next);
  } catch (error) {
    next(error);
  }
}

export async function applyCoupon(req: Request, res: Response, next: NextFunction) {
  try {
    const { code } = couponSchema.parse(req.body);
    const cart = await findOrCreateCart(req.user?.id, req.sessionId);

    const coupon = await prisma.coupon.findUnique({
      where: { code: code.toUpperCase().trim() },
    });

    if (!coupon || !coupon.isActive) {
      return next(new AppError('Invalid or inactive coupon code.', 400));
    }

    if (coupon.expiresAt && new Date() > coupon.expiresAt) {
      return next(new AppError('This coupon has expired.', 400));
    }

    if (coupon.usageLimit && coupon.usageCount >= coupon.usageLimit) {
      return next(new AppError('This coupon has reached its maximum redemption limit.', 400));
    }

    await prisma.cart.update({
      where: { id: cart.id },
      data: { couponCode: coupon.code },
    });

    return getCart(req, res, next);
  } catch (error) {
    next(error);
  }
}

export async function removeCoupon(req: Request, res: Response, next: NextFunction) {
  try {
    const cart = await findOrCreateCart(req.user?.id, req.sessionId);

    await prisma.cart.update({
      where: { id: cart.id },
      data: { couponCode: null, discountTotal: 0 },
    });

    return getCart(req, res, next);
  } catch (error) {
    next(error);
  }
}
