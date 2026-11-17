import React, { useState, useEffect, useRef } from 'react';
import { Modal } from '../ui/Modal';
import { productApi } from '../../services/api';
import { Search, ArrowRight, Sparkles, Tag } from 'lucide-react';

interface SearchModalProps {
  isOpen: boolean;
  onClose: () => void;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const SearchModal: React.FC<SearchModalProps> = ({ isOpen, onClose, onNavigate }) => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<{
    products: any[];
    categories: any[];
    brands: any[];
  }>({ products: [], categories: [], brands: [] });
  const [isLoading, setIsLoading] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 50);
    } else {
      setQuery('');
      setResults({ products: [], categories: [], brands: [] });
    }
  }, [isOpen]);

  useEffect(() => {
    if (query.trim().length < 2) {
      setResults({ products: [], categories: [], brands: [] });
      return;
    }

    const timer = setTimeout(async () => {
      setIsLoading(true);
      try {
        const res = await productApi.searchAutocomplete(query.trim());
        if (res.data.success) {
          setResults(res.data.data);
        }
      } catch (err) {
        console.error('Search error:', err);
      } finally {
        setIsLoading(false);
      }
    }, 200);

    return () => clearTimeout(timer);
  }, [query]);

  const handleProductClick = (slug: string) => {
    onClose();
    onNavigate('product-detail', { slug });
  };

  const handleCategoryClick = (slug: string) => {
    onClose();
    onNavigate('shop', { category: slug });
  };

  const handleFullSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onClose();
      onNavigate('shop', { search: query.trim() });
    }
  };

  const popularSearches = [
    'iPhone 16',
    'Sony Headphones',
    'Figma UI Kit',
    'Nike Air Max',
    'Mechanical Keyboard',
    'SaaS Starter',
  ];

  return (
    <Modal isOpen={isOpen} onClose={onClose} maxWidth="max-w-2xl">
      <div className="flex flex-col gap-4">
        {/* Search Input Bar */}
        <form onSubmit={handleFullSearchSubmit} className="relative flex items-center">
          <Search className="w-5 h-5 text-slate-400 absolute left-3.5" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search products, brands, digital kits, electronics..."
            className="w-full h-12 pl-11 pr-24 text-base bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-600 focus:bg-white text-slate-900 transition-all"
          />
          <button
            type="submit"
            className="absolute right-2 px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold rounded-lg transition-colors flex items-center gap-1"
          >
            <span>Search</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </form>

        {/* Results or Suggestions */}
        {query.trim().length >= 2 ? (
          <div className="max-h-[60vh] overflow-y-auto divide-y divide-slate-100 pr-1">
            {isLoading ? (
              <div className="py-8 text-center text-sm text-slate-500">Searching catalog...</div>
            ) : results.products.length === 0 &&
              results.categories.length === 0 &&
              results.brands.length === 0 ? (
              <div className="py-8 text-center text-slate-500">
                <p className="text-sm font-medium text-slate-700">No exact matches found for "{query}"</p>
                <p className="text-xs text-slate-400 mt-1">
                  Try checking for typos or searching by general product categories.
                </p>
              </div>
            ) : (
              <div className="py-2 space-y-4">
                {/* Categories & Brands Chips */}
                {(results.categories.length > 0 || results.brands.length > 0) && (
                  <div className="flex flex-wrap gap-2 pb-2">
                    {results.categories.map((c) => (
                      <button
                        key={c.id}
                        onClick={() => handleCategoryClick(c.slug)}
                        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-brand-50 hover:text-brand-700 text-slate-700 text-xs font-medium transition-colors"
                      >
                        <Tag className="w-3 h-3 text-slate-400" />
                        <span>Category: <strong>{c.name}</strong></span>
                      </button>
                    ))}
                    {results.brands.map((b) => (
                      <button
                        key={b.id}
                        onClick={() => {
                          onClose();
                          onNavigate('shop', { brand: b.slug });
                        }}
                        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-brand-50 hover:text-brand-700 text-slate-700 text-xs font-medium transition-colors"
                      >
                        <Sparkles className="w-3 h-3 text-brand-600" />
                        <span>Brand: <strong>{b.name}</strong></span>
                      </button>
                    ))}
                  </div>
                )}

                {/* Product Matches */}
                {results.products.length > 0 && (
                  <div>
                    <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                      Matching Products
                    </h4>
                    <div className="space-y-1">
                      {results.products.map((p) => (
                        <div
                          key={p.id}
                          onClick={() => handleProductClick(p.slug)}
                          className="flex items-center gap-3 p-2 rounded-lg hover:bg-slate-50 cursor-pointer transition-colors group"
                        >
                          <div className="w-12 h-12 rounded-lg bg-slate-100 overflow-hidden shrink-0 border border-slate-200/60">
                            {p.thumbnail ? (
                              <img
                                src={p.thumbnail}
                                alt={p.title}
                                className="w-full h-full object-cover"
                              />
                            ) : (
                              <div className="w-full h-full flex items-center justify-center text-slate-400 text-xs">
                                IMG
                              </div>
                            )}
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center justify-between">
                              <h5 className="text-sm font-medium text-slate-900 group-hover:text-brand-600 truncate transition-colors">
                                {p.title}
                              </h5>
                              <span className="text-sm font-semibold text-slate-900 ml-2">
                                ₹{p.basePrice.toLocaleString('en-IN')}
                              </span>
                            </div>
                            <p className="text-xs text-slate-500 flex items-center gap-1.5 mt-0.5">
                              <span>{p.category?.name}</span>
                              {p.productType === 'DIGITAL' && (
                                <span className="text-[10px] bg-blue-50 text-blue-700 font-semibold px-1 rounded">
                                  DIGITAL
                                </span>
                              )}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ) : (
          /* Default Popular Searches view */
          <div className="py-2">
            <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2.5">
              Popular Searches
            </h4>
            <div className="flex flex-wrap gap-2">
              {popularSearches.map((term) => (
                <button
                  key={term}
                  onClick={() => {
                    setQuery(term);
                  }}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 hover:border-slate-300 bg-white hover:bg-slate-50 text-xs font-medium text-slate-700 transition-colors flex items-center gap-1.5"
                >
                  <Search className="w-3 h-3 text-slate-400" />
                  <span>{term}</span>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
};
