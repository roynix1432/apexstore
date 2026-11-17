# Requirements Traceability Matrix

## Functional Requirements

### REQ-CAT: Categories & Taxonomy
- [x] REQ-CAT-01: Dynamic nested category management (Parent, Subcategory) via database & admin.
- [x] REQ-CAT-02: Category tree traversal for navigation and breadcrumbs.
- [x] REQ-CAT-03: Filtering products by category hierarchy.

### REQ-PROD: Products & Variations
- [x] REQ-PROD-01: Support multiple product types: `PHYSICAL`, `DIGITAL`, `SUBSCRIPTION`.
- [x] REQ-PROD-02: Support dynamic product variants with specific attributes (e.g. Size, Color, RAM, License Type).
- [x] REQ-PROD-03: Accurate inventory tracking per variant with out-of-stock protections.
- [x] REQ-PROD-04: Multi-image galleries with image zoom and thumbnail navigation.
- [x] REQ-PROD-05: Product specifications key-value table and structured metadata.

### REQ-SEARCH: Search & Discovery
- [x] REQ-SEARCH-01: Autocomplete live search with thumbnail and category suggestions.
- [x] REQ-SEARCH-02: Faceted filtering (Category, Price range, Brand, Rating, In-stock, Product Type).
- [x] REQ-SEARCH-03: Sorting (Popularity, Price low-high, Price high-low, Newest, Top rated).
- [x] REQ-SEARCH-04: Grid and List view switcher.

### REQ-CART: Cart & Discounts
- [x] REQ-CART-01: Persistent cart for guest and authenticated users.
- [x] REQ-CART-02: Dynamic quantity updates and variant re-selection.
- [x] REQ-CART-03: Coupon code validation (Percentage and Fixed amount, minimum purchase check, expiry check).
- [x] REQ-CART-04: Real-time calculation of subtotal, discount, tax, shipping, and grand total.

### REQ-CHECKOUT: Checkout & Fulfillment
- [x] REQ-CHECKOUT-01: Intelligent checkout workflow (adapts for physical vs purely digital cart).
- [x] REQ-CHECKOUT-02: Shipping address capture & saved address selection for customers.
- [x] REQ-CHECKOUT-03: Razorpay payment gateway integration + Sandbox Test Mode for direct verification.
- [x] REQ-CHECKOUT-04: Order creation inside atomic database transaction with inventory decrement.
- [x] REQ-CHECKOUT-05: Order confirmation page with complete breakdown, tracking link, and instant downloads.

### REQ-DIGITAL: Digital & Subscriptions
- [x] REQ-DIGITAL-01: Secure digital asset storage and authenticated streaming.
- [x] REQ-DIGITAL-02: Signed expiring download tokens (prevents link sharing).
- [x] REQ-DIGITAL-03: Automated license key generation and binding to order.
- [x] REQ-DIGITAL-04: Customer downloads tab with active licenses and download history.

### REQ-ADMIN: Administration Console
- [x] REQ-ADMIN-01: Dashboard KPI cards (Total Revenue, Total Orders, Total Products, Total Customers).
- [x] REQ-ADMIN-02: Product CRUD management with variant builder and image manager.
- [x] REQ-ADMIN-03: Category CRUD management with parent-child nesting.
- [x] REQ-ADMIN-04: Order management with lifecycle status transitions (Pending -> Paid -> Processing -> Shipped -> Delivered) and tracking numbers.
- [x] REQ-ADMIN-05: Coupon management (Create, Edit, Delete, Toggle active).
- [x] REQ-ADMIN-06: Customer directory with order history and spend summaries.
- [x] REQ-ADMIN-07: Store settings and homepage announcement banner editor.

### REQ-UX: UI/UX & Design System
- [x] REQ-UX-01: Professional, minimalist aesthetic inspired by Apple, Linear, Nike.
- [x] REQ-UX-02: Complete design tokens in Tailwind CSS (Typography, Colors, Spacing, Elevation).
- [x] REQ-UX-03: Responsive across Desktop, Tablet, and Mobile.
- [x] REQ-UX-04: Subtle micro-animations, skeleton loaders, and feedback toasts.
