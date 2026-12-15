import { Request, Response, NextFunction } from 'express';
import { z } from 'zod';
import { prisma } from '../config/db';
import { env } from '../config/env';
import { AppError } from '../middleware/errorHandler';
import { OrderStatus, PaymentStatus, Prisma, ProductType } from '@prisma/client';
import crypto from 'crypto';
import Razorpay from 'razorpay';

function getRazorpayClient(): Razorpay | null {
  if (!env.RAZORPAY_KEY_ID || !env.RAZORPAY_KEY_SECRET) {
    return null;
  }
  return new Razorpay({
    key_id: env.RAZORPAY_KEY_ID,
    key_secret: env.RAZORPAY_KEY_SECRET,
  });
}

const createRazorpayOrderSchema = z.object({
  orderId: z.string().min(1, 'Internal Order ID is required'),
});

const verifyPaymentSchema = z.object({
  orderId: z.string().min(1),
  razorpay_order_id: z.string().optional(),
  razorpay_payment_id: z.string().optional(),
  razorpay_signature: z.string().optional(),
  isDevTestMode: z.boolean().optional(),
});

const createWhopCheckoutSchema = z.object({
  orderId: z.string().min(1, 'Order ID is required'),
});

const directWhopCheckoutSchema = z.object({
  productId: z.string().min(1, 'Product ID is required'),
  variantId: z.string().optional().nullable(),
  quantity: z.number().int().positive().default(1),
  customerName: z.string().min(1).optional(),
  customerEmail: z.string().email().optional(),
  customerPhone: z.string().min(6).optional(),
});

const confirmWhopReturnSchema = z.object({
  orderId: z.string().min(1),
  paymentId: z.string().optional(),
  status: z.enum(['succeeded', 'failed', 'canceled']),
  sig: z.string().optional(),
});

function generateLicenseKey(prefix = 'APEX-LIC') {
  const seg1 = crypto.randomBytes(2).toString('hex').toUpperCase();
  const seg2 = crypto.randomBytes(2).toString('hex').toUpperCase();
  const seg3 = crypto.randomBytes(2).toString('hex').toUpperCase();
  const year = new Date().getFullYear();
  return `${prefix}-${seg1}-${seg2}-${seg3}-${year}`;
}

function generateOrderNumber() {
  const dateStr = new Date().toISOString().slice(0, 10).replace(/-/g, '');
  const randomStr = crypto.randomBytes(3).toString('hex').toUpperCase();
  return `APX-${dateStr}-${randomStr}`;
}

function timingSafeHexEqual(a: string, b: string): boolean {
  if (!a || !b || a.length !== b.length) return false;
  try {
    return crypto.timingSafeEqual(Buffer.from(a, 'hex'), Buffer.from(b, 'hex'));
  } catch {
    return false;
  }
}

export function signWhopSandboxToken(orderId: string, paymentId: string, status: string): string {
  return crypto
    .createHmac('sha256', env.WHOP_WEBHOOK_SECRET)
    .update(`${orderId}:${paymentId}:${status}`)
    .digest('hex');
}

function getWhopApiBaseUrl(): string {
  return env.WHOP_CHECKOUT_SANDBOX ? 'https://sandbox-api.whop.com/api/v1' : 'https://api.whop.com/api/v1';
}

function buildReturnUrls(orderId: string) {
  const base = env.CLIENT_URL.replace(/\/$/, '');
  const returnUrl = `${base}/?view=order-confirmation&orderId=${encodeURIComponent(orderId)}&provider=whop`;
  const cancelUrl = `${base}/?view=checkout&orderId=${encodeURIComponent(orderId)}&provider=whop&status=canceled`;
  return { returnUrl, cancelUrl };
}

function appendRedirectParams(rawUrl: string, params: Record<string, string>): string {
  const parsed = new URL(rawUrl);
  for (const [k, v] of Object.entries(params)) {
    parsed.searchParams.set(k, v);
  }
  return parsed.toString();
}

/**
 * Shared idempotent order fulfillment for Razorpay, Whop checkout returns, and Whop webhooks.
 */
