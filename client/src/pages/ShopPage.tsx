import React, { useEffect, useState, useCallback } from 'react';
import { productApi, categoryApi } from '../services/api';
import { Product, Category } from '../types';
import { ProductCard } from '../components/product/ProductCard';
import { Skeleton } from '../components/ui/Skeleton';
import { SEOHead } from '../components/common/SEOHead';
import {
  SlidersHorizontal,
  ChevronDown,
  X,
  LayoutGrid,
  List,
  Star,
  Check,
  RotateCcw,
} from 'lucide-react';

interface ShopPageProps {
  initialParams?: Record<string, string>;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const ShopPage: React.FC<ShopPageProps> = ({ initialParams = {}, onNavigate }) => {
  const [products, setProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isMobileFiltersOpen, setIsMobileFiltersOpen] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  // Filter States
  const [selectedCategory, setSelectedCategory] = useState<string>(initialParams.category || '');
  const [selectedProductType, setSelectedProductType] = useState<string>(initialParams.productType || '');
  const [selectedBrand, setSelectedBrand] = useState<string>(initialParams.brand || '');
  const [minPrice, setMinPrice] = useState<string>('');
  const [maxPrice, setMaxPrice] = useState<string>('');
  const [minRating, setMinRating] = useState<number | null>(null);
  const [inStockOnly, setInStockOnly] = useState<boolean>(false);
  const [searchQuery, setSearchQuery] = useState<string>(initialParams.search || '');
  const [sortBy, setSortBy] = useState<string>(initialParams.sort || 'popularity');

  // Pagination
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalProducts, setTotalProducts] = useState(0);

  // Load Categories for sidebar
  useEffect(() => {
    categoryApi
      .getCategories()
      .then((res) => {
        if (res.data.success) {
          setCategories(res.data.data);
        }
      })
      .catch((err) => console.error(err));
  }, []);

  // Sync initialParams changes
  useEffect(() => {
    if (initialParams.category !== undefined) setSelectedCategory(initialParams.category);
    if (initialParams.productType !== undefined) setSelectedProductType(initialParams.productType);
    if (initialParams.brand !== undefined) setSelectedBrand(initialParams.brand);
    if (initialParams.search !== undefined) setSearchQuery(initialParams.search);
    if (initialParams.sort !== undefined) setSortBy(initialParams.sort);
    setPage(1);
  }, [initialParams]);

  const fetchProducts = useCallback(async () => {
    setIsLoading(true);
    try {
      const params: Record<string, any> = {
        page,
        limit: 12,
        sort: sortBy,
      };

      if (selectedCategory) params.category = selectedCategory;
      if (selectedProductType) params.productType = selectedProductType;
      if (selectedBrand) params.brand = selectedBrand;
      if (minPrice) params.minPrice = minPrice;
      if (maxPrice) params.maxPrice = maxPrice;
      if (minRating) params.rating = minRating;
      if (inStockOnly) params.inStock = 'true';
      if (searchQuery) params.search = searchQuery;

      const res = await productApi.getProducts(params);
      if (res.data.success) {
        setProducts(res.data.data.products);
        setTotalPages(res.data.data.pagination.totalPages);
        setTotalProducts(res.data.data.pagination.total);
      }
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setIsLoading(false);
    }
  }, [
    page,
    sortBy,
    selectedCategory,
    selectedProductType,
    selectedBrand,
    minPrice,
    maxPrice,
    minRating,
    inStockOnly,
    searchQuery,
  ]);

  useEffect(() => {
    fetchProducts();
  }, [fetchProducts]);

  const clearAllFilters = () => {
    setSelectedCategory('');
    setSelectedProductType('');
    setSelectedBrand('');
    setMinPrice('');
    setMaxPrice('');
    setMinRating(null);
    setInStockOnly(false);
    setSearchQuery('');
    setSortBy('popularity');
    setPage(1);
  };

