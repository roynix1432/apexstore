import React, { useEffect, useState } from 'react';
import { productApi, categoryApi } from '../services/api';
import { Product, Category } from '../types';
import { ProductCard } from '../components/product/ProductCard';
import { Button } from '../components/ui/Button';
import { SEOHead } from '../components/common/SEOHead';
import {
  ArrowRight,
  ShieldCheck,
  Zap,
  Cpu,
  Shirt,
  DownloadCloud,
  Gamepad2,
  Home as HomeIcon,
  Sparkles,
  Layers,
  Award,
} from 'lucide-react';

interface HomePageProps {
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const HomePage: React.FC<HomePageProps> = ({ onNavigate }) => {
  const [featuredProducts, setFeaturedProducts] = useState<Product[]>([]);
  const [trendingProducts, setTrendingProducts] = useState<Product[]>([]);
  const [digitalProducts, setDigitalProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function loadHomeData() {
      try {
        const [prodRes, catRes] = await Promise.all([
          productApi.getFeatured(),
          categoryApi.getCategories(),
        ]);

        if (prodRes.data.success) {
          setFeaturedProducts(prodRes.data.data.featured || []);
          setTrendingProducts(prodRes.data.data.trending || []);
          setDigitalProducts(prodRes.data.data.digitalSpotlight || []);
        }

        if (catRes.data.success) {
          setCategories(catRes.data.data || []);
        }
      } catch (err) {
        console.error('Failed to load homepage feeds:', err);
      } finally {
        setIsLoading(false);
      }
    }

    loadHomeData();
  }, []);

  const getCategoryIcon = (slug: string) => {
    switch (slug) {
      case 'electronics':
        return <Cpu className="w-5 h-5 text-brand-600" />;
      case 'fashion-apparel':
        return <Shirt className="w-5 h-5 text-amber-600" />;
      case 'digital-products':
        return <DownloadCloud className="w-5 h-5 text-blue-600" />;
      case 'gaming-setup':
        return <Gamepad2 className="w-5 h-5 text-purple-600" />;
      case 'home-living':
        return <HomeIcon className="w-5 h-5 text-emerald-600" />;
      default:
        return <Sparkles className="w-5 h-5 text-slate-600" />;
    }
  };

  const siteOrigin =
    typeof window !== 'undefined' ? window.location.origin : 'https://apexstorehyd.netlify.app';