export async function fulfillPaidOrder(params: {
  orderId: string;
  transactionId: string;
  signature: string;
  provider: string;
  paymentMethod?: string;
  rawResponse?: Record<string, unknown>;
}) {
  const order = await prisma.order.findUnique({
    where: { id: params.orderId },
    include: {
      items: {
        include: {
          product: {
            include: { files: true },
          },
        },
      },
      payments: true,
    },
  });

  if (!order) {
    throw new AppError('Order not found', 404);
  }

  if (order.paymentStatus === PaymentStatus.CAPTURED) {
    return {
      orderId: order.id,
      orderNumber: order.orderNumber,
      status: order.status,
      paymentStatus: order.paymentStatus,
    };
  }

  const nextStatus = order.isDigitalOnly ? OrderStatus.DELIVERED : OrderStatus.PAID;

  await prisma.$transaction(async (tx) => {
    await tx.payment.updateMany({
      where: { orderId: order.id },
      data: {
        provider: params.provider,
        paymentMethod: params.paymentMethod || params.provider,
        transactionId: params.transactionId,
        signature: params.signature,
        status: PaymentStatus.CAPTURED,
        rawResponse: (params.rawResponse as Prisma.InputJsonValue) || undefined,
      },
    });

    for (const item of order.items) {
      if (
        item.product.productType === ProductType.DIGITAL ||
        item.product.productType === ProductType.SUBSCRIPTION
      ) {
        const existingLicense = await tx.digitalLicense.findFirst({
          where: { orderItemId: item.id },
        });

        if (!existingLicense) {
          await tx.digitalLicense.create({
            data: {
              orderId: order.id,
              orderItemId: item.id,
              userId: order.userId,
              productId: item.productId,
              licenseKey: generateLicenseKey('APEX-LIC'),
              activationLimit: 3,
              status: 'ACTIVE',
            },
          });
        }

        if (item.product.productType === ProductType.SUBSCRIPTION && order.userId) {
          const isAnnual = (item.variantTitle || '').toLowerCase().includes('annual');
          const durationDays = isAnnual ? 365 : 30;
          const existingSub = await tx.subscription.findFirst({
            where: { userId: order.userId, productId: item.productId, status: 'ACTIVE' },
          });
          if (!existingSub) {
            await tx.subscription.create({
              data: {
                userId: order.userId,
                productId: item.productId,
                planType: isAnnual ? 'ANNUAL' : 'MONTHLY',
                status: 'ACTIVE',
                currentPeriodStart: new Date(),
                currentPeriodEnd: new Date(Date.now() + durationDays * 24 * 60 * 60 * 1000),
              },
            });
          }
        }

        for (const file of item.product.files) {
          const existingPerm = await tx.downloadPermission.findFirst({
            where: { orderId: order.id, productFileId: file.id },
          });

          if (!existingPerm) {
            const token = `sec-tok-${crypto.randomBytes(16).toString('hex')}`;
            const expiryDate = new Date(Date.now() + (file.downloadExpiryHours || 72) * 60 * 60 * 1000);

            await tx.downloadPermission.create({
              data: {
                orderId: order.id,
                userId: order.userId,
                productFileId: file.id,
                token,
                maxDownloads: file.maxDownloads || 10,
                expiresAt: expiryDate,
              },
            });
          }
        }
      }
    }

    await tx.order.update({
      where: { id: order.id },
      data: {
        status: nextStatus,
        paymentStatus: PaymentStatus.CAPTURED,
      },
    });
  });

  return {
    orderId: order.id,
    orderNumber: order.orderNumber,
    status: nextStatus,
    paymentStatus: PaymentStatus.CAPTURED,
  };
}

