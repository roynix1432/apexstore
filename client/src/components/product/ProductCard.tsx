import React from 'react';
import { Product } from '../../types';
import { useCart } from '../../context/CartContext';
import { useWishlist } from '../../context/WishlistContext';
import { Heart, Star, ShoppingBag, Zap, Layers } from 'lucide-react';
import { Badge } from '../ui/Badge';

interface ProductCardProps {
  product: Product;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const ProductCard: React.FC<ProductCardProps> = ({ product, onNavigate }) => {
  const { addToCart } = useCart();
  const { isInWishlist, toggleWishlist } = useWishlist();

  const isFavorited = isInWishlist(product.id);
  const thumbnail =
    product.images?.find((img) => img.isThumbnail)?.url ||
    product.images?.[0]?.url ||
    'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80';

  const hasDiscount = product.compareAtPrice && product.compareAtPrice > product.basePrice;
  const discountPercent = hasDiscount
    ? Math.round(((product.compareAtPrice! - product.basePrice) / product.compareAtPrice!) * 100)
    : 0;

  // Determine variant for quick add
  const defaultVariant = product.variants?.find((v) => v.isDefault) || product.variants?.[0];

  const handleCardClick = () => {
    onNavigate('product-detail', { slug: product.slug });
  };

  const handleQuickAdd = async (e: React.MouseEvent) => {
    e.stopPropagation();
    await addToCart(product.id, defaultVariant?.id, 1);
  };

  const handleWishlistClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    toggleWishlist(product.id, product.title);
  };

  return (
    <div
      onClick={handleCardClick}
      className="group relative bg-white rounded-xl border border-slate-200/80 overflow-hidden hover:shadow-lift transition-all duration-300 flex flex-col cursor-pointer"
    >
      {/* Product Image & Badges Container */}
      <div className="relative aspect-4/5 bg-slate-100 overflow-hidden">
        <img
          src={thumbnail}
          alt={product.title}
          className="w-full h-full object-cover object-center group-hover:scale-105 transition-transform duration-500 ease-out"
          loading="lazy"
        />

        {/* Floating Top Badges */}
        <div className="absolute top-2.5 left-2.5 flex flex-col gap-1.5 z-10">
          {product.productType === 'DIGITAL' && (
            <Badge variant="brand" size="sm" className="bg-blue-600 text-white border-0 shadow-sm">
              <Zap className="w-2.5 h-2.5 mr-1" />
              DIGITAL ASSET
            </Badge>
          )}
          {product.productType === 'SUBSCRIPTION' && (
            <Badge variant="brand" size="sm" className="bg-indigo-600 text-white border-0 shadow-sm">
              <Layers className="w-2.5 h-2.5 mr-1" />
              SUBSCRIPTION
            </Badge>
          )}
          {hasDiscount && (
            <Badge variant="success" size="sm" className="bg-emerald-600 text-white border-0 shadow-sm">
              -{discountPercent}% OFF
            </Badge>
          )}
          {product.isFeatured && !hasDiscount && (
            <Badge variant="default" size="sm" className="bg-slate-900 text-white border-0 shadow-sm">
              FEATURED
            </Badge>
          )}
        </div>

        {/* Floating Wishlist Heart Button */}
        <button
          onClick={handleWishlistClick}
          className={`absolute top-2.5 right-2.5 w-8 h-8 rounded-full flex items-center justify-center transition-all duration-200 z-10 ${
            isFavorited
              ? 'bg-rose-50 text-rose-600 shadow-sm'
              : 'bg-white/90 text-slate-600 hover:text-rose-600 hover:bg-white shadow-subtle'
          }`}
          aria-label="Add to wishlist"
        >
          <Heart className={`w-4 h-4 ${isFavorited ? 'fill-rose-600 text-rose-600' : ''}`} />
        </button>

        {/* Quick Add Button overlay */}
        <div className="absolute inset-x-3 bottom-3 opacity-0 translate-y-2 group-hover:opacity-100 group-hover:translate-y-0 transition-all duration-200 z-10 hidden sm:block">
          <button
            onClick={handleQuickAdd}
            className="w-full h-9 bg-slate-900/90 hover:bg-slate-900 text-white text-xs font-semibold rounded-lg backdrop-blur-xs flex items-center justify-center gap-1.5 shadow-md active:scale-95 transition-all"
          >
            <ShoppingBag className="w-3.5 h-3.5" />
            <span>Quick Bag</span>
          </button>
        </div>
      </div>

      {/* Product Content Details */}
      <div className="p-4 flex-1 flex flex-col justify-between">
        <div>
          {/* Category & Brand line */}
          <div className="flex items-center justify-between text-[11px] text-slate-500 mb-1">
            <span className="font-medium truncate">{product.category?.name || 'General'}</span>
            {product.brand && <span className="font-semibold text-slate-600">{product.brand.name}</span>}
          </div>

          {/* Product Title */}
          <h3 className="text-sm font-semibold text-slate-900 line-clamp-1 group-hover:text-brand-600 transition-colors">
            {product.title}
          </h3>

          {/* Rating */}
          <div className="flex items-center gap-1 mt-1 text-xs">
            <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
            <span className="font-semibold text-slate-800">{product.ratingAvg.toFixed(1)}</span>
            <span className="text-[11px] text-slate-400">({product.ratingCount})</span>
          </div>
        </div>

        {/* Price & Savings */}
        <div className="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between">
          <div className="flex items-baseline gap-2">
            <span className="text-base font-bold text-slate-900">
              ₹{product.basePrice.toLocaleString('en-IN')}
            </span>
            {hasDiscount && (
              <span className="text-xs text-slate-400 line-through">
                ₹{product.compareAtPrice?.toLocaleString('en-IN')}
              </span>
            )}
          </div>

          {/* Mobile Quick Add icon */}
          <button
            onClick={handleQuickAdd}
            className="sm:hidden p-1.5 text-slate-700 bg-slate-100 rounded-md active:scale-95"
            aria-label="Add to bag"
          >
            <ShoppingBag className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