  return (
    <div className="space-y-16 sm:space-y-24 pb-16">
      <SEOHead
        title="Universal Commerce & Software Standard"
        description="Shop flagship consumer electronics, designer apparel, architectural home decor, and instant digital assets & developer tools in one unified universal store."
        canonicalUrl={`${siteOrigin}/`}
        jsonLd={{
          '@context': 'https://schema.org',
          '@type': 'WebSite',
          'name': 'ApexStore Universal',
          'url': `${siteOrigin}/`,
          'potentialAction': {
            '@type': 'SearchAction',
            'target': `${siteOrigin}/shop?search={search_term_string}`,
            'query-input': 'required name=search_term_string',
          },
        }}
      />

      {/* 1. Hero Promotional Staging Section */}
      <section className="relative overflow-hidden bg-slate-900 text-white pt-12 pb-20 sm:pt-20 sm:pb-28">
        {/* Subtle geometric gradient backdrop (restrained, high-end Apple/Linear style) */}
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_80%_60%_at_50%_-20%,rgba(37,99,235,0.25),rgba(255,255,255,0))]" />

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-3xl space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-white/90 text-xs font-semibold backdrop-blur-md border border-white/15">
              <Sparkles className="w-3.5 h-3.5 text-amber-300" />
              <span>Universal Multi-Category Retail & Software Standard</span>
            </div>

            <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight leading-[1.08] text-white">
              Every Category.<br />
              One Unified Standard.
            </h1>

            <p className="text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
              Explore flagship consumer tech, street fashion, architectural decor, and verified
              production-ready digital assets. Fully integrated real-time inventory and instant
              cryptographic license delivery.
            </p>

            <div className="flex flex-wrap items-center gap-3.5 pt-2">
              <Button
                variant="primary"
                size="lg"
                className="bg-white text-slate-900 hover:bg-slate-100 shadow-lg"
                onClick={() => onNavigate('shop')}
                rightIcon={<ArrowRight className="w-4 h-4" />}
              >
                Shop All Products
              </Button>

              <Button
                variant="outline"
                size="lg"
                className="border-white/20 text-white hover:bg-white/10"
                onClick={() => onNavigate('shop', { productType: 'DIGITAL' })}
                leftIcon={<Zap className="w-4 h-4 text-brand-400" />}
              >
                Explore Digital Assets
              </Button>
            </div>
          </div>

          {/* Feature Highlights Pill Row */}
          <div className="mt-12 pt-8 border-t border-white/10 grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs text-slate-300">
            <div className="flex items-center gap-2.5">
              <ShieldCheck className="w-4 h-4 text-emerald-400 shrink-0" />
              <span>Razorpay & UPI Verified</span>
            </div>
            <div className="flex items-center gap-2.5">
              <Zap className="w-4 h-4 text-blue-400 shrink-0" />
              <span>Instant Digital License Delivery</span>
            </div>
            <div className="flex items-center gap-2.5">
              <Award className="w-4 h-4 text-amber-400 shrink-0" />
              <span>Authentic Warrantied Products</span>
            </div>
            <div className="flex items-center gap-2.5">
              <Layers className="w-4 h-4 text-purple-400 shrink-0" />
              <span>Dynamic Nested Catalog</span>
            </div>
          </div>
        </div>
      </section>

      {/* 2. Featured Categories Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-end justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold tracking-tight text-slate-900">Explore by Category</h2>
            <p className="text-sm text-slate-500 mt-1">
              Carefully curated departments engineered for seamless discovery
            </p>
          </div>
          <button
            onClick={() => onNavigate('shop')}
            className="text-xs font-semibold text-brand-600 hover:text-brand-700 flex items-center gap-1 group"
          >
            <span>All Departments</span>
            <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
          </button>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
          {categories.map((cat) => (
            <div
              key={cat.id}
              onClick={() => onNavigate('shop', { category: cat.slug })}
              className="bg-white p-5 rounded-xl border border-slate-200/80 hover:border-brand-500/40 hover:shadow-subtle transition-all duration-200 cursor-pointer flex flex-col justify-between group"
            >
              <div className="w-10 h-10 rounded-lg bg-slate-50 flex items-center justify-center group-hover:bg-brand-50 transition-colors mb-3">
                {getCategoryIcon(cat.slug)}
              </div>
              <div>
                <h3 className="text-sm font-semibold text-slate-900 group-hover:text-brand-600 transition-colors">
                  {cat.name}
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  {cat._count?.products ? `${cat._count.products} products` : 'Browse collection'}
                </p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 3. Featured Physical Electronics & Hardware */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-end justify-between mb-8">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-bold uppercase tracking-wider text-brand-600 bg-brand-50 px-2 py-0.5 rounded">
                FLAGSHIP SPOTLIGHT
              </span>
            </div>
            <h2 className="text-2xl font-bold tracking-tight text-slate-900">Featured Releases</h2>
            <p className="text-sm text-slate-500 mt-0.5">
              Top-rated audio, smartphones, and precision gear
            </p>
          </div>
          <button
            onClick={() => onNavigate('shop')}
            className="text-xs font-semibold text-slate-600 hover:text-slate-900 flex items-center gap-1"
          >
            <span>View All</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {featuredProducts.map((product) => (
            <ProductCard key={product.id} product={product} onNavigate={onNavigate} />
          ))}
        </div>
      </section>

      {/* 4. Digital Asset Vault Showcase Banner */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="relative rounded-2xl bg-gradient-to-r from-slate-900 via-slate-850 to-blue-950 text-white p-8 sm:p-12 overflow-hidden shadow-xl border border-slate-800">
          <div className="relative z-10 max-w-xl space-y-4">
            <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider bg-blue-500/20 text-blue-300 px-2.5 py-1 rounded-full border border-blue-400/30">
              <Zap className="w-3.5 h-3.5 text-blue-400" />
              Instant Download Software & UI Kits
            </span>

            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
              Apex Digital Vault
            </h2>

            <p className="text-sm text-slate-300 leading-relaxed">
              Design systems, full-stack production boilerplates, and developer subscriptions.
              Instant delivery upon verified payment with unique cryptographic license keys and
              expiring signed access tokens.
            </p>

            <div className="flex gap-3 pt-2">
              <Button
                variant="primary"
                className="bg-blue-600 hover:bg-blue-500 text-white"
                onClick={() => onNavigate('shop', { productType: 'DIGITAL' })}
              >
                Browse Digital Assets
              </Button>
            </div>
          </div>

          {/* Digital Items preview row */}
          <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-4">
            {digitalProducts.map((p) => (
              <div
                key={p.id}
                onClick={() => onNavigate('product-detail', { slug: p.slug })}
                className="bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl p-4 flex gap-4 cursor-pointer transition-colors backdrop-blur-sm"
              >
                <div className="w-16 h-16 rounded-lg bg-slate-800 overflow-hidden shrink-0">
                  <img
                    src={p.images[0]?.url || 'https://images.unsplash.com/photo-1581291518857-4e27b48ff24e?auto=format&fit=crop&w=300&q=80'}
                    alt={p.title}
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="flex-1 min-w-0">
                  <h4 className="text-sm font-semibold text-white truncate">{p.title}</h4>
                  <p className="text-xs text-slate-400 line-clamp-1 mt-0.5">{p.shortDescription}</p>
                  <div className="flex items-center justify-between mt-2">
                    <span className="text-xs font-bold text-blue-400">
                      ₹{p.basePrice.toLocaleString('en-IN')}
                    </span>
                    <span className="text-[10px] bg-blue-500/20 text-blue-200 px-2 py-0.5 rounded">
                      Instant Access
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 5. Trending & Popular Products */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-end justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold tracking-tight text-slate-900">Trending Now</h2>
            <p className="text-sm text-slate-500 mt-0.5">
              Most requested items this week across all departments
            </p>
          </div>
          <button
            onClick={() => onNavigate('shop', { sort: 'popularity' })}
            className="text-xs font-semibold text-slate-600 hover:text-slate-900 flex items-center gap-1"
          >
            <span>See More</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {trendingProducts.map((product) => (
            <ProductCard key={product.id} product={product} onNavigate={onNavigate} />
          ))}
        </div>
      </section>
    </div>
  );
};
