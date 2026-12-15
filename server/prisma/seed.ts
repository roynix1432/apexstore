import { PrismaClient, Role, ProductType, ProductStatus, OrderStatus, PaymentStatus, CouponType, AddressType } from '@prisma/client';
import bcrypt from 'bcryptjs';
import fs from 'fs';
import path from 'path';
import { WHOP_COMPLIANT_DIGITAL_PRODUCTS } from './whopDigitalCatalog';

const prisma = new PrismaClient();

function loadVaultManifest(): Record<string, { bytes: number; human: string }> {
  try {
    const manifestPath = path.resolve(__dirname, '../uploads/digital-vault/manifest.json');
    if (fs.existsSync(manifestPath)) {
      return JSON.parse(fs.readFileSync(manifestPath, 'utf-8'));
    }
  } catch (err) {
    console.warn('Could not read digital-vault manifest.json:', err);
  }
  return {};
}

async function main() {
  console.log('🌱 Starting comprehensive database seed for ApexStore...');
  const vaultManifest = loadVaultManifest();

  // 1. Clean existing data in reverse order of dependencies
  await prisma.auditLog.deleteMany();
  await prisma.downloadPermission.deleteMany();
  await prisma.digitalLicense.deleteMany();
  await prisma.shipment.deleteMany();
  await prisma.refund.deleteMany();
  await prisma.payment.deleteMany();
  await prisma.couponUsage.deleteMany();
  await prisma.orderItem.deleteMany();
  await prisma.order.deleteMany();
  await prisma.cartItem.deleteMany();
  await prisma.cart.deleteMany();
  await prisma.inventory.deleteMany();
  await prisma.productVariant.deleteMany();
  await prisma.productFile.deleteMany();
  await prisma.productImage.deleteMany();
  await prisma.review.deleteMany();
  await prisma.wishlist.deleteMany();
  await prisma.subscription.deleteMany();
  await prisma.product.deleteMany();
  await prisma.coupon.deleteMany();
  await prisma.brand.deleteMany();
  await prisma.category.deleteMany();
  await prisma.address.deleteMany();
  await prisma.customerProfile.deleteMany();
  await prisma.user.deleteMany();
  await prisma.storeSetting.deleteMany();

  console.log('🧹 Cleaned existing records.');

  // 2. Seed Store Settings
  await prisma.storeSetting.createMany({
    data: [
      { key: 'store_name', value: 'ApexStore Universal', group: 'general', description: 'Public store brand name' },
      { key: 'store_tagline', value: 'The Universal Commerce Standard', group: 'general', description: 'Store tagline' },
      { key: 'currency', value: 'INR', group: 'localization', description: 'Primary store currency' },
      { key: 'currency_symbol', value: '₹', group: 'localization', description: 'Currency symbol' },
      { key: 'tax_rate_percent', value: '18', group: 'tax', description: 'Standard GST / VAT percentage' },
      { key: 'free_shipping_threshold', value: '999', group: 'shipping', description: 'Order minimum for free delivery' },
      { key: 'standard_shipping_rate', value: '99', group: 'shipping', description: 'Standard flat rate shipping' },
      { key: 'announcement_bar', value: '⚡ Summer Tech & Design Gala: Up to 40% OFF with code APEX40 | Free express shipping on orders over ₹999', group: 'marketing', description: 'Top header announcement message' },
      { key: 'contact_email', value: 'support@apexstore.com', group: 'contact', description: 'Primary support email' },
      { key: 'contact_phone', value: '+91 98765 43210', group: 'contact', description: 'Support helpline' },
    ]
  });

  // 3. Seed Users
  const passwordHash = await bcrypt.hash('Admin@123', 10);
  const customerPasswordHash = await bcrypt.hash('Customer@123', 10);

  const adminUser = await prisma.user.create({
    data: {
      email: 'admin@apexstore.com',
      passwordHash,
      firstName: 'Apex',
      lastName: 'Administrator',
      role: Role.ADMIN,
      isEmailVerified: true,
      avatar: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=250&q=80',
      customerProfile: {
        create: {
          phone: '+91 98765 00001',
          bio: 'Lead System Administrator at ApexStore'
        }
      }
    }
  });

  const demoCustomer = await prisma.user.create({
    data: {
      email: 'customer@apexstore.com',
      passwordHash: customerPasswordHash,
      firstName: 'Rohan',
      lastName: 'Sharma',
      role: Role.CUSTOMER,
      isEmailVerified: true,
      avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=250&q=80',
      customerProfile: {
        create: {
          phone: '+91 98765 11223',
          bio: 'Passionate tech enthusiast and designer'
        }
      },
      addresses: {
        create: [
          {
            type: AddressType.SHIPPING,
            isDefault: true,
            fullName: 'Rohan Sharma',
            phone: '+91 98765 11223',
            addressLine1: 'Flat 402, Skyline Residency, Indiranagar',
            addressLine2: '100 Feet Road',
            city: 'Bengaluru',
            state: 'Karnataka',
            postalCode: '560038',
            country: 'India'
          },
          {
            type: AddressType.BILLING,
            isDefault: false,
            fullName: 'Rohan Sharma Tech Labs',
            phone: '+91 98765 11223',
            addressLine1: 'Office 12, Koramangala 4th Block',
            city: 'Bengaluru',
            state: 'Karnataka',
            postalCode: '560034',
            country: 'India'
          }
        ]
      }
    },
    include: { addresses: true }
  });

  console.log('👤 Created Admin & Demo Customer accounts.');

  // 4. Seed Brands
  const brandsData = [
    { name: 'Apple', slug: 'apple', website: 'https://apple.com' },
    { name: 'Sony', slug: 'sony', website: 'https://sony.com' },
    { name: 'Nike', slug: 'nike', website: 'https://nike.com' },
    { name: 'Razer', slug: 'razer', website: 'https://razer.com' },
    { name: 'Logitech', slug: 'logitech', website: 'https://logitech.com' },
    { name: 'ApexDigital', slug: 'apexdigital', website: 'https://apexstore.com' },
    { name: 'Minimalist Studio', slug: 'minimalist-studio', website: 'https://minimalist.design' },
    { name: 'Bose', slug: 'bose', website: 'https://bose.com' }
  ];

  const brandMap = new Map<string, string>();
  for (const b of brandsData) {
    const brand = await prisma.brand.create({ data: b });
    brandMap.set(b.slug, brand.id);
  }

  // 5. Seed Categories & Subcategories (Hierarchy)
  const categoryTree = [
    {
      name: 'Electronics',
      slug: 'electronics',
      description: 'Cutting-edge smartphones, audio systems, computing, and peripherals',
      icon: 'Cpu',
      children: [
        { name: 'Smartphones & Audio', slug: 'smartphones-audio', description: 'Flagship phones and high-fidelity sound' },
        { name: 'Laptops & Computers', slug: 'laptops-computers', description: 'Pro workstations and ultrabooks' },
        { name: 'Accessories & Peripherals', slug: 'accessories-peripherals', description: 'Keyboards, mice, docks, and chargers' },
      ]
    },
    {
      name: 'Fashion & Apparel',
      slug: 'fashion-apparel',
      description: 'Contemporary menswear, womenswear, footwear, and luxury watches',
      icon: 'Shirt',
      children: [
        { name: 'Footwear & Sneakers', slug: 'footwear-sneakers', description: 'Performance and streetwear sneakers' },
        { name: 'Men’s Essentials', slug: 'mens-essentials', description: 'Tailored shirts, hoodies, and jackets' },
        { name: 'Watches & Jewelry', slug: 'watches-jewelry', description: 'Minimalist chronographs and accessories' }
      ]
    },
    {
      name: 'Digital Products',
      slug: 'digital-products',
      description: 'Instant download UI kits, source codes, design templates, and digital assets',
      icon: 'DownloadCloud',
      children: [
        { name: 'UI Kits & Design Systems', slug: 'ui-kits', description: 'Figma and React design systems' },
        { name: 'Developer Templates & Code', slug: 'code-templates', description: 'Full-stack production boilerplates' },
        { name: 'E-Books & Learning', slug: 'ebooks-learning', description: 'Masterclasses and technical guides' }
      ]
    },
    {
      name: 'Software & Subscriptions',
      slug: 'software-subscriptions',
      description: 'SaaS passes, developer licenses, productivity suites, and APIs',
      icon: 'Layers',
      children: [
        { name: 'Developer Toolkits', slug: 'dev-toolkits', description: 'Code generator passes and APIs' },
        { name: 'Cloud Subscriptions', slug: 'cloud-subscriptions', description: 'Monthly and annual team subscriptions' }
      ]
    },
    {
      name: 'Gaming & Setup',
      slug: 'gaming-setup',
      description: 'Mechanical keyboards, ergonomic desks, headsets, and pro controllers',
      icon: 'Gamepad2',
      children: [
        { name: 'Mechanical Keyboards', slug: 'mechanical-keyboards', description: 'Custom switches and hot-swap boards' },
        { name: 'Pro Audio & Headsets', slug: 'pro-headsets', description: 'Spatial audio and broadcast mics' }
      ]
    },
    {
      name: 'Home & Living',
      slug: 'home-living',
      description: 'Nordic furniture, architectural lighting, and smart home appliances',
      icon: 'Home',
      children: [
        { name: 'Minimalist Lighting', slug: 'minimalist-lighting', description: 'Ambient LED bars and desk lamps' },
        { name: 'Home Organization', slug: 'home-organization', description: 'Desk trays, cable tidies, and storage' }
      ]
    }
  ];

  const catMap = new Map<string, string>();
  for (const parent of categoryTree) {
    const parentCat = await prisma.category.create({
      data: {
        name: parent.name,
        slug: parent.slug,
        description: parent.description,
        icon: parent.icon,
        sortOrder: 1
      }
    });
    catMap.set(parent.slug, parentCat.id);

    for (let i = 0; i < parent.children.length; i++) {
      const child = parent.children[i];
      const childCat = await prisma.category.create({
        data: {
          name: child.name,
          slug: child.slug,
          description: child.description,
          parentId: parentCat.id,
          sortOrder: i + 1
        }
      });
      catMap.set(child.slug, childCat.id);
    }
  }

  console.log('📁 Categories and nested taxonomy established.');

  // 6. Seed Realistic Multi-Category Products
  // Product 1: Apple iPhone 16 Pro Max (Physical Electronics)
  const iphone = await prisma.product.create({
    data: {
      title: 'Titanium iPhone 16 Pro Studio',
      slug: 'titanium-iphone-16-pro-studio',
      description: 'Crafted from aerospace-grade Grade 5 titanium, featuring the revolutionary A18 Pro chip, 48MP Fusion camera system with 5x telephoto optical zoom, and tactile Camera Control button.',
      shortDescription: 'Aerospace titanium frame, A18 Pro silicon, 48MP Pro camera system with all-day battery life.',
      productType: ProductType.PHYSICAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 129900,
      compareAtPrice: 139900,
      isFeatured: true,
      isTrending: true,
      categoryId: catMap.get('smartphones-audio')!,
      brandId: brandMap.get('apple')!,
      sku: 'IP16PRO-STUDIO',
      tags: ['apple', 'smartphone', 'flagship', 'titanium', '5g'],
      specifications: {
        "Processor": "Apple A18 Pro (3nm)",
        "Display": "6.7-inch Super Retina XDR OLED 120Hz ProMotion",
        "Camera": "48MP Main + 48MP Ultra Wide + 12MP 5x Telephoto",
        "Material": "Grade 5 Titanium & Ceramic Shield front",
        "Connectivity": "Wi-Fi 7, Bluetooth 5.3, USB-C 3.2 Gen 2 (10Gbps)",
        "Water Resistance": "IP68 (6 meters up to 30 mins)"
      },
      returnPolicy: '10-day replacement policy for manufacturing defects.',
      deliveryInfo: 'Express delivery within 24-48 hours across major Indian metro hubs.',
      ratingAvg: 4.9,
      ratingCount: 84,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'iPhone 16 Pro Titanium' },
          { url: 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?auto=format&fit=crop&w=1000&q=80', altText: 'iPhone Pro angled profile' },
          { url: 'https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?auto=format&fit=crop&w=1000&q=80', altText: 'Camera array detail' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Natural Titanium / 256GB',
            sku: 'IP16PRO-NAT-256',
            price: 129900,
            compareAtPrice: 139900,
            attributes: { Color: 'Natural Titanium', Storage: '256GB' },
            isDefault: true,
            inventory: { create: { quantity: 24, lowStockThreshold: 5 } }
          },
          {
            title: 'Black Titanium / 512GB',
            sku: 'IP16PRO-BLK-512',
            price: 149900,
            compareAtPrice: 159900,
            attributes: { Color: 'Black Titanium', Storage: '512GB' },
            isDefault: false,
            inventory: { create: { quantity: 15, lowStockThreshold: 5 } }
          },
          {
            title: 'Desert Titanium / 1TB',
            sku: 'IP16PRO-DES-1TB',
            price: 169900,
            compareAtPrice: 179900,
            attributes: { Color: 'Desert Titanium', Storage: '1TB' },
            isDefault: false,
            inventory: { create: { quantity: 8, lowStockThreshold: 3 } }
          }
        ]
      }
    }
  });

  // Product 2: Sony WH-1000XM5 Studio Headphones (Physical Audio)
  const sonyHeadphones = await prisma.product.create({
    data: {
      title: 'Sony WH-1000XM5 Noise-Canceling Headphones',
      slug: 'sony-wh-1000xm5-wireless-headphones',
      description: 'Industry-leading noise canceling with two processors and 8 microphones. Magnificent sound quality engineered with the new Integrated Processor V1, Hi-Res Audio wireless, and 30-hour battery life.',
      shortDescription: 'Dual-processor Active Noise Cancellation, LDAC Hi-Res Audio, 30h battery life with ultra-comfort synthetic soft-fit leather.',
      productType: ProductType.PHYSICAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 28990,
      compareAtPrice: 34990,
      isFeatured: true,
      isTrending: true,
      categoryId: catMap.get('smartphones-audio')!,
      brandId: brandMap.get('sony')!,
      sku: 'SONY-XM5-STUDIO',
      tags: ['sony', 'audio', 'headphones', 'noise-canceling', 'wireless'],
      specifications: {
        "Driver Unit": "30mm precision carbon fiber dome",
        "Battery Life": "Up to 30 hours (ANC On), 40 hours (ANC Off)",
        "Charging": "USB-PD Quick charge (3 mins = 3 hours playback)",
        "Microphones": "8 mics with beamforming voice pickup",
        "Weight": "250 grams"
      },
      returnPolicy: '7-day replacement for audio hardware faults.',
      deliveryInfo: 'Free 2-day delivery across pan-India pincodes.',
      ratingAvg: 4.8,
      ratingCount: 142,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'Sony WH-1000XM5 Headphones' },
          { url: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=1000&q=80', altText: 'Headphones on stand' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Midnight Black',
            sku: 'SONY-XM5-BLK',
            price: 28990,
            compareAtPrice: 34990,
            attributes: { Color: 'Midnight Black' },
            isDefault: true,
            inventory: { create: { quantity: 45, lowStockThreshold: 8 } }
          },
          {
            title: 'Silver Platinum',
            sku: 'SONY-XM5-SLV',
            price: 28990,
            compareAtPrice: 34990,
            attributes: { Color: 'Silver Platinum' },
            isDefault: false,
            inventory: { create: { quantity: 30, lowStockThreshold: 5 } }
          }
        ]
      }
    }
  });

  // Product 3: Nike Air Max Pulse Horizon (Physical Fashion)
  const nikeShoes = await prisma.product.create({
    data: {
      title: 'Nike Air Max Pulse Horizon Streetwear',
      slug: 'nike-air-max-pulse-horizon',
      description: 'Taking inspiration from the London music scene, the Air Max Pulse brings a tough, underground touch to the iconic Air Max line. Point-loaded Air cushioning provides unmatched bounce.',
      shortDescription: 'Point-loaded responsive Air unit, breathable mesh upper, and reinforced textile overlays for all-day streetwear comfort.',
      productType: ProductType.PHYSICAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 13995,
      compareAtPrice: 15995,
      isFeatured: true,
      categoryId: catMap.get('footwear-sneakers')!,
      brandId: brandMap.get('nike')!,
      sku: 'NIKE-AMP-HORIZON',
      tags: ['nike', 'sneakers', 'streetwear', 'fashion', 'air-max'],
      specifications: {
        "Upper Material": "Breathable mesh with synthetic leather overlays",
        "Midsole": "Foam midsole with point-loaded Air Max bag",
        "Outsole": "Durable rubber waffle tread pattern",
        "Style": "FD6409-002"
      },
      returnPolicy: '30-day hassle-free return and size exchange.',
      deliveryInfo: 'Shipped via Nike direct express network.',
      ratingAvg: 4.7,
      ratingCount: 65,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'Nike Air Max Red' },
          { url: 'https://images.unsplash.com/photo-1608231387042-66d1773070a5?auto=format&fit=crop&w=1000&q=80', altText: 'Nike sneaker side profile' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Chili Red / UK 8',
            sku: 'NIKE-AMP-RED-8',
            price: 13995,
            compareAtPrice: 15995,
            attributes: { Color: 'Chili Red', Size: 'UK 8' },
            isDefault: true,
            inventory: { create: { quantity: 18, lowStockThreshold: 4 } }
          },
          {
            title: 'Chili Red / UK 9',
            sku: 'NIKE-AMP-RED-9',
            price: 13995,
            compareAtPrice: 15995,
            attributes: { Color: 'Chili Red', Size: 'UK 9' },
            isDefault: false,
            inventory: { create: { quantity: 22, lowStockThreshold: 5 } }
          },
          {
            title: 'Chili Red / UK 10',
            sku: 'NIKE-AMP-RED-10',
            price: 13995,
            compareAtPrice: 15995,
            attributes: { Color: 'Chili Red', Size: 'UK 10' },
            isDefault: false,
            inventory: { create: { quantity: 12, lowStockThreshold: 3 } }
          }
        ]
      }
    }
  });

  // Product 4: Apex Design System Pro - Figma & React UI Kit (DIGITAL PRODUCT)
  const apexUiKit = await prisma.product.create({
    data: {
      title: 'Apex Design System & Component Studio Pro',
      slug: 'apex-design-system-component-studio-pro',
      description: 'The definitive enterprise design kit containing 1,200+ Figma components, tokens, auto-layout variables, and full production React + Tailwind CSS code equivalents. Includes 12 months of version updates and access to our private GitHub repository.',
      shortDescription: '1,200+ Figma components, WCAG AA accessible React + Tailwind tokens, dark mode presets, and instant download.',
      productType: ProductType.DIGITAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 4999,
      compareAtPrice: 8999,
      isFeatured: true,
      isTrending: true,
      categoryId: catMap.get('ui-kits')!,
      brandId: brandMap.get('apexdigital')!,
      sku: 'DIG-APEX-DS-PRO',
      tags: ['figma', 'ui-kit', 'react', 'tailwind', 'digital', 'design-system'],
      specifications: {
        "Figma Files": "Components.fig, Tokens.fig, Wireframes.fig",
        "Code Package": "React 18/19, TypeScript, Tailwind CSS v3/v4",
        "License": "Commercial license for personal and client projects",
        "File Size": vaultManifest['apex-design-system-v2.4.zip']?.human || "1.3 KB archive",
        "Updates": "12 months of minor and major version upgrades"
      },
      returnPolicy: 'Instant digital delivery. Non-refundable once downloaded.',
      deliveryInfo: 'Instant digital access via customer dashboard and authenticated secure token link.',
      ratingAvg: 5.0,
      ratingCount: 118,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1581291518857-4e27b48ff24e?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'Apex Design System Preview' },
          { url: 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=1000&q=80', altText: 'UI Components Grid' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Individual Creator License',
            sku: 'DIG-APEX-INDIVIDUAL',
            price: 4999,
            compareAtPrice: 8999,
            attributes: { License: 'Individual (1 Developer)' },
            isDefault: true,
            inventory: { create: { quantity: 99999, trackInventory: false } }
          },
          {
            title: 'Team & Agency License',
            sku: 'DIG-APEX-TEAM',
            price: 14999,
            compareAtPrice: 24999,
            attributes: { License: 'Team (Up to 15 Developers)' },
            isDefault: false,
            inventory: { create: { quantity: 99999, trackInventory: false } }
          }
        ]
      },
      files: {
        create: [
          {
            title: 'Apex-Design-System-v2.4-Production.zip',
            fileUrl: '/digital-vault/apex-design-system-v2.4.zip',
            fileSize: vaultManifest['apex-design-system-v2.4.zip']?.human || '1.3 KB',
            fileType: 'application/zip',
            version: '2.4.0',
            maxDownloads: 10,
            downloadExpiryHours: 72,
            isProtected: true
          }
        ]
      }
    }
  });

  // Product 5: FullStack SaaS Boilerplate & Microservices Core (DIGITAL PRODUCT)
  const saasBoilerplate = await prisma.product.create({
    data: {
      title: 'FullStack Cloud SaaS Engine & Starter Monorepo',
      slug: 'fullstack-cloud-saas-engine-monorepo',
      description: 'Ship your next B2B or B2C SaaS in days. Complete with multi-tenant auth, Stripe & Razorpay billing, RBAC, background jobs, automated CI/CD pipeline, and beautiful analytics dashboards.',
      shortDescription: 'Production-ready Node.js, Express, React, Prisma, Redis queue, and automated Docker orchestration.',
      productType: ProductType.DIGITAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 7999,
      compareAtPrice: 12999,
      isFeatured: false,
      isTrending: true,
      categoryId: catMap.get('code-templates')!,
      brandId: brandMap.get('apexdigital')!,
      sku: 'DIG-SAAS-BOILERPLATE',
      tags: ['saas', 'boilerplate', 'nodejs', 'react', 'prisma', 'docker'],
      specifications: {
        "Stack": "Node.js 22, Express, TypeScript, Prisma, React, Vite",
        "Authentication": "JWT, Refresh tokens, OAuth2 Google & GitHub",
        "Billing": "Razorpay Subscriptions + Stripe Webhooks integrated",
        "Database": "PostgreSQL with connection pooling & Redis Cache"
      },
      returnPolicy: 'Digital asset. Download link verified post-payment.',
      deliveryInfo: 'Instant digital delivery with unique cryptographic license key.',
      ratingAvg: 4.9,
      ratingCount: 52,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'SaaS Codebase Editor' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Developer Standard License',
            sku: 'DIG-SAAS-DEV',
            price: 7999,
            compareAtPrice: 12999,
            attributes: { License: 'Standard Single Project' },
            isDefault: true,
            inventory: { create: { quantity: 99999, trackInventory: false } }
          }
        ]
      },
      files: {
        create: [
          {
            title: 'saas-starter-monorepo-master.tar.gz',
            fileUrl: '/digital-vault/saas-starter-monorepo-master.tar.gz',
            fileSize: vaultManifest['saas-starter-monorepo-master.tar.gz']?.human || '1 KB',
            fileType: 'application/gzip',
            version: '3.1.0',
            maxDownloads: 5,
            downloadExpiryHours: 72,
            isProtected: true
          }
        ]
      }
    }
  });

  // Product 6: Apex Cloud Studio Pro Subscription (SUBSCRIPTION PRODUCT)
  const cloudSubscription = await prisma.product.create({
    data: {
      title: 'Apex Cloud API & AI Studio Pass',
      slug: 'apex-cloud-api-ai-studio-pass',
      description: 'Unlimited access to Apex Cloud neural processing endpoints, priority server execution, 99.99% uptime SLA, and 100k API calls per month with real-time analytics.',
      shortDescription: 'High-throughput developer API pass, zero rate limits, neural acceleration, and 24/7 dedicated engineering support.',
      productType: ProductType.SUBSCRIPTION,
      status: ProductStatus.PUBLISHED,
      basePrice: 1999,
      compareAtPrice: 2999,
      isFeatured: false,
      categoryId: catMap.get('cloud-subscriptions')!,
      brandId: brandMap.get('apexdigital')!,
      sku: 'SUB-APEX-API',
      tags: ['subscription', 'api', 'saas', 'cloud', 'ai'],
      specifications: {
        "Monthly Quota": "100,000 requests included",
        "SLA": "99.99% Guaranteed uptime",
        "Support": "Private Slack channel & priority ticket resolution"
      },
      returnPolicy: 'Cancel anytime. Pro-rated billing applied.',
      deliveryInfo: 'Instant API credential activation.',
      ratingAvg: 4.9,
      ratingCount: 37,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'Cloud API Stream' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Monthly Plan',
            sku: 'SUB-APEX-MONTHLY',
            price: 1999,
            compareAtPrice: 2999,
            attributes: { Cadence: 'Monthly' },
            isDefault: true,
            inventory: { create: { quantity: 99999, trackInventory: false } }
          },
          {
            title: 'Annual Pass (Save 25%)',
            sku: 'SUB-APEX-ANNUAL',
            price: 17990,
            compareAtPrice: 23988,
            attributes: { Cadence: 'Annual' },
            isDefault: false,
            inventory: { create: { quantity: 99999, trackInventory: false } }
          }
        ]
      }
    }
  });

  // Product 7: Razer BlackWidow V4 Pro Mechanical Keyboard (Physical Gaming)
  const razerKeyboard = await prisma.product.create({
    data: {
      title: 'Razer BlackWidow V4 Pro Mechanical Gaming Keyboard',
      slug: 'razer-blackwidow-v4-pro-keyboard',
      description: 'The ultimate battlestation centerpiece with Razer Command Dial, 8 dedicated macro keys, 8000Hz hyperpolling rate, and vibrant 3-side Chroma underglow lighting.',
      shortDescription: 'Tactile mechanical switches, dedicated command dial, plush magnetic wrist rest, and per-key RGB lighting.',
      productType: ProductType.PHYSICAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 19999,
      compareAtPrice: 22999,
      isFeatured: false,
      isTrending: true,
      categoryId: catMap.get('mechanical-keyboards')!,
      brandId: brandMap.get('razer')!,
      sku: 'RZ-BW-V4PRO',
      tags: ['razer', 'keyboard', 'gaming', 'mechanical', 'rgb'],
      specifications: {
        "Switch Type": "Razer Green Tactile Clicky or Yellow Linear Silent",
        "Polling Rate": "Up to 8,000 Hz",
        "Keycaps": "Doubleshot ABS keycaps",
        "Wrist Rest": "Plush leatherette magnetic wrist rest with underglow"
      },
      returnPolicy: '14-day warranty against mechanical switch defects.',
      deliveryInfo: 'Express delivery within 48 hours.',
      ratingAvg: 4.6,
      ratingCount: 39,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'Mechanical Gaming Keyboard' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Green Clicky Switches',
            sku: 'RZ-BW-V4-GREEN',
            price: 19999,
            compareAtPrice: 22999,
            attributes: { Switch: 'Green Clicky' },
            isDefault: true,
            inventory: { create: { quantity: 14, lowStockThreshold: 4 } }
          },
          {
            title: 'Yellow Linear Switches',
            sku: 'RZ-BW-V4-YELLOW',
            price: 19999,
            compareAtPrice: 22999,
            attributes: { Switch: 'Yellow Linear' },
            isDefault: false,
            inventory: { create: { quantity: 7, lowStockThreshold: 3 } }
          }
        ]
      }
    }
  });

  // Product 8: Minimalist Architectural Desk Lamp (Physical Home & Living)
  const deskLamp = await prisma.product.create({
    data: {
      title: 'Nordic Horizon Minimalist Smart LED Desk Lamp',
      slug: 'nordic-horizon-minimalist-desk-lamp',
      description: 'Precision machined anodized aluminum architectural task lamp. Features glare-free asymmetrical optical illumination, 98+ CRI natural spectrum LED, and smooth rotary capacitive dimmer.',
      shortDescription: 'Anodized aluminum task lamp, 98+ CRI sun-spectrum light, capacitive rotary dimming, and integrated wireless charging base.',
      productType: ProductType.PHYSICAL,
      status: ProductStatus.PUBLISHED,
      basePrice: 6499,
      compareAtPrice: 8499,
      isFeatured: false,
      categoryId: catMap.get('minimalist-lighting')!,
      brandId: brandMap.get('minimalist-studio')!,
      sku: 'MIN-DESK-LAMP-01',
      tags: ['lighting', 'lamp', 'desk-setup', 'minimalist', 'interior'],
      specifications: {
        "Color Rendering Index": "CRI 98+ Eye-Protection certified",
        "Color Temp": "Adjustable 2700K (Warm) to 6500K (Cool daylight)",
        "Materials": "Aircraft-grade 6063 Aluminum with matte anodized finish",
        "Wireless Charger": "15W Qi Fast Charging integrated in base"
      },
      returnPolicy: '15-day return window in original packaging.',
      deliveryInfo: 'Safe courier delivery in reinforced foam packaging.',
      ratingAvg: 4.8,
      ratingCount: 29,
      images: {
        create: [
          { url: 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=1000&q=80', isThumbnail: true, altText: 'Architectural Desk Lamp' }
        ]
      },
      variants: {
        create: [
          {
            title: 'Matte Space Grey',
            sku: 'MIN-LAMP-GREY',
            price: 6499,
            compareAtPrice: 8499,
            attributes: { Finish: 'Space Grey' },
            isDefault: true,
            inventory: { create: { quantity: 35, lowStockThreshold: 5 } }
          },
          {
            title: 'Anodized Silver',
            sku: 'MIN-LAMP-SLV',
            price: 6499,
            compareAtPrice: 8499,
            attributes: { Finish: 'Anodized Silver' },
            isDefault: false,
            inventory: { create: { quantity: 20, lowStockThreshold: 5 } }
          }
        ]
      }
    }
  });

  // Products 9-28: 20 Whop-ToS-Compliant Genuine Digital & Subscription Products
  for (const spec of WHOP_COMPLIANT_DIGITAL_PRODUCTS) {
    const fileSize = vaultManifest[spec.file.fileName]?.human || '1.5 KB';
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
        categoryId: catMap.get(spec.categorySlug)!,
        brandId: brandMap.get(spec.brandSlug)!,
        sku: spec.sku,
        tags: spec.tags,
        specifications: spec.specifications,
        returnPolicy: spec.returnPolicy,
        deliveryInfo: spec.deliveryInfo,
        ratingAvg: spec.ratingAvg,
        ratingCount: spec.ratingCount,
        images: {
          create: [
            { url: spec.imageUrl, isThumbnail: true, altText: spec.title },
          ],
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
  }

  console.log('🛍️ Seeded rich multi-category products + 20 Whop-ToS digital products.');

  // 7. Seed Reviews
  await prisma.review.createMany({
    data: [
      {
        productId: iphone.id,
        userId: demoCustomer.id,
        rating: 5,
        title: 'Outstanding camera and battery life',
        comment: 'The Grade 5 titanium feels incredibly light in hand compared to stainless steel. The camera control button makes street photography a breeze.',
        isVerifiedPurchase: true,
        helpfulVotes: 14
      },
      {
        productId: apexUiKit.id,
        userId: demoCustomer.id,
        rating: 5,
        title: 'Saved our team 2 months of dev time',
        comment: 'The Figma variables and Tailwind tokens match 1:1. The cleanest component architecture I have ever purchased.',
        isVerifiedPurchase: true,
        helpfulVotes: 32
      },
      {
        productId: sonyHeadphones.id,
        userId: demoCustomer.id,
        rating: 5,
        title: 'Noise cancellation is practically magic',
        comment: 'Eliminates all office chatter and flight engine roar. Audio balance is crisp with punchy low end.',
        isVerifiedPurchase: true,
        helpfulVotes: 9
      }
    ]
  });

  // 8. Seed Coupons
  await prisma.coupon.createMany({
    data: [
      {
        code: 'APEX10',
        description: '10% discount on all orders above ₹500',
        discountType: CouponType.PERCENTAGE,
        discountValue: 10,
        minOrderAmount: 500,
        maxDiscountAmount: 2000,
        usageLimit: 1000,
        isActive: true,
        expiresAt: new Date(Date.now() + 90 * 24 * 60 * 60 * 1000)
      },
      {
        code: 'WELCOME500',
        description: 'Flat ₹500 off for first-time shoppers on orders above ₹2000',
        discountType: CouponType.FIXED_AMOUNT,
        discountValue: 500,
        minOrderAmount: 2000,
        usageLimit: 500,
        isActive: true,
        expiresAt: new Date(Date.now() + 60 * 24 * 60 * 60 * 1000)
      },
      {
        code: 'APEX40',
        description: 'Special 40% OFF discount for developer and design digital tools',
        discountType: CouponType.PERCENTAGE,
        discountValue: 40,
        minOrderAmount: 1000,
        maxDiscountAmount: 5000,
        usageLimit: 200,
        isActive: true,
        expiresAt: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000)
      }
    ]
  });

  console.log('🎟️ Seeded promotional coupons.');

  // 9. Seed Completed Past Orders for Demo Customer (One Physical, One Digital)
  // Order 1: Completed Digital Purchase with verified license and download permission
  const digitalVariant = await prisma.productVariant.findFirst({ where: { productId: apexUiKit.id, isDefault: true } });
  const digitalFile = await prisma.productFile.findFirst({ where: { productId: apexUiKit.id } });

  const pastDigitalOrder = await prisma.order.create({
    data: {
      orderNumber: 'APX-2026-DIG-901',
      userId: demoCustomer.id,
      customerEmail: demoCustomer.email,
      customerName: `${demoCustomer.firstName} ${demoCustomer.lastName}`,
      customerPhone: '+91 98765 11223',
      status: OrderStatus.DELIVERED,
      paymentStatus: PaymentStatus.CAPTURED,
      subtotal: 4999,
      discountAmount: 500,
      taxAmount: 809.82,
      shippingAmount: 0,
      totalAmount: 5308.82,
      currency: 'INR',
      isDigitalOnly: true,
      items: {
        create: [
          {
            productId: apexUiKit.id,
            variantId: digitalVariant?.id,
            title: apexUiKit.title,
            variantTitle: digitalVariant?.title,
            sku: digitalVariant?.sku || 'DIG-APEX-01',
            price: 4999,
            quantity: 1,
            total: 4999,
            isDigital: true
          }
        ]
      },
      payments: {
        create: {
          provider: 'RAZORPAY',
          paymentOrderId: 'order_test_9876543210',
          transactionId: 'pay_test_trans_11223344',
          signature: 'verified_mock_signature_apex_digital',
          amount: 5308.82,
          currency: 'INR',
          status: PaymentStatus.CAPTURED,
          paymentMethod: 'UPI'
        }
      }
    },
    include: { items: true }
  });

  // Create Digital License for the order item
  if (pastDigitalOrder.items[0]) {
    await prisma.digitalLicense.create({
      data: {
        orderId: pastDigitalOrder.id,
        orderItemId: pastDigitalOrder.items[0].id,
        userId: demoCustomer.id,
        productId: apexUiKit.id,
        licenseKey: 'APEX-PRO-DS-9821-X4K9-2026',
        activationLimit: 3,
        activationsCount: 1,
        status: 'ACTIVE'
      }
    });

    if (digitalFile) {
      await prisma.downloadPermission.create({
        data: {
          orderId: pastDigitalOrder.id,
          userId: demoCustomer.id,
          productFileId: digitalFile.id,
          token: 'sec-tok-9a8b7c6d5e4f3a2b1c0d-apex-ds',
          downloadsCount: 1,
          maxDownloads: 10,
          expiresAt: new Date(Date.now() + 365 * 24 * 60 * 60 * 1000)
        }
      });
    }
  }

  // Order 2: Active Physical Shipment Order
  const headphoneVariant = await prisma.productVariant.findFirst({ where: { productId: sonyHeadphones.id, isDefault: true } });
  const shippingAddress = demoCustomer.addresses[0];

  await prisma.order.create({
    data: {
      orderNumber: 'APX-2026-SHP-402',
      userId: demoCustomer.id,
      customerEmail: demoCustomer.email,
      customerName: `${demoCustomer.firstName} ${demoCustomer.lastName}`,
      customerPhone: '+91 98765 11223',
      status: OrderStatus.SHIPPED,
      paymentStatus: PaymentStatus.CAPTURED,
      subtotal: 28990,
      discountAmount: 2000,
      taxAmount: 4858.20,
      shippingAmount: 0,
      totalAmount: 31848.20,
      currency: 'INR',
      isDigitalOnly: false,
      shippingAddressId: shippingAddress.id,
      shippingAddressSnapshot: shippingAddress as any,
      items: {
        create: [
          {
            productId: sonyHeadphones.id,
            variantId: headphoneVariant?.id,
            title: sonyHeadphones.title,
            variantTitle: headphoneVariant?.title,
            sku: headphoneVariant?.sku || 'SONY-XM5-BLK',
            price: 28990,
            quantity: 1,
            total: 28990,
            isDigital: false
          }
        ]
      },
      payments: {
        create: {
          provider: 'RAZORPAY',
          paymentOrderId: 'order_test_8877665544',
          transactionId: 'pay_test_trans_99887766',
          signature: 'verified_mock_signature_headphones',
          amount: 31848.20,
          currency: 'INR',
          status: PaymentStatus.CAPTURED,
          paymentMethod: 'Credit Card'
        }
      },
      shipments: {
        create: {
          carrier: 'BlueDart Express',
          trackingNumber: 'BD-882910482IN',
          trackingUrl: 'https://track.bluedart.com/?track=BD-882910482IN',
          status: 'IN_TRANSIT',
          shippedAt: new Date(Date.now() - 24 * 60 * 60 * 1000),
          estimatedDelivery: new Date(Date.now() + 24 * 60 * 60 * 1000)
        }
      }
    }
  });

  console.log('📦 Seeded customer order history with active tracking and digital downloads.');
  console.log('✅ ApexStore seed completed successfully!');
}

main()
  .catch((e) => {
    console.error('❌ Error during seeding:', e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
