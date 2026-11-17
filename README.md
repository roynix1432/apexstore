# ApexStore — Universal Multi-Category E-Commerce Platform

> A production-oriented, scalable, universal e-commerce platform built to unify physical consumer hardware, designer apparel, and verified digital assets / developer software under a single commercial storefront.

[![Stack](https://img.shields.io/badge/Stack-React%2018%20%7C%20Node.js%20%7C%20Express%20%7C%20Prisma%20%7C%20PostgreSQL-blue)](#)
[![Design](https://img.shields.io/badge/Design%20System-Tailwind%20%7C%20Framer%20Motion%20%7C%20Lucide-emerald)](#)
[![Security](https://img.shields.io/badge/Security-JWT%20%7C%20RBAC%20%7C%20256--bit%20Fulfillment-purple)](#)
[![Payments](https://img.shields.io/badge/Payments-Razorpay%20%7C%20UPI%20%7C%20Cards%20%7C%20Sandbox-amber)](#)

---

## 1. Architectural Overview & Philosophy

ApexStore was engineered following the **GSD (Get Sh*t Done)** structured framework and the **UI/UX Designer** discipline. The platform avoids generic template tropes in favor of an **Apple / Linear / Nike / Shopify**-inspired minimalist visual hierarchy:

- **Monorepo Architecture**: Clean separation between server runtime, client application, and shared database models.
- **Dynamic Taxonomy**: Zero hardcoded categories. Parent and subcategories are managed, reordered, and nested via PostgreSQL relations and the Admin Console.
- **Dual Physical & Digital Pipeline**:
  - *Physical Goods*: Inventory tracking per variant (size, color, RAM), low-stock thresholds, and carrier shipment waybill tracking (BlueDart, Delhivery).
  - *Digital Assets*: Automated cryptographic license key issuance (`APEX-LIC-XXXX-YYYY`) and signed, expiring download tokens (`/api/digital/download/:token`) that stream binaries securely without exposing storage paths.
- **Production Payment Architecture**: Razorpay server-side order generation (`paise` subunits), HMAC SHA-256 signature verification, and a developer sandbox test mode for immediate end-to-end evaluation.

---

## 2. Technology Stack

### Frontend (`/client`)
- **Framework**: React 18 with Vite and TypeScript
- **Styling & Tokens**: Tailwind CSS with custom canvas surfaces (`#FBFBFD`), high-contrast charcoal typography, and subtle box elevations
- **Motion & Micro-interactions**: Framer Motion spring physics for modals, slide-out cart bag drawer, and hover interactions
- **Icons**: Lucide Icons
- **HTTP Client**: Axios with persistent guest session headers and JWT interceptors
- **Celebration Effects**: Canvas Confetti for verified order completion

### Backend (`/server`)
- **Runtime**: Node.js 22 LTS with Express.js and TypeScript (`tsx` watcher)
- **Database & ORM**: PostgreSQL with Prisma ORM (32 normalized relational models)
- **Authentication**: JWT (JSON Web Tokens), `bcryptjs` password hashing, and Role-Based Access Control (`ADMIN`, `CUSTOMER`)
- **Payments**: Razorpay SDK with HMAC SHA-256 cryptographic verification and Sandbox mode
- **Security**: Helmet, CORS with strict origin controls, Morgan logging, Zod request schema validation, and secure file streaming

---

## 3. Repository Structure

```tree
shop-website/
├── .planning/                     # GSD Project Memory & Specifications
│   ├── config.json                # Project stack configuration
│   ├── PROJECT.md                 # Product context & architecture
│   ├── REQUIREMENTS.md            # Traceability matrix for PRD
│   ├── ROADMAP.md                 # Implementation roadmap
│   ├── STATE.md                   # Live phase tracking memory
│   └── UI-SPEC.md                 # UI/UX design system & token contract
├── docker-compose.yml             # Orchestration for PostgreSQL, Server, & Client
├── package.json                   # Root monorepo orchestration scripts
├── server/                        # Express + TypeScript REST API
│   ├── prisma/
│   │   ├── schema.prisma          # 32 Normalized database models
│   │   └── seed.ts                # Rich seed dataset with realistic products
│   ├── src/
│   │   ├── config/                # Database and environment configs
│   │   ├── controllers/           # Auth, Product, Cart, Order, Payment, Admin
│   │   ├── middleware/            # JWT Auth, Role guards, Error handler
│   │   ├── routes/                # REST API router endpoints
│   │   ├── __tests__/             # Automated Supertest & Jest test suite
│   │   ├── app.ts                 # Express application configuration
│   │   └── index.ts               # Server entry point
│   ├── uploads/                   # Digital vault & product uploads
│   └── Dockerfile
└── client/                        # React 18 + Vite + Tailwind Storefront
    ├── src/
    │   ├── components/
    │   │   ├── ui/                # Button, Input, Badge, Modal, Drawer, Skeleton
    │   │   ├── layout/            # Header, AnnouncementBar, CartDrawer, SearchModal, Footer
    │   │   └── product/           # ProductCard, WriteReviewModal
    │   ├── context/               # AuthContext, CartContext, WishlistContext, ToastContext
    │   ├── pages/                 # Home, Shop, ProductDetail, Cart, Checkout, Confirmation, Account, Admin, Login, Register
    │   ├── services/              # API client methods
    │   ├── types/                 # TypeScript interfaces
    │   ├── App.tsx                # Client routing & view switcher
    │   └── main.tsx
    └── Dockerfile
```

---

## 4. Default Seed Accounts

The database comes pre-seeded with verified test accounts:

| Role | Email | Password | Access Level |
|---|---|---|---|
| **Administrator** | `admin@apexstore.com` | `Admin@123` | Full Admin Console, Metrics, Order fulfillment, Catalog manager |
| **Customer** | `customer@apexstore.com` | `Customer@123` | Storefront buyer with active past physical & digital orders |

*Note: The Login screen includes 1-click quick login buttons for both accounts.*

---

## 5. Quick Start Instructions

### Prerequisites
- Node.js >= 18
- Docker & Docker Compose (or local PostgreSQL)

### Option A: Running with Docker Compose (Recommended)
```bash
docker-compose up -d
```
- Frontend will be available at: `http://localhost:5173`
- Backend API will be available at: `http://localhost:5000/api`
- PostgreSQL running on port `5442`

### Option B: Local Development
1. **Start the database container:**
   ```bash
   docker run -d --name universal-shop-postgres -p 5442:5432 -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=universal_shop postgres:16-alpine
   ```

2. **Setup Server:**
   ```bash
   cd server
   npm install
   npx prisma generate
   npx prisma db push
   npm run seed
   npm run dev
   ```

3. **Setup Client:**
   ```bash
   cd client
   npm install
   npm run dev
   ```

4. **Run Automated Tests:**
   ```bash
   cd server
   npm test
   ```

---

## 6. Key Features Implemented

1. **Intelligent Autocomplete Search**: Modal overlay (accessible via `Cmd+K` or clicking search) that dynamically queries categories, brands, and product titles with live thumbnails.
2. **Faceted Filtering**: Filter by hierarchical category, brand, price range slider, star rating, in-stock availability, or product format (Physical vs Digital vs Subscription).
3. **Cart & Dynamic Discount Engine**: Supports both guest sessions and authenticated users, auto-calculating 18% GST, free shipping thresholds (₹999), and coupon validation (`APEX10`, `WELCOME500`, `APEX40`).
4. **Smart Checkout**: Adapts workflow based on cart contents—automatically bypasses shipping address capture if the order is purely digital.
5. **Instant Digital Fulfillment**: Cryptographic license key generation and secure, expiring download tokens with download counter protections.
6. **Admin Operations Center**: KPI revenue telemetry, sales breakdowns, low-stock warnings, order status transitions (with logistics waybill tracking input), category nesting manager, and coupon creator.

---

## 7. License
ApexStore is distributed under the MIT License.
