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
          create: [{ url: spec.imageUrl, isThumbnail: true, altText: spec.title }],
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