  const activeFiltersCount =
    (selectedCategory ? 1 : 0) +
    (selectedProductType ? 1 : 0) +
    (selectedBrand ? 1 : 0) +
    (minPrice || maxPrice ? 1 : 0) +
    (minRating ? 1 : 0) +
    (inStockOnly ? 1 : 0) +
    (searchQuery ? 1 : 0);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <SEOHead
        title={
          selectedCategory
            ? `${selectedCategory.charAt(0).toUpperCase() + selectedCategory.slice(1).replace('-', ' ')} Collection`
            : searchQuery
            ? `Search: "${searchQuery}"`
            : 'All Departments & Catalog'
        }
        description={`Explore verified products in ${selectedCategory || 'all departments'}. Compare prices, specifications, and verified customer reviews on ApexStore.`}
        canonicalUrl={`${typeof window !== 'undefined' ? window.location.origin : 'https://apexstorehyd.netlify.app'}/shop${selectedCategory ? `?category=${selectedCategory}` : ''}`}
        jsonLd={{
          '@context': 'https://schema.org',
          '@type': 'CollectionPage',
          name: selectedCategory || 'Store Catalog',
          url: `${typeof window !== 'undefined' ? window.location.origin : 'https://apexstorehyd.netlify.app'}/shop${selectedCategory ? `?category=${selectedCategory}` : ''}`,
          description: 'Catalog listing of physical electronics, apparel, and digital software products.',
        }}
      />

      {/* Top Header / Breadcrumb & View Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            {searchQuery ? `Search results for "${searchQuery}"` : 'Store Catalog'}
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Showing {totalProducts} verified products across all departments
          </p>
        </div>

        {/* Right Controls: Sort & Grid View Switcher */}
        <div className="flex items-center gap-3 self-end sm:self-auto">
          {/* Mobile Filter Toggle Button */}
          <button
            onClick={() => setIsMobileFiltersOpen(!isMobileFiltersOpen)}
            className="lg:hidden flex items-center gap-2 px-3.5 py-2 border border-slate-300 rounded-lg text-xs font-semibold text-slate-700 bg-white"
          >
            <SlidersHorizontal className="w-3.5 h-3.5" />
            <span>Filters {activeFiltersCount > 0 && `(${activeFiltersCount})`}</span>
          </button>

