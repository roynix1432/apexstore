import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../config/db';
import { env } from '../config/env';

const router = Router();

router.get('/sitemap.xml', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const baseUrl = env.CLIENT_URL.replace(/\/$/, '');

    const [products, categories] = await Promise.all([
      prisma.product.findMany({
        where: { status: 'PUBLISHED' },
        select: { slug: true, updatedAt: true, productType: true },
      }),
      prisma.category.findMany({
        where: { isActive: true },
        select: { slug: true, updatedAt: true },
      }),
    ]);

    const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <!-- Core Static Landing Pages -->
  <url>
    <loc>${baseUrl}/</loc>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>${baseUrl}/shop</loc>
    <changefreq>daily</changefreq>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>${baseUrl}/shop?productType=DIGITAL</loc>
    <changefreq>weekly</changefreq>
    <priority>0.85</priority>
  </url>

  <!-- Categories (${categories.length} entries) -->
${categories
  .map(
    (c) => `  <url>
    <loc>${baseUrl}/shop?category=${encodeURIComponent(c.slug)}</loc>
    <lastmod>${c.updatedAt.toISOString().split('T')[0]}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>`
  )
  .join('\n')}

  <!-- Published Products (${products.length} entries) -->
${products
  .map(
    (p) => `  <url>
    <loc>${baseUrl}/product/${encodeURIComponent(p.slug)}</loc>
    <lastmod>${p.updatedAt.toISOString().split('T')[0]}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>${p.productType === 'DIGITAL' ? '0.85' : '0.8'}</priority>
  </url>`
  )
  .join('\n')}
</urlset>`;

    res.setHeader('Content-Type', 'application/xml');
    res.setHeader('Cache-Control', 'public, max-age=3600'); // Cache for 1 hour
    res.send(xml);
  } catch (error) {
    next(error);
  }
});

router.get('/robots.txt', (req: Request, res: Response) => {
  const baseUrl = env.CLIENT_URL.replace(/\/$/, '');
  const robots = `# ApexStore Universal Search Engine Directives
User-agent: *
Allow: /
Allow: /shop
Allow: /product/
Allow: /categories/

# Disallow authenticated checkout & administration paths
Disallow: /admin
Disallow: /account
Disallow: /checkout
Disallow: /cart
Disallow: /api/

Sitemap: ${baseUrl}/sitemap.xml
`;
  res.setHeader('Content-Type', 'text/plain');
  res.send(robots);
});

export default router;
