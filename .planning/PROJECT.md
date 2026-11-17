# Project Context: Universal Multi-Category E-Commerce Platform (ApexStore)

## 1. Overview
ApexStore is a commercial-grade, multi-category e-commerce platform engineered to handle both physical and digital products across varied verticals (Electronics, Fashion, Home & Living, Beauty, Gaming, Digital Software, Subscriptions, Sports, Essentials).

The project combines clean, human-centered UI/UX design (inspired by Apple, Linear, Nike, and Shopify) with a robust, production-oriented backend:
- Real PostgreSQL relational database with Prisma ORM
- Express.js TypeScript REST backend
- React + Vite + Tailwind CSS + Framer Motion frontend
- Secure RBAC (Admin, Customer)
- Real-time cart & inventory management
- Dual product fulfillment (Physical shipping tracking vs. Secure digital asset token downloads & license keys)
- Indian & Global payment architectures (Razorpay SDK, Stripe-ready adapter, and Instant Dev Sandbox)
- Comprehensive administration console for products, dynamic categories, orders, coupons, customers, and site settings

## 2. Key Architectural Tenets
1. **No Fake / Demo Code**: Backend routes handle real data mutations, inventory locking/decrementing, order number generation, discount math, and database transactions.
2. **Dynamic Taxonomy**: Categories and attributes are not hardcoded. The admin creates nested hierarchies (Parent -> Child -> Leaf) and dynamic attributes (size, color, RAM, license type).
3. **Dual Physical/Digital Pipeline**: Digital products bypass physical shipping in checkout, instantly receive cryptographically generated license keys and time-limited secure download tokens.
4. **Design Quality (UI/UX Designer Skill)**: Strict tokenized design system (`UI-SPEC.md`), WCAG 2.1 AA accessible contrast, zero generic template tropes, fluid micro-interactions with Framer Motion, and true mobile responsiveness.
5. **Security First**: Password hashing with bcrypt, JWT token authentication, secure input validation (Zod / express-validator), route guards, SQL injection immunity via Prisma parameterization, and sanitized download file streaming.