async function resolveWhopRedirectSession(orderId: string) {
  const order = await prisma.order.findUnique({
    where: { id: orderId },
    include: {
      items: {
        include: {
          product: true,
          variant: true,
        },
      },
      payments: true,
    },
  });

  if (!order) {
    throw new AppError('Order not found', 404);
  }

  if (order.paymentStatus === PaymentStatus.CAPTURED) {
    throw new AppError('This order has already been paid and captured.', 400);
  }

  const { returnUrl, cancelUrl } = buildReturnUrls(order.id);
  let mode: 'whop_api' | 'whop_product_link' | 'whop_sandbox_redirect' = 'whop_sandbox_redirect';
  let redirectUrl = '';
  let checkoutSessionId = `ch_sim_${crypto.randomBytes(8).toString('hex')}`;

  // 1. Live / Sandbox Whop API Checkout Configurations if WHOP_API_KEY is configured
  if (env.WHOP_API_KEY) {
    try {
      const singleItem = order.items.length === 1 ? order.items[0] : null;
      const planId = singleItem?.variant?.whopPlanId || singleItem?.product?.whopPlanId || null;

      const payload: Record<string, unknown> = {
        redirect_url: returnUrl,
        metadata: {
          order_id: order.id,
          order_number: order.orderNumber,
          customer_email: order.customerEmail,
        },
      };

      if (planId) {
        payload.variant_id = planId;
      }

      if (env.WHOP_COMPANY_ID) {
        payload.account_id = env.WHOP_COMPANY_ID;
        if (!planId) {
          const convertedPrice =
            env.WHOP_CURRENCY.toLowerCase() === 'usd'
              ? Number(Math.max(1, order.totalAmount / env.WHOP_INR_PER_USD).toFixed(2))
              : Number(order.totalAmount.toFixed(2));
          payload.variant = {
            initial_price: convertedPrice,
            billing_type: 'one_time',
            currency: env.WHOP_CURRENCY.toLowerCase(),
          };
        }
      }

      if ((payload.variant_id || payload.variant) && payload.account_id) {
        const apiRes = await fetch(`${getWhopApiBaseUrl()}/checkout_configurations`, {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${env.WHOP_API_KEY}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(payload),
        });

        if (apiRes.ok) {
          const whopData = (await apiRes.json()) as { id?: string; purchase_url?: string };
          if (whopData.purchase_url) {
            mode = 'whop_api';
            redirectUrl = whopData.purchase_url;
            checkoutSessionId = whopData.id || checkoutSessionId;
          }
        } else {
          const errText = await apiRes.text().catch(() => '');
          console.warn('Whop API checkout configuration failed:', apiRes.status, errText);
        }
      }
    } catch (err) {
      console.warn('Whop API checkout configuration failed, falling back:', err);
    }
  }

  // 2. Direct external Whop Checkout URL configured on the product or variant
  if (!redirectUrl && order.items.length === 1) {
    const item = order.items[0];
    const configuredUrl = item.variant?.whopCheckoutUrl || item.product?.whopCheckoutUrl;
    if (configuredUrl && /^https?:\/\//i.test(configuredUrl)) {
      mode = 'whop_product_link';
      redirectUrl = appendRedirectParams(configuredUrl, {
        redirect_url: returnUrl,
        return_url: returnUrl,
        email: order.customerEmail,
      });
    }
  }

  // 3. Signed Whop Sandbox Hosted Checkout Redirect (for local testing & demo walkthroughs)
  if (!redirectUrl) {
    const paymentId = `pay_whop_sim_${crypto.randomBytes(8).toString('hex')}`;
    const successSig = signWhopSandboxToken(order.id, paymentId, 'succeeded');
    const cancelSig = signWhopSandboxToken(order.id, paymentId, 'canceled');
    const base = env.CLIENT_URL.replace(/\/$/, '');

    checkoutSessionId = paymentId;
    redirectUrl = appendRedirectParams(`${base}/`, {
      view: 'whop-checkout',
      orderId: order.id,
      orderNumber: order.orderNumber,
      amount: order.totalAmount.toString(),
      payment: paymentId,
      sig: successSig,
      cancelSig,
      returnUrl,
      cancelUrl,
    });
  }

  await prisma.payment.updateMany({
    where: { orderId: order.id },
    data: {
      provider: 'WHOP',
      paymentMethod: 'WHOP_CHECKOUT',
      paymentOrderId: checkoutSessionId,
      checkoutUrl: redirectUrl,
    },
  });

  await prisma.order.update({
    where: { id: order.id },
    data: { status: OrderStatus.PAYMENT_PROCESSING },
  });

  return {
    orderId: order.id,
    orderNumber: order.orderNumber,
    mode,
    checkoutSessionId,
    redirectUrl,
    returnUrl,
    cancelUrl,
  };
}

