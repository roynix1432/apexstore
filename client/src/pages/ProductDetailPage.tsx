import React, { useEffect, useState } from 'react';
import { productApi, paymentApi } from '../services/api';
import { Product, ProductVariant } from '../types';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { ProductCard } from '../components/product/ProductCard';
import { WriteReviewModal } from '../components/product/WriteReviewModal';
import { SEOHead } from '../components/common/SEOHead';
import {
  Star,
  Heart,
  ShoppingBag,
  Zap,
  Truck,
  RotateCcw,
  ShieldCheck,
  Check,
  Download,
  AlertCircle,
  MessageSquarePlus,
  ExternalLink,
} from 'lucide-react';

interface ProductDetailPageProps {
  slug: string;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const ProductDetailPage: React.FC<ProductDetailPageProps> = ({ slug, onNavigate }) => {
  const [product, setProduct] = useState<Product | null>(null);
  const [selectedVariant, setSelectedVariant] = useState<ProductVariant | null>(null);
  const [activeImageIndex, setActiveImageIndex] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [isWriteReviewOpen, setIsWriteReviewOpen] = useState(false);
  const [isWhopRedirecting, setIsWhopRedirecting] = useState(false);

  const { addToCart } = useCart();
  const { isInWishlist, toggleWishlist } = useWishlist();
  const { user } = useAuth();
  const { showToast } = useToast();

  const loadProduct = async () => {
    setIsLoading(true);
    try {
      const res = await productApi.getBySlug(slug);
      if (res.data.success) {
        const prod: Product = res.data.data;
        setProduct(prod);
        const defaultVar = prod.variants?.find((v) => v.isDefault) || prod.variants?.[0] || null;
        setSelectedVariant(defaultVar);
      }
    } catch (err) {
      console.error('Failed to load product details:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadProduct();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [slug]);

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center text-slate-500">
        <div className="inline-block animate-spin w-8 h-8 border-2 border-brand-600 border-t-transparent rounded-full mb-3" />
        <p className="text-sm font-medium">Loading product specifications...</p>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <h2 className="text-xl font-bold text-slate-900 mb-2">Product Not Found</h2>
        <p className="text-sm text-slate-500 mb-6">The product you are looking for does not exist or has been archived.</p>
        <Button variant="secondary" onClick={() => onNavigate('shop')}>
          Return to Catalog
        </Button>
      </div>
    );
  }

  const isFavorited = isInWishlist(product.id);
  const images = product.images && product.images.length > 0
    ? product.images
    : [{ id: '1', url: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80', isThumbnail: true, sortOrder: 0 }];

  const currentPrice = selectedVariant?.price ?? product.basePrice;
  const comparePrice = selectedVariant?.compareAtPrice ?? product.compareAtPrice;
  const hasDiscount = comparePrice && comparePrice > currentPrice;
  const discountPercent = hasDiscount
    ? Math.round(((comparePrice! - currentPrice) / comparePrice!) * 100)
    : 0;

  // Stock status check
  const isPhysical = product.productType === 'PHYSICAL';
  const availableQty = selectedVariant?.inventory?.quantity ?? 999;
  const isOutOfStock = isPhysical && availableQty <= 0;
  const isLowStock = isPhysical && availableQty > 0 && availableQty <= 5;

  const handleAddToCart = async () => {
    if (isOutOfStock) return;
    await addToCart(product.id, selectedVariant?.id, quantity);
  };

  const handleBuyNowCheckout = async () => {
    if (isOutOfStock) return;
    // Signed-in digital/subscription buyers jump straight to hosted payment gateway;
    // guests & physical orders route to CheckoutPage to capture email/shipping first.
    if (!isPhysical && user) {
      setIsWhopRedirecting(true);
      try {
        const res = await paymentApi.directCheckout({
          productId: product.id,
          variantId: selectedVariant?.id || null,
          quantity,
        });
        if (res.data.success && res.data.data?.redirectUrl) {
          showToast('Redirecting to secure checkout...');
          window.location.assign(res.data.data.redirectUrl);
          return;
        }
        throw new Error('Could not initialize hosted checkout URL');
      } catch (err: any) {
        showToast(err.response?.data?.message || err.message || 'Checkout redirect failed', 'error');
        setIsWhopRedirecting(false);
      }
      return;
    }

    await addToCart(product.id, selectedVariant?.id, quantity);
    onNavigate('checkout');
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-16">
      <SEOHead
        title={`${product.title} — Buy Online`}
        description={product.shortDescription || product.description.slice(0, 155)}
        canonicalUrl={`${typeof window !== 'undefined' ? window.location.origin : 'https://apexstorehyd.netlify.app'}/product/${product.slug}`}
        image={images[0]?.url}
        type="product"
        jsonLd={{
          '@context': 'https://schema.org',
          '@type': 'Product',
          name: product.title,
          image: images.map((img) => img.url),
          description: product.shortDescription || product.description,
          sku: selectedVariant?.sku || product.sku,
          brand: product.brand ? { '@type': 'Brand', name: product.brand.name } : undefined,
          offers: {
            '@type': 'Offer',
            url: `${typeof window !== 'undefined' ? window.location.origin : 'https://apexstorehyd.netlify.app'}/product/${product.slug}`,
            priceCurrency: 'INR',
            price: currentPrice,
            availability: isOutOfStock
              ? 'https://schema.org/OutOfStock'
              : 'https://schema.org/InStock',
            itemCondition: 'https://schema.org/NewCondition',
          },
          aggregateRating:
            product.ratingCount > 0
              ? {
                  '@type': 'AggregateRating',
                  ratingValue: product.ratingAvg,
                  reviewCount: product.ratingCount,
                }
              : undefined,
        }}
      />

      {/* Breadcrumb Navigation */}
      <nav className="text-xs text-slate-500 flex items-center gap-2">
        <button onClick={() => onNavigate('home')} className="hover:text-slate-900">Home</button>
        <span>/</span>
        <button onClick={() => onNavigate('shop')} className="hover:text-slate-900">Shop</button>
        <span>/</span>
        {product.category && (
          <>
            <button
              onClick={() => onNavigate('shop', { category: product.category!.slug })}
              className="hover:text-slate-900 font-medium"
            >
              {product.category.name}
            </button>
            <span>/</span>
          </>
        )}
        <span className="text-slate-900 font-semibold truncate max-w-[200px]">{product.title}</span>
      </nav>

      {/* Main Product Showcase Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-16 items-start">
        {/* Left Column: Image Gallery with thumbnail selector */}
        <div className="space-y-4">
          <div className="aspect-[16/10] rounded-2xl bg-slate-100 overflow-hidden border border-slate-200/80 relative shadow-subtle">
            <img
              src={images[activeImageIndex]?.url || images[0].url}
              alt={product.title}
              className="w-full h-full object-cover object-center transition-all duration-300"
            />
            {product.productType === 'DIGITAL' && (
              <div className="absolute top-4 left-4">
                <Badge variant="solid-blue">
                  <Zap className="w-3 h-3 mr-1" />
                  INSTANT DIGITAL ASSET
                </Badge>
              </div>
            )}
            {product.productType === 'SUBSCRIPTION' && (
              <div className="absolute top-4 left-4">
                <Badge variant="solid-indigo">
                  <Zap className="w-3 h-3 mr-1" />
                  RECURRING DIGITAL PASS
                </Badge>
              </div>
            )}
          </div>

          {/* Thumbnails Row */}
          {images.length > 1 && (
            <div className="flex gap-3 overflow-x-auto pb-2">
              {images.map((img, idx) => (
                <button
                  key={img.id || idx}
                  onClick={() => setActiveImageIndex(idx)}
                  className={`w-24 aspect-[16/10] rounded-xl overflow-hidden shrink-0 border-2 transition-all ${
                    activeImageIndex === idx
                      ? 'border-brand-600 ring-2 ring-brand-100'
                      : 'border-slate-200 hover:border-slate-300 opacity-70 hover:opacity-100'
                  }`}
                >
                  <img src={img.url} alt="" className="w-full h-full object-cover" />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Right Column: Title, Variations, Pricing & Purchase Actions */}
        <div className="space-y-6">
          <div>
            {product.brand && (
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider block mb-1">
                {product.brand.name}
              </span>
            )}
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-900">
              {product.title}
            </h1>

            {/* Ratings Summary */}
            <div className="flex items-center gap-2 mt-2">
              <div className="flex items-center text-amber-400">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Star
                    key={i}
                    className={`w-4 h-4 ${
                      i < Math.floor(product.ratingAvg) ? 'fill-amber-400' : 'text-slate-200'
                    }`}
                  />
                ))}
              </div>
              <span className="text-xs font-bold text-slate-900">{product.ratingAvg.toFixed(1)}</span>
              <span className="text-xs text-slate-400">({product.ratingCount} customer reviews)</span>
              <span className="text-xs text-slate-300">•</span>
              <span className="text-xs text-slate-500 font-mono">SKU: {selectedVariant?.sku || product.sku}</span>
            </div>
          </div>

          {/* Price Box */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between">
            <div>
              <div className="flex items-baseline gap-3">
                <span className="text-3xl font-extrabold text-slate-900">
                  ₹{currentPrice.toLocaleString('en-IN')}
                </span>
                {hasDiscount && (
                  <span className="text-base text-slate-400 line-through">
                    ₹{comparePrice?.toLocaleString('en-IN')}
                  </span>
                )}
                {hasDiscount && (
                  <span className="text-xs font-bold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded">
                    Save {discountPercent}%
                  </span>
                )}
              </div>
              <p className="text-[11px] text-slate-500 mt-1">
                {isPhysical
                  ? 'Inclusive of 18% GST. Free express shipping on orders over ₹999.'
                  : 'Inclusive of 18% GST. Secure hosted payment unlocks vault downloads & license keys.'}
              </p>
            </div>

            {/* Stock status indicator */}
            <div className="text-right">
              {isOutOfStock ? (
                <span className="inline-flex items-center gap-1 text-xs font-bold text-rose-600 bg-rose-50 px-2.5 py-1 rounded-full border border-rose-200">
                  <AlertCircle className="w-3.5 h-3.5" />
                  Out of Stock
                </span>
              ) : isLowStock ? (
                <span className="inline-flex items-center gap-1 text-xs font-bold text-amber-700 bg-amber-50 px-2.5 py-1 rounded-full border border-amber-200">
                  Only {availableQty} left
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200">
                  <Check className="w-3.5 h-3.5" />
                  In Stock & Ready
                </span>
              )}
            </div>
          </div>

          {/* Variant Selector (Handles dynamic options: Size, Color, Storage, License) */}
          {product.variants && product.variants.length > 1 && (
            <div className="space-y-3 pt-2">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-700 block">
                Select Option / Configuration
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {product.variants.map((v) => {
                  const isSelected = selectedVariant?.id === v.id;
                  const vStock = v.inventory?.quantity ?? 999;
                  const isVOutOfStock = isPhysical && vStock <= 0;

                  return (
                    <button
                      key={v.id}
                      type="button"
                      disabled={isVOutOfStock}
                      onClick={() => setSelectedVariant(v)}
                      className={`p-3 rounded-xl border text-left transition-all flex flex-col justify-between ${
                        isSelected
                          ? 'border-brand-600 bg-brand-50/40 ring-1 ring-brand-500'
                          : 'border-slate-200 hover:border-slate-300 bg-white'
                      } ${isVOutOfStock ? 'opacity-40 cursor-not-allowed' : ''}`}
                    >
                      <div className="flex justify-between items-start">
                        <span className="text-xs font-semibold text-slate-900">{v.title}</span>
                        {isSelected && <Check className="w-4 h-4 text-brand-600" />}
                      </div>
                      <div className="flex justify-between items-baseline mt-2">
                        <span className="text-xs font-bold text-slate-800">
                          ₹{v.price.toLocaleString('en-IN')}
                        </span>
                        {isPhysical && (
                          <span className="text-[10px] text-slate-400">
                            {isVOutOfStock ? 'Sold out' : `${vStock} in stock`}
                          </span>
                        )}
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Detailed Overview */}
          <div className="pt-2 text-sm text-slate-600 leading-relaxed space-y-2 whitespace-pre-line">
            <p>{product.description}</p>
          </div>

          {/* Included Digital Package Breakdown */}
          {!isPhysical && product.files && product.files.length > 0 && (
            <div className="rounded-xl bg-slate-50 border border-slate-200/80 p-4 space-y-2.5 text-xs">
              <p className="font-bold text-slate-900 uppercase tracking-wider text-[11px]">
                Included Package &amp; Verified Vault Delivery
              </p>
              {product.files.map((f) => (
                <div key={f.id} className="flex flex-wrap items-center justify-between gap-2 text-slate-700 bg-white border border-slate-200 rounded-lg px-3 py-2">
                  <span className="font-mono font-semibold text-slate-900 truncate">{f.title}</span>
                  <div className="flex items-center gap-2 text-[11px] text-slate-500">
                    <span>v{f.version}</span>
                    <span>•</span>
                    <span>{f.fileSize}</span>
                    <span>•</span>
                    <span>{f.maxDownloads} downloads / {f.downloadExpiryHours}h window</span>
                  </div>
                </div>
              ))}
              <p className="text-[11px] text-slate-500">
                Includes unique <span className="font-mono font-semibold text-slate-700">APEX-LIC</span> license key (up to 3 activations) unlocked immediately once hosted payment settles.
              </p>
            </div>
          )}

          {/* Quantity & CTA Buttons */}
          <div className="space-y-3 pt-4 border-t border-slate-200">
            <div className="flex items-center gap-3">
              {/* Quantity incrementor */}
              <div className="flex items-center border border-slate-300 rounded-lg bg-white h-11">
                <button
                  type="button"
                  onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                  className="px-3 text-slate-500 hover:text-slate-900"
                  aria-label="Decrease quantity"
                >
                  -
                </button>
                <span className="w-10 text-center text-sm font-semibold text-slate-900">{quantity}</span>
                <button
                  type="button"
                  onClick={() => setQuantity((q) => Math.min(availableQty, q + 1))}
                  className="px-3 text-slate-500 hover:text-slate-900"
                  aria-label="Increase quantity"
                >
                  +
                </button>
              </div>

              {/* Add to Cart Button */}
              <Button
                variant="secondary"
                size="lg"
                disabled={isOutOfStock}
                onClick={handleAddToCart}
                leftIcon={<ShoppingBag className="w-4 h-4" />}
                className="flex-1 h-11"
              >
                Add to Bag
              </Button>

              {/* Wishlist Button */}
              <button
                type="button"
                onClick={() => toggleWishlist(product.id, product.title)}
                className={`h-11 w-11 rounded-lg border flex items-center justify-center transition-colors shrink-0 ${
                  isFavorited
                    ? 'border-rose-200 bg-rose-50 text-rose-600'
                    : 'border-slate-300 bg-white text-slate-600 hover:text-rose-600 hover:bg-slate-50'
                }`}
                aria-label="Wishlist toggle"
              >
                <Heart className={`w-5 h-5 ${isFavorited ? 'fill-rose-600' : ''}`} />
              </button>
            </div>

            {/* Single Hosted Payment Gateway Checkout CTA */}
            <Button
              variant="primary"
              size="lg"
              disabled={isOutOfStock}
              isLoading={isWhopRedirecting}
              onClick={handleBuyNowCheckout}
              rightIcon={<ExternalLink className="w-4 h-4" />}
              className="w-full h-11 font-semibold"
            >
              {isPhysical
                ? `Buy Now & Proceed to Checkout — ₹${currentPrice.toLocaleString('en-IN')}`
                : `Buy Now & Pay Securely — ₹${currentPrice.toLocaleString('en-IN')}`}
            </Button>
          </div>

          {/* Delivery & Trust Badges */}
          <div className="pt-4 grid grid-cols-2 gap-3 text-xs text-slate-600">
            <div className="flex items-start gap-2.5 p-3 rounded-xl bg-slate-50 border border-slate-200/60">
              <Truck className="w-4 h-4 text-brand-600 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-slate-900">
                  {product.productType === 'DIGITAL' ? 'Instant Delivery' : 'Standard Shipping'}
                </p>
                <p className="text-[11px] text-slate-500 mt-0.5">
                  {product.deliveryInfo || 'Dispatched via verified courier network'}
                </p>
              </div>
            </div>

            <div className="flex items-start gap-2.5 p-3 rounded-xl bg-slate-50 border border-slate-200/60">
              <RotateCcw className="w-4 h-4 text-purple-600 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-slate-900">Return Policy</p>
                <p className="text-[11px] text-slate-500 mt-0.5">
                  {product.returnPolicy || 'Full return protection on eligible items'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Specifications Table */}
      {product.specifications && Object.keys(product.specifications).length > 0 && (
        <section className="pt-8 border-t border-slate-200">
          <h2 className="text-xl font-bold text-slate-900 mb-6">Technical Specifications</h2>
          <div className="border border-slate-200 rounded-xl overflow-hidden bg-white max-w-3xl">
            <table className="w-full text-xs text-left">
              <tbody className="divide-y divide-slate-100">
                {Object.entries(product.specifications).map(([key, value]) => (
                  <tr key={key} className="hover:bg-slate-50/50">
                    <td className="py-3 px-4 font-semibold text-slate-600 w-1/3 bg-slate-50/80">
                      {key}
                    </td>
                    <td className="py-3 px-4 text-slate-900 font-medium">{String(value)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Verified Customer Reviews Section */}
      <section className="pt-8 border-t border-slate-200 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-900">Customer Reviews & Ratings</h2>
            <div className="flex items-center gap-2 mt-1">
              <div className="flex items-center text-amber-400">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Star
                    key={i}
                    className={`w-4 h-4 ${
                      i < Math.floor(product.ratingAvg) ? 'fill-amber-400' : 'text-slate-200'
                    }`}
                  />
                ))}
              </div>
              <span className="text-sm font-bold text-slate-900">{product.ratingAvg.toFixed(1)} out of 5</span>
              <span className="text-xs text-slate-400">based on {product.ratingCount} ratings</span>
            </div>
          </div>

          <Button
            variant="secondary"
            size="sm"
            onClick={() => (user ? setIsWriteReviewOpen(true) : onNavigate('login'))}
            leftIcon={<MessageSquarePlus className="w-4 h-4" />}
          >
            Write a Review
          </Button>
        </div>

        {/* Reviews List */}
        {!product.reviews || product.reviews.length === 0 ? (
          <div className="p-8 text-center bg-slate-50 border border-slate-200 rounded-xl text-slate-500 text-xs">
            No customer reviews yet. Be the first to share your experience!
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {product.reviews.map((rev) => (
              <div
                key={rev.id}
                className="bg-white p-5 rounded-xl border border-slate-200 space-y-2.5"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-full bg-slate-100 flex items-center justify-center font-bold text-xs text-slate-700">
                      {rev.user?.firstName?.[0] || 'U'}
                    </div>
                    <div>
                      <span className="text-xs font-semibold text-slate-900">
                        {rev.user ? `${rev.user.firstName} ${rev.user.lastName}` : 'Verified Customer'}
                      </span>
                      {rev.isVerifiedPurchase && (
                        <span className="ml-2 text-[10px] font-bold text-emerald-700 bg-emerald-50 px-1.5 py-0.5 rounded">
                          VERIFIED PURCHASE
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="flex text-amber-400">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <Star
                        key={i}
                        className={`w-3.5 h-3.5 ${
                          i < rev.rating ? 'fill-amber-400' : 'text-slate-200'
                        }`}
                      />
                    ))}
                  </div>
                </div>

                <h4 className="text-sm font-bold text-slate-900">{rev.title}</h4>
                <p className="text-xs text-slate-600 leading-relaxed">{rev.comment}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Related Products Recommendation */}
      {product.relatedProducts && product.relatedProducts.length > 0 && (
        <section className="pt-8 border-t border-slate-200 space-y-6">
          <h2 className="text-xl font-bold text-slate-900">You Might Also Like</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {product.relatedProducts.map((p) => (
              <ProductCard key={p.id} product={p} onNavigate={onNavigate} />
            ))}
          </div>
        </section>
      )}

      {/* Review Modal */}
      <WriteReviewModal
        isOpen={isWriteReviewOpen}
        onClose={() => setIsWriteReviewOpen(false)}
        productId={product.id}
        productTitle={product.title}
        onReviewSubmitted={loadProduct}
      />
    </div>
  );
};
