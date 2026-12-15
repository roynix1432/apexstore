import React, { useState, useEffect } from 'react';
import { ToastProvider } from './context/ToastContext';
import { AuthProvider } from './context/AuthContext';
import { CartProvider } from './context/CartContext';
import { WishlistProvider } from './context/WishlistContext';

import { AnnouncementBar } from './components/layout/AnnouncementBar';
import { Header } from './components/layout/Header';
import { Footer } from './components/layout/Footer';
import { CartDrawer } from './components/layout/CartDrawer';
import { SearchModal } from './components/layout/SearchModal';

import { HomePage } from './pages/HomePage';
import { ShopPage } from './pages/ShopPage';
import { ProductDetailPage } from './pages/ProductDetailPage';
import { CartPage } from './pages/CartPage';
import { CheckoutPage } from './pages/CheckoutPage';
import { WhopCheckoutPage } from './pages/WhopCheckoutPage';
import { OrderConfirmationPage } from './pages/OrderConfirmationPage';
import { AccountPage } from './pages/AccountPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { AdminDashboardPage } from './pages/AdminDashboardPage';

function parseLocationRoute(): { page: string; params: Record<string, string> } {
  const url = new URL(window.location.href);
  const urlParams = url.searchParams;
  const params: Record<string, string> = {};
  urlParams.forEach((v, k) => {
    if (k !== 'view') params[k] = v;
  });

  const viewParam = urlParams.get('view');
  if (viewParam) {
    return { page: viewParam, params };
  }

  const pathname = url.pathname.replace(/\/+$/, '') || '/';
  if (pathname === '/') return { page: 'home', params };
  if (pathname.startsWith('/product/')) {
    return { page: 'product-detail', params: { ...params, slug: pathname.slice('/product/'.length) } };
  }
  const cleanSegment = pathname.slice(1);
  const knownPages = new Set([
    'shop',
    'cart',
    'checkout',
    'gateway-checkout',
    'whop-checkout',
    'order-confirmation',
    'account',
    'login',
    'register',
    'admin',
  ]);
  if (knownPages.has(cleanSegment)) {
    return { page: cleanSegment, params };
  }

  return { page: 'home', params };
}

export function AppContent() {
  const initialRoute = parseLocationRoute();
  const [currentPage, setCurrentPage] = useState<string>(initialRoute.page);
  const [navParams, setNavParams] = useState<Record<string, string>>(initialRoute.params);
  const [isSearchOpen, setIsSearchOpen] = useState(false);

  // Sync with browser history and back/forward buttons
  const navigate = (page: string, params: Record<string, string> = {}) => {
    setCurrentPage(page);
    setNavParams(params);
    window.scrollTo({ top: 0, behavior: 'smooth' });

    const url = new URL(window.location.origin);
    url.searchParams.set('view', page);
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== '') {
        url.searchParams.set(k, v);
      }
    });
    window.history.pushState({ page, params }, '', url.toString());
  };

  useEffect(() => {
    const handlePopState = (event: PopStateEvent) => {
      if (event.state?.page) {
        setCurrentPage(event.state.page);
        setNavParams(event.state.params || {});
      } else {
        const parsed = parseLocationRoute();
        setCurrentPage(parsed.page);
        setNavParams(parsed.params);
      }
    };

    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  // Keyboard shortcut: Cmd+K or Ctrl+K opens search
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setIsSearchOpen(true);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-canvas text-slate-900 selection:bg-brand-500 selection:text-white">
      {/* Top Marketing Announcement Bar */}
      <AnnouncementBar onActionClick={() => navigate('shop', { productType: 'DIGITAL' })} />

      {/* Main Sticky Header */}
      <Header onNavigate={navigate} onOpenSearch={() => setIsSearchOpen(true)} />

      {/* Main Dynamic Viewport */}
      <main className="flex-1">
        {currentPage === 'home' && <HomePage onNavigate={navigate} />}
        {currentPage === 'shop' && <ShopPage initialParams={navParams} onNavigate={navigate} />}
        {currentPage === 'product-detail' && (
          <ProductDetailPage slug={navParams.slug || ''} onNavigate={navigate} />
        )}
        {currentPage === 'cart' && <CartPage onNavigate={navigate} />}
        {currentPage === 'checkout' && <CheckoutPage initialParams={navParams} onNavigate={navigate} />}
        {(currentPage === 'gateway-checkout' || currentPage === 'whop-checkout') && (
          <WhopCheckoutPage params={navParams} onNavigate={navigate} />
        )}
        {currentPage === 'order-confirmation' && (
          <OrderConfirmationPage orderId={navParams.orderId || ''} params={navParams} onNavigate={navigate} />
        )}
        {currentPage === 'account' && (
          <AccountPage initialTab={navParams.tab || 'orders'} onNavigate={navigate} />
        )}
        {currentPage === 'login' && <LoginPage params={navParams} onNavigate={navigate} />}
        {currentPage === 'register' && <RegisterPage onNavigate={navigate} />}
        {currentPage === 'admin' && <AdminDashboardPage onNavigate={navigate} />}
      </main>

      {/* Slide-over Cart Bag Drawer */}
      <CartDrawer onNavigate={navigate} />

      {/* Autocomplete Search Modal */}
      <SearchModal
        isOpen={isSearchOpen}
        onClose={() => setIsSearchOpen(false)}
        onNavigate={navigate}
      />

      {/* Global Comprehensive Footer */}
      <Footer onNavigate={navigate} />
    </div>
  );
}

export default function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <CartProvider>
          <WishlistProvider>
            <AppContent />
          </WishlistProvider>
        </CartProvider>
      </AuthProvider>
    </ToastProvider>
  );
}
