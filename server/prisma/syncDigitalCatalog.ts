import { PrismaClient, ProductStatus } from '@prisma/client';
import fs from 'fs';
import path from 'path';
import { WHOP_COMPLIANT_DIGITAL_PRODUCTS } from './whopDigitalCatalog';

const prisma = new PrismaClient();

function loadVaultManifest(): Record<string, { bytes: number; human: string }> {
  const manifestPath = path.resolve(__dirname, '../uploads/digital-vault/manifest.json');
  if (fs.existsSync(manifestPath)) {
    return JSON.parse(fs.readFileSync(manifestPath, 'utf-8'));
  }
  return {};
}

async function main() {
  const vaultManifest = loadVaultManifest();
  const categories = await prisma.category.findMany({ select: { id: true, slug: true } });
  const brands = await prisma.brand.findMany({ select: { id: true, slug: true } });

  const catMap = new Map(categories.map((c) => [c.slug, c.id]));
  const brandMap = new Map(brands.map((b) => [b.slug, b.id]));

  let created = 0;
  let updated = 0;

  // Remove old renamed slug if present and zero orders reference it
  const legacyWebhook = await prisma.product.findUnique({
    where: { slug: 'stripe-whop-webhook-verifier-toolkit' },
    select: { id: true },
  });
  if (legacyWebhook) {
    const orderRefs = await prisma.orderItem.count({ where: { productId: legacyWebhook.id } });
    if (orderRefs === 0) {
      await prisma.productImage.deleteMany({ where: { productId: legacyWebhook.id } });
      await prisma.productFile.deleteMany({ where: { productId: legacyWebhook.id } });
      await prisma.inventory.deleteMany({ where: { variant: { productId: legacyWebhook.id } } });
      await prisma.productVariant.deleteMany({ where: { productId: legacyWebhook.id } });
      await prisma.product.delete({ where: { id: legacyWebhook.id } });
    }
  }

  for (const spec of WHOP_COMPLIANT_DIGITAL_PRODUCTS) {
    const categoryId = catMap.get(spec.categorySlug);
    const brandId = brandMap.get(spec.brandSlug);
    if (!categoryId || !brandId) {
      throw new Error(`Missing category (${spec.categorySlug}) or brand (${spec.brandSlug}) for ${spec.slug}`);
    }

    const fileSize = vaultManifest[spec.file.fileName]?.human || '1.5 KB';
    const existing = await prisma.product.findUnique({
      where: { slug: spec.slug },
      include: { files: true, variants: true },
    });

    if (existing) {
      await prisma.product.update({
        where: { id: existing.id },
        data: {
          title: spec.title,
          description: spec.description,
          shortDescription: spec.shortDescription,
          productType: spec.productType,
          status: ProductStatus.PUBLISHED,
          basePrice: spec.basePrice,
          compareAtPrice: spec.compareAtPrice,
          isFeatured: spec.isFeatured,
          isTrending: spec.isTrending,
          categoryId,
          brandId,
          tags: spec.tags,
          specifications: spec.specifications,
          returnPolicy: spec.returnPolicy,
          deliveryInfo: spec.deliveryInfo,
        },
      });
      if (existing.files.length > 0) {
        await prisma.productFile.update({
          where: { id: existing.files[0].id },
          data: {
            title: spec.file.title,
            fileUrl: `/digital-vault/${spec.file.fileName}`,
            fileSize,
            fileType: spec.file.fileType,
            version: spec.file.version,
            maxDownloads: spec.file.maxDownloads,
            downloadExpiryHours: spec.file.downloadExpiryHours,
            isProtected: true,
          },
        });
      }
      await prisma.productImage.deleteMany({ where: { productId: existing.id } });
      await prisma.productImage.create({
        data: {
          productId: existing.id,
          url: `/product-covers/${spec.slug}.svg`,
          altText: spec.title,
          isThumbnail: true,
          sortOrder: 0,
        },
      });
      updated += 1;
      continue;
    }

    await prisma.product.create({
      data: {
        title: spec.title,
        slug: spec.slug,
        description: spec.description,
        shortDescription: spec.shortDescription,
        productType: spec.productType,
        status: ProductStatus.PUBLISHED,
        basePrice: spec.basePrice,
        compareAtPrice: spec.compareAtPrice,
        isFeatured: spec.isFeatured,
        isTrending: spec.isTrending,
        categoryId,
        brandId,
        sku: spec.sku,
        tags: spec.tags,
        specifications: spec.specifications,
        returnPolicy: spec.returnPolicy,
        deliveryInfo: spec.deliveryInfo,
        ratingAvg: spec.ratingAvg,
        ratingCount: spec.ratingCount,
        salesCount: 0,
        images: {
          create: [{ url: `/product-covers/${spec.slug}.svg`, isThumbnail: true, altText: spec.title }],
        },
        variants: {
          create: spec.variants.map((v) => ({
            title: v.title,
            sku: v.sku,
            price: v.price,
            compareAtPrice: v.compareAtPrice,
            attributes: v.attributes,
            isDefault: v.isDefault,
            inventory: { create: { quantity: 99999, trackInventory: false } },
          })),
        },
        files: {
          create: [
            {
              title: spec.file.title,
              fileUrl: `/digital-vault/${spec.file.fileName}`,
              fileSize,
              fileType: spec.file.fileType,
              version: spec.file.version,
              maxDownloads: spec.file.maxDownloads,
              downloadExpiryHours: spec.file.downloadExpiryHours,
              isProtected: true,
            },
          ],
        },
      },
    });
    created += 1;
  }

  // Also sync covers for the 3 core digital/subscription products from seed.ts and fix iPhone 16 Pro broken image
  const extraCoverUpdates: Array<{ slug: string; images: Array<{ url: string; altText: string; isThumbnail: boolean }> }> = [
    {
      slug: 'apex-design-system-component-studio-pro',
      images: [{ url: '/product-covers/apex-design-system-component-studio-pro.svg', altText: 'Apex Design System Preview', isThumbnail: true }],
    },
    {
      slug: 'fullstack-cloud-saas-engine-monorepo',
      images: [{ url: '/product-covers/fullstack-cloud-saas-engine-monorepo.svg', altText: 'SaaS Codebase Editor', isThumbnail: true }],
    },
    {
      slug: 'apex-cloud-api-ai-studio-pass',
      images: [{ url: '/product-covers/apex-cloud-api-ai-studio-pass.svg', altText: 'Cloud API Stream', isThumbnail: true }],
    },
    {
      slug: 'titanium-iphone-16-pro-studio',
      images: [
        { url: 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?auto=format&fit=crop&w=800&h=500&q=80', altText: 'iPhone 16 Pro Titanium', isThumbnail: true },
        { url: 'https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Camera array detail', isThumbnail: false },
      ],
    },
    {
      slug: 'sony-wh-1000xm5-wireless-headphones',
      images: [
        { url: 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Sony WH-1000XM5 Headphones', isThumbnail: true },
        { url: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Headphones on stand', isThumbnail: false },
      ],
    },
    {
      slug: 'nike-air-max-pulse-horizon',
      images: [
        { url: 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Nike Air Max Red', isThumbnail: true },
        { url: 'https://images.unsplash.com/photo-1608231387042-66d1773070a5?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Nike sneaker side profile', isThumbnail: false },
      ],
    },
    {
      slug: 'razer-blackwidow-v4-pro-keyboard',
      images: [
        { url: 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Mechanical Gaming Keyboard', isThumbnail: true },
      ],
    },
    {
      slug: 'nordic-horizon-minimalist-desk-lamp',
      images: [
        { url: 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=800&h=500&q=80', altText: 'Architectural Desk Lamp', isThumbnail: true },
      ],
    },
  ];

  // Also sync covers, rich copy, and downloadable SDK archive for seed.ts core products
  const saasProd = await prisma.product.findUnique({ where: { slug: 'fullstack-cloud-saas-engine-monorepo' }, select: { id: true } });
  if (saasProd) {
    await prisma.product.update({
      where: { id: saasProd.id },
      data: {
        description:
          'Ship your next B2B or B2C SaaS in days. Complete with multi-tenant auth, hosted payment gateway integration, RBAC, background jobs, automated CI/CD pipeline, and analytics dashboards.\n\nIncluded Package (saas-starter-monorepo-master.tar.gz · v3.1.0):\n• Full TypeScript Express + Prisma + React monorepo skeleton with Docker setup\n• Pre-configured RBAC guards, Redis queue helpers, and commercial software license',
        specifications: {
          Stack: 'Node.js 22, Express, TypeScript, Prisma, React, Vite',
          Authentication: 'JWT, Refresh tokens, OAuth2 session architecture',
          Billing: 'Hosted Payment Gateway Checkout & Webhook Settlement',
          Database: 'PostgreSQL with connection pooling & Redis Cache',
          'Archive Package': 'saas-starter-monorepo-master.tar.gz (v3.1.0)',
          'Seat Activations': 'Up to 3 Machine/Seat Activations (APEX-LIC)',
        },
      },
    });
  }

  const apiPassProd = await prisma.product.findUnique({
    where: { slug: 'apex-cloud-api-ai-studio-pass' },
    include: { files: true },
  });
  if (apiPassProd) {
    await prisma.product.update({
      where: { id: apiPassProd.id },
      data: {
        description:
          'Dedicated high-throughput developer API pass featuring priority server execution, 99.99% uptime SLA, 100k API calls per billing cycle, SDK quickstart ZIP, and real-time usage telemetry.\n\nIncluded Package (apex-cloud-api-pass-v1.0.zip · v1.0.0):\n• TypeScript API client SDK wrapper, retry backoff helper & webhook parser\n• Architecture onboarding guide and transparent Monthly / Annual billing terms',
        shortDescription: 'High-throughput developer API pass, neural endpoint SDK kit, and dedicated engineering support.',
        deliveryInfo: 'Instant API credential activation & onboarding SDK ZIP download.',
        returnPolicy: 'Cancel anytime prior to renewal. Active cycle quota remains available until period end.',
        specifications: {
          'Monthly Quota': '100,000 requests included per billing cycle',
          SLA: '99.99% Guaranteed uptime',
          'Included SDK': 'apex-cloud-api-pass-v1.0.zip (TS SDK + Retry Client)',
          Cancellation: 'Cancel anytime prior to next renewal',
          Support: 'Private priority ticket channel & engineering onboarding',
        },
      },
    });
    if (apiPassProd.files.length === 0) {
      await prisma.productFile.create({
        data: {
          productId: apiPassProd.id,
          title: 'apex-cloud-api-pass-v1.0.zip',
          fileUrl: '/digital-vault/apex-cloud-api-pass-v1.0.zip',
          fileSize: vaultManifest['apex-cloud-api-pass-v1.0.zip']?.human || '2.0 KB',
          fileType: 'application/zip',
          version: '1.0.0',
          maxDownloads: 10,
          downloadExpiryHours: 720,
          isProtected: true,
        },
      });
    }
  }

  for (const item of extraCoverUpdates) {
    const prod = await prisma.product.findUnique({ where: { slug: item.slug }, select: { id: true } });
    if (!prod) continue;
    await prisma.productImage.deleteMany({ where: { productId: prod.id } });
    await prisma.productImage.createMany({
      data: item.images.map((img, i) => ({
        productId: prod.id,
        url: img.url,
        altText: img.altText,
        isThumbnail: img.isThumbnail,
        sortOrder: i,
      })),
    });
  }

  const [digitalCount, subCount, totalCount] = await Promise.all([
    prisma.product.count({ where: { productType: 'DIGITAL' } }),
    prisma.product.count({ where: { productType: 'SUBSCRIPTION' } }),
    prisma.product.count(),
  ]);

  console.log(
    JSON.stringify({
      created,
      updated,
      digitalCount,
      subscriptionCount: subCount,
      totalCatalogProducts: totalCount,
    })
  );
}

main()
  .catch((err) => {
    console.error(err);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
