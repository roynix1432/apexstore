# UI/UX Design System Specification: ApexStore

## 1. Design Philosophy
ApexStore delivers a refined, commercial-grade shopping experience that combines:
- **Apple's** clean product staging, airy margins, and high-contrast typography.
- **Linear's** functional precision, sharp borders, and subtle micro-interactions.
- **Nike's** energetic visual merchandising and bold product hierarchy.
- **Shopify's** frictionless conversion architecture, intuitive faceted filters, and streamlined checkout.

Anti-goals:
- No generic AI-generated purple/cyan gradient soup.
- No blurry glassmorphism that obscures text contrast.
- No placeholder or broken buttons; every interactive element provides visual feedback, aria attributes, and working states.

---

## 2. Color Palette & Design Tokens

| Role | Token | Hex | Usage |
|---|---|---|---|
| Background Canvas | `bg-canvas` | `#FBFBFD` | Main page background (Apple-style warm off-white) |
| Surface Primary | `bg-white` | `#FFFFFF` | Cards, modals, drawers, input backgrounds |
| Surface Secondary | `bg-neutral-50` | `#F8F9FA` | Secondary containers, table header, sticky nav bar |
| Surface Border | `border-neutral-200` | `#E5E7EB` | Dividers, card borders, subtle gridlines |
| Text Primary | `text-slate-900` | `#0F172A` | Product titles, primary headers, high emphasis text |
| Text Secondary | `text-slate-500` | `#64748B` | Subtitles, specifications labels, timestamps |
| Text Muted | `text-slate-400` | `#94A3B8` | Placeholder text, breadcrumb arrows |
| Accent / Brand | `primary-600` | `#2563EB` | Primary buttons, active state indicators, focus rings |
| Accent Hover | `primary-700` | `#1D4ED8` | Primary button hover states |
| Accent Soft | `primary-50` | `#EFF6FF` | Active category chips, tag badges, digital item badge |
| Accent Dark | `slate-900` | `#0F172A` | Black checkout button, luxury CTA option |
| Success | `emerald-600` | `#059669` | In-stock pill, discount badge, payment verified |
| Warning | `amber-600` | `#D97706` | Low stock alert (<5 remaining), pending status |
| Destructive | `rose-600` | `#E11D48` | Delete actions, payment failure, error alerts |

---

## 3. Typography Scale (Inter / Apple System Font)

| Level | Size | Weight | Line Height | Tracking | Usage |
|---|---|---|---|---|---|
| Display | 36px / 2.25rem | 800 (Extrabold) | 1.15 | -0.02em | Hero headline |
| H1 | 28px / 1.75rem | 700 (Bold) | 1.25 | -0.015em | Page title, product title |
| H2 | 22px / 1.375rem | 600 (Semibold) | 1.3 | -0.01em | Section headers |
| H3 | 18px / 1.125rem | 600 (Semibold) | 1.4 | normal | Card titles, modal headers |
| Body Regular | 14px / 0.875rem | 400 (Regular) | 1.5 | normal | Product descriptions, specs, body copy |
| Body Medium | 14px / 0.875rem | 500 (Medium) | 1.5 | normal | Navigation items, button text |
| Caption / Small | 12px / 0.75rem | 500 (Medium) | 1.4 | 0.01em | Badges, timestamps, SKU labels |

---

## 4. Spacing Scale (4px Base Grid)

- `xs`: 4px (Icon gap, tag padding)
- `sm`: 8px (Button inline gap, form field spacing)
- `md`: 16px (Card internal padding, standard layout gap)
- `lg`: 24px (Grid gaps, modal inner padding)
- `xl`: 32px (Section header margin, desktop sidebar width margin)
- `2xl`: 48px (Hero section padding)
- `3xl`: 64px (Major landing page section breaks)

---

## 5. Component Style Guidelines

### 5.1 Buttons
- **Primary**: Solid Slate-900 or Primary-600 with white text. Height: 44px (touch friendly). Rounded: 8px. Hover: subtle brightness lift with `shadow-sm`. Active: `scale-[0.98]`.
- **Secondary**: Neutral white background with `#E5E7EB` border and slate-800 text. Hover: `bg-neutral-50`.
- **Ghost**: Transparent background, text-slate-700. Hover: `bg-slate-100`.
- **Destructive**: `bg-rose-600` text-white or `text-rose-600 hover:bg-rose-50`.

### 5.2 Product Card
- Ratio: 4:5 image container with neutral-100 placeholder background to prevent layout shifts.
- Badges: Top-left floating pills:
  - "DIGITAL" in `bg-blue-50 text-blue-700 border-blue-200`
  - "-25%" in `bg-emerald-50 text-emerald-700 border-emerald-200`
  - "LOW STOCK" in `bg-amber-50 text-amber-700 border-amber-200`
- Favorite / Wishlist: Top-right floating glass button with heart icon.
- Quick Add button: Revealed on card hover with smooth upward slide.

### 5.3 Forms & Inputs
- Height: 42px.
- Border: 1px solid `#D1D5DB`, transitions to 2px solid `#2563EB` with `ring-2 ring-blue-100` on focus.
- Floating labels or crisp stacked labels with required asterisks.
- Instant validation messages in `text-rose-600 text-xs`.

### 5.4 Navigation & Megamenu
- Sticky top header with announcement banner above (`bg-slate-900 text-white text-xs py-2 text-center`).
- Main row: Logo, Category dropdown with multi-column visual subcategories, search input with instant autocomplete dropdown, currency/theme, wishlist counter, cart drawer trigger with badge, user avatar.

---

## 6. Accessibility & Inclusive Design Checklist (WCAG 2.1 AA)
- [x] All body text meets at least 4.5:1 contrast against background.
- [x] Large headers meet at least 3:1 contrast.
- [x] All interactive controls (buttons, links, inputs) have visible focus indicators (`focus-visible:ring-2`).
- [x] Minimum touch target size: 44 x 44px on mobile viewports.
- [x] Aria labels on icon-only buttons (Cart, Wishlist, Close, Search).
- [x] Image tags require `alt` descriptions.
- [x] Color is never the sole indicator of status (always accompanied by text or icon).