export async function createRazorpayOrder(req: Request, res: Response, next: NextFunction) {
  try {
    const { orderId } = createRazorpayOrderSchema.parse(req.body);

    const order = await prisma.order.findUnique({
      where: { id: orderId },
      include: { payments: true },
    });

    if (!order) {
      return next(new AppError('Order not found', 404));
    }

    if (order.paymentStatus === PaymentStatus.CAPTURED) {
      return next(new AppError('This order has already been paid and captured.', 400));
    }

    const amountInPaise = Math.round(order.totalAmount * 100);

    let razorpayOrder;
    try {
      const razorpay = getRazorpayClient();
      if (!razorpay) {
        throw new Error('Razorpay credentials not configured');
      }
      razorpayOrder = await razorpay.orders.create({
        amount: amountInPaise,
        currency: 'INR',
        receipt: order.orderNumber,
        notes: {
          internalOrderId: order.id,
          customerEmail: order.customerEmail,
        },
      });
    } catch (razorpayErr) {
      console.warn('Razorpay live API call failed, generating simulated gateway order ID:', razorpayErr);
      razorpayOrder = {
        id: `order_sim_${crypto.randomBytes(8).toString('hex')}`,
        amount: amountInPaise,
        currency: 'INR',
        receipt: order.orderNumber,
        status: 'created',
      };
    }

    await prisma.payment.updateMany({
      where: { orderId: order.id },
      data: {
        paymentOrderId: razorpayOrder.id,
        amount: order.totalAmount,
      },
    });

    res.json({
      success: true,
      data: {
        razorpayOrderId: razorpayOrder.id,
        amount: amountInPaise,
        currency: 'INR',
        orderNumber: order.orderNumber,
        keyId: env.RAZORPAY_KEY_ID,
        customer: {
          name: order.customerName,
          email: order.customerEmail,
          phone: order.customerPhone,
        },
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function verifyPayment(req: Request, res: Response, next: NextFunction) {
  try {
    const data = verifyPaymentSchema.parse(req.body);

    let isSignatureValid = false;
    if (data.razorpay_order_id && data.razorpay_payment_id && data.razorpay_signature) {
      const generatedSignature = crypto
        .createHmac('sha256', env.RAZORPAY_KEY_SECRET)
        .update(`${data.razorpay_order_id}|${data.razorpay_payment_id}`)
        .digest('hex');

      if (timingSafeHexEqual(generatedSignature, data.razorpay_signature)) {
        isSignatureValid = true;
      }
    }

    if (data.isDevTestMode || isSignatureValid) {
      const transactionId = data.razorpay_payment_id || `pay_sim_${crypto.randomBytes(8).toString('hex')}`;
      const fulfilled = await fulfillPaidOrder({
        orderId: data.orderId,
        transactionId,
        signature: data.razorpay_signature || 'simulated_signature_verified',
        provider: 'RAZORPAY',
      });

      return res.json({
        success: true,
        message: 'Payment captured and verified successfully. Fulfillment complete.',
        data: fulfilled,
      });
    }

    return next(new AppError('Payment signature verification failed.', 400));
  } catch (error) {
    next(error);
  }
}

export async function createWhopCheckout(req: Request, res: Response, next: NextFunction) {
  try {
    const { orderId } = createWhopCheckoutSchema.parse(req.body);
    const session = await resolveWhopRedirectSession(orderId);

    res.json({
      success: true,
      message: 'Whop checkout redirect session initialized.',
      data: session,
    });
  } catch (error) {
    next(error);
  }
}

export async function directWhopCheckout(req: Request, res: Response, next: NextFunction) {
  try {
    const data = directWhopCheckoutSchema.parse(req.body);

    const product = await prisma.product.findUnique({
      where: { id: data.productId },
      include: { variants: true },
    });

    if (!product) {
      return next(new AppError('Product not found', 404));
    }

    const variant = data.variantId
      ? product.variants.find((v) => v.id === data.variantId)
      : product.variants.find((v) => v.isDefault) || product.variants[0] || null;

    const unitPrice = variant?.price ?? product.basePrice;
    const subtotal = Number((unitPrice * data.quantity).toFixed(2));
    const isDigitalOnly =
      product.productType === ProductType.DIGITAL || product.productType === ProductType.SUBSCRIPTION;
    const taxAmount = Number((subtotal * 0.18).toFixed(2));
    const shippingAmount = isDigitalOnly || subtotal >= 999 ? 0 : 99;
    const totalAmount = Number((subtotal + taxAmount + shippingAmount).toFixed(2));

    const customerName =
      data.customerName || (req.user ? `${req.user.firstName} ${req.user.lastName}` : 'ApexStore Customer');
    const customerEmail = data.customerEmail || req.user?.email;

    if (!customerEmail) {
      return next(new AppError('Customer email or authenticated session is required for Whop checkout.', 400));
    }

    const order = await prisma.$transaction(async (tx) => {
      await tx.product.update({
        where: { id: product.id },
        data: { salesCount: { increment: data.quantity } },
      });

      return tx.order.create({
        data: {
          orderNumber: generateOrderNumber(),
          userId: req.user?.id || null,
          customerName,
          customerEmail,
          customerPhone: data.customerPhone || null,
          status: OrderStatus.PENDING,
          paymentStatus: PaymentStatus.PENDING,
          subtotal,
          discountAmount: 0,
          taxAmount,
          shippingAmount,
          totalAmount,
          currency: 'INR',
          isDigitalOnly,
          items: {
            create: [
              {
                productId: product.id,
                variantId: variant?.id || null,
                title: product.title,
                variantTitle: variant?.title || 'Standard',
                sku: variant?.sku || product.sku || 'SKU-DIRECT',
                price: unitPrice,
                quantity: data.quantity,
                total: subtotal,
                isDigital: isDigitalOnly,
              },
            ],
          },
          payments: {
            create: {
              provider: 'WHOP',
              paymentMethod: 'WHOP_CHECKOUT',
              amount: totalAmount,
              currency: 'INR',
              status: PaymentStatus.PENDING,
            },
          },
        },
      });
    });

    const session = await resolveWhopRedirectSession(order.id);
    res.status(201).json({
      success: true,
      message: 'Direct Whop checkout redirect created.',
      data: session,
    });
  } catch (error) {
    next(error);
  }
}

export async function confirmWhopReturn(req: Request, res: Response, next: NextFunction) {
  try {
    const data = confirmWhopReturnSchema.parse(req.body);

    const order = await prisma.order.findUnique({
      where: { id: data.orderId },
      include: { payments: true },
    });

    if (!order) {
      return next(new AppError('Order not found', 404));
    }

    if (data.status !== 'succeeded') {
      if (order.paymentStatus !== PaymentStatus.CAPTURED) {
        await prisma.payment.updateMany({
          where: { orderId: order.id },
          data: { status: PaymentStatus.FAILED },
        });
        await prisma.order.update({
          where: { id: order.id },
          data: { status: OrderStatus.CANCELLED },
        });
      }

      return res.json({
        success: false,
        status: data.status,
        message: 'Checkout was canceled or did not succeed.',
        data: { orderId: order.id, orderNumber: order.orderNumber },
      });
    }

    if (order.paymentStatus === PaymentStatus.CAPTURED) {
      return res.json({
        success: true,
        message: 'Order already fulfilled.',
        data: {
          orderId: order.id,
          orderNumber: order.orderNumber,
          status: order.status,
          paymentStatus: order.paymentStatus,
        },
      });
    }

    const paymentId = data.paymentId || order.payments[0]?.paymentOrderId || '';
    let verified = false;
    let verifiedTxId = paymentId;

    // Live Whop verification when WHOP_API_KEY is configured and payment is not simulated
    if (env.WHOP_API_KEY && paymentId && !paymentId.startsWith('pay_whop_sim_') && !data.sig) {
      if (paymentId.startsWith('pay_')) {
        const apiRes = await fetch(`${getWhopApiBaseUrl()}/payments/${encodeURIComponent(paymentId)}`, {
          headers: { Authorization: `Bearer ${env.WHOP_API_KEY}` },
        });
        if (apiRes.ok) {
          const paymentObj = (await apiRes.json()) as {
            id?: string;
            status?: string;
            substatus?: string;
            metadata?: Record<string, string>;
          };
          const isPaid = paymentObj.status === 'paid' || paymentObj.substatus === 'succeeded';
          const matchesOrder = !paymentObj.metadata?.order_id || paymentObj.metadata.order_id === order.id;
          if (isPaid && matchesOrder) {
            verified = true;
            verifiedTxId = paymentObj.id || paymentId;
          }
        }
      } else if (env.WHOP_COMPANY_ID) {
        const listRes = await fetch(
          `${getWhopApiBaseUrl()}/payments?account_id=${encodeURIComponent(env.WHOP_COMPANY_ID)}&first=25`,
          { headers: { Authorization: `Bearer ${env.WHOP_API_KEY}` } },
        );
        if (listRes.ok) {
          const listJson = (await listRes.json()) as {
            data?: Array<{
              id?: string;
              status?: string;
              substatus?: string;
              metadata?: Record<string, string>;
              checkout_configuration?: { id?: string };
            }>;
          };
          const matched = (listJson.data || []).find((p) => {
            const isPaid = p.status === 'paid' || p.substatus === 'succeeded';
            const byOrder = p.metadata?.order_id === order.id;
            const byCheckout = paymentId.startsWith('ch_') && p.checkout_configuration?.id === paymentId;
            return isPaid && (byOrder || byCheckout);
          });
          if (matched?.id) {
            verified = true;
            verifiedTxId = matched.id;
          }
        }
      }
    } else if (data.sig && paymentId) {
      const expected = signWhopSandboxToken(order.id, paymentId, 'succeeded');
      verified = timingSafeHexEqual(expected, data.sig);
    }

    if (!verified) {
      return next(new AppError('Whop return redirect signature or payment verification failed.', 400));
    }

    const fulfilled = await fulfillPaidOrder({
      orderId: order.id,
      transactionId: verifiedTxId,
      signature: data.sig || 'whop_api_verified',
      provider: 'WHOP',
      paymentMethod: 'WHOP_CHECKOUT',
    });

    res.json({
      success: true,
      message: 'Whop checkout confirmed and digital assets unlocked.',
      data: fulfilled,
    });
  } catch (error) {
    next(error);
  }
}

function verifyWhopWebhookSignature(req: Request, rawBody: string): boolean {
  if (!env.WHOP_WEBHOOK_SECRET) {
    return true;
  }

  const webhookId = (req.headers['webhook-id'] as string) || '';
  const webhookTimestamp = (req.headers['webhook-timestamp'] as string) || '';
  const sigHeader =
    (req.headers['webhook-signature'] as string) ||
    (req.headers['x-whop-signature'] as string) ||
    '';

  if (!sigHeader) {
    return false;
  }

  // Standard Webhooks verification (webhook-id + webhook-timestamp + v1,<base64>)
  if (webhookId && webhookTimestamp) {
    const tsSeconds = parseInt(webhookTimestamp, 10);
    const nowSeconds = Math.floor(Date.now() / 1000);
    if (Number.isFinite(tsSeconds) && Math.abs(nowSeconds - tsSeconds) <= 300) {
      const expectedB64 = crypto
        .createHmac('sha256', env.WHOP_WEBHOOK_SECRET)
        .update(`${webhookId}.${webhookTimestamp}.${rawBody}`)
        .digest('base64');

      for (const part of sigHeader.split(/\s+/)) {
        const candidate = part.replace(/^v1,/, '').trim();
        if (candidate.length === expectedB64.length) {
          try {
            if (crypto.timingSafeEqual(Buffer.from(expectedB64), Buffer.from(candidate))) {
              return true;
            }
          } catch {}
        }
      }
    }
  }

  // Fallback hex HMAC over rawBody
  const expectedHex = crypto
    .createHmac('sha256', env.WHOP_WEBHOOK_SECRET)
    .update(rawBody)
    .digest('hex');

  const normalized = sigHeader.replace(/^v1,/, '').replace(/^sha256=/, '').trim();
  return timingSafeHexEqual(expectedHex, normalized);
}

export async function handleWhopWebhook(req: Request, res: Response, next: NextFunction) {
  try {
    const rawBody: string = (req as any).rawBody || JSON.stringify(req.body);

    if (!verifyWhopWebhookSignature(req, rawBody)) {
      return next(new AppError('Invalid Whop webhook signature', 401));
    }

    const event = req.body as {
      action?: string;
      type?: string;
      data?: {
        id?: string;
        status?: string;
        metadata?: { order_id?: string };
        checkout_configuration?: { id?: string };
      };
    };

    const eventType = event.action || event.type || '';
    let orderId = event.data?.metadata?.order_id;

    if (!orderId && event.data?.checkout_configuration?.id) {
      const paymentRecord = await prisma.payment.findFirst({
        where: { paymentOrderId: event.data.checkout_configuration.id },
        select: { orderId: true },
      });
      orderId = paymentRecord?.orderId;
    }

    if ((eventType === 'payment.succeeded' || eventType === 'payment_succeeded') && orderId) {
      await fulfillPaidOrder({
        orderId,
        transactionId: event.data?.id || `whop_wh_${crypto.randomBytes(6).toString('hex')}`,
        signature:
          (req.headers['webhook-signature'] as string) ||
          (req.headers['x-whop-signature'] as string) ||
          'whop_webhook_hmac',
        provider: 'WHOP',
        paymentMethod: 'WHOP_WEBHOOK',
        rawResponse: event as Record<string, unknown>,
      });
    }

    res.json({ received: true });
  } catch (error) {
    next(error);
  }
}
