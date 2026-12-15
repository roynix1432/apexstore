export type Role = 'CUSTOMER' | 'ADMIN' | 'MANAGER' | 'SUPPORT';
export type ProductType = 'PHYSICAL' | 'DIGITAL' | 'SUBSCRIPTION' | 'SERVICE';
export type ProductStatus = 'DRAFT' | 'PUBLISHED' | 'ARCHIVED';
export type OrderStatus =
  | 'PENDING'
  | 'PAYMENT_PROCESSING'
  | 'PAID'
  | 'PROCESSING'
  | 'PACKED'
  | 'SHIPPED'
  | 'DELIVERED'
  | 'CANCELLED'
  | 'REFUNDED';
export type PaymentStatus = 'PENDING' | 'AUTHORIZED' | 'CAPTURED' | 'FAILED' | 'REFUNDED';
export type CouponType = 'PERCENTAGE' | 'FIXED_AMOUNT' | 'FREE_SHIPPING';

export interface User {
  id: string;
  email: string;
  firstName: string;
  lastName: string;
  role: Role;
  avatar?: string | null;
  profile?: {
    phone?: string | null;
    bio?: string | null;
  } | null;
  addresses?: Address[];
}

export interface Address {
  id: string;
  type: 'SHIPPING' | 'BILLING';
  isDefault: boolean;
  fullName: string;
  phone: string;
  addressLine1: string;
  addressLine2?: string | null;
  city: string;
  state: string;
  postalCode: string;
  country: string;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  description?: string | null;
  image?: string | null;
  icon?: string | null;
  sortOrder: number;
  isActive: boolean;
  parentId?: string | null;
  parent?: { id: string; name: string } | null;
  children?: Category[];
  _count?: {
    products?: number;
    children?: number;
  };
}

export interface Brand {
  id: string;
  name: string;
  slug: string;
  logo?: string | null;
  website?: string | null;
}

export interface ProductImage {
  id: string;
  url: string;
  altText?: string | null;
  sortOrder: number;
  isThumbnail: boolean;
}

export interface Inventory {
  id: string;
  quantity: number;
  lowStockThreshold: number;
  trackInventory: boolean;
}

export interface ProductVariant {
  id: string;
  title: string;
  sku: string;
  price: number;
  compareAtPrice?: number | null;
  attributes: Record<string, string>;
  isDefault: boolean;
  image?: string | null;
  whopPlanId?: string | null;
  whopCheckoutUrl?: string | null;
  inventory?: Inventory | null;
}

export interface ProductFile {
  id: string;
  title: string;
  fileSize?: string | null;
  fileType?: string | null;
  version: string;
  maxDownloads: number;
  downloadExpiryHours: number;
}

export interface Review {
  id: string;
  productId: string;
  rating: number;
  title: string;
  comment: string;
  isVerifiedPurchase: boolean;
  helpfulVotes: number;
  images: string[];
  createdAt: string;
  user: {
    id: string;
    firstName: string;
    lastName: string;
    avatar?: string | null;
  };
}

export interface Product {
  id: string;
  title: string;
  slug: string;
  description: string;
  shortDescription?: string | null;
  productType: ProductType;
  status: ProductStatus;
  basePrice: number;
  compareAtPrice?: number | null;
  isFeatured: boolean;
  isTrending: boolean;
  categoryId: string;
  category?: Category;
  brandId?: string | null;
  brand?: Brand | null;
  sku?: string | null;
  tags: string[];
  specifications?: Record<string, string> | null;
  returnPolicy?: string | null;
  deliveryInfo?: string | null;
  whopPlanId?: string | null;
  whopCheckoutUrl?: string | null;
  viewsCount: number;
  salesCount: number;
  ratingAvg: number;
  ratingCount: number;
  images: ProductImage[];
  variants: ProductVariant[];
  files?: ProductFile[];
  reviews?: Review[];
  relatedProducts?: Product[];
  createdAt: string;
}

export interface CartItem {
  id: string;
  productId: string;
  variantId?: string | null;
  title: string;
  variantTitle: string;
  sku: string;
  thumbnail?: string | null;
  productType: ProductType;
  unitPrice: number;
  quantity: number;
  total: number;
  stockQuantity: number;
}

export interface CartTotals {
  id?: string;
  couponCode?: string | null;
  items: CartItem[];
  subtotal: number;
  discountTotal: number;
  taxTotal: number;
  shippingTotal: number;
  total: number;
  isPurelyDigital: boolean;
  coupon?: {
    code: string;
    description?: string | null;
    discountValue: number;
    discountType: CouponType;
  } | null;
}

export interface Shipment {
  id: string;
  carrier: string;
  trackingNumber: string;
  trackingUrl?: string | null;
  status: string;
  shippedAt: string;
  estimatedDelivery?: string | null;
  deliveredAt?: string | null;
}

export interface DigitalLicense {
  id: string;
  licenseKey: string;
  activationLimit: number;
  status: string;
  product: {
    id: string;
    title: string;
    slug: string;
    images?: ProductImage[];
  };
  order: {
    orderNumber: string;
    createdAt: string;
  };
}

export interface DownloadItem {
  id: string;
  title: string;
  productTitle: string;
  orderNumber: string;
  version: string;
  fileSize?: string | null;
  token: string;
  downloadsCount: number;
  maxDownloads: number;
  expiresAt: string;
  isExpired: boolean;
  isLimitReached: boolean;
  downloadUrl: string;
}

export interface OrderItem {
  id: string;
  productId: string;
  variantId?: string | null;
  title: string;
  variantTitle?: string | null;
  sku: string;
  price: number;
  quantity: number;
  total: number;
  isDigital: boolean;
  product?: Product;
}

export interface Order {
  id: string;
  orderNumber: string;
  customerName: string;
  customerEmail: string;
  customerPhone?: string | null;
  status: OrderStatus;
  paymentStatus: PaymentStatus;
  subtotal: number;
  discountAmount: number;
  taxAmount: number;
  shippingAmount: number;
  totalAmount: number;
  currency: string;
  isDigitalOnly: boolean;
  shippingAddressSnapshot?: Address | null;
  billingAddressSnapshot?: Address | null;
  items: OrderItem[];
  shipments?: Shipment[];
  createdAt: string;
}

export interface AdminMetrics {
  totalRevenue: number;
  totalOrders: number;
  totalCustomers: number;
  totalProducts: number;
  pendingOrders: number;
  paidOrders: number;
  shippedOrders: number;
  deliveredOrders: number;
}
