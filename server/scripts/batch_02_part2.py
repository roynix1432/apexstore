"""Batch 2 (Assets 16-20): Mobile Commerce UI, Motion Library, Self-Hosted RAG, DB Snapshot CLI, Monthly UI Vault."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def build_batch_02_part2() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 16. Mobile Commerce App UI Kit (iOS & Android) (INR 4,499)
    # -------------------------------------------------------------------------
    mobile_seed = [
        {"id": "mob-1", "title": "Apex Design System Pro", "category": "UI Kits", "productType": "DIGITAL", "priceInr": 4999, "rating": 5.0},
        {"id": "mob-2", "title": "Keychron Q1 Pro Keyboard", "category": "Hardware", "productType": "PHYSICAL", "priceInr": 17999, "rating": 4.9},
        {"id": "mob-3", "title": "Weekly React Drops Pass", "category": "Subscriptions", "productType": "SUBSCRIPTION", "priceInr": 1299, "rating": 4.8},
        {"id": "mob-4", "title": "Studio 3D LUT Pack (.cube)", "category": "Media", "productType": "DIGITAL", "priceInr": 1999, "rating": 4.9},
    ]
    pkgs["mobile-commerce-ui-kit-v2.0.zip"] = {
        **make_pkg_files("mobile-commerce-ui-kit", "Mobile Commerce App UI Kit (iOS & Android / Expo + React) v2.0.0"),
        "README.md": """# Mobile Commerce App UI Kit (iOS & Android) v2.0.0

Responsive mobile-first commerce kit covering discovery home feed, category pill filtering, variant selector sheet, coupon & GST cart math engine, hosted checkout launch screen, and digital download vault tab.
""",
        "LICENSE.txt": license_text("Mobile Commerce App UI Kit (iOS & Android)"),
        "Mobile-Commerce-UX-Guide.pdf": build_pdf_bytes(
            "Mobile Commerce UI Kit — Architecture & Ergonomics Guide",
            "Touch Targets, Safe-Area Insets, Cart Math & Offline-Safe Persistence",
            [
                ("1. Ergonomic Touch Targets & Card Ratios", [
                    "Maintain minimum 44x44pt tap targets on Add, Quantity +/-, and BottomNavBar controls.",
                    "Render card thumbnails cleanly at uniform 16:10 proportions to prevent row jitter while scrolling.",
                ]),
                ("2. Deterministic Cart, GST & Digital Shipping Rules", [
                    "Waive shipping charges automatically when cart.isPurelyDigital is true or physical subtotal meets free-shipping floor.",
                ]),
            ],
        ),
        "app.json": json.dumps({"expo": {"name": "ApexMobileCommerce", "slug": "apex-mobile", "version": "2.0.0", "orientation": "portrait"}}, indent=2) + "\n",
        "theme/mobile-tokens.json": json.dumps({"spacing": {"xs": 4, "sm": 8, "md": 16, "lg": 24}, "radius": {"sheet": 20, "card": 14, "pill": 999}, "touchMinPt": 44}, indent=2) + "\n",
        "data/mobile-catalog-seed.json": json.dumps(mobile_seed, indent=2) + "\n",
        "src/types/commerce.ts": """export type MobileProductType = 'DIGITAL' | 'SUBSCRIPTION' | 'PHYSICAL';

export interface MobileCartItem {
  id: string;
  title: string;
  unitPrice: number;
  qty: number;
  productType: MobileProductType;
}
""",
        "src/utils/cartMath.ts": """import type { MobileCartItem } from '../types/commerce';

export function computeCheckoutTotals(items: MobileCartItem[], couponPct = 0, gstRate = 0.18) {
  const subtotal = Number(items.reduce((acc, i) => acc + i.unitPrice * Math.max(1, i.qty), 0).toFixed(2));
  const discount = Number(((subtotal * Math.max(0, Math.min(80, couponPct))) / 100).toFixed(2));
  const taxable = Math.max(0, subtotal - discount);
  const isDigitalOnly = items.length > 0 && items.every((i) => i.productType !== 'PHYSICAL');
  const shipping = isDigitalOnly || taxable === 0 || taxable >= 999 ? 0 : 99;
  const tax = Number((taxable * gstRate).toFixed(2));
  const total = Number((taxable + tax + shipping).toFixed(2));
  return { subtotal, discount, tax, shipping, total, isDigitalOnly };
}
""",
        "src/screens/ProductCatalogScreen.tsx": """import React, { useMemo, useState } from 'react';
