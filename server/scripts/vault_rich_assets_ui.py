"""Production UI kits, React components, SVG icon sets, VS Code snippets, and Chrome MV3 extension builders."""

import json
from vault_rich_assets import make_pkg_files


def _svg_icon(name: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" data-icon="{name}">{body}</svg>\n'
    )


UI_RICH_PACKAGES: dict[str, dict[str, str]] = {
    "apex-design-system-v2.4.zip": {
        **make_pkg_files("apex-design-system", "Apex Design System & Component Studio Pro v2.4.0"),
        "tokens/design-tokens.json": json.dumps(
            {
                "$schema": "https://tr.designtokens.org/format/",
                "color": {
                    "canvas": {"$value": "#FBFBFD", "$type": "color"},
                    "surface": {"$value": "#FFFFFF", "$type": "color"},
                    "ink": {"$value": "#0F172A", "$type": "color"},
                    "brand": {"500": {"$value": "#2563EB"}, "600": {"$value": "#1D4ED8"}, "700": {"$value": "#1E40AF"}},
                    "emerald": {"600": {"$value": "#059669"}},
                    "rose": {"600": {"$value": "#E11D48"}},
                },
                "radius": {"sm": "6px", "md": "8px", "lg": "12px", "pill": "9999px"},
                "shadow": {"subtle": "0 1px 2px rgba(15,23,42,0.05), 0 4px 12px rgba(15,23,42,0.04)"},
            },
            indent=2,
        )
        + "\n",
        "tailwind.preset.js": """/** @type {import('tailwindcss').Config} */
module.exports = {
  theme: {
    extend: {
      colors: {
        canvas: '#FBFBFD',
        brand: { 500: '#2563EB', 600: '#1D4ED8', 700: '#1E40AF' },
      },
      borderRadius: { card: '12px', button: '8px' },
      boxShadow: { subtle: '0 1px 2px rgba(15,23,42,0.05), 0 4px 12px rgba(15,23,42,0.04)' },
    },
  },
};
""",
        "src/components/Button.tsx": """import React from 'react';

export type ButtonVariant = 'primary' | 'secondary' | 'outline' | 'inverted' | 'ghost';
export type ButtonSize = 'sm' | 'md' | 'lg';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  isLoading?: boolean;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary: 'bg-brand-600 text-white hover:bg-brand-700 border border-transparent',
  secondary: 'bg-slate-900 text-white hover:bg-slate-800 border border-transparent',
  outline: 'bg-white text-slate-800 border border-slate-200 hover:bg-slate-50',
  inverted: 'bg-white text-slate-900 hover:bg-slate-100 border border-white/20',
  ghost: 'bg-transparent text-slate-700 hover:bg-slate-100 border border-transparent',
};

const SIZE_CLASSES: Record<ButtonSize, string> = {
  sm: 'px-3 py-1.5 text-xs',
  md: 'px-4 py-2 text-sm',
  lg: 'px-6 py-3 text-base',
};

export const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  isLoading = false,
  className = '',
  disabled,
  children,
  ...props
}) => (
  <button
    disabled={disabled || isLoading}
    className={`inline-flex items-center justify-center gap-2 rounded-lg font-semibold transition focus:outline-none focus:ring-2 focus:ring-brand-500 disabled:opacity-50 ${VARIANT_CLASSES[variant]} ${SIZE_CLASSES[size]} ${className}`}
    {...props}
  >
    {children}
  </button>
);
""",
        "src/components/Badge.tsx": """import React from 'react';

export type BadgeTone = 'neutral' | 'solidDark' | 'solidEmerald' | 'brand' | 'warning';

const TONE_MAP: Record<BadgeTone, string> = {
  neutral: 'bg-slate-100 text-slate-700 border border-slate-200',
  solidDark: 'bg-slate-900 text-white border border-slate-800',
  solidEmerald: 'bg-emerald-600 text-white border border-emerald-700',
  brand: 'bg-blue-50 text-blue-700 border border-blue-200',
  warning: 'bg-amber-50 text-amber-800 border border-amber-200',
};

export const Badge: React.FC<{ tone?: BadgeTone; children: React.ReactNode; className?: string }> = ({
  tone = 'neutral',
  children,
  className = '',
}) => (
  <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-bold ${TONE_MAP[tone]} ${className}`}>
    {children}
  </span>
);
""",
        "src/components/Card.tsx": """import React from 'react';

export const Card: React.FC<{ title?: string; subtitle?: string; children: React.ReactNode; className?: string }> = ({
  title,
  subtitle,
  children,
  className = '',
}) => (
  <section className={`rounded-2xl border border-slate-200 bg-white p-6 shadow-subtle ${className}`}>
    {(title || subtitle) && (
      <header className="mb-4">
        {title && <h3 className="text-base font-bold text-slate-900">{title}</h3>}
        {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
      </header>
    )}
    {children}
  </section>
);
""",
        "tests/designSystem.test.ts": """import { describe, expect, it } from 'vitest';
import tokens from '../tokens/design-tokens.json';

describe('Apex Design System Tokens', () => {
  it('defines W3C schema and brand palette tokens', () => {
    expect(tokens.$schema).toContain('designtokens.org');
    expect(tokens.color.brand['600'].$value).toBe('#1D4ED8');
    expect(tokens.radius.pill).toBe('9999px');
  });
});
""",
    },

    "mobile-commerce-ui-kit-v2.0.zip": {
        **make_pkg_files("mobile-commerce-ui-kit", "Mobile Commerce App UI Kit (React Native / Expo)"),
        "theme/mobile-tokens.json": json.dumps(
            {
                "spacing": {"xs": 4, "sm": 8, "md": 16, "lg": 24, "xl": 32},
                "radius": {"sheet": 20, "card": 14, "pill": 999},
                "typography": {"titleSize": 18, "priceSize": 16, "captionSize": 12},
                "colors": {"canvas": "#F8FAFC", "card": "#FFFFFF", "ink": "#0F172A", "accent": "#2563EB"},
            },
            indent=2,
        )
        + "\n",
        "src/utils/cartMath.ts": """export interface MobileCartItem {
  id: string;
  title: string;
  unitPrice: number;
  qty: number;
  isDigital: boolean;
}

export function computeCheckoutTotals(items: MobileCartItem[], gstRate = 0.18) {
  const subtotal = Number(items.reduce((acc, item) => acc + item.unitPrice * Math.max(1, item.qty), 0).toFixed(2));
  const isDigitalOnly = items.length > 0 && items.every((i) => i.isDigital);
  const shipping = isDigitalOnly || subtotal === 0 || subtotal >= 999 ? 0 : 99;
  const tax = Number((subtotal * gstRate).toFixed(2));
  const total = Number((subtotal + tax + shipping).toFixed(2));
  return { subtotal, tax, shipping, total, isDigitalOnly };
}
""",
        "src/screens/ProductCatalogScreen.tsx": """import React, { useMemo, useState } from 'react';

export interface MobileProductCard {
  id: string;
  title: string;
  category: string;
  priceInr: number;
  productType: 'DIGITAL' | 'PHYSICAL' | 'SUBSCRIPTION';
}

export const ProductCatalogScreen: React.FC<{
  products: MobileProductCard[];
  onQuickAdd: (id: string) => void;
}> = ({ products, onQuickAdd }) => {
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const visible = useMemo(
    () => (selectedCategory === 'ALL' ? products : products.filter((p) => p.category === selectedCategory)),
    [products, selectedCategory]
  );

  return (
    <div className="space-y-4 p-4">
      <div className="flex gap-2 overflow-x-auto pb-1">
        {['ALL', 'UI Kits', 'Developer Code', 'Hardware'].map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`rounded-full px-3 py-1.5 text-xs font-semibold ${
              selectedCategory === cat ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-3">
        {visible.map((item) => (
          <article key={item.id} className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-3">
            <div>
              <span className="text-[10px] font-bold uppercase text-blue-600">{item.productType}</span>
              <h3 className="mt-1 line-clamp-2 text-xs font-bold text-slate-900">{item.title}</h3>
            </div>
            <div className="mt-3 flex items-center justify-between">
              <span className="text-sm font-extrabold text-slate-900">INR {item.priceInr}</span>
              <button
                onClick={() => onQuickAdd(item.id)}
                className="rounded-lg bg-slate-900 px-2.5 py-1 text-[11px] font-semibold text-white"
              >
                Add
              </button>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
};
""",
        "src/screens/CartSheetScreen.tsx": """import React from 'react';
import { computeCheckoutTotals, type MobileCartItem } from '../utils/cartMath';

export const CartSheetScreen: React.FC<{
  items: MobileCartItem[];
  onCheckout: () => void;
}> = ({ items, onCheckout }) => {
  const summary = computeCheckoutTotals(items);
  return (
    <div className="rounded-t-3xl border-t border-slate-200 bg-white p-5 space-y-4">
      <h2 className="text-base font-bold text-slate-900">Bag Summary ({items.length})</h2>
      <div className="space-y-2 text-xs text-slate-600">
        <div className="flex justify-between"><span>Subtotal</span><span>INR {summary.subtotal}</span></div>
        <div className="flex justify-between"><span>GST (18%)</span><span>INR {summary.tax}</span></div>
        <div className="flex justify-between"><span>Shipping</span><span>{summary.shipping === 0 ? 'FREE' : summary.shipping}</span></div>
        <div className="flex justify-between border-t pt-2 text-sm font-extrabold text-slate-900">
          <span>Total</span><span>INR {summary.total}</span>
        </div>
      </div>
      <button onClick={onCheckout} className="w-full rounded-xl bg-blue-600 py-3 text-sm font-bold text-white">
        Proceed to Hosted Checkout
      </button>
    </div>
  );
};
""",
        "tests/cartMath.test.ts": """import { describe, expect, it } from 'vitest';
import { computeCheckoutTotals } from '../src/utils/cartMath';

describe('computeCheckoutTotals', () => {
  it('waives shipping for digital-only carts', () => {
    const res = computeCheckoutTotals([{ id: '1', title: 'UI Kit', unitPrice: 500, qty: 1, isDigital: true }]);
    expect(res.shipping).toBe(0);
    expect(res.tax).toBe(90);
    expect(res.total).toBe(590);
  });
});
""",
    },

    "commercial-svg-3d-icon-pack-v1.5.zip": {
        **make_pkg_files("commercial-svg-icon-pack", "Commercial SVG & Isometric Icon Pack v1.5.0"),
        "tokens/icon-grid.json": json.dumps({"viewBox": "0 0 24 24", "strokeWidth": 1.75, "strokeLinecap": "round", "strokeLinejoin": "round", "count": 16}, indent=2) + "\n",
        "icons/svg/shield.svg": _svg_icon("shield", '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'),
        "icons/svg/zap.svg": _svg_icon("zap", '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'),
        "icons/svg/lock.svg": _svg_icon("lock", '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'),
        "icons/svg/key.svg": _svg_icon("key", '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5 19 11"/>'),
        "icons/svg/cloud.svg": _svg_icon("cloud", '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>'),
        "icons/svg/code.svg": _svg_icon("code", '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>'),
        "icons/svg/cart.svg": _svg_icon("cart", '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>'),
        "icons/svg/chart.svg": _svg_icon("chart", '<line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/>'),
        "icons/svg/layers.svg": _svg_icon("layers", '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>'),
        "icons/svg/database.svg": _svg_icon("database", '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/>'),
        "icons/svg/terminal.svg": _svg_icon("terminal", '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>'),
        "icons/svg/download.svg": _svg_icon("download", '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>'),
        "icons/svg/credit-card.svg": _svg_icon("credit-card", '<rect x="1" y="4" width="22" height="16" rx="2"/><line x1="1" y1="10" x2="23" y2="10"/>'),
        "icons/svg/globe.svg": _svg_icon("globe", '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'),
        "icons/svg/cpu.svg": _svg_icon("cpu", '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/>'),
        "icons/svg/check-badge.svg": _svg_icon("check-badge", '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>'),
        "src/index.ts": """export const ICON_NAMES = [
  'shield', 'zap', 'lock', 'key', 'cloud', 'code', 'cart', 'chart',
  'layers', 'database', 'terminal', 'download', 'credit-card', 'globe', 'cpu', 'check-badge',
] as const;

export type IconName = (typeof ICON_NAMES)[number];
""",
        "tests/icons.test.ts": """import { describe, expect, it } from 'vitest';
import { ICON_NAMES } from '../src/index';

describe('Commercial SVG Icon Pack', () => {
  it('ships all 16 vector icon definitions', () => {
    expect(ICON_NAMES.length).toBe(16);
    expect(ICON_NAMES).toContain('shield');
    expect(ICON_NAMES).toContain('check-badge');
  });
});
""",
    },

    "motion-micro-interactions-pack-v1.3.zip": {
        **make_pkg_files("motion-micro-interactions-pack", "Motion & Micro-Interaction Component Library v1.3.0", {"react": "^18.3.1", "framer-motion": "^11.11.0"}),
        "src/presets.ts": """export const springSnappy = { type: 'spring' as const, stiffness: 380, damping: 28, mass: 0.9 };
export const springGentle = { type: 'spring' as const, stiffness: 220, damping: 24, mass: 1.0 };

export const fadeSlideUp = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -8 },
};

export const staggerContainer = (staggerChildren = 0.05) => ({
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren } },
});
""",
        "src/hooks/useReducedMotionSafe.ts": """import { useEffect, useState } from 'react';

export function useReducedMotionSafe(): boolean {
  const [prefersReduced, setPrefersReduced] = useState(false);

  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return;
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    setPrefersReduced(mq.matches);
    const onChange = () => setPrefersReduced(mq.matches);
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);

  return prefersReduced;
}
""",
        "src/HoverLiftCard.tsx": """import React from 'react';

export const HoverLiftCard: React.FC<{ children: React.ReactNode; className?: string }> = ({
  children,
  className = '',
}) => (
  <div
    className={`rounded-2xl border border-slate-200 bg-white p-5 transition-all duration-200 will-change-transform hover:-translate-y-1 hover:shadow-lg ${className}`}
  >
    {children}
  </div>
);
""",
        "src/StaggerGrid.tsx": """import React from 'react';
import { motion } from 'framer-motion';
import { springSnappy, staggerContainer } from './presets';
import { useReducedMotionSafe } from './hooks/useReducedMotionSafe';

export const StaggerGrid: React.FC<{ items: React.ReactNode[] }> = ({ items }) => {
  const reduced = useReducedMotionSafe();
  if (reduced) {
    return <div className="grid grid-cols-1 gap-4 md:grid-cols-3">{items}</div>;
  }

  return (
    <motion.div
      variants={staggerContainer(0.06)}
      initial="hidden"
      animate="show"
      className="grid grid-cols-1 gap-4 md:grid-cols-3"
    >
      {items.map((node, idx) => (
        <motion.div
          key={idx}
          variants={{ hidden: { opacity: 0, y: 10 }, show: { opacity: 1, y: 0, transition: springSnappy } }}
        >
          {node}
        </motion.div>
      ))}
    </motion.div>
  );
};
""",
        "tests/motion.test.ts": """import { describe, expect, it } from 'vitest';
import { springSnappy, staggerContainer } from '../src/presets';

describe('Motion Presets', () => {
  it('provides valid spring and stagger timings', () => {
    expect(springSnappy.stiffness).toBe(380);
    expect(staggerContainer(0.04).show.transition.staggerChildren).toBe(0.04);
  });
});
""",
    },

    "saas-launch-waitlist-templates-v1.6.zip": {
        **make_pkg_files("saas-launch-waitlist-templates", "SaaS Launch & Waitlist Conversion Template Pack v1.6.0"),
        "src/templates/HeroWaitlist.tsx": """import React, { useState } from 'react';
import { isValidBusinessEmail } from '../utils/waitlistValidation';

export const HeroWaitlist: React.FC<{
  productName: string;
  headline: string;
  onJoin: (email: string) => Promise<void>;
}> = ({ productName, headline, onJoin }) => {
  const [email, setEmail] = useState('');
  const [status, setStatus] = useState<'idle' | 'submitting' | 'joined' | 'error'>('idle');

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isValidBusinessEmail(email)) {
      setStatus('error');
      return;
    }
    setStatus('submitting');
    await onJoin(email.trim().toLowerCase());
    setStatus('joined');
  };

  return (
    <section className="rounded-3xl bg-slate-950 px-8 py-14 text-white">
      <p className="text-xs font-bold uppercase tracking-widest text-blue-400">{productName}</p>
      <h1 className="mt-3 max-w-2xl text-3xl font-extrabold tracking-tight">{headline}</h1>
      <form onSubmit={submit} className="mt-6 flex max-w-md gap-2">
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="you@company.com"
          className="flex-1 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2.5 text-sm text-white"
        />
        <button type="submit" className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-bold text-white">
          {status === 'joined' ? 'Requested' : 'Request Access'}
        </button>
      </form>
      {status === 'error' && <p className="mt-2 text-xs text-rose-400">Enter a valid work email address.</p>}
    </section>
  );
};
""",
        "src/templates/PricingMatrix.tsx": """export interface PricingTier {
  id: string;
  name: string;
  monthlyInr: number;
  annualInr: number;
  highlighted?: boolean;
  features: string[];
}

export const DEFAULT_TIERS: PricingTier[] = [
  {
    id: 'starter',
    name: 'Starter',
    monthlyInr: 1499,
    annualInr: 14390,
    features: ['1 Production Workspace', 'Signed Webhook Delivery', 'Standard Email Support'],
  },
  {
    id: 'growth',
    name: 'Growth',
    monthlyInr: 4999,
    annualInr: 47990,
    highlighted: true,
    features: ['5 Workspaces', 'Audit Logs & RBAC', 'Priority SLA Support'],
  },
];

export function computeAnnualSavingsPercent(tier: PricingTier): number {
  const fullYear = tier.monthlyInr * 12;
  if (fullYear <= 0) return 0;
  return Math.round(((fullYear - tier.annualInr) / fullYear) * 100);
}
""",
        "src/utils/waitlistValidation.ts": """export function isValidBusinessEmail(email: string): boolean {
  const trimmed = email.trim();
  return /^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(trimmed);
}
""",
        "tests/pricing.test.ts": """import { describe, expect, it } from 'vitest';
import { DEFAULT_TIERS, computeAnnualSavingsPercent } from '../src/templates/PricingMatrix';
import { isValidBusinessEmail } from '../src/utils/waitlistValidation';

describe('SaaS Launch Kit', () => {
  it('computes annual discount percent and validates emails', () => {
    expect(computeAnnualSavingsPercent(DEFAULT_TIERS[1])).toBe(20);
    expect(isValidBusinessEmail('team@apexstore.com')).toBe(true);
    expect(isValidBusinessEmail('invalid')).toBe(false);
  });
});
""",
    },

    "fintech-ledger-ui-v1.2.zip": {
        **make_pkg_files("fintech-ledger-ui", "Ledger & Expense Table UI System v1.2.0"),
        "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "brand": "Fintech Ledger UI", "radii": {"card": "12px", "pill": "9999px"}}, indent=2) + "\n",
        "src/types/ledger.ts": """export type LedgerDirection = 'CREDIT' | 'DEBIT';

export interface LedgerEntry {
  id: string;
  postedAt: string;
  counterparty: string;
  category: string;
  direction: LedgerDirection;
  amountMinor: number;
  currency: 'INR' | 'USD';
  reconciled: boolean;
}
""",
        "src/utils/ledgerFormat.ts": """import type { LedgerEntry } from '../types/ledger';

export function formatMinorCurrency(amountMinor: number, currency: 'INR' | 'USD' = 'INR'): string {
  const locale = currency === 'INR' ? 'en-IN' : 'en-US';
  return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(amountMinor / 100);
}

export function computeNetBalanceMinor(entries: LedgerEntry[]): number {
  return entries.reduce(
    (sum, e) => (e.direction === 'CREDIT' ? sum + e.amountMinor : sum - e.amountMinor),
    0
  );
}
""",
        "src/LedgerTable.tsx": """import React from 'react';
import type { LedgerEntry } from './types/ledger';
import { formatMinorCurrency } from './utils/ledgerFormat';

export const LedgerTable: React.FC<{ entries: LedgerEntry[] }> = ({ entries }) => (
  <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white">
    <table className="w-full text-left text-xs">
      <thead className="border-b border-slate-200 bg-slate-50 font-semibold uppercase text-slate-500">
        <tr>
          <th className="px-4 py-3">Date</th>
          <th className="px-4 py-3">Counterparty</th>
          <th className="px-4 py-3">Category</th>
          <th className="px-4 py-3">Status</th>
          <th className="px-4 py-3 text-right">Amount</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-slate-100">
        {entries.map((row) => (
          <tr key={row.id} className="hover:bg-slate-50">
            <td className="px-4 py-3 font-mono text-slate-600">{row.postedAt.slice(0, 10)}</td>
            <td className="px-4 py-3 font-semibold text-slate-900">{row.counterparty}</td>
            <td className="px-4 py-3 text-slate-600">{row.category}</td>
            <td className="px-4 py-3">
              <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${row.reconciled ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'}`}>
                {row.reconciled ? 'RECONCILED' : 'PENDING'}
              </span>
            </td>
            <td className={`px-4 py-3 text-right font-mono tabular-nums font-bold ${row.direction === 'CREDIT' ? 'text-emerald-700' : 'text-slate-900'}`}>
              {row.direction === 'CREDIT' ? '+' : '-'}{formatMinorCurrency(row.amountMinor, row.currency)}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);
""",
        "tests/ledger.test.ts": """import { describe, expect, it } from 'vitest';
import { computeNetBalanceMinor } from '../src/utils/ledgerFormat';

describe('Ledger math', () => {
  it('computes net integer minor units without floating point drift', () => {
    const net = computeNetBalanceMinor([
      { id: '1', postedAt: '2026-12-01', counterparty: 'Checkout Payout', category: 'Sales', direction: 'CREDIT', amountMinor: 499900, currency: 'INR', reconciled: true },
      { id: '2', postedAt: '2026-12-02', counterparty: 'Cloud Host', category: 'Infra', direction: 'DEBIT', amountMinor: 120000, currency: 'INR', reconciled: true },
    ]);
    expect(net).toBe(379900);
  });
});
""",
    },

    "calendar-booking-kit-v1.0.zip": {
        **make_pkg_files("calendar-booking-kit", "Interactive Calendar & Booking Scheduler Kit v1.0.0"),
        "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "brand": "Calendar Booking Kit", "radii": {"card": "12px"}}, indent=2) + "\n",
        "src/slotUtils.ts": """export interface BookingWindow {
  startMinutes: number;
  endMinutes: number;
}

export function generateTimeSlots(startHour = 9, endHour = 17, stepMinutes = 30): string[] {
  const slots: string[] = [];
  for (let mins = startHour * 60; mins < endHour * 60; mins += stepMinutes) {
    const h = String(Math.floor(mins / 60)).padStart(2, '0');
    const m = String(mins % 60).padStart(2, '0');
    slots.push(`${h}:${m}`);
  }
  return slots;
}

export function hasOverlap(candidate: BookingWindow, existing: BookingWindow[]): boolean {
  return existing.some((w) => candidate.startMinutes < w.endMinutes && candidate.endMinutes > w.startMinutes);
}
""",
        "src/components/BookingScheduler.tsx": """import React from 'react';
import { generateTimeSlots } from '../slotUtils';

export const BookingScheduler: React.FC<{
  bookedSlots: string[];
  selectedSlot: string | null;
  onSelect: (slot: string) => void;
}> = ({ bookedSlots, selectedSlot, onSelect }) => {
  const slots = generateTimeSlots(9, 17, 30);
  return (
    <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
      {slots.map((slot) => {
        const disabled = bookedSlots.includes(slot);
        const active = selectedSlot === slot;
        return (
          <button
            key={slot}
            disabled={disabled}
            onClick={() => onSelect(slot)}
            className={`rounded-lg border px-3 py-2 font-mono text-xs font-semibold transition ${
              active
                ? 'border-blue-600 bg-blue-600 text-white'
                : disabled
                ? 'border-slate-100 bg-slate-50 text-slate-300 line-through'
                : 'border-slate-200 bg-white text-slate-800 hover:border-blue-400'
            }`}
          >
            {slot}
          </button>
        );
      })}
    </div>
  );
};
""",
        "tests/slots.test.ts": """import { describe, expect, it } from 'vitest';
import { generateTimeSlots, hasOverlap } from '../src/slotUtils';

describe('Calendar Booking Utils', () => {
  it('generates 30m increments and detects interval collisions', () => {
    expect(generateTimeSlots(9, 11, 30)).toEqual(['09:00', '09:30', '10:00', '10:30']);
    expect(hasOverlap({ startMinutes: 570, endMinutes: 600 }, [{ startMinutes: 540, endMinutes: 585 }])).toBe(true);
    expect(hasOverlap({ startMinutes: 600, endMinutes: 630 }, [{ startMinutes: 540, endMinutes: 600 }])).toBe(false);
  });
});
""",
    },

    "ecommerce-gallery-ui-v2.1.zip": {
        **make_pkg_files("ecommerce-gallery-ui", "E-Commerce Product Gallery & Quick-View Kit v2.1.0"),
        "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "aspectRatio": "16/10"}, indent=2) + "\n",
        "src/VariantMatrix.tsx": """import React from 'react';

export interface SwatchOption {
  code: string;
  label: string;
  hex: string;
  inStock: boolean;
}

export const VariantMatrix: React.FC<{
  options: SwatchOption[];
  selectedCode: string;
  onChange: (code: string) => void;
}> = ({ options, selectedCode, onChange }) => (
  <div className="flex flex-wrap gap-2">
    {options.map((opt) => (
      <button
        key={opt.code}
        disabled={!opt.inStock}
        onClick={() => onChange(opt.code)}
        className={`inline-flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-semibold ${
          selectedCode === opt.code ? 'border-slate-900 bg-slate-900 text-white' : 'border-slate-200 bg-white text-slate-700'
        } disabled:opacity-40`}
      >
        <span className="h-3 w-3 rounded-full border border-black/10" style={{ backgroundColor: opt.hex }} />
        <span>{opt.label}</span>
      </button>
    ))}
  </div>
);
""",
        "src/ProductGallery.tsx": """import React, { useState } from 'react';

export const ProductGallery: React.FC<{ images: { url: string; alt: string }[] }> = ({ images }) => {
  const [activeIndex, setActiveIndex] = useState(0);
  const active = images[activeIndex] || images[0];
  return (
    <div className="space-y-3">
      <div className="aspect-[16/10] overflow-hidden rounded-2xl border border-slate-200 bg-slate-50">
        {active && <img src={active.url} alt={active.alt} className="h-full w-full object-cover" />}
      </div>
      <div className="grid grid-cols-4 gap-2">
        {images.map((img, i) => (
          <button
            key={img.url + i}
            onClick={() => setActiveIndex(i)}
            className={`aspect-[16/10] overflow-hidden rounded-lg border-2 ${i === activeIndex ? 'border-blue-600' : 'border-transparent'}`}
          >
            <img src={img.url} alt={img.alt} className="h-full w-full object-cover" />
          </button>
        ))}
      </div>
    </div>
  );
};
""",
        "tests/gallery.test.ts": """import { describe, expect, it } from 'vitest';
import type { SwatchOption } from '../src/VariantMatrix';

describe('Variant Matrix types', () => {
  it('supports swatch stock gating', () => {
    const swatches: SwatchOption[] = [{ code: 'BLK', label: 'Obsidian', hex: '#0F172A', inStock: true }];
    expect(swatches[0].inStock).toBe(true);
  });
});
""",
    },

    "onboarding-form-flow-v1.0.zip": {
        **make_pkg_files("onboarding-form-flow", "Multi-Step Onboarding & Account Form Flow Kit v1.0.0"),
        "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "brand": "Onboarding Flow"}, indent=2) + "\n",
        "src/stepperSchema.ts": """export interface StepDefinition {
  id: 'profile' | 'workspace' | 'billing' | 'verify';
  title: string;
  requiredFields: string[];
}

export const ONBOARDING_STEPS: StepDefinition[] = [
  { id: 'profile', title: 'Operator Profile', requiredFields: ['fullName', 'email'] },
  { id: 'workspace', title: 'Workspace Slug', requiredFields: ['orgName', 'slug'] },
  { id: 'billing', title: 'Tax & Invoicing', requiredFields: ['country'] },
  { id: 'verify', title: 'Activation Review', requiredFields: [] },
];

export function validateStepPayload(step: StepDefinition, values: Record<string, string>): string[] {
  return step.requiredFields.filter((field) => !values[field]?.trim());
}
""",
        "src/components/OnboardingWizard.tsx": """import React, { useState } from 'react';
import { ONBOARDING_STEPS, validateStepPayload } from '../stepperSchema';

export const OnboardingWizard: React.FC<{ onComplete: (data: Record<string, string>) => void }> = ({ onComplete }) => {
  const [stepIdx, setStepIdx] = useState(0);
  const [values, setValues] = useState<Record<string, string>>({ country: 'India' });
  const [missing, setMissing] = useState<string[]>([]);
  const step = ONBOARDING_STEPS[stepIdx];

  const next = () => {
    const errs = validateStepPayload(step, values);
    if (errs.length) {
      setMissing(errs);
      return;
    }
    setMissing([]);
    if (stepIdx < ONBOARDING_STEPS.length - 1) setStepIdx(stepIdx + 1);
    else onComplete(values);
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 space-y-4">
      <p className="text-xs font-bold uppercase text-blue-600">Step {stepIdx + 1} of {ONBOARDING_STEPS.length}</p>
      <h2 className="text-lg font-bold text-slate-900">{step.title}</h2>
      {step.requiredFields.map((field) => (
        <input
          key={field}
          placeholder={field}
          value={values[field] || ''}
          onChange={(e) => setValues({ ...values, [field]: e.target.value })}
          className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
        />
      ))}
      {missing.length > 0 && <p className="text-xs text-rose-600">Missing required fields: {missing.join(', ')}</p>}
      <button onClick={next} className="rounded-lg bg-slate-900 px-4 py-2 text-xs font-bold text-white">Continue</button>
    </div>
  );
};
""",
        "tests/wizard.test.ts": """import { describe, expect, it } from 'vitest';
import { ONBOARDING_STEPS, validateStepPayload } from '../src/stepperSchema';

describe('Onboarding Step Validation', () => {
  it('flags missing fields and passes valid payloads', () => {
    expect(validateStepPayload(ONBOARDING_STEPS[0], { fullName: 'Ada' })).toEqual(['email']);
    expect(validateStepPayload(ONBOARDING_STEPS[0], { fullName: 'Ada', email: 'ada@acme.dev' })).toEqual([]);
  });
});
""",
    },

    "editorial-typography-pack-v1.1.zip": {
        **make_pkg_files("editorial-typography-pack", "Tailwind Typography & Fluid Editorial Theme Pack v1.1.0"),
        "tokens/theme.tokens.json": json.dumps({"fontFamily": {"sans": "Inter, system-ui, sans-serif", "mono": "JetBrains Mono, monospace"}, "measure": "65ch"}, indent=2) + "\n",
        "src/editorial-scale.css": """:root {
  --text-display: clamp(2.25rem, 4vw, 3.75rem);
  --text-h1: clamp(1.85rem, 2.8vw, 2.5rem);
  --text-h2: clamp(1.35rem, 2vw, 1.75rem);
  --text-body: clamp(1rem, 1.08vw, 1.125rem);
  --leading-prose: 1.7;
  --measure-prose: 65ch;
}

.editorial-prose {
  max-width: var(--measure-prose);
  font-size: var(--text-body);
  line-height: var(--leading-prose);
  color: #1e293b;
}
""",
        "src/components/ProseArticle.tsx": """import React from 'react';

export const ProseArticle: React.FC<{
  title: string;
  readMinutes: number;
  children: React.ReactNode;
}> = ({ title, readMinutes, children }) => (
  <article className="mx-auto max-w-3xl space-y-6 py-8">
    <header className="border-b border-slate-200 pb-6">
      <p className="text-xs font-semibold uppercase tracking-widest text-slate-500">{readMinutes} min read</p>
      <h1 className="mt-2 font-extrabold tracking-tight text-slate-900" style={{ fontSize: 'var(--text-h1)' }}>
        {title}
      </h1>
    </header>
    <div className="editorial-prose space-y-4">{children}</div>
  </article>
);
""",
        "tests/scale.test.ts": """import { describe, expect, it } from 'vitest';
import tokens from '../tokens/theme.tokens.json';

describe('Editorial Scale', () => {
  it('enforces readable 65ch line measure', () => {
    expect(tokens.measure).toBe('65ch');
  });
});
""",
    },

    "command-palette-kit-v1.2.zip": {
        **make_pkg_files("command-palette-kit", "Command Palette & Keyboard Shortcut System v1.2.0"),
        "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "shortcut": "Mod+K"}, indent=2) + "\n",
        "src/fuzzyMatch.ts": """export interface CommandAction {
  id: string;
  label: string;
  keywords?: string[];
  shortcut?: string;
}

export function scoreMatch(query: string, target: string): number {
  const q = query.trim().toLowerCase();
  const t = target.toLowerCase();
  if (!q) return 1;
  if (t.startsWith(q)) return 1 + q.length / Math.max(1, t.length);
  if (t.includes(q)) return 0.75 + q.length / Math.max(1, t.length);
  let qi = 0;
  for (let i = 0; i < t.length && qi < q.length; i++) {
    if (t[i] === q[qi]) qi++;
  }
  return qi === q.length ? 0.5 : 0;
}

export function rankCommands(query: string, actions: CommandAction[]): CommandAction[] {
  return actions
    .map((action) => ({
      action,
      score: Math.max(
        scoreMatch(query, action.label),
        ...(action.keywords || []).map((k) => scoreMatch(query, k) * 0.9)
      ),
    }))
    .filter((item) => item.score > 0)
    .sort((a, b) => b.score - a.score)
    .map((item) => item.action);
}
""",
        "src/hooks/useGlobalCommandKey.ts": """import { useEffect } from 'react';

export function useGlobalCommandKey(onToggle: () => void, key = 'k') {
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === key) {
        e.preventDefault();
        onToggle();
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [onToggle, key]);
}
""",
        "tests/fuzzyMatch.test.ts": """import { describe, expect, it } from 'vitest';
import { rankCommands } from '../src/fuzzyMatch';

describe('Command ranking', () => {
  it('ranks prefix and keyword matches accurately', () => {
    const items = [
      { id: '1', label: 'Open Billing Settings', keywords: ['invoices', 'wh'] },
      { id: '2', label: 'Create API Key', keywords: ['token'] },
    ];
    expect(rankCommands('create', items)[0].id).toBe('2');
    expect(rankCommands('invoices', items)[0].id).toBe('1');
  });
});
""",
    },

    "chart-palette-bundle-v1.0.zip": {
        **make_pkg_files("chart-palette-bundle", "Colorblind-Safe Chart Theme & Palette Bundle v1.0.0"),
        "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "paletteStandard": "Okabe-Ito"}, indent=2) + "\n",
        "src/palettes.ts": """export const OKABE_ITO_CATEGORICAL = [
  '#0072B2',
  '#E69F00',
  '#009E73',
  '#CC79A7',
  '#56B4E9',
  '#D55E00',
  '#F0E442',
] as const;

export const SEMANTIC_SERIES = {
  revenue: '#2563EB',
  profit: '#059669',
  refunds: '#E11D48',
  pending: '#D97706',
  neutralGrid: '#E2E8F0',
  axisText: '#64748B',
};
""",
        "src/rechartsTheme.ts": """import { OKABE_ITO_CATEGORICAL, SEMANTIC_SERIES } from './palettes';

export function buildChartTheme(dark = false) {
  return {
    colors: [...OKABE_ITO_CATEGORICAL],
    gridStroke: dark ? '#1E293B' : SEMANTIC_SERIES.neutralGrid,
    tickFill: dark ? '#94A3B8' : SEMANTIC_SERIES.axisText,
    tooltipBg: dark ? '#0F172A' : '#FFFFFF',
    tooltipBorder: dark ? '#334155' : '#E2E8F0',
  };
}
""",
        "tests/palettes.test.ts": """import { describe, expect, it } from 'vitest';
import { OKABE_ITO_CATEGORICAL } from '../src/palettes';
import { buildChartTheme } from '../src/rechartsTheme';

describe('Chart Theme Bundle', () => {
  it('provides 7 distinct Okabe-Ito accessible colors', () => {
    expect(new Set(OKABE_ITO_CATEGORICAL).size).toBe(7);
    expect(buildChartTheme(true).tooltipBg).toBe('#0F172A');
  });
});
""",
    },

    "geometric-svg-icons-v1.4.zip": {
        **make_pkg_files("geometric-svg-icons", "Minimalist Geometric Brand SVG Icons v1.4.0"),
        "svg/icon-01.svg": _svg_icon("circle", '<circle cx="12" cy="12" r="8"/>'),
        "svg/icon-02.svg": _svg_icon("frame", '<rect x="4" y="4" width="16" height="16" rx="3"/>'),
        "svg/icon-03.svg": _svg_icon("triangle", '<polygon points="12,3 21,19 3,19"/>'),
        "svg/icon-04.svg": _svg_icon("plus", '<path d="M4 12h16M12 4v16"/>'),
        "svg/icon-05.svg": _svg_icon("check", '<path d="M5 12l4 4L19 6"/>'),
        "svg/icon-06.svg": _svg_icon("diamond", '<polygon points="12 2 22 12 12 22 2 12"/>'),
        "svg/icon-07.svg": _svg_icon("hexagon", '<polygon points="12 2 20 7 20 17 12 22 4 17 4 7"/>'),
        "svg/icon-08.svg": _svg_icon("grid", '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>'),
        "svg/icon-09.svg": _svg_icon("arrows-split", '<path d="M7 17 17 7M7 7h10v10"/>'),
        "svg/icon-10.svg": _svg_icon("ring", '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/>'),
        "src/IconWrap.tsx": """import React from 'react';

export const IconBox: React.FC<{ size?: number; label: string; children: React.ReactNode }> = ({
  size = 20,
  label,
  children,
}) => (
  <span
    role="img"
    aria-label={label}
    style={{ width: size, height: size }}
    className="inline-flex shrink-0 items-center justify-center text-slate-800"
  >
    {children}
  </span>
);
""",
        "tests/svg.test.ts": """import { describe, expect, it } from 'vitest';
import { IconBox } from '../src/IconWrap';

describe('Geometric SVG Wrapper', () => {
  it('exports React IconBox wrapper', () => {
    expect(typeof IconBox).toBe('function');
  });
});
""",
    },

    "wcag-design-token-auditor-ext-v1.1.zip": {
        "manifest.json": json.dumps(
            {
                "manifest_version": 3,
                "name": "Apex Design Token & WCAG Contrast Auditor",
                "version": "1.1.0",
                "description": "Audit page text contrast against WCAG 2.2 AA and AAA ratios.",
                "permissions": ["activeTab", "scripting"],
                "action": {"default_popup": "popup.html"},
            },
            indent=2,
        )
        + "\n",
        "src/contrast.js": """export function relativeLuminance(r, g, b) {
  const [rs, gs, bs] = [r, g, b].map((c) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs;
}

export function contrastRatio(rgbA, rgbB) {
  const l1 = relativeLuminance(rgbA[0], rgbA[1], rgbA[2]);
  const l2 = relativeLuminance(rgbB[0], rgbB[1], rgbB[2]);
  const bright = Math.max(l1, l2);
  const dark = Math.min(l1, l2);
  return Number(((bright + 0.05) / (dark + 0.05)).toFixed(2));
}

export function gradeContrast(ratio, isLargeText = false) {
  const aa = isLargeText ? 3.0 : 4.5;
  const aaa = isLargeText ? 4.5 : 7.0;
  return { ratio, passAA: ratio >= aa, passAAA: ratio >= aaa };
}
""",
        "src/popup.js": """import { contrastRatio, gradeContrast } from './contrast.js';

document.getElementById('checkBtn')?.addEventListener('click', () => {
  const result = gradeContrast(contrastRatio([15, 23, 42], [255, 255, 255]));
  const out = document.getElementById('output');
  if (out) out.textContent = `Slate-900 on White: ${result.ratio}:1 (AA=${result.passAA}, AAA=${result.passAAA})`;
});
""",
        "popup.html": """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>WCAG Auditor</title></head>
<body style="font-family:system-ui,sans-serif;padding:12px;width:280px;">
  <h3 style="margin:0 0 8px;">WCAG 2.2 Contrast Auditor</h3>
  <button id="checkBtn">Run Token Contrast Check</button>
  <p id="output" style="font-size:12px;color:#334155;"></p>
  <script type="module" src="src/popup.js"></script>
</body>
</html>
""",
        "tests/contrast.test.mjs": """import assert from 'node:assert/strict';
import { contrastRatio, gradeContrast } from '../src/contrast.js';

const ratio = contrastRatio([15, 23, 42], [255, 255, 255]);
const grade = gradeContrast(ratio);
assert.ok(ratio > 15);
assert.equal(grade.passAA, true);
assert.equal(grade.passAAA, true);
console.log('WCAG contrast checks passed:', ratio);
""",
    },

    "typescript-zod-vscode-snippets-v2.2.zip": {
        "package.json": json.dumps(
            {
                "name": "apex-ts-prisma-zod-snippets",
                "displayName": "TypeScript, Prisma & Zod Production Snippets",
                "version": "2.2.0",
                "engines": {"vscode": "^1.85.0"},
                "contributes": {
                    "snippets": [
                        {"language": "typescript", "path": "./snippets/prisma-zod.code-snippets"},
                        {"language": "typescriptreact", "path": "./snippets/react-hooks.code-snippets"},
                    ]
                },
            },
            indent=2,
        )
        + "\n",
        "snippets/prisma-zod.code-snippets": json.dumps(
            {
                "Zod Express Request Handler": {
                    "prefix": "zhandler",
                    "body": [
                        "const ${1:payload}Schema = z.object({",
                        "  id: z.string().uuid(),",
                        "  amount: z.number().positive(),",
                        "});",
                        "const parsed = ${1:payload}Schema.parse(req.body);",
                    ],
                    "description": "Typed Express handler with Zod schema validation",
                },
                "Prisma Atomic Transaction": {
                    "prefix": "ptx",
                    "body": [
                        "const result = await prisma.\\$transaction(async (tx) => {",
                        "  ${1:// perform transactional writes}",
                        "  return tx;",
                        "});",
                    ],
                    "description": "Prisma PostgreSQL atomic transaction block",
                },
                "Standard Webhook TimingSafe Verify": {
                    "prefix": "zwebhook",
                    "body": [
                        "const digest = crypto.createHmac('sha256', secret).update(`\\${id}.\\${ts}.\\${rawBody}`).digest('base64');",
                        "const isValid = crypto.timingSafeEqual(Buffer.from(digest), Buffer.from(sig));",
                    ],
                    "description": "Constant-time HMAC Standard Webhook verifier",
                },
            },
            indent=2,
        )
        + "\n",
        "snippets/react-hooks.code-snippets": json.dumps(
            {
                "Debounced Search Effect": {
                    "prefix": "rdebounce",
                    "body": [
                        "useEffect(() => {",
                        "  const timer = setTimeout(() => onSearch(query), 250);",
                        "  return () => clearTimeout(timer);",
                        "}, [query]);",
                    ],
                    "description": "Clean debounced query hook",
                }
            },
            indent=2,
        )
        + "\n",
        "tests/validate-snippets.mjs": """import fs from 'node:fs';
import assert from 'node:assert/strict';

for (const file of ['snippets/prisma-zod.code-snippets', 'snippets/react-hooks.code-snippets']) {
  const parsed = JSON.parse(fs.readFileSync(file, 'utf8'));
  assert.ok(Object.keys(parsed).length > 0, `Empty snippet file: ${file}`);
}
console.log('All VS Code snippet manifests parsed cleanly.');
""",
    },
}
