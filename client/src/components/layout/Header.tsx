import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useCart } from '../../context/CartContext';
import { useWishlist } from '../../context/WishlistContext';
import { categoryApi } from '../../services/api';
import { Category } from '../../types';
import {
  Search,
  ShoppingBag,
  Heart,
  User as UserIcon,
  ChevronDown,
  Menu,
  X,
  Package,
  DownloadCloud,
  LayoutDashboard,
  LogOut,
  Sparkles,
} from 'lucide-react';

interface HeaderProps {
  onNavigate: (page: string, params?: Record<string, string>) => void;
  onOpenSearch: () => void;
}

export const Header: React.FC<HeaderProps> = ({ onNavigate, onOpenSearch }) => {
  const { user, isAdmin, logout } = useAuth();
  const { totalItemsCount, setIsDrawerOpen } = useCart();
  const { count: wishlistCount } = useWishlist();

  const [categories, setCategories] = useState<Category[]>([]);
  const [isMegaMenuOpen, setIsMegaMenuOpen] = useState(false);
  const [isUserMenuOpen, setIsUserMenuOpen] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    categoryApi
      .getCategories()
      .then((res) => {
        if (res.data.success) {
          setCategories(res.data.data);
        }
      })
      .catch((err) => console.error('Failed to load categories for nav:', err));
  }, []);

  const handleCategoryClick = (slug: string) => {
    setIsMegaMenuOpen(false);
    setIsMobileMenuOpen(false);
    onNavigate('shop', { category: slug });
  };

  return (
    <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-slate-200/80 transition-all">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 gap-4">
          {/* Left: Mobile Menu Trigger & Brand Logo */}
          <div className="flex items-center gap-3">
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="lg:hidden p-2 text-slate-600 hover:text-slate-900 rounded-lg hover:bg-slate-100 transition-colors"
              aria-label="Toggle mobile menu"
            >
              {isMobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>

            <div
              onClick={() => onNavigate('home')}
              className="flex items-center gap-2 cursor-pointer select-none group"
            >
              <div className="w-8 h-8 rounded-lg bg-slate-900 flex items-center justify-center text-white font-black text-base shadow-sm group-hover:bg-brand-600 transition-colors">
                ▲
              </div>
              <div className="flex flex-col">
                <span className="font-extrabold tracking-tight text-lg text-slate-900 leading-none">
                  APEX<span className="text-brand-600 font-normal">STORE</span>
                </span>
                <span className="text-[9px] uppercase tracking-widest text-slate-400 font-semibold leading-none mt-0.5">
                  Universal
                </span>
              </div>
            </div>
          </div>

          {/* Center: Desktop Navigation Links & Mega Menu */}
          <nav className="hidden lg:flex items-center gap-6">
            <button
              onClick={() => onNavigate('home')}
              className="text-sm font-medium text-slate-700 hover:text-slate-900 transition-colors"
            >
              Home
            </button>

            {/* Categories Dropdown Trigger */}
            <div
              className="relative"
              onMouseEnter={() => setIsMegaMenuOpen(true)}
              onMouseLeave={() => setIsMegaMenuOpen(false)}
            >
              <button
                onClick={() => onNavigate('shop')}
                className="flex items-center gap-1 text-sm font-medium text-slate-700 hover:text-slate-900 transition-colors py-2"
              >
                <span>Categories</span>
                <ChevronDown
                  className={`w-4 h-4 transition-transform duration-200 ${
                    isMegaMenuOpen ? 'rotate-180 text-brand-600' : 'text-slate-400'
                  }`}
                />
              </button>

              {/* Mega Menu Dropdown */}
              {isMegaMenuOpen && (
                <div className="absolute top-full left-0 w-[540px] -ml-16 bg-white border border-slate-200/90 rounded-xl shadow-2xl p-6 grid grid-cols-2 gap-6 z-50 animate-in fade-in slide-in-from-top-2 duration-150">
                  {categories.map((cat) => (
                    <div key={cat.id} className="space-y-2">
                      <div
                        onClick={() => handleCategoryClick(cat.slug)}
                        className="font-semibold text-sm text-slate-900 hover:text-brand-600 cursor-pointer flex items-center justify-between group"
                      >
                        <span>{cat.name}</span>
                        <span className="text-[11px] text-slate-400 group-hover:text-brand-500 font-normal">
                          {cat._count?.products ? `${cat._count.products} items` : 'Explore'}
                        </span>
                      </div>
                      {cat.children && cat.children.length > 0 && (
                        <ul className="space-y-1.5 pl-2 border-l border-slate-100">
                          {cat.children.map((sub) => (
                            <li key={sub.id}>
                              <button
                                onClick={() => handleCategoryClick(sub.slug)}
                                className="text-xs text-slate-600 hover:text-brand-600 transition-colors block text-left truncate w-full"
                              >
                                {sub.name}
                              </button>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                  <div className="col-span-2 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                    <span className="flex items-center gap-1.5 font-medium text-slate-700">
                      <Sparkles className="w-3.5 h-3.5 text-brand-600" />
                      Physical hardware & instant digital software in one unified checkout
                    </span>
                    <button
                      onClick={() => {
                        setIsMegaMenuOpen(false);
                        onNavigate('shop');
                      }}
                      className="text-brand-600 hover:text-brand-700 font-semibold"
                    >
                      View All Catalog →
                    </button>
                  </div>
                </div>
              )}
            </div>

            <button
              onClick={() => onNavigate('shop', { productType: 'DIGITAL' })}
              className="text-sm font-medium text-slate-700 hover:text-slate-900 transition-colors flex items-center gap-1"
            >
              <span>Digital Vault</span>
              <span className="text-[10px] font-bold bg-brand-50 text-brand-700 px-1.5 py-0.5 rounded-full border border-brand-200">
                PRO
              </span>
            </button>

            <button
              onClick={() => onNavigate('shop')}
              className="text-sm font-medium text-slate-700 hover:text-slate-900 transition-colors"
            >
              All Products
            </button>
          </nav>

          {/* Right Actions: Search, Wishlist, Cart, Profile */}
          <div className="flex items-center gap-1 sm:gap-2">
            {/* Search Trigger */}
            <button
              onClick={onOpenSearch}
              className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-100/80 hover:bg-slate-200/80 text-slate-500 hover:text-slate-800 text-xs transition-colors border border-slate-200/60"
              aria-label="Open search dialog"
            >
              <Search className="w-3.5 h-3.5 text-slate-500" />
              <span className="hidden sm:inline">Search store...</span>
              <kbd className="hidden md:inline-block px-1.5 py-0.5 text-[10px] font-semibold text-slate-400 bg-white border border-slate-200 rounded">
                ⌘K
              </kbd>
            </button>

            {/* Wishlist Button */}
            <button
              onClick={() => (user ? onNavigate('account', { tab: 'wishlist' }) : onNavigate('login'))}
              className="relative p-2 text-slate-700 hover:text-slate-900 rounded-lg hover:bg-slate-100 transition-colors"
              aria-label="View Wishlist"
            >
              <Heart className="w-5 h-5" />
              {wishlistCount > 0 && (
                <span className="absolute top-1 right-1 w-4 h-4 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
                  {wishlistCount}
                </span>
              )}
            </button>

            {/* Cart Trigger */}
            <button
              onClick={() => setIsDrawerOpen(true)}
              className="relative p-2 text-slate-700 hover:text-slate-900 rounded-lg hover:bg-slate-100 transition-colors"
              aria-label="View Shopping Bag"
            >
              <ShoppingBag className="w-5 h-5" />
              {totalItemsCount > 0 && (
                <span className="absolute top-1 right-1 w-4 h-4 rounded-full bg-slate-900 text-white text-[10px] font-bold flex items-center justify-center">
                  {totalItemsCount}
                </span>
              )}
            </button>

            {/* User Account Dropdown */}
            <div className="relative">
              {user ? (
                <button
                  onClick={() => setIsUserMenuOpen(!isUserMenuOpen)}
                  className="flex items-center gap-1.5 p-1 rounded-full border border-slate-200 hover:border-slate-300 transition-colors"
                  aria-label="User account menu"
                >
                  {user.avatar ? (
                    <img
                      src={user.avatar}
                      alt={user.firstName}
                      className="w-7 h-7 rounded-full object-cover"
                    />
                  ) : (
                    <div className="w-7 h-7 rounded-full bg-slate-800 text-white flex items-center justify-center text-xs font-bold">
                      {user.firstName[0]}
                    </div>
                  )}
                  <ChevronDown className="w-3.5 h-3.5 text-slate-400 mr-1 hidden sm:inline" />
                </button>
              ) : (
                <button
                  onClick={() => onNavigate('login')}
                  className="flex items-center gap-1 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:text-slate-900 rounded-lg hover:bg-slate-100 transition-colors"
                >
                  <UserIcon className="w-4 h-4 text-slate-500" />
                  <span>Sign In</span>
                </button>
              )}

              {/* User Dropdown Menu */}
              {isUserMenuOpen && user && (
                <div
                  className="absolute right-0 mt-2 w-56 bg-white border border-slate-200 rounded-xl shadow-xl py-2 z-50 divide-y divide-slate-100 animate-in fade-in slide-in-from-top-1 duration-150"
                  onMouseLeave={() => setIsUserMenuOpen(false)}
                >
                  <div className="px-4 py-2.5">
                    <p className="text-xs font-semibold text-slate-900 truncate">
                      {user.firstName} {user.lastName}
                    </p>
                    <p className="text-[11px] text-slate-500 truncate">{user.email}</p>
                    {isAdmin && (
                      <span className="inline-block mt-1 text-[10px] font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                        ADMINISTRATOR
                      </span>
                    )}
                  </div>

                  <div className="py-1">
                    {isAdmin && (
                      <button
                        onClick={() => {
                          setIsUserMenuOpen(false);
                          onNavigate('admin');
                        }}
                        className="w-full text-left px-4 py-2 text-xs font-semibold text-brand-600 hover:bg-brand-50 flex items-center gap-2"
                      >
                        <LayoutDashboard className="w-3.5 h-3.5" />
                        <span>Admin Dashboard</span>
                      </button>
                    )}
                    <button
                      onClick={() => {
                        setIsUserMenuOpen(false);
                        onNavigate('account', { tab: 'orders' });
                      }}
                      className="w-full text-left px-4 py-2 text-xs text-slate-700 hover:bg-slate-50 flex items-center gap-2"
                    >
                      <Package className="w-3.5 h-3.5 text-slate-400" />
                      <span>My Orders</span>
                    </button>
                    <button
                      onClick={() => {
                        setIsUserMenuOpen(false);
                        onNavigate('account', { tab: 'downloads' });
                      }}
                      className="w-full text-left px-4 py-2 text-xs text-slate-700 hover:bg-slate-50 flex items-center gap-2"
                    >
                      <DownloadCloud className="w-3.5 h-3.5 text-slate-400" />
                      <span>Digital Downloads & Keys</span>
                    </button>
                    <button
                      onClick={() => {
                        setIsUserMenuOpen(false);
                        onNavigate('account', { tab: 'addresses' });
                      }}
                      className="w-full text-left px-4 py-2 text-xs text-slate-700 hover:bg-slate-50 flex items-center gap-2"
                    >
                      <UserIcon className="w-3.5 h-3.5 text-slate-400" />
                      <span>Addresses & Profile</span>
                    </button>
                  </div>

                  <div className="py-1">
                    <button
                      onClick={() => {
                        setIsUserMenuOpen(false);
                        logout();
                      }}
                      className="w-full text-left px-4 py-2 text-xs text-rose-600 hover:bg-rose-50 flex items-center gap-2 font-medium"
                    >
                      <LogOut className="w-3.5 h-3.5" />
                      <span>Sign Out</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Mobile Drawer Navigation Menu */}
      {isMobileMenuOpen && (
        <div className="lg:hidden border-t border-slate-200 bg-white px-4 py-4 space-y-4">
          <div className="space-y-1">
            <button
              onClick={() => {
                setIsMobileMenuOpen(false);
                onNavigate('home');
              }}
              className="w-full text-left py-2 text-sm font-semibold text-slate-900"
            >
              Home
            </button>
            <button
              onClick={() => {
                setIsMobileMenuOpen(false);
                onNavigate('shop');
              }}
              className="w-full text-left py-2 text-sm font-semibold text-slate-900"
            >
              All Products
            </button>
            <button
              onClick={() => {
                setIsMobileMenuOpen(false);
                onNavigate('shop', { productType: 'DIGITAL' });
              }}
              className="w-full text-left py-2 text-sm font-semibold text-brand-600 flex items-center justify-between"
            >
              <span>Digital Products & UI Kits</span>
              <span className="text-[10px] font-bold bg-brand-50 text-brand-700 px-2 py-0.5 rounded">PRO</span>
            </button>
          </div>

          <div className="pt-3 border-t border-slate-100">
            <p className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Categories</p>
            <div className="grid grid-cols-2 gap-2">
              {categories.map((c) => (
                <button
                  key={c.id}
                  onClick={() => handleCategoryClick(c.slug)}
                  className="text-left text-xs text-slate-700 hover:text-brand-600 py-1"
                >
                  {c.name}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </header>
  );
};