          {/* Sort Dropdown */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-500 font-medium hidden sm:inline">Sort:</span>
            <select
              value={sortBy}
              onChange={(e) => {
                setSortBy(e.target.value);
                setPage(1);
              }}
              className="text-xs font-semibold text-slate-800 bg-white border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-1 focus:ring-brand-500 cursor-pointer"
            >
              <option value="popularity">Most Popular</option>
              <option value="newest">Newest Arrivals</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
              <option value="rating">Highest Rated</option>
            </select>
          </div>

          {/* View Mode Toggle */}
          <div className="hidden sm:flex items-center border border-slate-200 rounded-lg bg-white overflow-hidden p-0.5">
            <button
              onClick={() => setViewMode('grid')}
              className={`p-1.5 rounded ${
                viewMode === 'grid' ? 'bg-slate-900 text-white' : 'text-slate-500 hover:text-slate-900'
              }`}
              aria-label="Grid view"
            >
              <LayoutGrid className="w-4 h-4" />
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`p-1.5 rounded ${
                viewMode === 'list' ? 'bg-slate-900 text-white' : 'text-slate-500 hover:text-slate-900'
              }`}
              aria-label="List view"
            >
              <List className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Active Filter Tags */}
      {activeFiltersCount > 0 && (
        <div className="flex flex-wrap items-center gap-2 pt-1 pb-2">
          <span className="text-xs text-slate-400 font-medium mr-1">Active filters:</span>
          {selectedCategory && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-800">
              Category: {selectedCategory}
              <X className="w-3 h-3 cursor-pointer text-slate-400 hover:text-slate-800" onClick={() => setSelectedCategory('')} />
            </span>
          )}
          {selectedProductType && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-blue-50 text-blue-700">
              Type: {selectedProductType}
              <X className="w-3 h-3 cursor-pointer text-blue-400 hover:text-blue-800" onClick={() => setSelectedProductType('')} />
            </span>
          )}
          {searchQuery && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-amber-50 text-amber-800">
              Query: "{searchQuery}"
              <X className="w-3 h-3 cursor-pointer text-amber-400 hover:text-amber-800" onClick={() => setSearchQuery('')} />
            </span>
          )}
          {inStockOnly && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-50 text-emerald-800">
              In Stock Only
              <X className="w-3 h-3 cursor-pointer text-emerald-400 hover:text-emerald-800" onClick={() => setInStockOnly(false)} />
            </span>
          )}
          <button
            onClick={clearAllFilters}
            className="text-xs font-semibold text-rose-600 hover:text-rose-700 flex items-center gap-1 ml-2 underline"
          >
            <RotateCcw className="w-3 h-3" />
            <span>Reset All</span>
          </button>
        </div>
      )}

      {/* Main Content Layout (Sidebar Filters + Products Grid) */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        {/* Desktop Sidebar Faceted Filters */}
        <aside className="hidden lg:block space-y-6 pr-4 border-r border-slate-200">
          {/* Department / Category Filter */}
          <div>
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-3">
              Departments
            </h3>
            <ul className="space-y-1.5 text-xs">
              <li>
                <button
                  onClick={() => {
                    setSelectedCategory('');
                    setPage(1);
                  }}
                  className={`w-full text-left py-1 px-2 rounded-md transition-colors ${
                    !selectedCategory ? 'font-bold text-brand-600 bg-brand-50' : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  All Categories
                </button>
              </li>
              {categories.map((cat) => (
                <li key={cat.id}>
                  <button
                    onClick={() => {
                      setSelectedCategory(cat.slug);
                      setPage(1);
                    }}
                    className={`w-full text-left py-1 px-2 rounded-md transition-colors flex items-center justify-between ${
                      selectedCategory === cat.slug
                        ? 'font-bold text-brand-600 bg-brand-50'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    <span>{cat.name}</span>
                    <span className="text-[10px] text-slate-400">
                      {cat._count?.products || ''}
                    </span>
                  </button>
                  {/* Nested Subcategories */}
                  {cat.children && cat.children.length > 0 && selectedCategory === cat.slug && (
                    <ul className="pl-4 mt-1 space-y-1 border-l border-slate-200">
                      {cat.children.map((sub) => (
                        <li key={sub.id}>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              setSelectedCategory(sub.slug);
                              setPage(1);
                            }}
                            className="text-[11px] text-slate-500 hover:text-brand-600 py-0.5 block"
                          >
                            {sub.name}
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}
                </li>
              ))}
            </ul>
          </div>

          {/* Product Type Filter */}
          <div className="pt-4 border-t border-slate-200">
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-3">
              Product Format
            </h3>
            <div className="space-y-1.5 text-xs">
              {[
                { label: 'All Formats', value: '' },
                { label: 'Physical Shipped Items', value: 'PHYSICAL' },
                { label: 'Instant Digital Downloads', value: 'DIGITAL' },
                { label: 'Cloud Subscriptions', value: 'SUBSCRIPTION' },
              ].map((type) => (
                <label key={type.value} className="flex items-center gap-2 cursor-pointer text-slate-700">
                  <input
                    type="radio"
                    name="productType"
                    checked={selectedProductType === type.value}
                    onChange={() => {
                      setSelectedProductType(type.value);
                      setPage(1);
                    }}
                    className="text-brand-600 focus:ring-brand-500 w-3.5 h-3.5"
                  />
                  <span>{type.label}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Price Range Filter */}
          <div className="pt-4 border-t border-slate-200">
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-3">
              Price Range (₹)
            </h3>
            <div className="flex items-center gap-2 text-xs">
              <input
                type="number"
                placeholder="Min"
                value={minPrice}
                onChange={(e) => setMinPrice(e.target.value)}
                className="w-full h-8 px-2.5 bg-white border border-slate-200 rounded-md focus:outline-none focus:ring-1 focus:ring-brand-500"
              />
              <span className="text-slate-400">-</span>
              <input
                type="number"
                placeholder="Max"
                value={maxPrice}
                onChange={(e) => setMaxPrice(e.target.value)}
                className="w-full h-8 px-2.5 bg-white border border-slate-200 rounded-md focus:outline-none focus:ring-1 focus:ring-brand-500"
              />
            </div>
          </div>

          {/* Customer Rating Filter */}
          <div className="pt-4 border-t border-slate-200">
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-3">
              Customer Rating
            </h3>
            <div className="space-y-1 text-xs">
              {[4, 3, 2].map((stars) => (
                <button
                  key={stars}
                  onClick={() => {
                    setMinRating(minRating === stars ? null : stars);
                    setPage(1);
                  }}
                  className={`w-full text-left py-1 px-1.5 rounded flex items-center gap-2 transition-colors ${
                    minRating === stars ? 'bg-amber-50 text-amber-900 font-semibold' : 'text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center text-amber-400">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <Star
                        key={i}
                        className={`w-3 h-3 ${i < stars ? 'fill-amber-400' : 'text-slate-200'}`}
                      />
                    ))}
                  </div>
                  <span>& Up</span>
                </button>
              ))}
            </div>
          </div>

          {/* In Stock Toggle */}
          <div className="pt-4 border-t border-slate-200">
            <label className="flex items-center gap-2 cursor-pointer text-xs font-semibold text-slate-700">
              <input
                type="checkbox"
                checked={inStockOnly}
                onChange={(e) => {
                  setInStockOnly(e.target.checked);
                  setPage(1);
                }}
                className="rounded border-slate-300 text-brand-600 focus:ring-brand-500 w-4 h-4"
              />
              <span>In Stock Only</span>
            </label>
          </div>
        </aside>

        {/* Product Grid / List Results */}
        <main className="lg:col-span-3">
          {isLoading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="space-y-3">
                  <Skeleton className="aspect-[16/10] w-full rounded-xl" />
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-1/3" />
                </div>
              ))}
            </div>
          ) : products.length === 0 ? (
            <div className="bg-white rounded-xl border border-slate-200 p-12 text-center space-y-3">
              <div className="w-12 h-12 rounded-full bg-slate-100 flex items-center justify-center text-slate-400 mx-auto">
                <SlidersHorizontal className="w-6 h-6" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">No products match your criteria</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto">
                Try widening your price range, clearing specific filters, or checking different categories.
              </p>
              <button
                onClick={clearAllFilters}
                className="mt-2 text-xs font-semibold text-brand-600 hover:text-brand-700 underline"
              >
                Clear all filters
              </button>
            </div>
          ) : viewMode === 'grid' ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {products.map((product) => (
                <ProductCard key={product.id} product={product} onNavigate={onNavigate} />
              ))}
            </div>
          ) : (
            /* List View */
            <div className="space-y-4">
              {products.map((product) => (
                <div
                  key={product.id}
                  onClick={() => onNavigate('product-detail', { slug: product.slug })}
                  className="bg-white rounded-xl border border-slate-200 p-4 flex gap-5 hover:shadow-subtle transition-all cursor-pointer group"
                >
                  <div className="w-40 sm:w-48 aspect-[16/10] rounded-lg bg-slate-100 overflow-hidden shrink-0">
                    <img
                      src={
                        product.images[0]?.url ||
                        'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80'
                      }
                      alt={product.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                  </div>
                  <div className="flex-1 flex flex-col justify-between py-1">
                    <div>
                      <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                        <span>{product.category?.name}</span>
                        {product.brand && (
                          <>
                            <span>•</span>
                            <span className="font-semibold text-slate-600">{product.brand.name}</span>
                          </>
                        )}
                      </div>
                      <h3 className="text-base font-bold text-slate-900 group-hover:text-brand-600 transition-colors">
                        {product.title}
                      </h3>
                      <p className="text-xs text-slate-500 line-clamp-2 mt-1 leading-relaxed">
                        {product.shortDescription || product.description}
                      </p>
                    </div>

                    <div className="flex items-center justify-between pt-3 border-t border-slate-100">
                      <div className="flex items-baseline gap-2">
                        <span className="text-lg font-bold text-slate-900">
                          ₹{product.basePrice.toLocaleString('en-IN')}
                        </span>
                        {product.compareAtPrice && product.compareAtPrice > product.basePrice && (
                          <span className="text-xs text-slate-400 line-through">
                            ₹{product.compareAtPrice.toLocaleString('en-IN')}
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-1 text-xs">
                        <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
                        <span className="font-semibold">{product.ratingAvg.toFixed(1)}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Pagination Navigation */}
          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 pt-10">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="px-3 py-1.5 text-xs font-semibold rounded-lg border border-slate-200 bg-white hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none"
              >
                Previous
              </button>
              {Array.from({ length: totalPages }).map((_, idx) => (
                <button
                  key={idx + 1}
                  onClick={() => setPage(idx + 1)}
                  className={`w-8 h-8 rounded-lg text-xs font-semibold transition-colors ${
                    page === idx + 1
                      ? 'bg-slate-900 text-white'
                      : 'border border-slate-200 bg-white hover:bg-slate-50 text-slate-700'
                  }`}
                >
                  {idx + 1}
                </button>
              ))}
              <button
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                className="px-3 py-1.5 text-xs font-semibold rounded-lg border border-slate-200 bg-white hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none"
              >
                Next
              </button>
            </div>
          )}
        </main>
      </div>
    </div>
  );
};
