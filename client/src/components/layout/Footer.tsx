import React, { useState } from 'react';
import { ShieldCheck, Truck, RefreshCw, Zap, ArrowRight, Heart } from 'lucide-react';
import { useToast } from '../../context/ToastContext';

interface FooterProps {
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const Footer: React.FC<FooterProps> = ({ onNavigate }) => {
  const [email, setEmail] = useState('');
  const { showToast } = useToast();

  const handleSubscribe = (e: React.FormEvent) => {
    e.preventDefault();
    if (email.trim()) {
      showToast('Thank you for subscribing to ApexStore Dispatch!');
      setEmail('');
    }
  };

  return (
    <footer className="bg-slate-950 text-slate-400 text-xs border-t border-slate-900 mt-20">
      {/* Trust & Value Proposition Pillars */}
      <div className="border-b border-slate-900/80">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 grid grid-cols-2 md:grid-cols-4 gap-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-slate-900 flex items-center justify-center text-brand-400 shrink-0">
              <Truck className="w-5 h-5" />
            </div>
            <div>
              <h5 className="text-white font-semibold text-xs">Express Pan-India Shipping</h5>
              <p className="text-[11px] text-slate-500 mt-0.5">Free delivery on orders over ₹999</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-slate-900 flex items-center justify-center text-emerald-400 shrink-0">
              <Zap className="w-5 h-5" />
            </div>
            <div>
              <h5 className="text-white font-semibold text-xs">Instant Digital Delivery</h5>
              <p className="text-[11px] text-slate-500 mt-0.5">Secure expiring tokens & licenses</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-slate-900 flex items-center justify-center text-blue-400 shrink-0">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h5 className="text-white font-semibold text-xs">Verified 256-Bit Checkout</h5>
              <p className="text-[11px] text-slate-500 mt-0.5">Cards, Apple Pay, Google Pay &amp; UPI</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-slate-900 flex items-center justify-center text-purple-400 shrink-0">
              <RefreshCw className="w-5 h-5" />
            </div>
            <div>
              <h5 className="text-white font-semibold text-xs">Hassle-Free Returns</h5>
              <p className="text-[11px] text-slate-500 mt-0.5">10-day replacement on physical items</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Footer Links & Newsletter */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 grid grid-cols-1 md:grid-cols-5 gap-10">
        {/* Brand Column */}
        <div className="md:col-span-2 space-y-4">
          <div className="flex items-center gap-2 cursor-pointer" onClick={() => onNavigate('home')}>
            <div className="w-7 h-7 rounded-lg bg-white flex items-center justify-center text-slate-950 font-black text-sm">
              ▲
            </div>
            <span className="font-extrabold tracking-tight text-base text-white">
              APEX<span className="text-brand-500 font-normal">STORE</span>
            </span>
          </div>
          <p className="text-xs text-slate-400 max-w-sm leading-relaxed">
            The universal commerce platform unifying premium consumer electronics, designer fashion,
            architectural home goods, and instant verified digital software developer toolkits.
          </p>

          {/* Newsletter Box */}
          <form onSubmit={handleSubscribe} className="pt-2">
            <p className="text-xs font-semibold text-white mb-2">Subscribe to Apex Insider</p>
            <div className="flex max-w-sm">
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Enter your email address"
                className="bg-slate-900 border border-slate-800 text-white text-xs px-3.5 py-2.5 rounded-l-lg focus:outline-none focus:border-brand-500 flex-1 placeholder:text-slate-600"
              />
              <button
                type="submit"
                className="bg-brand-600 hover:bg-brand-500 text-white font-semibold px-4 rounded-r-lg transition-colors flex items-center justify-center"
                aria-label="Subscribe"
              >
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </form>
        </div>

        {/* Shop Navigation */}
        <div>
          <h4 className="text-white text-xs font-bold uppercase tracking-wider mb-4">Shop Categories</h4>
          <ul className="space-y-2.5 text-xs">
            <li>
              <button onClick={() => onNavigate('shop', { category: 'electronics' })} className="hover:text-white transition-colors">
                Electronics & Sound
              </button>
            </li>
            <li>
              <button onClick={() => onNavigate('shop', { category: 'fashion-apparel' })} className="hover:text-white transition-colors">
                Fashion & Footwear
              </button>
            </li>
            <li>
              <button onClick={() => onNavigate('shop', { productType: 'DIGITAL' })} className="hover:text-white transition-colors flex items-center gap-1.5 text-brand-400">
                <span>Digital UI Kits</span>
              </button>
            </li>
            <li>
              <button onClick={() => onNavigate('shop', { category: 'gaming-setup' })} className="hover:text-white transition-colors">
                Mechanical Keyboards
              </button>
            </li>
            <li>
              <button onClick={() => onNavigate('shop', { category: 'home-living' })} className="hover:text-white transition-colors">
                Home & Nordic Lighting
              </button>
            </li>
          </ul>
        </div>

        {/* Customer Support */}
        <div>
          <h4 className="text-white text-xs font-bold uppercase tracking-wider mb-4">Customer Care</h4>
          <ul className="space-y-2.5 text-xs">
            <li>
              <button onClick={() => onNavigate('account', { tab: 'orders' })} className="hover:text-white transition-colors">
                Order Tracking & History
              </button>
            </li>
            <li>
              <button onClick={() => onNavigate('account', { tab: 'downloads' })} className="hover:text-white transition-colors">
                Digital License Portal
              </button>
            </li>
            <li>
              <span className="text-slate-500">Shipping Policy (India Standard)</span>
            </li>
            <li>
              <span className="text-slate-500">Return & Refund Terms</span>
            </li>
            <li>
              <span className="text-slate-500">24/7 Helpline: +91 98765 43210</span>
            </li>
          </ul>
        </div>

        {/* Security & System */}
        <div>
          <h4 className="text-white text-xs font-bold uppercase tracking-wider mb-4">Platform</h4>
          <ul className="space-y-2.5 text-xs">
            <li>
              <button onClick={() => onNavigate('admin')} className="text-amber-400 hover:text-amber-300 font-medium">
                Admin Management Console
              </button>
            </li>
            <li>
              <span className="text-slate-500">Encrypted Hosted Payment Gateway</span>
            </li>
            <li>
              <span className="text-slate-500">PCI-DSS Compliant Layer</span>
            </li>
            <li>
              <span className="text-slate-500">Privacy & Cookie Settings</span>
            </li>
            <li>
              <span className="text-slate-500">Status: All Systems Operational</span>
            </li>
          </ul>
        </div>
      </div>

      {/* Bottom Sub-bar */}
      <div className="border-t border-slate-900 py-6 text-center text-[11px] text-slate-600">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <p>© {new Date().getFullYear()} ApexStore Universal Commerce Inc. All rights reserved.</p>
          <div className="flex items-center gap-4 text-slate-500">
            <span>Cards</span>
            <span>•</span>
            <span>Apple / Google Pay</span>
            <span>•</span>
            <span>UPI</span>
            <span>•</span>
            <span>PayPal</span>
          </div>
        </div>
      </div>
    </footer>
  );
};