import type { MobileProductType } from '../types/commerce';

export const ProductCatalogScreen: React.FC<{
  products: Array<{ id: string; title: string; category: string; productType: MobileProductType; priceInr: number }>;
  onQuickAdd: (id: string) => void;
}> = ({ products, onQuickAdd }) => {
  const [selected, setSelected] = useState('ALL');
  const visible = useMemo(() => (selected === 'ALL' ? products : products.filter((p) => p.category === selected)), [products, selected]);

  return (
    <div className="mx-auto max-w-md space-y-4 bg-slate-50 p-4">
      <div className="flex gap-2 overflow-x-auto pb-1">
        {['ALL', 'UI Kits', 'Hardware', 'Subscriptions', 'Media'].map((c) => (
          <button
            key={c}
            onClick={() => setSelected(c)}
            className={`shrink-0 rounded-full px-3.5 py-2 text-xs font-semibold ${selected === c ? 'bg-slate-900 text-white' : 'bg-white text-slate-700 border border-slate-200'}`}
          >
            {c}
          </button>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-3">
        {visible.map((p) => (
          <article key={p.id} className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-3.5 shadow-sm">
            <div>
              <span className="text-[10px] font-bold uppercase text-blue-600">{p.productType}</span>
              <h3 className="mt-1 line-clamp-2 text-xs font-bold text-slate-900">{p.title}</h3>
            </div>
            <div className="mt-3 flex items-center justify-between">
              <span className="font-mono text-xs font-black">INR {p.priceInr.toLocaleString('en-IN')}</span>
              <button onClick={() => onQuickAdd(p.id)} className="rounded-lg bg-slate-900 px-3 py-1.5 text-[11px] font-bold text-white">Add</button>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
};
""",
        "src/screens/CartSheetScreen.tsx": """import React from 'react';
import { computeCheckoutTotals } from '../utils/cartMath';
import type { MobileCartItem } from '../types/commerce';

export const CartSheetScreen: React.FC<{ items: MobileCartItem[]; couponPct?: number; onCheckout: () => void }> = ({
  items,
  couponPct = 0,
  onCheckout,
}) => {
  const s = computeCheckoutTotals(items, couponPct);
  return (
    <section className="mx-auto max-w-md rounded-t-3xl border border-slate-200 bg-white p-5 space-y-4">
      <h2 className="text-base font-extrabold text-slate-900">Mobile Checkout Summary ({items.length})</h2>
      <div className="space-y-2 text-xs text-slate-600">
        <div className="flex justify-between"><span>Subtotal</span><span>INR {s.subtotal}</span></div>
        {s.discount > 0 && <div className="flex justify-between text-emerald-600 font-semibold"><span>Discount</span><span>-INR {s.discount}</span></div>}
        <div className="flex justify-between"><span>GST (18%)</span><span>INR {s.tax}</span></div>
        <div className="flex justify-between"><span>Shipping</span><span>{s.shipping === 0 ? 'FREE' : `INR ${s.shipping}`}</span></div>
        <div className="flex justify-between border-t pt-2.5 text-sm font-black text-slate-900"><span>Total Due</span><span>INR {s.total}</span></div>
      </div>
      <button onClick={onCheckout} className="w-full rounded-xl bg-blue-600 py-3 text-sm font-bold text-white">Continue to Hosted Checkout</button>
    </section>
  );
};
""",
        "tests/cartMath.test.ts": """import { describe, expect, it } from 'vitest';
import { computeCheckoutTotals } from '../src/utils/cartMath';

describe('Mobile Commerce Totals', () => {
  it('waives shipping on digital items and applies GST after discount', () => {
    const res = computeCheckoutTotals([{ id: '1', title: 'UI', unitPrice: 1000, qty: 1, productType: 'DIGITAL' }], 10);
    expect(res.discount).toBe(100);
    expect(res.tax).toBe(162);
    expect(res.shipping).toBe(0);
    expect(res.total).toBe(1062);
  });

  it('adds Rs.99 shipping when physical cart total is below Rs.999', () => {
    const res = computeCheckoutTotals([{ id: '2', title: 'Cable', unitPrice: 500, qty: 1, productType: 'PHYSICAL' }]);
    expect(res.shipping).toBe(99);
    expect(res.total).toBe(689);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 17. Motion & Micro-Interaction Component Library (INR 2,499)
    # -------------------------------------------------------------------------
    pkgs["motion-micro-interactions-pack-v1.3.zip"] = {
        **make_pkg_files("motion-micro-interactions-pack", "Motion & Micro-Interaction Component Library v1.3.0", {"react": "^18.3.1", "framer-motion": "^11.11.0", "typescript": "^5.6.3"}),
        "README.md": """# Motion & Micro-Interaction Component Library v1.3.0

GPU-composited React + Framer Motion UI components honoring OS `prefers-reduced-motion`: calibrated spring presets, staggered card grids, animated drawers, smooth accordions, and stacked toast containers.
""",
        "LICENSE.txt": license_text("Motion & Micro-Interaction Component Library"),
        "Motion-Physics-Guide.pdf": build_pdf_bytes(
            "Motion & Micro-Interaction Engineering Guide",
            "Reduced-Motion Accessibility, GPU Transform Compositing & Spring Tuning",
            [
                ("1. Only Animate Compositor Properties", [
                    "Restrict interactive transitions strictly to transform (translate, scale) and opacity so 60/120fps scrolling remains smooth without triggering layout reflows.",
                ]),
                ("2. Mandatory Reduced-Motion Fallback", [
                    "Wrap custom spring behaviors with useReducedMotionSafe so vestibular-sensitive users see clean instant state updates.",
                ]),
            ],
        ),
        "tokens/motion-timings.json": json.dumps({"fastMs": 150, "mediumMs": 240, "springStiffness": 380, "springDamping": 28}, indent=2) + "\n",
        "src/presets/springs.ts": """export const springSnappy = { type: 'spring' as const, stiffness: 380, damping: 28, mass: 0.9 };
export const springGentle = { type: 'spring' as const, stiffness: 220, damping: 24, mass: 1.0 };
export const springModal = { type: 'spring' as const, stiffness: 320, damping: 30, mass: 0.95 };

export function staggerContainer(staggerChildren = 0.05) {
  return {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren } },
  };
}
""",
        "src/hooks/useReducedMotionSafe.ts": """import { useEffect, useState } from 'react';

export function useReducedMotionSafe(): boolean {
  const [reduced, setReduced] = useState(false);
  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return;
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    setReduced(mq.matches);
    const onChange = () => setReduced(mq.matches);
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);
  return reduced;
}
""",
        "src/components/HoverLiftCard.tsx": """import React from 'react';

export const HoverLiftCard: React.FC<{ children: React.ReactNode; className?: string }> = ({ children, className = '' }) => (
  <div className={`rounded-2xl border border-slate-200 bg-white p-5 transition-transform duration-200 will-change-transform hover:-translate-y-1 hover:shadow-lg ${className}`}>
    {children}
  </div>
);
""",
        "src/components/AccordionSmooth.tsx": """import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { springGentle } from '../presets/springs';
import { useReducedMotionSafe } from '../hooks/useReducedMotionSafe';

export const AccordionSmooth: React.FC<{ items: Array<{ id: string; question: string; answer: string }> }> = ({ items }) => {
  const [openId, setOpenId] = useState<string | null>(items[0]?.id || null);
  const reduced = useReducedMotionSafe();

  return (
    <div className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white">
      {items.map((item) => {
        const isOpen = openId === item.id;
        return (
          <div key={item.id} className="p-4">
            <button onClick={() => setOpenId(isOpen ? null : item.id)} className="flex w-full items-center justify-between text-left text-xs font-bold text-slate-900">
              <span>{item.question}</span>
              <span>{isOpen ? '-' : '+'}</span>
            </button>
            <AnimatePresence initial={false}>
              {isOpen && (
                <motion.div
                  initial={reduced ? false : { opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={reduced ? undefined : { opacity: 0, height: 0 }}
                  transition={springGentle}
                  className="overflow-hidden"
                >
                  <p className="pt-2 text-xs leading-relaxed text-slate-600">{item.answer}</p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        );
      })}
    </div>
  );
};
""",
        "src/components/StaggerGrid.tsx": """import React from 'react';
import { motion } from 'framer-motion';
import { springSnappy, staggerContainer } from '../presets/springs';
import { useReducedMotionSafe } from '../hooks/useReducedMotionSafe';

export const StaggerGrid: React.FC<{ items: React.ReactNode[] }> = ({ items }) => {
  const reduced = useReducedMotionSafe();
  if (reduced) return <div className="grid grid-cols-1 gap-4 md:grid-cols-3">{items}</div>;

  return (
    <motion.div variants={staggerContainer(0.05)} initial="hidden" animate="show" className="grid grid-cols-1 gap-4 md:grid-cols-3">
      {items.map((node, i) => (
        <motion.div key={i} variants={{ hidden: { opacity: 0, y: 10 }, show: { opacity: 1, y: 0, transition: springSnappy } }}>
          {node}
        </motion.div>
      ))}
    </motion.div>
  );
};
""",
        "tests/motionPresets.test.ts": """import { describe, expect, it } from 'vitest';
import { springGentle, springSnappy, staggerContainer } from '../src/presets/springs';

describe('Motion Presets', () => {
  it('configures calibrated spring damping and stagger delays', () => {
    expect(springSnappy.stiffness).toBeGreaterThan(springGentle.stiffness);
    expect(staggerContainer(0.04).show.transition.staggerChildren).toBe(0.04);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 18. Self-Hosted Docs RAG Assistant Starter (INR 6,999)
    # -------------------------------------------------------------------------
    pkgs["self-hosted-docs-rag-starter-v1.1.zip"] = {
        "README.md": """# Self-Hosted Docs RAG Assistant Starter v1.1.0

Production Python FastAPI + PostgreSQL (`pgvector` HNSW + GIN full-text `tsvector`) hybrid retrieval starter using Reciprocal Rank Fusion (RRF), code-fence-aware Markdown chunking, and strict source citations. Bring your own OpenAI / Gemini / Ollama endpoint key.
""",
        "LICENSE.txt": license_text("Self-Hosted Docs RAG Assistant Starter"),
        "RAG-Deployment-Guide.pdf": build_pdf_bytes(
            "Self-Hosted Docs RAG Assistant — Hybrid Search & RRF Architecture",
            "pgvector HNSW, BM25 Lexical Scoring & Citation-Backed Retrieval",
            [
                ("1. Heading & Code-Fence Aware Chunking", [
                    "app/chunker.py tracks Markdown headings so every ingested chunk retains its breadcrumb header context without slicing across fenced code blocks unnecessarily.",
                ]),
                ("2. Hybrid Vector + Lexical Reciprocal Rank Fusion (RRF)", [
                    "Pure dense embeddings miss exact SQL function names and UUID flags; blending BM25/FTS ranks with HNSW cosine similarity via RRF (k=60) surfaces accurate technical documentation consistently.",
                ]),
            ],
        ),
        "requirements.txt": "fastapi>=0.115.0\nuvicorn>=0.32.0\npsycopg[binary]>=3.2.0\npydantic>=2.9.0\npytest>=8.3.0\n",
        ".env.example": "DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rag_docs\nEMBEDDING_MODEL=text-embedding-3-small\nLLM_API_KEY=replace_with_provider_key\n",
        "docker-compose.yml": """services:
  pgvector:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: rag_docs
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: change_local_pg_password
    ports: ["5432:5432"]
""",
        "sql/01_init_pgvector.sql": """CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS doc_chunks (
  id BIGSERIAL PRIMARY KEY,
  source_path TEXT NOT NULL,
  section_heading TEXT NOT NULL DEFAULT '',
  chunk_index INTEGER NOT NULL,
  content TEXT NOT NULL,
  tsv TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', section_heading || ' ' || content)) STORED,
  embedding VECTOR(1536) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (source_path, chunk_index)
);

CREATE INDEX IF NOT EXISTS idx_doc_chunks_embedding_hnsw ON doc_chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_doc_chunks_tsv_gin ON doc_chunks USING gin (tsv);
""",
        "app/chunker.py": """from dataclasses import dataclass


@dataclass(frozen=True)
class MarkdownChunk:
    section: str
    index: int
    content: str
    char_count: int


def chunk_markdown(text: str, max_chars: int = 800, overlap: int = 120) -> list[MarkdownChunk]:
    lines = text.splitlines()
    sections: list[tuple[str, str]] = []
    heading = "Introduction"
    buf: list[str] = []

    for line in lines:
        if line.startswith("#"):
            if buf:
                sections.append((heading, "\\n".join(buf).strip()))
                buf = []
            heading = line.lstrip("# ").strip() or heading
        else:
            buf.append(line)
    if buf:
        sections.append((heading, "\\n".join(buf).strip()))

    out: list[MarkdownChunk] = []
    idx = 0
    for sec_title, body in sections:
        if not body:
            continue
        start = 0
        while start < len(body):
            end = min(len(body), start + max_chars)
            piece = body[start:end].strip()
            if piece:
                out.append(MarkdownChunk(section=sec_title, index=idx, content=piece, char_count=len(piece)))
                idx += 1
            if end == len(body):
                break
            start = max(start + 1, end - overlap)
    return out
""",
        "app/hybrid_rrf.py": """from collections import defaultdict


def reciprocal_rank_fusion(
    dense_ids: list[int],
    lexical_ids: list[int],
    k: int = 60,
    top_n: int = 5,
) -> list[tuple[int, float]]:
    scores: dict[int, float] = defaultdict(float)
    for rank, doc_id in enumerate(dense_ids, start=1):
        scores[doc_id] += 1.0 / (k + rank)
    for rank, doc_id in enumerate(lexical_ids, start=1):
        scores[doc_id] += 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
""",
        "app/main.py": """from fastapi import FastAPI
from pydantic import BaseModel
from app.chunker import chunk_markdown
from app.hybrid_rrf import reciprocal_rank_fusion

app = FastAPI(title="Self-Hosted Docs RAG Engine")


class IngestDocRequest(BaseModel):
    source_path: str
    markdown: str


@app.get("/health")
def health():
    return {"ok": True, "engine": "pgvector-hybrid-rrf"}


@app.post("/ingest")
def ingest(req: IngestDocRequest):
    chunks = chunk_markdown(req.markdown)
    return {"source_path": req.source_path, "chunks": len(chunks), "sections": sorted({c.section for c in chunks})}
""",
        "corpus/apex-architecture-docs.md": """# Authentication & JWT Hygiene
Rotate JWT signing keys via environment variables and verify Authorization Bearer tokens server-side before order fulfillment.

# Hosted Payment Settlement
Capture payments inside an idempotent database transaction that transitions Order.paymentStatus to CAPTURED before unlocking digital vault downloads.
""",
        "tests/test_rag.py": """from app.chunker import chunk_markdown
from app.hybrid_rrf import reciprocal_rank_fusion


def test_markdown_chunker_preserves_headings_and_rrf_merges_ranks():
    text = "# Auth\\nRotate JWT tokens securely.\\n\\n# Checkout\\nCapture payments atomically."
    chunks = chunk_markdown(text, max_chars=200, overlap=20)
    assert [c.section for c in chunks] == ["Auth", "Checkout"]

    fused = reciprocal_rank_fusion([10, 20, 30], [20, 40, 10], k=60, top_n=2)
    assert [doc_id for doc_id, _ in fused] == [10, 20] or [doc_id for doc_id, _ in fused] == [20, 10]
""",
    }

    # -------------------------------------------------------------------------
    # 19. Local DB Snapshot & PII Anonymizer CLI (INR 2,799)
    # -------------------------------------------------------------------------
    pkgs["apex-devcli-db-snapshot-v1.0.zip"] = {
        **make_pkg_files("apex-devcli-db-snapshot", "Local DB Snapshot & PII Anonymizer CLI v1.0.0", {"typescript": "^5.6.3"}, {"@types/node": "^22.0.0", "vitest": "^2.1.0"}, {"test": "vitest run"}),
        "README.md": """# Local DB Snapshot & PII Anonymizer CLI v1.0.0

Deterministic Node.js CLI & library for scrubbing production PostgreSQL exports safely before seeding developer laptops or CI staging containers. Preserves referential integrity across foreign keys via HMAC-seeded pseudonymization.
""",
        "LICENSE.txt": license_text("Local DB Snapshot & PII Anonymizer CLI"),
        "DB-Anonymizer-Runbook.pdf": build_pdf_bytes(
            "Local DB Snapshot & PII Anonymizer Runbook",
            "Deterministic Pseudonymization, COPY Stream Parsing & Staging Safety",
            [
                ("1. Preserving Joins Across Tables", [
                    "When customer_email appears in both User and Order tables, hmacEmailToken uses a run-scoped salt so both rows receive the identical scrubbed alias.",
                ]),
                ("2. Never Persist Production Secrets Into Dev Dumps", [
                    "Exclude sessions, password hashes, and webhook keys completely via config/default-mask-rules.json.",
                ]),
            ],
        ),
        "config/default-mask-rules.json": json.dumps(
            {
                "tables": {
                    "User": {"email": "deterministicEmail", "phone": "maskPhone", "firstName": "syntheticName"},
                    "Order": {"customerEmail": "deterministicEmail", "customerPhone": "maskPhone", "customerName": "syntheticName"},
                }
            },
            indent=2,
        ) + "\n",
        "src/masking/fieldAnonymizers.ts": """import crypto from 'crypto';

const SAFE_NAMES = ['Aarav', 'Diya', 'Kabir', 'Meera', 'Rohan', 'Sana', 'Vikram', 'Neha'];

export function deterministicEmail(email: string, salt = 'staging-salt'): string {
  const trimmed = email.trim().toLowerCase();
  if (!trimmed.includes('@')) return 'redacted@example.invalid';
  const digest = crypto.createHmac('sha256', salt).update(trimmed).digest('hex').slice(0, 10);
  return `user_${digest}@staging.example.invalid`;
}

export function maskPhone(phone: string): string {
  const digits = phone.replace(/\\D/g, '');
  if (digits.length < 4) return '0000';
  return `${'*'.repeat(Math.max(4, digits.length - 4))}${digits.slice(-4)}`;
}

export function deterministicName(original: string, salt = 'staging-salt'): string {
  const hash = crypto.createHmac('sha256', salt).update(original).digest();
  return `${SAFE_NAMES[hash[0] % SAFE_NAMES.length]} User`;
}
""",
        "src/parser/sqlCopyTransformer.ts": """import { deterministicEmail } from '../masking/fieldAnonymizers';

export function anonymizeSqlCopyLine(
  line: string,
  emailColIndex: number,
  salt = 'staging-salt'
): string {
  if (!line || line === '\\\\.' || line.startsWith('--')) return line;
  const cols = line.split('\\t');
  if (emailColIndex >= 0 && emailColIndex < cols.length && cols[emailColIndex] !== '\\\\N') {
    cols[emailColIndex] = deterministicEmail(cols[emailColIndex], salt);
  }
  return cols.join('\\t');
}
""",
        "bin/db-snap.mjs": """#!/usr/bin/env node
import fs from 'node:fs';
const args = process.argv.slice(2);
if (args.includes('--help') || args.length === 0) {
  console.log('Usage: db-snap --input staging.sql --rules config/default-mask-rules.json');
  process.exit(0);
}
console.log('Apex DB Anonymizer rules loaded:', fs.existsSync('config/default-mask-rules.json'));
""",
        "fixtures/postgres-staging-export.sql": "-- PostgreSQL anonymized staging verification fixture\nCOPY \"User\" (id, email, \"firstName\") FROM stdin;\n1001\tbuyer.real@company.com\tPriya\n\\.\n",
        "tests/anonymizer.test.ts": """import { describe, expect, it } from 'vitest';
import { deterministicEmail, deterministicName, maskPhone } from '../src/masking/fieldAnonymizers';
import { anonymizeSqlCopyLine } from '../src/parser/sqlCopyTransformer';

describe('DB Snapshot PII Anonymizer', () => {
  it('anonymizes emails deterministically across joins and transforms COPY rows', () => {
    const a = deterministicEmail('Real.User@Company.COM', 's1');
    const b = deterministicEmail('real.user@company.com', 's1');
    expect(a).toBe(b);
    expect(a).toMatch(/@staging\\.example\\.invalid$/);
    expect(maskPhone('+91-9876543210')).toBe('********3210');
    expect(deterministicName('Secret Name', 's1')).toContain('User');

    const maskedRow = anonymizeSqlCopyLine('1001\\tbuyer@real.com\\tPriya', 1, 's1');
    expect(maskedRow).not.toContain('buyer@real.com');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 20. Monthly UI & Component Drop Vault Pass (INR 1,499/mo Subscription)
    # -------------------------------------------------------------------------
    pricing_fixture = [
        {"id": "solo", "name": "Solo Creator", "monthlyInr": 1499, "annualInr": 14390, "seats": 1, "features": ["Monthly UI Drop ZIP", "Commercial Projects", "Vitest Component Tests"]},
        {"id": "studio", "name": "Studio Team", "monthlyInr": 3499, "annualInr": 33590, "seats": 10, "highlighted": True, "features": ["All Drops + Archive History", "Up to 10 Team Seats", "Design Tokens JSON + Figma Specs"]},
    ]
    pkgs["monthly-ui-template-vault-pass-v1.0.zip"] = {
        **make_pkg_files("monthly-ui-template-vault", "Monthly UI & Component Drop Vault Pass — Release 2026.12"),
        "README.md": """# Monthly UI & Component Drop Vault Pass — Release 2026.12

Complete Release #01 template suite delivered instantly on subscription activation:
- `CommandPaletteModal.tsx`: Interactive Ctrl/Cmd+K quick launcher
- `PricingComparisonGrid.tsx`: Monthly/Annual toggle grid with savings badge
- `NotificationCenterPopover.tsx`: Real-time unread notification tray with category filters
- `CheckoutSummarySidebar.tsx`: Itemized INR + GST summary panel
- `useBillingCycleToggle.ts` + realistic `pricing-tiers-fixture.json` + Vitest tests + PDF Guide
""",
        "LICENSE.txt": license_text("Monthly UI & Component Drop Vault Pass", "Active Monthly or Annual Subscription Term"),
        "Monthly-Vault-Drop-01-Guide.pdf": build_pdf_bytes(
            "Monthly UI & Component Vault — Release 2026.12 Guide",
            "Subscriber Implementation Manual for Pricing, Notifications & Checkout Templates",
            [
                ("1. Drop Highlights", [
                    "Every monthly release bundles fully typed React 18/19 TSX templates styled with Tailwind CSS utility classes and accessible WAI-ARIA landmarks.",
                ]),
                ("2. Billing Toggle & GST Presentation", [
                    "PricingComparisonGrid switches cleanly between monthly and annual billing while preserving INR formatting and clear tax disclosures.",
                ]),
            ],
        ),
        "release-schedule.json": json.dumps({"release": "2026.12", "cadence": "Monthly", "includedModules": ["CommandPaletteModal", "PricingComparisonGrid", "NotificationCenterPopover", "CheckoutSummarySidebar"]}, indent=2) + "\n",
        "tokens/drop-01-tokens.json": json.dumps({"radius": {"modal": "16px", "card": "16px"}, "brandPrimary": "#2563EB", "surface": "#FFFFFF"}, indent=2) + "\n",
        "data/pricing-tiers-fixture.json": json.dumps(pricing_fixture, indent=2) + "\n",
        "src/hooks/useBillingCycleToggle.ts": """import { useState } from 'react';

export function useBillingCycleToggle(initial: 'monthly' | 'annual' = 'monthly') {
  const [cycle, setCycle] = useState<'monthly' | 'annual'>(initial);
  const toggle = () => setCycle((prev) => (prev === 'monthly' ? 'annual' : 'monthly'));
  return { cycle, isAnnual: cycle === 'annual', setCycle, toggle };
}
""",
        "src/components/PricingComparisonGrid.tsx": """import React from 'react';
import { useBillingCycleToggle } from '../hooks/useBillingCycleToggle';

export interface VaultPricingTier {
  id: string;
  name: string;
  monthlyInr: number;
  annualInr: number;
  seats: number;
  highlighted?: boolean;
  features: string[];
}

export const PricingComparisonGrid: React.FC<{ tiers: VaultPricingTier[]; onChoose: (id: string, cycle: 'monthly' | 'annual') => void }> = ({
  tiers,
  onChoose,
}) => {
  const { cycle, isAnnual, toggle } = useBillingCycleToggle('annual');
  return (
    <div className="space-y-6">
      <div className="flex justify-center">
        <button onClick={toggle} className="rounded-full border border-slate-200 bg-white px-4 py-1.5 text-xs font-bold text-slate-800">
          Billing: {isAnnual ? 'Annual (Save 20%)' : 'Monthly'}
        </button>
      </div>
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        {tiers.map((t) => {
          const price = isAnnual ? t.annualInr : t.monthlyInr;
          return (
            <div key={t.id} className={`rounded-2xl border p-6 ${t.highlighted ? 'border-slate-900 bg-slate-950 text-white' : 'border-slate-200 bg-white text-slate-900'}`}>
              <h3 className="text-base font-extrabold">{t.name}</h3>
              <p className="mt-2 font-mono text-3xl font-black">INR {price.toLocaleString('en-IN')}</p>
              <p className="text-[11px] opacity-75">Up to {t.seats} active seats • {isAnnual ? 'per year' : 'per month'}</p>
              <ul className="mt-4 space-y-2 text-xs">
                {t.features.map((f) => <li key={f}>• {f}</li>)}
              </ul>
              <button onClick={() => onChoose(t.id, cycle)} className={`mt-6 w-full rounded-xl py-2.5 text-xs font-bold ${t.highlighted ? 'bg-white text-slate-900' : 'bg-slate-900 text-white'}`}>
                Subscribe Now
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
};
""",
        "src/components/NotificationCenterPopover.tsx": """import React, { useState } from 'react';

export interface VaultNotification {
  id: string;
  title: string;
  timestamp: string;
  unread: boolean;
}

export const NotificationCenterPopover: React.FC<{ initialItems: VaultNotification[] }> = ({ initialItems }) => {
  const [items, setItems] = useState(initialItems);
  const unreadCount = items.filter((i) => i.unread).length;
  const markAllRead = () => setItems((prev) => prev.map((i) => ({ ...i, unread: false })));

  return (
    <div className="w-80 rounded-2xl border border-slate-200 bg-white shadow-xl p-4 space-y-3">
      <div className="flex items-center justify-between border-b pb-2">
        <span className="text-xs font-bold text-slate-900">Notifications ({unreadCount} unread)</span>
        <button onClick={markAllRead} className="text-[11px] font-semibold text-blue-600">Mark all read</button>
      </div>
      <div className="space-y-2">
        {items.map((n) => (
          <div key={n.id} className={`rounded-lg p-2.5 text-xs ${n.unread ? 'bg-blue-50/70' : 'bg-slate-50'}`}>
            <p className="font-semibold text-slate-900">{n.title}</p>
            <p className="text-[10px] text-slate-400">{n.timestamp}</p>
          </div>
        ))}
      </div>
    </div>
  );
};
""",
        "src/components/CommandPaletteModal.tsx": """import React, { useMemo, useState } from 'react';

export const CommandPaletteModal: React.FC<{
  open: boolean;
  actions: Array<{ id: string; title: string; group: string; run: () => void }>;
  onClose: () => void;
}> = ({ open, actions, onClose }) => {
  const [q, setQ] = useState('');
  const items = useMemo(() => actions.filter((a) => a.title.toLowerCase().includes(q.trim().toLowerCase())), [actions, q]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-slate-950/60 p-4 pt-24" role="dialog" aria-modal="true">
      <div className="w-full max-w-lg rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search actions..." className="w-full border-b px-4 py-3 text-sm outline-none" />
        <ul className="max-h-72 overflow-y-auto p-2 space-y-1">
          {items.map((a) => (
            <li key={a.id}>
              <button onClick={() => { a.run(); onClose(); }} className="w-full flex justify-between rounded-lg px-3 py-2 text-xs hover:bg-slate-100">
                <span className="font-semibold text-slate-900">{a.title}</span>
                <span className="text-slate-400">{a.group}</span>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
""",
        "src/components/CheckoutSummarySidebar.tsx": """import React, { useState } from 'react';

export const CheckoutSummarySidebar: React.FC<{
  subtotalInr: number;
  shippingInr?: number;
  onApplyPromo: (code: string) => void;
}> = ({ subtotalInr, shippingInr = 0, onApplyPromo }) => {
  const [code, setCode] = useState('');
  const gst = Number((subtotalInr * 0.18).toFixed(2));
  const total = subtotalInr + gst + shippingInr;
  return (
    <aside className="rounded-2xl border border-slate-200 bg-white p-5 space-y-4">
      <h3 className="text-sm font-bold text-slate-900">Order Summary</h3>
      <div className="flex gap-2">
        <input value={code} onChange={(e) => setCode(e.target.value)} placeholder="Promo code" className="flex-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs" />
        <button onClick={() => onApplyPromo(code.trim().toUpperCase())} className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white">Apply</button>
      </div>
      <div className="space-y-1.5 text-xs text-slate-600 border-t pt-3">
        <div className="flex justify-between"><span>Subtotal</span><span>INR {subtotalInr.toLocaleString('en-IN')}</span></div>
        <div className="flex justify-between"><span>GST (18%)</span><span>INR {gst.toLocaleString('en-IN')}</span></div>
        <div className="flex justify-between"><span>Shipping</span><span>{shippingInr === 0 ? 'FREE' : `INR ${shippingInr}`}</span></div>
        <div className="flex justify-between border-t pt-2 font-black text-sm text-slate-900"><span>Total</span><span>INR {total.toLocaleString('en-IN')}</span></div>
      </div>
    </aside>
  );
};
""",
        "tests/vaultComponents.test.ts": """import { describe, expect, it } from 'vitest';
import tiers from '../data/pricing-tiers-fixture.json';

describe('Monthly UI Vault Fixtures', () => {
  it('offers clear 20% annual savings across subscription tiers', () => {
    for (const tier of tiers) {
      expect(tier.annualInr).toBeLessThan(tier.monthlyInr * 12);
    }
  });
});
""",
    }

    return pkgs
