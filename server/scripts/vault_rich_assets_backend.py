"""Production backend, DevOps, IaC, database, security, and CLI deliverable builders."""

import json
from vault_rich_assets import make_pkg_files


BACKEND_RICH_PACKAGES: dict[str, dict[str, str]] = {
    "saas-starter-monorepo-master.tar.gz": {
        "package.json": json.dumps(
            {
                "name": "saas-starter-monorepo",
                "version": "3.1.0",
                "private": True,
                "workspaces": ["apps/*", "packages/*"],
                "scripts": {
                    "dev": "npm --workspace=apps/api run dev",
                    "build": "npm --workspaces run build",
                    "test": "vitest run",
                },
                "devDependencies": {"typescript": "^5.6.3", "vitest": "^2.1.0"},
            },
            indent=2,
        )
        + "\n",
        ".env.example": "DATABASE_URL=postgresql://postgres:postgres@localhost:5432/saas_prod\nJWT_SECRET=replace_with_64_char_secret\nREDIS_URL=redis://localhost:6379\n",
        "docker-compose.yml": """services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: saas_prod
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: change_in_local_dev
    ports: ["5432:5432"]
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
""",
        "prisma/schema.prisma": """datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

enum MemberRole {
  OWNER
  ADMIN
  MEMBER
}

model Tenant {
  id        String   @id @default(uuid())
  slug      String   @unique
  name      String
  createdAt DateTime @default(now())
}

model OrderFulfillment {
  id            String   @id @default(uuid())
  orderNumber   String   @unique
  paymentStatus String
  licenseKey    String?
  createdAt     DateTime @default(now())
}
""",
        "apps/api/package.json": json.dumps(
            {
                "name": "@saas/api",
                "version": "3.1.0",
                "dependencies": {"@prisma/client": "^5.22.0", "express": "^4.21.1", "zod": "^3.23.8"},
            },
            indent=2,
        )
        + "\n",
        "apps/api/src/health.ts": """export interface ServiceHealth {
  ok: boolean;
  uptimeSeconds: number;
  timestamp: string;
}

export function buildHealthPayload(uptimeSeconds = process.uptime()): ServiceHealth {
  return {
    ok: true,
    uptimeSeconds: Math.round(uptimeSeconds),
    timestamp: new Date().toISOString(),
  };
}
""",
        "apps/api/src/middleware/rbacGuard.ts": """import type { NextFunction, Request, Response } from 'express';

export type Role = 'OWNER' | 'ADMIN' | 'MEMBER';

export function requireRole(...allowed: Role[]) {
  return (req: Request & { userRole?: Role }, res: Response, next: NextFunction) => {
    if (!req.userRole || !allowed.includes(req.userRole)) {
      return res.status(403).json({ success: false, message: 'Forbidden resource access' });
    }
    return next();
  };
}
""",
        "apps/web/src/AppShell.tsx": """import React from 'react';

export const AppShell: React.FC<{ orgName: string; children: React.ReactNode }> = ({ orgName, children }) => (
  <div className="min-h-screen bg-slate-50 text-slate-900">
    <header className="border-b border-slate-200 bg-white px-6 py-4 flex items-center justify-between">
      <span className="text-sm font-extrabold tracking-tight">{orgName}</span>
      <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-bold text-emerald-700">Production</span>
    </header>
    <main className="mx-auto max-w-6xl p-6">{children}</main>
  </div>
);
""",
        "tests/monorepo.test.ts": """import { describe, expect, it } from 'vitest';
import { buildHealthPayload } from '../apps/api/src/health';

describe('SaaS Monorepo API', () => {
  it('returns structured ISO health check response', () => {
    const res = buildHealthPayload(42);
    expect(res.ok).toBe(true);
    expect(res.uptimeSeconds).toBe(42);
  });
});
""",
    },

    "webhook-queue-worker-starter-v1.4.zip": {
        **make_pkg_files("webhook-queue-worker", "Webhook & Queue Worker Microservice Starter v1.4.0", {"bullmq": "^5.0.0", "ioredis": "^5.4.1"}),
        ".env.example": "REDIS_URL=redis://localhost:6379\nWEBHOOK_SECRET=replace_with_whsec\n",
        "docker-compose.yml": "services:\n  redis:\n    image: redis:7-alpine\n    ports: ['6379:6379']\n",
        "src/webhookVerifier.ts": """import crypto from 'crypto';

export function verifyHmacSignature(payload: string, signatureHex: string, secret: string): boolean {
  if (!payload || !signatureHex || !secret) return false;
  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');
  const a = Buffer.from(signatureHex.trim(), 'hex');
  const b = Buffer.from(expected, 'hex');
  return a.length === b.length && a.length > 0 && crypto.timingSafeEqual(a, b);
}
""",
        "src/idempotencyGuard.ts": """export class EventIdempotencySet {
  private readonly processed = new Map<string, number>();

  constructor(private readonly ttlMs = 3_600_000) {}

  tryAcquire(eventId: string, now = Date.now()): boolean {
    const existing = this.processed.get(eventId);
    if (existing !== undefined && now - existing < this.ttlMs) {
      return false;
    }
    this.processed.set(eventId, now);
    return true;
  }
}
""",
        "src/queueWorker.ts": """import { EventIdempotencySet } from './idempotencyGuard';

export interface WebhookJob {
  eventId: string;
  eventType: string;
  orderId: string;
}

export async function processWebhookJob(
  job: WebhookJob,
  dedupe: EventIdempotencySet,
  fulfill: (orderId: string) => Promise<void>
): Promise<{ status: 'processed' | 'duplicate' }> {
  if (!dedupe.tryAcquire(job.eventId)) {
    return { status: 'duplicate' };
  }
  if (job.eventType === 'payment.succeeded') {
    await fulfill(job.orderId);
  }
  return { status: 'processed' };
}
""",
        "tests/worker.test.ts": """import { describe, expect, it } from 'vitest';
import crypto from 'crypto';
import { verifyHmacSignature } from '../src/webhookVerifier';
import { EventIdempotencySet } from '../src/idempotencyGuard';
import { processWebhookJob } from '../src/queueWorker';

describe('Webhook Queue Worker', () => {
  it('verifies timing-safe HMAC and deduplicates repeated webhook IDs', async () => {
    const secret = 'whsec_test_123';
    const raw = JSON.stringify({ id: 'evt_1', type: 'payment.succeeded' });
    const sig = crypto.createHmac('sha256', secret).update(raw).digest('hex');
    expect(verifyHmacSignature(raw, sig, secret)).toBe(true);

    let count = 0;
    const dedupe = new EventIdempotencySet();
    const job = { eventId: 'evt_1', eventType: 'payment.succeeded', orderId: 'ord_1' };
    await processWebhookJob(job, dedupe, async () => { count++; });
    const second = await processWebhookJob(job, dedupe, async () => { count++; });
    expect(count).toBe(1);
    expect(second.status).toBe('duplicate');
  });
});
""",
    },

    "self-hosted-docs-rag-starter-v1.1.zip": {
        "requirements.txt": "fastapi>=0.115.0\nuvicorn>=0.32.0\npsycopg[binary]>=3.2.0\npytest>=8.3.0\n",
        ".env.example": "DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rag_docs\nEMBEDDING_MODEL=text-embedding-3-small\n",
        "sql/init_pgvector.sql": """CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS doc_chunks (
  id BIGSERIAL PRIMARY KEY,
  source_path TEXT NOT NULL,
  heading TEXT NOT NULL DEFAULT '',
  chunk_index INTEGER NOT NULL,
  content TEXT NOT NULL,
  token_count INTEGER NOT NULL,
  embedding VECTOR(1536) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_doc_chunks_embedding_hnsw
  ON doc_chunks USING hnsw (embedding vector_cosine_ops);
""",
        "app/chunker.py": """from dataclasses import dataclass


@dataclass(frozen=True)
class DocChunk:
    index: int
    content: str
    char_count: int


def chunk_markdown(text: str, max_chars: int = 800, overlap: int = 120) -> list[DocChunk]:
    normalized = text.strip()
    if not normalized:
        return []
    chunks: list[DocChunk] = []
    start = 0
    idx = 0
    while start < len(normalized):
        end = min(len(normalized), start + max_chars)
        slice_text = normalized[start:end].strip()
        if slice_text:
            chunks.append(DocChunk(index=idx, content=slice_text, char_count=len(slice_text)))
            idx += 1
        if end == len(normalized):
            break
        start = max(start + 1, end - overlap)
    return chunks
""",
        "app/main.py": """from fastapi import FastAPI
from pydantic import BaseModel
from app.chunker import chunk_markdown

app = FastAPI(title="Self-Hosted Docs RAG Engine")


class IngestRequest(BaseModel):
    source: str
    markdown: str


@app.post("/ingest")
def ingest_markdown(req: IngestRequest):
    chunks = chunk_markdown(req.markdown)
    return {"source": req.source, "chunk_count": len(chunks)}
""",
        "tests/test_chunker.py": """from app.chunker import chunk_markdown


def test_chunk_markdown_respects_overlap_and_non_empty():
    body = "# Heading\\n\\n" + ("word " * 300)
    chunks = chunk_markdown(body, max_chars=400, overlap=60)
    assert len(chunks) >= 3
    assert all(c.char_count <= 400 for c in chunks)
""",
    },

    "postgres-prisma-admin-portal-v2.0.zip": {
        **make_pkg_files("postgres-prisma-admin-portal", "PostgreSQL & Prisma Internal Admin Portal v2.0.0"),
        "prisma/audit.prisma": """model AuditEvent {
  id         String   @id @default(uuid())
  actorId    String
  actorEmail String
  action     String
  entityType String
  entityId   String
  metadata   Json?
  createdAt  DateTime @default(now())

  @@index([actorId, createdAt])
  @@index([entityType, entityId])
}
""",
        "src/middleware/requireAdminRole.ts": """import type { NextFunction, Request, Response } from 'express';

export function requireAdminRole(req: Request & { user?: { role?: string } }, res: Response, next: NextFunction) {
  if (!req.user || req.user.role !== 'ADMIN') {
    return res.status(403).json({ success: false, message: 'Administrator role required.' });
  }
  return next();
}
""",
        "src/services/csvExporter.ts": """export function sanitizeCsvCell(raw: unknown): string {
  const s = raw === null || raw === undefined ? '' : String(raw);
  const formulaSafe = /^[=+\\-@]/.test(s) ? `'${s}` : s;
  return /[",\\n\\r]/.test(formulaSafe) ? `"${formulaSafe.replace(/"/g, '""')}"` : formulaSafe;
}

export function exportRowsToCsv(rows: Record<string, unknown>[], columns?: string[]): string {
  if (!rows.length) return '';
  const headers = columns || Object.keys(rows[0]);
  const lines = [headers.join(',')];
  for (const row of rows) {
    lines.push(headers.map((col) => sanitizeCsvCell(row[col])).join(','));
  }
  return lines.join('\\n') + '\\n';
}
""",
        "tests/csvExporter.test.ts": """import { describe, expect, it } from 'vitest';
import { exportRowsToCsv, sanitizeCsvCell } from '../src/services/csvExporter';

describe('Admin CSV Exporter', () => {
  it('escapes formula prefixes and quotes embedded commas', () => {
    expect(sanitizeCsvCell('=cmd|calc')).toBe("'=cmd|calc");
    const csv = exportRowsToCsv([{ order: 'APX-1', buyer: 'Ada, Lovelace', total: 4999 }]);
    expect(csv).toContain('"Ada, Lovelace"');
  });
});
""",
    },

    "gst-vat-invoice-pdf-kit-v1.2.zip": {
        **make_pkg_files("gst-vat-invoice-pdf-kit", "GST & VAT PDF Invoice Generator Kit v1.2.0"),
        "src/taxCalculator.ts": """export interface InvoiceLine {
  sku: string;
  title: string;
  unitPriceMinor: number;
  quantity: number;
  taxRatePercent: number;
}

export interface GstBreakup {
  subtotalMinor: number;
  cgstMinor: number;
  sgstMinor: number;
  igstMinor: number;
  totalMinor: number;
}

export function computeGstBreakup(lines: InvoiceLine[], sameState = true): GstBreakup {
  const subtotalMinor = lines.reduce((sum, l) => sum + l.unitPriceMinor * l.quantity, 0);
  const totalTax = lines.reduce(
    (sum, l) => sum + Math.round((l.unitPriceMinor * l.quantity * l.taxRatePercent) / 100),
    0
  );
  const cgstMinor = sameState ? Math.floor(totalTax / 2) : 0;
  const sgstMinor = sameState ? totalTax - cgstMinor : 0;
  const igstMinor = sameState ? 0 : totalTax;
  return { subtotalMinor, cgstMinor, sgstMinor, igstMinor, totalMinor: subtotalMinor + totalTax };
}
""",
        "src/renderInvoiceHtml.ts": """import { computeGstBreakup, type InvoiceLine } from './taxCalculator';

export function renderGstInvoiceHtml(opts: {
  invoiceNumber: string;
  sellerName: string;
  buyerName: string;
  sameState: boolean;
  lines: InvoiceLine[];
}): string {
  const totals = computeGstBreakup(opts.lines, opts.sameState);
  const rows = opts.lines
    .map(
      (l) =>
        `<tr><td>${l.title}</td><td>${l.quantity}</td><td>${(l.unitPriceMinor / 100).toFixed(2)}</td></tr>`
    )
    .join('');
  return `<!doctype html><html><body><h1>Tax Invoice ${opts.invoiceNumber}</h1><p>${opts.sellerName} -> ${opts.buyerName}</p><table>${rows}</table><p>Total: INR ${(totals.totalMinor / 100).toFixed(2)}</p></body></html>`;
}
""",
        "fixtures/gst-intrastate-invoice.json": json.dumps(
            {
                "invoiceNumber": "INV-2026-0042",
                "currency": "INR",
                "sameState": True,
                "lines": [{"sku": "DIG-SAAS-RBAC", "title": "Multi-Tenant SaaS RBAC Starter", "unitPriceMinor": 499900, "quantity": 1, "taxRatePercent": 18}],
            },
            indent=2,
        )
        + "\n",
        "tests/taxCalculator.test.ts": """import { describe, expect, it } from 'vitest';
import { computeGstBreakup } from '../src/taxCalculator';

describe('GST Tax Calculator', () => {
  it('splits CGST+SGST for intrastate and uses IGST for interstate', () => {
    const intra = computeGstBreakup([{ sku: 'A', title: 'Kit', unitPriceMinor: 10000, quantity: 1, taxRatePercent: 18 }], true);
    expect(intra.cgstMinor).toBe(900);
    expect(intra.sgstMinor).toBe(900);
    expect(intra.igstMinor).toBe(0);

    const inter = computeGstBreakup([{ sku: 'A', title: 'Kit', unitPriceMinor: 10000, quantity: 1, taxRatePercent: 18 }], false);
    expect(inter.igstMinor).toBe(1800);
  });
});
""",
    },

    "apex-devcli-db-snapshot-v1.0.zip": {
        **make_pkg_files("apex-devcli-db-snapshot", "Local DB Snapshot & PII Anonymizer CLI v1.0.0"),
        "config/mask-rules.json": json.dumps(
            {"columns": {"email": "maskEmail", "phone": "maskPhone", "customerName": "redactName"}},
            indent=2,
        )
        + "\n",
        "src/maskPii.ts": """export function maskEmail(email: string): string {
  const parts = email.trim().split('@');
  if (parts.length !== 2 || !parts[1]) return '***';
  const local = parts[0];
  const prefix = local.slice(0, Math.min(2, local.length));
  return `${prefix}***@${parts[1].toLowerCase()}`;
}

export function maskPhone(phone: string): string {
  const digits = phone.replace(/\\D/g, '');
  if (digits.length < 4) return '****';
  return `${'*'.repeat(digits.length - 4)}${digits.slice(-4)}`;
}
""",
        "bin/db-snap.mjs": """#!/usr/bin/env node
import fs from 'node:fs';
const args = process.argv.slice(2);
if (args.includes('--help') || args.length === 0) {
  console.log('Usage: db-snap --input <dump.sql> --output <masked.sql>');
  process.exit(0);
}
console.log('Apex DevCLI PII Anonymizer ready:', fs.existsSync(args[1] || ''));
""",
        "tests/maskPii.test.ts": """import { describe, expect, it } from 'vitest';
import { maskEmail, maskPhone } from '../src/maskPii';

describe('PII Anonymizer', () => {
  it('masks email local parts and phone prefixes', () => {
    expect(maskEmail('founder@ApexStore.com')).toBe('fo***@apexstore.com');
    expect(maskPhone('+91 98765 43210')).toBe('********3210');
  });
});
""",
    },

    "webhook-inspector-mock-app-v1.4.zip": {
        **make_pkg_files("webhook-inspector-mock-app", "Webhook Inspector & Local Mock Server Toolkit v1.4.0"),
        "src/signatureSigner.ts": """import crypto from 'crypto';

export function signStandardWebhook(secret: string, webhookId: string, timestampSec: number, rawBody: string): string {
  const b64 = crypto
    .createHmac('sha256', secret)
    .update(`${webhookId}.${timestampSec}.${rawBody}`)
    .digest('base64');
  return `v1,${b64}`;
}
""",
        "src/mockServer.ts": """import http from 'http';

export interface CapturedWebhook {
  receivedAt: string;
  path: string;
  headers: http.IncomingHttpHeaders;
  body: string;
}

export function createInspectorServer(store: CapturedWebhook[]) {
  return http.createServer((req, res) => {
    const chunks: Buffer[] = [];
    req.on('data', (c: Buffer) => chunks.push(c));
    req.on('end', () => {
      const body = Buffer.concat(chunks).toString('utf8');
      store.push({ receivedAt: new Date().toISOString(), path: req.url || '/', headers: req.headers, body });
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ received: true, capturedCount: store.length }));
    });
  });
}
""",
        "fixtures/payment-succeeded.json": json.dumps(
            {"type": "payment.succeeded", "data": {"id": "pay_tx_9001", "status": "paid", "metadata": {"order_id": "ord_101"}}},
            indent=2,
        )
        + "\n",
        "tests/mockServer.test.ts": """import { describe, expect, it } from 'vitest';
import { signStandardWebhook } from '../src/signatureSigner';

describe('Webhook Signer', () => {
  it('emits v1 base64 Standard Webhooks header format', () => {
    const header = signStandardWebhook('whsec_local', 'msg_1', 1734240000, '{}');
    expect(header.startsWith('v1,')).toBe(true);
    expect(header.length).toBeGreaterThan(20);
  });
});
""",
    },

    "pg-audit-triggers-v1.2.zip": {
        "migrations/001_audit_schema.sql": """CREATE SCHEMA IF NOT EXISTS audit;

CREATE TABLE IF NOT EXISTS audit.events (
  id BIGSERIAL PRIMARY KEY,
  table_name TEXT NOT NULL,
  operation TEXT NOT NULL CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
  actor_id TEXT,
  row_pk TEXT,
  old_row JSONB,
  new_row JSONB,
  occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_events_table_time
  ON audit.events (table_name, occurred_at DESC);
""",
        "migrations/002_audit_trigger_fn.sql": """CREATE OR REPLACE FUNCTION audit.record_row_change()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
  v_actor TEXT := NULLIF(current_setting('app.current_actor_id', true), '');
BEGIN
  IF (TG_OP = 'DELETE') THEN
    INSERT INTO audit.events (table_name, operation, actor_id, row_pk, old_row)
    VALUES (TG_TABLE_NAME, TG_OP, v_actor, OLD.id::TEXT, to_jsonb(OLD));
    RETURN OLD;
  ELSIF (TG_OP = 'UPDATE') THEN
    INSERT INTO audit.events (table_name, operation, actor_id, row_pk, old_row, new_row)
    VALUES (TG_TABLE_NAME, TG_OP, v_actor, NEW.id::TEXT, to_jsonb(OLD), to_jsonb(NEW));
    RETURN NEW;
  ELSE
    INSERT INTO audit.events (table_name, operation, actor_id, row_pk, new_row)
    VALUES (TG_TABLE_NAME, TG_OP, v_actor, NEW.id::TEXT, to_jsonb(NEW));
    RETURN NEW;
  END IF;
END;
$$;
""",
        "migrations/003_soft_delete_views.sql": """-- Example soft-delete view excluding archived rows
-- Replace orders_source with your target table containing deleted_at TIMESTAMPTZ
CREATE OR REPLACE VIEW public.active_audit_summary AS
SELECT table_name, operation, COUNT(*) AS total_events, MAX(occurred_at) AS last_event_at
FROM audit.events
GROUP BY table_name, operation;
""",
        "scripts/verify_audit.sql": "SELECT table_name, operation, occurred_at FROM audit.events ORDER BY id DESC LIMIT 50;\n",
    },

    "express-rate-limiter-v1.0.zip": {
        **make_pkg_files("express-rate-limiter", "Express + Redis Sliding-Window Rate Limiter Pack v1.0.0", {"express": "^4.21.1", "ioredis": "^5.4.1"}),
        "lua/sliding_window.lua": """-- Atomic Redis sliding-window rate limiter using sorted set timestamps
local key = KEYS[1]
local now_ms = tonumber(ARGV[1])
local window_ms = tonumber(ARGV[2])
local max_requests = tonumber(ARGV[3])
local member = ARGV[4]

redis.call('ZREMRANGEBYSCORE', key, '-inf', now_ms - window_ms)
local current = redis.call('ZCARD', key)
if current >= max_requests then
  return { 0, max_requests - current }
end
redis.call('ZADD', key, now_ms, member)
redis.call('PEXPIRE', key, window_ms)
return { 1, max_requests - current - 1 }
""",
        "src/rateLimitMiddleware.ts": """export interface RateLimitDecision {
  allowed: boolean;
  remaining: number;
  retryAfterSeconds: number;
}

export class InMemorySlidingLimiter {
  private readonly buckets = new Map<string, number[]>();

  check(key: string, maxRequests: number, windowMs: number, nowMs = Date.now()): RateLimitDecision {
    const cutoff = nowMs - windowMs;
    const recent = (this.buckets.get(key) || []).filter((ts) => ts > cutoff);
    if (recent.length >= maxRequests) {
      const oldest = recent[0];
      const retryAfterSeconds = Math.max(1, Math.ceil((oldest + windowMs - nowMs) / 1000));
      this.buckets.set(key, recent);
      return { allowed: false, remaining: 0, retryAfterSeconds };
    }
    recent.push(nowMs);
    this.buckets.set(key, recent);
    return { allowed: true, remaining: maxRequests - recent.length, retryAfterSeconds: 0 };
  }
}
""",
        "tests/rateLimiter.test.ts": """import { describe, expect, it } from 'vitest';
import { InMemorySlidingLimiter } from '../src/rateLimitMiddleware';

describe('Sliding-Window Limiter', () => {
  it('blocks requests exceeding threshold inside window and resets afterwards', () => {
    const limiter = new InMemorySlidingLimiter();
    expect(limiter.check('ip:1', 2, 1000, 100).allowed).toBe(true);
    expect(limiter.check('ip:1', 2, 1000, 200).allowed).toBe(true);
    const blocked = limiter.check('ip:1', 2, 1000, 300);
    expect(blocked.allowed).toBe(false);
    expect(limiter.check('ip:1', 2, 1000, 1200).allowed).toBe(true);
  });
});
""",
    },

    "graphql-pothos-starter-v1.1.zip": {
        **make_pkg_files("graphql-pothos-starter", "GraphQL Pothos + Prisma Type-Safe API Starter v1.1.0", {"@pothos/core": "^4.0.0", "graphql": "^16.9.0"}),
        "src/pagination.ts": """export interface CursorPage<T> {
  edges: Array<{ cursor: string; node: T }>;
  pageInfo: { hasNextPage: boolean; endCursor: string | null };
}

export function encodeOffsetCursor(offset: number): string {
  return Buffer.from(`offset:${Math.max(0, offset)}`, 'utf8').toString('base64url');
}

export function decodeOffsetCursor(cursor?: string | null): number {
  if (!cursor) return 0;
  const decoded = Buffer.from(cursor, 'base64url').toString('utf8');
  const match = /^offset:(\\d+)$/.exec(decoded);
  return match ? parseInt(match[1], 10) : 0;
}

export function buildCursorConnection<T>(rows: T[], offset: number, limit: number): CursorPage<T> {
  const hasNextPage = rows.length > limit;
  const sliced = hasNextPage ? rows.slice(0, limit) : rows;
  const edges = sliced.map((node, idx) => ({
    cursor: encodeOffsetCursor(offset + idx + 1),
    node,
  }));
  return {
    edges,
    pageInfo: { hasNextPage, endCursor: edges.length ? edges[edges.length - 1].cursor : null },
  };
}
""",
        "src/schemaConfig.ts": """export interface GraphQLContext {
  userId?: string;
  role?: 'USER' | 'ADMIN';
  requestId: string;
}

export const DEFAULT_PAGE_LIMIT = 20;
export const MAX_PAGE_LIMIT = 100;
""",
        "tests/pagination.test.ts": """import { describe, expect, it } from 'vitest';
import { buildCursorConnection, decodeOffsetCursor, encodeOffsetCursor } from '../src/pagination';

describe('GraphQL Cursor Pagination', () => {
  it('round-trips cursors and slices N+1 fetch rows accurately', () => {
    const c = encodeOffsetCursor(15);
    expect(decodeOffsetCursor(c)).toBe(15);
    const page = buildCursorConnection(['a', 'b', 'c'], 0, 2);
    expect(page.edges.length).toBe(2);
    expect(page.pageInfo.hasNextPage).toBe(true);
  });
});
""",
    },

    "sse-progress-engine-v1.0.zip": {
        **make_pkg_files("sse-progress-engine", "Server-Sent Events (SSE) Real-Time Progress Engine v1.0.0"),
        "src/sseStream.ts": """import type { Response } from 'express';

export function formatSseEvent(event: string, data: unknown, id?: string): string {
  const lines: string[] = [];
  if (id) lines.push(`id: ${id}`);
  lines.push(`event: ${event}`);
  lines.push(`data: ${JSON.stringify(data)}`);
  return `${lines.join('\\n')}\\n\\n`;
}

export function initSseResponse(res: Response): void {
  res.setHeader('Content-Type', 'text/event-stream; charset=utf-8');
  res.setHeader('Cache-Control', 'no-cache, no-transform');
  res.setHeader('Connection', 'keep-alive');
  res.flushHeaders?.();
}
""",
        "src/progressRegistry.ts": """export interface JobProgress {
  jobId: string;
  percent: number;
  stage: string;
  done: boolean;
}

export class JobProgressRegistry {
  private readonly states = new Map<string, JobProgress>();

  update(progress: JobProgress): void {
    this.states.set(progress.jobId, { ...progress, percent: Math.min(100, Math.max(0, progress.percent)) });
  }

  get(jobId: string): JobProgress | null {
    return this.states.get(jobId) || null;
  }
}
""",
        "tests/sseStream.test.ts": """import { describe, expect, it } from 'vitest';
import { formatSseEvent } from '../src/sseStream';

describe('SSE Event Formatter', () => {
  it('formats standard double-newline terminated event frames', () => {
    const frame = formatSseEvent('progress', { percent: 80 }, 'evt-80');
    expect(frame).toBe('id: evt-80\\nevent: progress\\ndata: {"percent":80}\\n\\n');
  });
});
""",
    },

    "cf-worker-signed-proxy-v1.1.zip": {
        **make_pkg_files("cf-worker-signed-proxy", "Cloudflare Worker Edge Redirect & Signed URL Proxy v1.1.0"),
        "wrangler.toml": """name = "apex-signed-download-proxy"
main = "src/worker.ts"
compatibility_date = "2026-01-01"
""",
        "src/signing.ts": """export async function signUrlToken(secret: string, key: string, expiresAtSec: number): Promise<string> {
  const enc = new TextEncoder();
  const cryptoKey = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const mac = await crypto.subtle.sign('HMAC', cryptoKey, enc.encode(`${key}:${expiresAtSec}`));
  return Array.from(new Uint8Array(mac)).map((b) => b.toString(16).padStart(2, '0')).join('');
}

export function isExpiredEpoch(expiresAtSec: number, nowSec = Math.floor(Date.now() / 1000)): boolean {
  return nowSec > expiresAtSec;
}
""",
        "src/worker.ts": """import { isExpiredEpoch, signUrlToken } from './signing';

export interface Env {
  SIGNING_SECRET: string;
  ORIGIN_BASE: string;
}

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const url = new URL(req.url);
    const key = url.searchParams.get('key') || '';
    const exp = parseInt(url.searchParams.get('exp') || '0', 10);
    const sig = url.searchParams.get('sig') || '';
    if (!key || !exp || !sig || isExpiredEpoch(exp)) {
      return new Response('Expired or missing download signature', { status: 403 });
    }
    const expected = await signUrlToken(env.SIGNING_SECRET, key, exp);
    if (sig !== expected) {
      return new Response('Invalid signature', { status: 403 });
    }
    return fetch(`${env.ORIGIN_BASE}/${encodeURIComponent(key)}`);
  },
};
""",
        "tests/signing.test.ts": """import { describe, expect, it } from 'vitest';
import { isExpiredEpoch, signUrlToken } from '../src/signing';

describe('Signed URL Edge Token', () => {
  it('validates expiry and deterministic HMAC digest', async () => {
    expect(isExpiredEpoch(1000, 1001)).toBe(true);
    const sig = await signUrlToken('secret', 'vault/kit.zip', 1900000000);
    expect(sig).toHaveLength(64);
  });
});
""",
    },

    "streaming-csv-exporter-v1.0.zip": {
        **make_pkg_files("streaming-csv-exporter", "CSV & Excel Streaming Exporter for Large Catalogs v1.0.0"),
        "src/csvEscape.ts": """export function escapeCsvCell(value: unknown): string {
  const s = value === null || value === undefined ? '' : String(value);
  const formulaSafe = /^[=+\\-@\\t\\r]/.test(s) ? `'${s}` : s;
  return /[",\\n\\r]/.test(formulaSafe) ? `"${formulaSafe.replace(/"/g, '""')}"` : formulaSafe;
}

export async function* generateCsvChunks<T extends Record<string, unknown>>(
  columns: string[],
  fetchBatch: (cursor?: string) => Promise<{ rows: T[]; nextCursor?: string }>
): AsyncGenerator<string> {
  yield `${columns.map(escapeCsvCell).join(',')}\\n`;
  let cursor: string | undefined;
  do {
    const batch = await fetchBatch(cursor);
    for (const row of batch.rows) {
      yield `${columns.map((c) => escapeCsvCell(row[c])).join(',')}\\n`;
    }
    cursor = batch.nextCursor;
  } while (cursor);
}
""",
        "tests/csvEscape.test.ts": """import { describe, expect, it } from 'vitest';
import { generateCsvChunks, escapeCsvCell } from '../src/csvEscape';

describe('Streaming CSV Exporter', () => {
  it('streams multi-page cursor batches without loading entire dataset', async () => {
    expect(escapeCsvCell('a,b')).toBe('"a,b"');
    let out = '';
    for await (const chunk of generateCsvChunks(['sku', 'price'], async (c) =>
      !c ? { rows: [{ sku: 'A1', price: 100 }], nextCursor: '2' } : { rows: [{ sku: 'A2', price: 200 }] }
    )) {
      out += chunk;
    }
    expect(out.trim().split('\\n')).toHaveLength(3);
  });
});
""",
    },

    "fastapi-job-queue-v1.2.zip": {
        "requirements.txt": "fastapi>=0.115.0\nuvicorn>=0.32.0\npydantic>=2.9.0\npytest>=8.3.0\n",
        ".env.example": "QUEUE_MAX_RETRIES=3\nWORKER_CONCURRENCY=4\n",
        "app/worker.py": """from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class BackgroundJob:
    job_id: str
    task_name: str
    attempts: int = 0
    max_attempts: int = 3
    status: str = "queued"
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


async def execute_with_retry(job: BackgroundJob, handler) -> BackgroundJob:
    while job.attempts < job.max_attempts:
        job.attempts += 1
        try:
            await handler(job)
            job.status = "completed"
            return job
        except Exception:
            if job.attempts >= job.max_attempts:
                job.status = "dead_letter"
                return job
    return job
""",
        "app/main.py": """from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="FastAPI Background Queue Blueprint")


class EnqueuePayload(BaseModel):
    task_name: str
    reference_id: str


@app.post("/jobs")
def enqueue(payload: EnqueuePayload):
    return {"accepted": True, "task_name": payload.task_name, "reference_id": payload.reference_id}
""",
        "tests/test_worker.py": """import asyncio
from app.worker import BackgroundJob, execute_with_retry


def test_retry_transitions_to_completed_after_transient_error():
    calls = 0

    async def flaky(_job):
        nonlocal calls
        calls += 1
        if calls < 2:
            raise RuntimeError("transient")

    res = asyncio.run(execute_with_retry(BackgroundJob("j1", "sync_order"), flaky))
    assert res.status == "completed"
    assert res.attempts == 2
""",
    },

    "docker-node-vite-pack-v1.1.zip": {
        "Dockerfile": """# Multi-stage Node 22 + Vite + TypeScript production build
FROM node:22-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci

FROM node:22-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/dist ./dist
RUN npm ci --omit=dev && addgroup -S app && adduser -S app -G app
USER app
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s CMD node -e "fetch('http://127.0.0.1:5000/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "dist/index.js"]
""",
        ".dockerignore": "node_modules\ndist\n.env\n.git\ncoverage\n",
        "nginx/spa.conf": """server {
  listen 80;
  root /usr/share/nginx/html;
  location /assets/ {
    expires 1y;
    add_header Cache-Control "public, immutable";
  }
  location / {
    try_files $uri $uri/ /index.html;
  }
}
""",
        "docker-compose.prod.yml": """services:
  api:
    build: .
    environment:
      NODE_ENV: production
      PORT: "5000"
    ports: ["5000:5000"]
    restart: unless-stopped
""",
    },

    "i18n-currency-kit-v1.0.zip": {
        **make_pkg_files("i18n-currency-kit", "Internationalization Currency & Locale Formatter Kit v1.0.0"),
        "src/formatCurrency.ts": """export type SupportedCurrency = 'INR' | 'USD' | 'EUR' | 'GBP';

const DEFAULT_LOCALE: Record<SupportedCurrency, string> = {
  INR: 'en-IN',
  USD: 'en-US',
  EUR: 'de-DE',
  GBP: 'en-GB',
};

export function formatMoney(amountMajor: number, currency: SupportedCurrency = 'INR', locale?: string): string {
  return new Intl.NumberFormat(locale || DEFAULT_LOCALE[currency], {
    style: 'currency',
    currency,
    maximumFractionDigits: currency === 'INR' ? 0 : 2,
  }).format(amountMajor);
}

export function convertInrToTarget(amountInr: number, ratePerUnit: number, minAmount = 1): number {
  return Number(Math.max(minAmount, amountInr / ratePerUnit).toFixed(2));
}
""",
        "tests/formatCurrency.test.ts": """import { describe, expect, it } from 'vitest';
import { convertInrToTarget, formatMoney } from '../src/formatCurrency';

describe('Currency Kit', () => {
  it('formats INR/USD cleanly and applies conversion floor', () => {
    expect(formatMoney(4999, 'INR')).toContain('4,999');
    expect(convertInrToTarget(850, 85)).toBe(10);
    expect(convertInrToTarget(10, 85, 1)).toBe(1);
  });
});
""",
    },

    "gh-actions-cicd-pack-v2.0.zip": {
        ".github/workflows/ci.yml": """name: CI Verification
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
          cache: "npm"
      - run: npm ci
      - run: npm run build
      - run: npm test
""",
        ".github/workflows/release-artifacts.yml": """name: Release Verification
on:
  push:
    tags: ["v*"]
jobs:
  package:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
      - run: npm ci && npm run build
""",
        "scripts/verify-env-contract.mjs": """const required = ['DATABASE_URL', 'JWT_SECRET', 'CLIENT_URL'];
const missing = required.filter((k) => !process.env[k]?.trim());
if (missing.length) {
  console.error('Missing required runtime environment variables:', missing.join(', '));
  process.exit(1);
}
console.log('Environment contract verified cleanly.');
""",
    },

    "otel-tracing-starter-v1.0.zip": {
        **make_pkg_files("otel-tracing-starter", "OpenTelemetry Express & Postgres Tracing Starter v1.0.0"),
        "otel-collector-config.yaml": """receivers:
  otlp:
    protocols:
      http:
        endpoint: 0.0.0.0:4318
processors:
  batch:
    timeout: 5s
exporters:
  logging:
    verbosity: normal
service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [batch]
      exporters: [logging]
""",
        "src/tracing.ts": """export interface OtelConfig {
  serviceName: string;
  environment: string;
  sampleRate: number;
}

export const defaultOtelConfig: OtelConfig = {
  serviceName: 'apexstore-api',
  environment: process.env.NODE_ENV || 'development',
  sampleRate: Number(process.env.OTEL_SAMPLE_RATE || '0.25'),
};

export function createSpanMetadata(route: string, orderId?: string) {
  return {
    'http.route': route,
    'service.name': defaultOtelConfig.serviceName,
    ...(orderId ? { 'apex.order_id': orderId } : {}),
  };
}
""",
        "tests/traceContext.test.ts": """import { describe, expect, it } from 'vitest';
import { createSpanMetadata, defaultOtelConfig } from '../src/tracing';

describe('OpenTelemetry Context', () => {
  it('builds structured span attributes without sensitive values', () => {
    expect(defaultOtelConfig.serviceName).toBe('apexstore-api');
    expect(createSpanMetadata('/api/orders/1', 'ord-1')['apex.order_id']).toBe('ord-1');
  });
});
""",
    },

    "pg-query-tuning-v1.1.zip": {
        "queries/01_slow_queries.sql": """SELECT
  calls,
  ROUND(total_exec_time::numeric, 2) AS total_ms,
  ROUND(mean_exec_time::numeric, 2) AS mean_ms,
  rows,
  LEFT(query, 180) AS query_snippet
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 25;
""",
        "queries/02_unused_indexes.sql": """SELECT
  schemaname,
  relname AS table_name,
  indexrelname AS index_name,
  idx_scan,
  pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
FROM pg_stat_user_indexes
WHERE idx_scan = 0
ORDER BY pg_relation_size(indexrelid) DESC;
""",
        "queries/03_seq_scan_hotspots.sql": """SELECT
  relname AS table_name,
  seq_scan,
  idx_scan,
  n_live_tup
FROM pg_stat_user_tables
WHERE seq_scan > 100 AND n_live_tup > 10000
ORDER BY seq_scan DESC;
""",
    },

    "owasp-prelaunch-audit-v1.2.zip": {
        **make_pkg_files("owasp-prelaunch-audit", "Defensive OWASP Web App Pre-Launch Audit CLI v1.2.0"),
        "rules/required-headers.json": json.dumps(
            {
                "required": [
                    "strict-transport-security",
                    "x-content-type-options",
                    "x-frame-options",
                    "referrer-policy",
                ]
            },
            indent=2,
        )
        + "\n",
        "scripts/check_headers.mjs": """export function evaluateResponseHeaders(headersObj) {
  const normalized = Object.fromEntries(Object.entries(headersObj).map(([k, v]) => [k.toLowerCase(), String(v)]));
  const findings = [];
  if (!normalized['strict-transport-security']) findings.push('Missing HSTS header');
  if (normalized['x-content-type-options'] !== 'nosniff') findings.push('Expected X-Content-Type-Options: nosniff');
  if (!normalized['content-security-policy']) findings.push('Missing Content-Security-Policy header');
  return { passed: findings.length === 0, findings };
}
""",
        "tests/headers.test.ts": """import { describe, expect, it } from 'vitest';
import { evaluateResponseHeaders } from '../scripts/check_headers.mjs';

describe('OWASP Header Checker', () => {
  it('flags missing security headers cleanly', () => {
    const fail = evaluateResponseHeaders({ 'x-content-type-options': 'nosniff' });
    expect(fail.passed).toBe(false);
    const pass = evaluateResponseHeaders({
      'strict-transport-security': 'max-age=31536000',
      'x-content-type-options': 'nosniff',
      'content-security-policy': "default-src 'self'",
    });
    expect(pass.passed).toBe(true);
  });
});
""",
    },

    "json-zod-contract-kit-v1.0.zip": {
        **make_pkg_files("json-zod-contract-kit", "JSON-to-TypeScript & Zod Contract Generator Kit v1.0.0", {"zod": "^3.23.8"}),
        "src/apiEnvelope.ts": """import { z } from 'zod';

export type ApiEnvelope<T> = { success: true; data: T } | { success: false; message: string; code?: string };

export const paginationMetaSchema = z.object({
  page: z.number().int().positive(),
  limit: z.number().int().positive().max(200),
  total: z.number().int().nonnegative(),
  totalPages: z.number().int().nonnegative(),
});

export function envelopeSchema<T extends z.ZodTypeAny>(dataSchema: T) {
  return z.union([
    z.object({ success: z.literal(true), data: dataSchema }),
    z.object({ success: z.literal(false), message: z.string(), code: z.string().optional() }),
  ]);
}
""",
        "tests/contracts.test.ts": """import { describe, expect, it } from 'vitest';
import { z } from 'zod';
import { envelopeSchema } from '../src/apiEnvelope';

describe('Zod API Envelope Contract', () => {
  it('validates both success and error response shapes', () => {
    const schema = envelopeSchema(z.object({ orderId: z.string() }));
    expect(schema.safeParse({ success: true, data: { orderId: '123' } }).success).toBe(true);
    expect(schema.safeParse({ success: false, message: 'Bad input' }).success).toBe(true);
  });
});
""",
    },

    "logger-pii-redactor-v1.1.zip": {
        **make_pkg_files("logger-pii-redactor", "Structured App Logger & PII Redactor Middleware v1.1.0"),
        "src/redactPii.ts": """const SENSITIVE_KEYS = new Set(['password', 'token', 'secret', 'authorization', 'apikey', 'whop_api_key', 'database_url']);

export function maskEmail(email: string): string {
  const [u, d] = email.split('@');
  return d ? `${u.slice(0, 2)}***@${d}` : '***';
}

export function redactObject<T>(input: T): T {
  if (Array.isArray(input)) {
    return input.map((item) => redactObject(item)) as unknown as T;
  }
  if (input && typeof input === 'object') {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(input as Record<string, unknown>)) {
      const lower = k.toLowerCase();
      if (SENSITIVE_KEYS.has(lower) || lower.includes('secret') || lower.includes('password')) {
        out[k] = '[REDACTED]';
      } else if (lower === 'email' && typeof v === 'string') {
        out[k] = maskEmail(v);
      } else {
        out[k] = redactObject(v);
      }
    }
    return out as T;
  }
  return input;
}
""",
        "tests/redactPii.test.ts": """import { describe, expect, it } from 'vitest';
import { redactObject } from '../src/redactPii';

describe('Structured Log PII Redactor', () => {
  it('redacts secrets recursively and masks customer emails', () => {
    const clean = redactObject({ email: 'buyer@example.com', auth: { token: 'jwt-123', webhookSecret: 'whsec_1' } });
    expect(clean.email).toBe('bu***@example.com');
    expect(clean.auth.token).toBe('[REDACTED]');
    expect(clean.auth.webhookSecret).toBe('[REDACTED]');
  });
});
""",
    },

    "nginx-hardened-pack-v1.0.zip": {
        "nginx/security.conf": """add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
server_tokens off;
""",
        "nginx/rate-limit.conf": """limit_req_zone $binary_remote_addr zone=api_limit:10m rate=20r/s;
limit_req_zone $binary_remote_addr zone=checkout_limit:10m rate=5r/s;
""",
        "nginx/site-production.conf": """server {
  listen 443 ssl http2;
  server_name store.example.com;

  include /etc/nginx/snippets/security.conf;
  client_max_body_size 2m;

  location /api/ {
    limit_req zone=api_limit burst=40 nodelay;
    proxy_pass http://127.0.0.1:5000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
""",
        "scripts/smoke-check.sh": "#!/usr/bin/env sh\nnginx -t\n",
    },

    "turborepo-workspace-starter-v1.3.zip": {
        "package.json": json.dumps(
            {
                "name": "apex-turborepo-starter",
                "private": True,
                "packageManager": "pnpm@9.12.0",
                "scripts": {"build": "turbo run build", "test": "turbo run test", "typecheck": "turbo run typecheck"},
                "devDependencies": {"turbo": "^2.3.0", "typescript": "^5.6.3"},
            },
            indent=2,
        )
        + "\n",
        "pnpm-workspace.yaml": "packages:\n  - 'apps/*'\n  - 'packages/*'\n",
        "turbo.json": json.dumps(
            {
                "$schema": "https://turbo.build/schema.json",
                "tasks": {
                    "build": {"dependsOn": ["^build"], "outputs": ["dist/**", ".next/**"]},
                    "typecheck": {"dependsOn": ["^typecheck"]},
                    "test": {"dependsOn": ["^build"]},
                },
            },
            indent=2,
        )
        + "\n",
        "packages/shared-types/src/index.ts": """export type OrderPaymentStatus = 'PENDING' | 'CAPTURED' | 'FAILED' | 'REFUNDED';

export interface DigitalDownloadContract {
  token: string;
  version: string;
  fileSize: string;
  expiresAtIso: string;
}
""",
        "apps/api/package.json": json.dumps({"name": "@workspace/api", "version": "1.0.0", "dependencies": {"@workspace/shared-types": "workspace:*"}}, indent=2) + "\n",
        "apps/web/package.json": json.dumps({"name": "@workspace/web", "version": "1.0.0", "dependencies": {"@workspace/shared-types": "workspace:*"}}, indent=2) + "\n",
    },

    "freelancer-agency-notion-os-v3.0.zip": {
        "templates/01-Discovery-Brief.md": """# Client Project Discovery Brief

- **Client Organization**: [Organization Name]
- **Project Objective**: Launch verified production storefront with automated fulfillment
- **Target Go-Live Window**: [YYYY-MM-DD]
- **Key Deliverables**: Storefront UI, Database Schema, Hosted Checkout Integration, Smoke Tests
""",
        "templates/02-Client-Onboarding-Checklist.md": """# Client Onboarding Checklist

1. [ ] Confirm repository permissions and staging deployment branch
2. [ ] Provision managed PostgreSQL database and verify migration history
3. [ ] Configure hosted checkout keys and webhook signing secrets in production environment
4. [ ] Approve production branding assets and domain TLS certificate
""",
        "templates/03-Handover-Runbook.md": """# Production Handover Runbook

1. Verify `/api/health` returns HTTP 200 with zero failed dependencies.
2. Confirm zero demo orders or test credentials remain in production database.
3. Verify webhook endpoint delivery logs return HTTP 200 on live payment settlement.
""",
        "data/Milestone-Tracker.csv": """Phase,Milestone,Owner,TargetDay,ExitCriteria
01,Architecture & Schema Sign-Off,Engineering Lead,3,Prisma schema and API contract approved
02,Checkout & Digital Vault Build,Full-Stack Team,12,End-to-end payment redirect and ZIP delivery passing tests
03,Production Cutover & Audit,Operations Lead,16,Live SSL check and clean revenue counter confirmed
""",
        "data/Retainer-Capacity-Planner.csv": """Role,WeeklyHoursAllocated,FocusArea
Principal Engineer,15,Backend API & Security Review
Product Designer,10,UI Kit Tokens & Responsive Polish
QA Automation,8,Checkout Flow & E2E Verification
""",
    },
}
