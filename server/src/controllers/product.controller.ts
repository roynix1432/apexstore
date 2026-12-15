import { Request, Response, NextFunction } from 'express';
import { z } from 'zod';
import { prisma } from '../config/db';
import { AppError } from '../middleware/errorHandler';
import { ProductType, ProductStatus, Prisma } from '@prisma/client';

const safeHttpUrlSchema = z
  .string()
  .url('Must be a valid URL')
  .refine((u) => /^https?:\/\//i.test(u), 'URL must use http or https')
  .optional()
  .nullable();

const productSchema = z.object({
  title: z.string().min(1, 'Title is required'),
  slug: z.string().min(1, 'Slug is required'),
  description: z.string().min(1, 'Description is required'),
  shortDescription: z.string().optional(),
  productType: z.nativeEnum(ProductType).default(ProductType.PHYSICAL),
  status: z.nativeEnum(ProductStatus).default(ProductStatus.PUBLISHED),
  basePrice: z.number().positive('Price must be greater than 0'),
  compareAtPrice: z.number().optional().nullable(),
  isFeatured: z.boolean().default(false),
  isTrending: z.boolean().default(false),
  categoryId: z.string().min(1, 'Category is required'),
  brandId: z.string().optional().nullable(),
  sku: z.string().optional().nullable(),
  tags: z.array(z.string()).default([]),
  specifications: z.record(z.any()).optional().nullable(),
  returnPolicy: z.string().optional().nullable(),
  deliveryInfo: z.string().optional().nullable(),
  whopPlanId: z.string().optional().nullable(),
  whopCheckoutUrl: safeHttpUrlSchema,
  images: z.array(
    z.object({
      url: z.string().min(1),
      altText: z.string().optional(),
      isThumbnail: z.boolean().default(false),
    })
  ).optional(),
  variants: z.array(
    z.object({
      title: z.string().min(1),
      sku: z.string().min(1),
      price: z.number().positive(),
      compareAtPrice: z.number().optional().nullable(),
      attributes: z.record(z.any()),
      isDefault: z.boolean().default(false),
      quantity: z.number().int().min(0).default(10),
      whopPlanId: z.string().optional().nullable(),
      whopCheckoutUrl: safeHttpUrlSchema,
    })
  ).optional(),
});

export async function getProducts(req: Request, res: Response, next: NextFunction) {
  try {
    const {
      category,
      brand,
      minPrice,
      maxPrice,
      rating,
      inStock,
      productType,
      search,
      sort = 'popularity',
      page = '1',
      limit = '12',
    } = req.query;

    const pageNum = Math.max(1, parseInt(page as string, 10));
    const pageSize = Math.min(200, Math.max(1, parseInt(limit as string, 10)));
    const skip = (pageNum - 1) * pageSize;

    const where: Prisma.ProductWhereInput = {
      status: ProductStatus.PUBLISHED,
    };

    // Category filter (handles category and its children)
    if (category) {
      const categoryRecord = await prisma.category.findFirst({
        where: { OR: [{ slug: category as string }, { id: category as string }] },
        include: { children: { select: { id: true } } },
      });

      if (categoryRecord) {
        const categoryIds = [categoryRecord.id, ...categoryRecord.children.map((c) => c.id)];
        where.categoryId = { in: categoryIds };
      }
    }

    // Brand filter
    if (brand) {
      const brandRecord = await prisma.brand.findFirst({
        where: { OR: [{ slug: brand as string }, { id: brand as string }] },
      });
      if (brandRecord) {
        where.brandId = brandRecord.id;
      }
    }

    // Product Type filter
    if (productType && Object.values(ProductType).includes(productType as ProductType)) {
      where.productType = productType as ProductType;
    }

    // Price range
    if (minPrice || maxPrice) {
      where.basePrice = {};
      if (minPrice) where.basePrice.gte = parseFloat(minPrice as string);
      if (maxPrice) where.basePrice.lte = parseFloat(maxPrice as string);
    }

    // Rating filter
    if (rating) {
      where.ratingAvg = { gte: parseFloat(rating as string) };
    }

    // Search query
    if (search) {
      const query = (search as string).trim();
      where.OR = [
        { title: { contains: query, mode: 'insensitive' } },
        { description: { contains: query, mode: 'insensitive' } },
        { tags: { hasSome: [query.toLowerCase()] } },
      ];
    }

    // Sorting
    let orderBy: Prisma.ProductOrderByWithRelationInput = { salesCount: 'desc' };
    if (sort === 'price_asc') {
      orderBy = { basePrice: 'asc' };
    } else if (sort === 'price_desc') {
      orderBy = { basePrice: 'desc' };
    } else if (sort === 'newest') {
      orderBy = { createdAt: 'desc' };
    } else if (sort === 'rating') {
      orderBy = { ratingAvg: 'desc' };
    }

    const [products, totalCount] = await Promise.all([
      prisma.product.findMany({
        where,
        include: {
          images: { orderBy: { isThumbnail: 'desc' } },
          category: { select: { id: true, name: true, slug: true } },
          brand: { select: { id: true, name: true, slug: true } },
          variants: {
            include: { inventory: true },
            orderBy: { isDefault: 'desc' },
          },
        },
        orderBy,
        skip,
        take: pageSize,
      }),
      prisma.product.count({ where }),
    ]);

    // Optional stock filter on fetched variants
    let result = products;
    if (inStock === 'true') {
      result = products.filter((p) =>
        p.productType !== ProductType.PHYSICAL ||
        p.variants.some((v) => (v.inventory?.quantity ?? 0) > 0)
      );
    }

    res.json({
      success: true,
      data: {
        products: result,
        pagination: {
          page: pageNum,
          limit: pageSize,
          total: totalCount,
          totalPages: Math.ceil(totalCount / pageSize),
        },
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function getFeaturedProducts(req: Request, res: Response, next: NextFunction) {
  try {
    const [featured, trending, digitalSpotlight] = await Promise.all([
      prisma.product.findMany({
        where: { isFeatured: true, status: ProductStatus.PUBLISHED },
        include: {
          images: true,
          category: true,
          brand: true,
          variants: { include: { inventory: true } },
        },
        take: 8,
      }),
      prisma.product.findMany({
        where: { isTrending: true, status: ProductStatus.PUBLISHED },
        include: {
          images: true,
          category: true,
          brand: true,
          variants: { include: { inventory: true } },
        },
        take: 8,
      }),
      prisma.product.findMany({
        where: { productType: ProductType.DIGITAL, status: ProductStatus.PUBLISHED },
        include: {
          images: true,
          category: true,
          files: { select: { id: true, title: true, version: true, fileSize: true } },
          variants: true,
        },
        take: 8,
      }),
    ]);

    res.json({
      success: true,
      data: {
        featured,
        trending,
        digitalSpotlight,
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function searchAutocomplete(req: Request, res: Response, next: NextFunction) {
  try {
    const query = (req.query.q as string || '').trim();
    if (!query || query.length < 2) {
      return res.json({ success: true, data: { products: [], categories: [], brands: [] } });
    }

    const [products, categories, brands] = await Promise.all([
      prisma.product.findMany({
        where: {
          status: ProductStatus.PUBLISHED,
          title: { contains: query, mode: 'insensitive' },
        },
        select: {
          id: true,
          title: true,
          slug: true,
          basePrice: true,
          productType: true,
          images: { where: { isThumbnail: true }, select: { url: true }, take: 1 },
          category: { select: { name: true, slug: true } },
        },
        take: 6,
      }),
      prisma.category.findMany({
        where: {
          isActive: true,
          name: { contains: query, mode: 'insensitive' },
        },
        select: { id: true, name: true, slug: true },
        take: 3,
      }),
      prisma.brand.findMany({
        where: {
          name: { contains: query, mode: 'insensitive' },
        },
        select: { id: true, name: true, slug: true },
        take: 3,
      }),
    ]);

    res.json({
      success: true,
      data: {
        products: products.map((p) => ({
          ...p,
          thumbnail: p.images[0]?.url || null,
        })),
        categories,
        brands,
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function getProductBySlug(req: Request, res: Response, next: NextFunction) {
  try {
    const slug = req.params.slug as string;

    const product = await prisma.product.findUnique({
      where: { slug },
      include: {
        images: { orderBy: { sortOrder: 'asc' } },
        category: {
          include: {
            parent: true,
          },
        },
        brand: true,
        variants: {
          include: { inventory: true },
          orderBy: { isDefault: 'desc' },
        },
        files: {
          select: {
            id: true,
            title: true,
            fileSize: true,
            fileType: true,
            version: true,
            maxDownloads: true,
            downloadExpiryHours: true,
          },
        },
        reviews: {
          where: { isApproved: true },
          include: {
            user: {
              select: {
                id: true,
                firstName: true,
                lastName: true,
                avatar: true,
              },
            },
          },
          orderBy: { createdAt: 'desc' },
          take: 10,
        },
      },
    });

    if (!product) {
      return next(new AppError('Product not found', 404));
    }

    // Increment view count asynchronously
    prisma.product.update({
      where: { id: product.id },
      data: { viewsCount: { increment: 1 } },
    }).catch(() => {});

    // Fetch related products from same category
    const relatedProducts = await prisma.product.findMany({
      where: {
        categoryId: product.categoryId,
        id: { not: product.id },
        status: ProductStatus.PUBLISHED,
      },
      include: {
        images: { where: { isThumbnail: true } },
        variants: true,
      },
      take: 4,
    });

    res.json({
      success: true,
      data: {
        ...product,
        relatedProducts,
      },
    });
  } catch (error) {
    next(error);
  }
}

export async function createProduct(req: Request, res: Response, next: NextFunction) {
  try {
    const data = productSchema.parse(req.body);

    const existing = await prisma.product.findUnique({ where: { slug: data.slug } });
    if (existing) {
      return next(new AppError('Product with this slug already exists', 400));
    }

    const product = await prisma.product.create({
      data: {
        title: data.title,
        slug: data.slug,
        description: data.description,
        shortDescription: data.shortDescription,
        productType: data.productType,
        status: data.status,
        basePrice: data.basePrice,
        compareAtPrice: data.compareAtPrice,
        isFeatured: data.isFeatured,
        isTrending: data.isTrending,
        categoryId: data.categoryId,
        brandId: data.brandId || null,
        sku: data.sku || `${data.slug.toUpperCase().slice(0, 8)}-${Date.now().toString().slice(-4)}`,
        tags: data.tags,
        specifications: data.specifications || {},
        returnPolicy: data.returnPolicy,
        deliveryInfo: data.deliveryInfo,
        whopPlanId: data.whopPlanId || null,
        whopCheckoutUrl: data.whopCheckoutUrl || null,
        images: data.images && data.images.length > 0
          ? {
              create: data.images.map((img, idx) => ({
                url: img.url,
                altText: img.altText || data.title,
                sortOrder: idx,
                isThumbnail: img.isThumbnail || idx === 0,
              })),
            }
          : undefined,
        variants: data.variants && data.variants.length > 0
          ? {
              create: data.variants.map((v, idx) => ({
                title: v.title,
                sku: v.sku,
                price: v.price,
                compareAtPrice: v.compareAtPrice,
                attributes: v.attributes,
                isDefault: v.isDefault || idx === 0,
                whopPlanId: v.whopPlanId || null,
                whopCheckoutUrl: v.whopCheckoutUrl || null,
                inventory: {
                  create: {
                    quantity: v.quantity,
                    trackInventory: data.productType === ProductType.PHYSICAL,
                  },
                },
              })),
            }
          : {
              create: [
                {
                  title: 'Standard',
                  sku: `${data.slug.toUpperCase().slice(0, 8)}-STD`,
                  price: data.basePrice,
                  compareAtPrice: data.compareAtPrice,
                  attributes: {},
                  isDefault: true,
                  inventory: {
                    create: {
                      quantity: 50,
                      trackInventory: data.productType === ProductType.PHYSICAL,
                    },
                  },
                },
              ],
            },
      },
      include: {
        images: true,
        variants: { include: { inventory: true } },
      },
    });

    res.status(201).json({
      success: true,
      message: 'Product created successfully',
      data: product,
    });
  } catch (error) {
    next(error);
  }
}

export async function updateProduct(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;
    const data = productSchema.partial().parse(req.body);

    const product = await prisma.product.update({
      where: { id },
      data: {
        title: data.title,
        slug: data.slug,
        description: data.description,
        shortDescription: data.shortDescription,
        productType: data.productType,
        status: data.status,
        basePrice: data.basePrice,
        compareAtPrice: data.compareAtPrice,
        isFeatured: data.isFeatured,
        isTrending: data.isTrending,
        categoryId: data.categoryId,
        brandId: data.brandId,
        sku: data.sku,
        tags: data.tags,
        specifications: data.specifications || undefined,
        returnPolicy: data.returnPolicy,
        deliveryInfo: data.deliveryInfo,
        whopPlanId: data.whopPlanId,
        whopCheckoutUrl: data.whopCheckoutUrl,
      },
      include: {
        images: true,
        variants: { include: { inventory: true } },
      },
    });

    res.json({
      success: true,
      message: 'Product updated successfully',
      data: product,
    });
  } catch (error) {
    next(error);
  }
}

export async function deleteProduct(req: Request, res: Response, next: NextFunction) {
  try {
    const id = req.params.id as string;
    await prisma.product.delete({ where: { id } });

    res.json({
      success: true,
      message: 'Product deleted successfully',
    });
  } catch (error) {
    next(error);
  }
}
