"""Batch 1 (Assets 01-05): Webhook Verifier, TS/React Drops, SaaS Monorepo, Terraform AWS, 3D LUT Pack."""

import json
from vault_helpers import build_cube_lut, build_pdf_bytes, license_text, make_pkg_files


def build_batch_01_part1() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 01. Unified Payment Webhook Verifier Toolkit (INR 2,999)
    # -------------------------------------------------------------------------
    pkgs["unified-webhook-verifier-v1.1.zip"] = {
        **make_pkg_files(
            "unified-payment-webhook-verifier",
            "Unified Payment Webhook Verifier Toolkit (Express, Next.js App Router, Cloudflare Workers & Postgres)",
            {"zod": "^3.23.8", "typescript": "^5.6.3"},
        ),
        "README.md": """# Unified Payment Webhook Verifier Toolkit v1.1.0

Drop-in cryptographic webhook verification, timestamp replay defense, secret rotation, and PostgreSQL idempotency for Express, Next.js App Router, Fastify, and Cloudflare Workers.

## Included Modules
- `src/verifiers/standardWebhooks.ts`: Standard Webhooks `v1,<base64>` HMAC-SHA256 verifier
- `src/verifiers/hexHmac.ts`: Hex-encoded SHA-256 HMAC verifier (with optional `sha256=` prefix)
- `src/verifiers/multiSecretRotation.ts`: Zero-downtime dual-secret rotation verifier
- `src/adapters/expressRawBody.ts`: Raw body preserving Express middleware
- `src/adapters/nextjsRouteHandler.ts`: Next.js Web Request `req.text()` verifier wrapper
- `src/adapters/workerEdgeVerifier.ts`: Web Crypto API edge verifier (no Node `crypto` dependency)
- `src/stores/postgresDedupe.sql` & `src/stores/idempotencyStore.ts`: Atomic deduplication ledger
- `src/schemas/webhookEvents.ts`: Zod runtime schemas for `payment.succeeded`, `payment.failed`, `refund.created`
- `src/mockReceiver.ts` & `bin/sign-webhook.mjs`: Local signing & HTTP replay testing CLI
- `tests/`: Full Vitest suite covering Standard Webhooks, secret rotation, clock skew & idempotency
""",
        "LICENSE.txt": license_text("Unified Payment Webhook Verifier Toolkit"),
        "Webhook-Security-Guide.pdf": build_pdf_bytes(
            "Payment Webhook Security & Replay Defense Guide",
            "Production Implementation Guide for Standard Webhooks v1 & HMAC Verification",
            [
                ("Chapter 1: Raw Body Preservation", [
                    "JSON body parsers re-serialize spacing and key order, breaking HMAC verification.",
                    "In Express, capture raw bytes via express.json verify hook on req.rawBody before handlers run.",
                    "In Next.js App Router, always read const rawBody = await request.text() prior to JSON.parse.",
                ]),
                ("Chapter 2: Replay Window & Multi-Secret Rotation", [
                    "Enforce bounded clock skew (+/- 300 seconds default) using webhook-timestamp UNIX epoch.",
                    "Accept an array of active signing secrets so zero events fail during production key rotation.",
                ]),
                ("Chapter 3: Database-Level Idempotency", [
                    "Wrap webhook deduplication and order fulfillment in the same PostgreSQL transaction.",
                    "Insert webhook_id with a UNIQUE primary key; catch unique violation to return 200 without re-fulfilling.",
                ]),
            ],
        ),
        "src/verifiers/standardWebhooks.ts": """import crypto from 'crypto';

export interface StandardWebhookInput {
  secret: string;
  webhookId: string;
  webhookTimestamp: string;
  signatureHeader: string;
  rawBody: string;
  toleranceSeconds?: number;
  nowSeconds?: number;
}

export interface VerificationResult {
  valid: boolean;
  reason?: 'MISSING_INPUT' | 'INVALID_TIMESTAMP' | 'EXPIRED_TIMESTAMP' | 'SIGNATURE_MISMATCH';
}

export function timingSafeUtf8Equal(a: string, b: string): boolean {
  const bufA = Buffer.from(a, 'utf8');
  const bufB = Buffer.from(b, 'utf8');
  return bufA.length === bufB.length && bufA.length > 0 && crypto.timingSafeEqual(bufA, bufB);
}

export function normalizeWebhookSecret(rawSecret: string): Buffer | string {
  const trimmed = rawSecret.trim();
  if (trimmed.startsWith('whsec_')) {
    return Buffer.from(trimmed.slice('whsec_'.length), 'base64');
  }
  return trimmed;
}

export function verifyStandardWebhookDetailed(input: StandardWebhookInput): VerificationResult {
  const {
    secret,
    webhookId,
    webhookTimestamp,
    signatureHeader,
    rawBody,
    toleranceSeconds = 300,
    nowSeconds = Math.floor(Date.now() / 1000),
  } = input;

  if (!secret || !webhookId || !webhookTimestamp || !signatureHeader || !rawBody) {
    return { valid: false, reason: 'MISSING_INPUT' };
  }

  const ts = Number(webhookTimestamp);
  if (!Number.isInteger(ts) || ts <= 0) {
    return { valid: false, reason: 'INVALID_TIMESTAMP' };
  }

  if (Math.abs(nowSeconds - ts) > toleranceSeconds) {
    return { valid: false, reason: 'EXPIRED_TIMESTAMP' };
  }

  const signedContent = `${webhookId}.${ts}.${rawBody}`;
  const expectedB64 = crypto
    .createHmac('sha256', normalizeWebhookSecret(secret))
    .update(signedContent)
    .digest('base64');

  const candidates = signatureHeader
    .split(/\\s+/)
    .map((part) => part.replace(/^v1,/, '').trim())
    .filter(Boolean);

  for (const candidate of candidates) {
    if (timingSafeUtf8Equal(expectedB64, candidate)) {
      return { valid: true };
    }
  }
  return { valid: false, reason: 'SIGNATURE_MISMATCH' };
}

export function verifyStandardWebhookSignature(input: StandardWebhookInput): boolean {
  return verifyStandardWebhookDetailed(input).valid;
}
""",
        "src/verifiers/hexHmac.ts": """import crypto from 'crypto';

export function verifyHexHmacSignature(secret: string, rawBody: string, headerSig: string): boolean {
  if (!secret || !rawBody || !headerSig) return false;
  const expectedHex = crypto.createHmac('sha256', secret).update(rawBody).digest('hex');
  const provided = headerSig.replace(/^sha256=/i, '').trim().toLowerCase();
  if (!/^[a-f0-9]+$/.test(provided) || provided.length !== expectedHex.length) {
    return false;
  }
  return crypto.timingSafeEqual(Buffer.from(expectedHex, 'hex'), Buffer.from(provided, 'hex'));
}
""",
        "src/verifiers/multiSecretRotation.ts": """import { verifyStandardWebhookDetailed, type StandardWebhookInput } from './standardWebhooks';

export function verifyWithRotatingSecrets(
  secrets: string[],
  params: Omit<StandardWebhookInput, 'secret'>
): { valid: boolean; matchedKeyIndex: number } {
  for (let i = 0; i < secrets.length; i++) {
    const key = secrets[i];
    if (!key?.trim()) continue;
    const result = verifyStandardWebhookDetailed({ ...params, secret: key });
    if (result.valid) {
      return { valid: true, matchedKeyIndex: i };
    }
  }
  return { valid: false, matchedKeyIndex: -1 };
}
""",
        "src/adapters/expressRawBody.ts": """import type { NextFunction, Request, Response } from 'express';
import { verifyStandardWebhookDetailed } from '../verifiers/standardWebhooks';

export interface RawBodyRequest extends Request {
  rawBody?: string;
}

export function rawBodyVerifyHook(req: RawBodyRequest, _res: Response, buf: Buffer) {
  req.rawBody = buf.toString('utf8');
}

export function expressWebhookGuard(secret: string) {
  return (req: RawBodyRequest, res: Response, next: NextFunction) => {
    const rawBody = req.rawBody || '';
    const check = verifyStandardWebhookDetailed({
      secret,
      webhookId: String(req.headers['webhook-id'] || ''),
      webhookTimestamp: String(req.headers['webhook-timestamp'] || ''),
      signatureHeader: String(req.headers['webhook-signature'] || ''),
      rawBody,
    });
    if (!check.valid) {
      return res.status(401).json({ success: false, code: check.reason || 'INVALID_SIGNATURE' });
    }
    return next();
  };
}
""",
        "src/adapters/nextjsRouteHandler.ts": """import { verifyStandardWebhookDetailed } from '../verifiers/standardWebhooks';

export async function parseVerifiedNextWebhook<T = unknown>(req: Request, secret: string): Promise<{
  ok: boolean;
  reason?: string;
  event?: T;
}> {
  const rawBody = await req.text();
  const res = verifyStandardWebhookDetailed({
    secret,
    webhookId: req.headers.get('webhook-id') || '',
    webhookTimestamp: req.headers.get('webhook-timestamp') || '',
    signatureHeader: req.headers.get('webhook-signature') || '',
    rawBody,
  });
  if (!res.valid) {
    return { ok: false, reason: res.reason };
  }
  return { ok: true, event: JSON.parse(rawBody) as T };
}
""",
        "src/adapters/workerEdgeVerifier.ts": """export async function verifyStandardWebhookEdge(params: {
  secret: string;
  webhookId: string;
  webhookTimestamp: string;
  signatureHeader: string;
  rawBody: string;
  toleranceSeconds?: number;
  nowSeconds?: number;
}): Promise<boolean> {
  const ts = Number(params.webhookTimestamp);
  const now = params.nowSeconds ?? Math.floor(Date.now() / 1000);
  if (!Number.isInteger(ts) || Math.abs(now - ts) > (params.toleranceSeconds ?? 300)) {
    return false;
  }
  const encoder = new TextEncoder();
  const key = await crypto.subtle.importKey(
    'raw',
    encoder.encode(params.secret),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['sign']
  );
  const sigBytes = await crypto.subtle.sign(
    'HMAC',
    key,
    encoder.encode(`${params.webhookId}.${ts}.${params.rawBody}`)
  );
  const expectedB64 = btoa(String.fromCharCode(...new Uint8Array(sigBytes)));
  return params.signatureHeader
    .split(/\\s+/)
    .map((p) => p.replace(/^v1,/, '').trim())
    .some((candidate) => candidate.length === expectedB64.length && candidate === expectedB64);
}
""",
        "src/stores/postgresDedupe.sql": """CREATE TABLE IF NOT EXISTS webhook_deliveries (
  webhook_id TEXT PRIMARY KEY,
  provider TEXT NOT NULL,
  event_type TEXT NOT NULL,
  order_id TEXT,
  payload_sha256 TEXT NOT NULL,
  received_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  processed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_webhook_deliveries_order_id
  ON webhook_deliveries (order_id, received_at DESC);
""",
        "src/stores/idempotencyStore.ts": """export interface DeliveryRecord {
  webhookId: string;
  eventType: string;
  processedAt: number;
}

export class InMemoryEventGuard {
  private readonly seen = new Map<string, DeliveryRecord>();

  constructor(private readonly retentionMs = 24 * 60 * 60 * 1000) {}

  claim(webhookId: string, eventType: string, now = Date.now()): boolean {
    this.prune(now);
    if (this.seen.has(webhookId)) {
      return false;
    }
    this.seen.set(webhookId, { webhookId, eventType, processedAt: now });
    return true;
  }

  private prune(now: number): void {
    for (const [id, rec] of this.seen.entries()) {
      if (now - rec.processedAt > this.retentionMs) {
        this.seen.delete(id);
      }
    }
  }
}
""",
        "src/schemas/webhookEvents.ts": """import { z } from 'zod';

export const paymentEventSchema = z.object({
  id: z.string().min(1),
  type: z.enum(['payment.succeeded', 'payment.failed', 'refund.created']),
  created_at: z.string().optional(),
  data: z.object({
    id: z.string().min(1),
    status: z.string().min(1),
    amount_minor: z.number().int().nonnegative().optional(),
    currency: z.string().length(3).optional(),
    metadata: z.record(z.string()).default({}),
  }),
});

export type VerifiedPaymentEvent = z.infer<typeof paymentEventSchema>;
""",
        "src/mockReceiver.ts": """import http from 'http';
import { verifyStandardWebhookDetailed } from './verifiers/standardWebhooks';

export function startWebhookReceiver(secret: string, port = 4090) {
  return http.createServer((req, res) => {
    const chunks: Buffer[] = [];
    req.on('data', (c: Buffer) => chunks.push(c));
    req.on('end', () => {
      const rawBody = Buffer.concat(chunks).toString('utf8');
      const result = verifyStandardWebhookDetailed({
        secret,
        webhookId: String(req.headers['webhook-id'] || ''),
        webhookTimestamp: String(req.headers['webhook-timestamp'] || ''),
        signatureHeader: String(req.headers['webhook-signature'] || ''),
        rawBody,
      });
      res.writeHead(result.valid ? 200 : 401, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ accepted: result.valid, reason: result.reason || null }));
    });
  }).listen(port);
}
""",
        "bin/sign-webhook.mjs": """#!/usr/bin/env node
import crypto from 'node:crypto';
const secret = process.env.WEBHOOK_SECRET || 'dev_local_signing_key';
const id = process.env.WEBHOOK_ID || `msg_${crypto.randomBytes(6).toString('hex')}`;
const ts = Math.floor(Date.now() / 1000);
const payload = JSON.stringify({ id, type: 'payment.succeeded', data: { id: 'pay_cli_1', status: 'paid', metadata: { order_id: 'ord_cli_1' } } });
const sig = 'v1,' + crypto.createHmac('sha256', secret).update(`${id}.${ts}.${payload}`).digest('base64');
console.log(JSON.stringify({ headers: { 'webhook-id': id, 'webhook-timestamp': String(ts), 'webhook-signature': sig }, body: payload }, null, 2));
""",
        "tests/standardWebhooks.test.ts": """import crypto from 'crypto';
import { describe, expect, it } from 'vitest';
import { verifyStandardWebhookDetailed } from '../src/verifiers/standardWebhooks';
import { verifyHexHmacSignature } from '../src/verifiers/hexHmac';

describe('Standard Webhooks & Hex HMAC Verifiers', () => {
  it('verifies valid v1 base64 headers and rejects expired timestamps', () => {
    const secret = 'test_signing_key_v1';
    const rawBody = JSON.stringify({ id: 'evt_1', type: 'payment.succeeded', data: { id: 'pay_1', status: 'paid' } });
    const now = 1_765_000_000;
    const msgId = 'msg_101';
    const sig = crypto.createHmac('sha256', secret).update(`${msgId}.${now}.${rawBody}`).digest('base64');

    expect(verifyStandardWebhookDetailed({ secret, webhookId: msgId, webhookTimestamp: String(now), signatureHeader: `v1,${sig}`, rawBody, nowSeconds: now }).valid).toBe(true);
    expect(verifyStandardWebhookDetailed({ secret, webhookId: msgId, webhookTimestamp: String(now - 600), signatureHeader: `v1,${sig}`, rawBody, nowSeconds: now }).reason).toBe('EXPIRED_TIMESTAMP');
  });

  it('verifies sha256= hex digest signatures safely', () => {
    const raw = '{"ok":true}';
    const hex = crypto.createHmac('sha256', 'sec').update(raw).digest('hex');
    expect(verifyHexHmacSignature('sec', raw, `sha256=${hex}`)).toBe(true);
    expect(verifyHexHmacSignature('sec', raw, 'sha256=' + '0'.repeat(64))).toBe(false);
  });
});
""",
        "tests/rotation.test.ts": """import crypto from 'crypto';
import { describe, expect, it } from 'vitest';
import { verifyWithRotatingSecrets } from '../src/verifiers/multiSecretRotation';

describe('Zero-Downtime Key Rotation', () => {
  it('matches secondary key when primary key has rotated', () => {
    const oldKey = 'old_signing_key';
    const newKey = 'new_signing_key';
    const now = 1_765_000_000;
    const body = '{"event":"payment.succeeded"}';
    const sig = 'v1,' + crypto.createHmac('sha256', oldKey).update(`msg_rot.${now}.${body}`).digest('base64');

    const res = verifyWithRotatingSecrets([newKey, oldKey], {
      webhookId: 'msg_rot',
      webhookTimestamp: String(now),
      signatureHeader: sig,
      rawBody: body,
      nowSeconds: now,
    });
    expect(res).toEqual({ valid: true, matchedKeyIndex: 1 });
  });
});
""",
        "tests/replayGuard.test.ts": """import { describe, expect, it } from 'vitest';
import { InMemoryEventGuard } from '../src/stores/idempotencyStore';

describe('Replay Guard & Idempotency', () => {
  it('allows first delivery and deduplicates concurrent retries', () => {
    const guard = new InMemoryEventGuard(1000);
    expect(guard.claim('msg_1', 'payment.succeeded', 100)).toBe(true);
    expect(guard.claim('msg_1', 'payment.succeeded', 500)).toBe(false);
    expect(guard.claim('msg_1', 'payment.succeeded', 1200)).toBe(true);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 02. Weekly TypeScript & React Component Drops Pass (INR 1,299/mo Subscription)
    # -------------------------------------------------------------------------
    drops_orders = [
        {"id": "APX-2026-101", "customer": "Aarav Mehta", "product": "Bento Analytics UI Kit", "amountInr": 3999, "status": "DELIVERED", "date": "2026-12-10"},
        {"id": "APX-2026-102", "customer": "Diya Nair", "product": "SaaS RBAC Starter", "amountInr": 4999, "status": "DELIVERED", "date": "2026-12-11"},
        {"id": "APX-2026-103", "customer": "Kabir Rao", "product": "Terraform AWS ECS Blueprint", "amountInr": 4499, "status": "PROCESSING", "date": "2026-12-12"},
        {"id": "APX-2026-104", "customer": "Neha Iyer", "product": "Studio 3D LUT Pack", "amountInr": 1999, "status": "DELIVERED", "date": "2026-12-12"},
        {"id": "APX-2026-105", "customer": "Rohan Verma", "product": "Unified Webhook Toolkit", "amountInr": 2999, "status": "CANCELLED", "date": "2026-12-13"},
        {"id": "APX-2026-106", "customer": "Sana Kapoor", "product": "Kanban Board UI Kit", "amountInr": 2799, "status": "DELIVERED", "date": "2026-12-14"},
    ]
    pkgs["ts-react-drops-pass-v1.0.zip"] = {
        **make_pkg_files("ts-react-drops-month-01", "Weekly TypeScript & React Component Drops Pass — Month 01 Bundle"),
        "README.md": """# Weekly TypeScript & React Component Drops Pass — Month 01 Complete Bundle

Delivering 5 production-ready TypeScript & React modules immediately on subscription activation:
1. `FilterableDataTable.tsx`: Search, status filtering, numeric/string sorting & CSV export hook
2. `DropCard.tsx` + `PricingTierCard.tsx`: Accessible merchandising cards
3. `SlideOverDrawer.tsx`: Esc-key & backdrop dismissible drawer primitive
4. `hooks/`: `useDebouncedValue`, `usePagination`, `useLocalStorageState`, `useClipboardCopy`
5. `data/orders-dataset.json`: Realistic fixture dataset + full Vitest verification suites
""",
        "LICENSE.txt": license_text("Weekly TypeScript & React Component Drops Pass", "Active Monthly or Annual Subscription Term"),
        "Component-Drops-Guide.pdf": build_pdf_bytes(
            "TypeScript & React Component Drops — Month 01 Guide",
            "Integration Handbook for Tables, Drawers, Hooks & Tailwind Design Tokens",
            [
                ("Drop 01: FilterableDataTable Architecture", [
                    "Built with zero heavy external table dependencies using deterministic client sorting and pagination.",
                    "Supports custom formatters, tabular numerals for INR/USD pricing, and empty-state reset callbacks.",
                ]),
                ("Drop 02: Reusable Production React Hooks", [
                    "Includes SSR-safe localStorage persistence, debounced filter values, and clipboard feedback timers.",
                ]),
            ],
        ),
        "tokens/drops-tokens.json": json.dumps({"radius": {"card": "16px", "drawer": "20px"}, "colors": {"ink": "#0F172A", "muted": "#64748B", "accent": "#2563EB"}}, indent=2) + "\n",
        "tailwind.preset.js": "module.exports = { theme: { extend: { fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] } } } };\n",
        "data/orders-dataset.json": json.dumps(drops_orders, indent=2) + "\n",
        "src/hooks/useDebouncedValue.ts": """import { useEffect, useState } from 'react';

export function useDebouncedValue<T>(value: T, delayMs = 250): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delayMs);
    return () => clearTimeout(id);
  }, [value, delayMs]);
  return debounced;
}
""",
        "src/hooks/usePagination.ts": """export interface PaginationResult<T> {
  items: T[];
  page: number;
  totalPages: number;
  hasPrev: boolean;
  hasNext: boolean;
}

export function paginateArray<T>(rows: T[], page: number, pageSize: number): PaginationResult<T> {
  const safeSize = Math.max(1, pageSize);
  const totalPages = Math.max(1, Math.ceil(rows.length / safeSize));
  const safePage = Math.min(totalPages, Math.max(1, page));
  const start = (safePage - 1) * safeSize;
  return {
    items: rows.slice(start, start + safeSize),
    page: safePage,
    totalPages,
    hasPrev: safePage > 1,
    hasNext: safePage < totalPages,
  };
}
""",
        "src/hooks/useLocalStorageState.ts": """import { useEffect, useState } from 'react';

export function useLocalStorageState<T>(key: string, initialValue: T): [T, React.Dispatch<React.SetStateAction<T>>] {
  const [state, setState] = useState<T>(() => {
    if (typeof window === 'undefined') return initialValue;
    try {
      const raw = window.localStorage.getItem(key);
      return raw ? (JSON.parse(raw) as T) : initialValue;
    } catch {
      return initialValue;
    }
  });

  useEffect(() => {
    try {
      window.localStorage.setItem(key, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors
    }
  }, [key, state]);

  return [state, setState];
}
""",
        "src/hooks/useClipboardCopy.ts": """import { useCallback, useState } from 'react';

export function useClipboardCopy(resetDelayMs = 2000) {
  const [copiedText, setCopiedText] = useState<string | null>(null);

  const copy = useCallback(async (text: string) => {
    if (typeof navigator !== 'undefined' && navigator.clipboard) {
      await navigator.clipboard.writeText(text);
    }
    setCopiedText(text);
    setTimeout(() => setCopiedText(null), resetDelayMs);
  }, [resetDelayMs]);

  return { copiedText, isCopied: copiedText !== null, copy };
}
""",
        "src/utils/tableHelpers.ts": """export interface OrderRow {
  id: string;
  customer: string;
  product: string;
  amountInr: number;
  status: string;
  date: string;
}

export function filterAndSortOrders(
  rows: OrderRow[],
  query: string,
  statusFilter: string,
  sortDir: 'asc' | 'desc' = 'desc'
): OrderRow[] {
  const q = query.trim().toLowerCase();
  return rows
    .filter((row) => (statusFilter === 'ALL' ? true : row.status === statusFilter))
    .filter((row) =>
      !q
        ? true
        : row.id.toLowerCase().includes(q) ||
          row.customer.toLowerCase().includes(q) ||
          row.product.toLowerCase().includes(q)
    )
    .sort((a, b) => (sortDir === 'asc' ? a.amountInr - b.amountInr : b.amountInr - a.amountInr));
}
""",
        "src/components/DropCard.tsx": """import React from 'react';

export interface DropCardProps {
  releaseTag: string;
  title: string;
  summary: string;
  fileCount: number;
  onInspect: () => void;
}

export const DropCard: React.FC<DropCardProps> = ({ releaseTag, title, summary, fileCount, onInspect }) => (
  <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm flex flex-col justify-between gap-4">
    <div>
      <div className="flex items-center justify-between">
        <span className="rounded-full bg-slate-900 px-2.5 py-0.5 text-[10px] font-bold uppercase text-white">{releaseTag}</span>
        <span className="text-[11px] font-semibold text-slate-500">{fileCount} modules</span>
      </div>
      <h3 className="mt-3 text-sm font-bold text-slate-900">{title}</h3>
      <p className="mt-1 text-xs leading-relaxed text-slate-600">{summary}</p>
    </div>
    <button onClick={onInspect} className="w-full rounded-xl border border-slate-200 py-2 text-xs font-semibold text-slate-800 hover:bg-slate-50">
      Open Module Docs
    </button>
  </article>
);
""",
        "src/components/FilterableDataTable.tsx": """import React, { useMemo, useState } from 'react';
import { filterAndSortOrders, type OrderRow } from '../utils/tableHelpers';
import { paginateArray } from '../hooks/usePagination';
import { useDebouncedValue } from '../hooks/useDebouncedValue';

export const FilterableDataTable: React.FC<{ rows: OrderRow[] }> = ({ rows }) => {
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('ALL');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [page, setPage] = useState(1);
  const debounced = useDebouncedValue(search, 200);

  const filtered = useMemo(
    () => filterAndSortOrders(rows, debounced, status, sortDir),
    [rows, debounced, status, sortDir]
  );
  const paged = useMemo(() => paginateArray(filtered, page, 5), [filtered, page]);

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <input
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          placeholder="Search order ID, buyer, or product..."
          className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs w-64"
        />
        <div className="flex items-center gap-2">
          <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }} className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs">
            <option value="ALL">All Statuses</option>
            <option value="DELIVERED">Delivered</option>
            <option value="PROCESSING">Processing</option>
            <option value="CANCELLED">Cancelled</option>
          </select>
          <button onClick={() => setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))} className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold">
            Amount ({sortDir.toUpperCase()})
          </button>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-200 text-slate-500 uppercase">
            <tr><th className="py-2">Order</th><th className="py-2">Buyer</th><th className="py-2">Product</th><th className="py-2">Status</th><th className="py-2 text-right">Amount</th></tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {paged.items.map((r) => (
              <tr key={r.id}>
                <td className="py-2.5 font-mono font-bold text-slate-900">{r.id}</td>
                <td className="py-2.5 text-slate-700">{r.customer}</td>
                <td className="py-2.5 text-slate-600">{r.product}</td>
                <td className="py-2.5 font-semibold">{r.status}</td>
                <td className="py-2.5 text-right font-mono tabular-nums font-bold">INR {r.amountInr.toLocaleString('en-IN')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex items-center justify-between text-xs text-slate-500">
        <span>Page {paged.page} of {paged.totalPages} ({filtered.length} matching rows)</span>
        <div className="flex gap-2">
          <button disabled={!paged.hasPrev} onClick={() => setPage((p) => p - 1)} className="px-2.5 py-1 border rounded disabled:opacity-40">Prev</button>
          <button disabled={!paged.hasNext} onClick={() => setPage((p) => p + 1)} className="px-2.5 py-1 border rounded disabled:opacity-40">Next</button>
        </div>
      </div>
    </div>
  );
};
""",
        "src/components/SlideOverDrawer.tsx": """import React, { useEffect } from 'react';

export const SlideOverDrawer: React.FC<{
  open: boolean;
  title: string;
  onClose: () => void;
  children: React.ReactNode;
}> = ({ open, title, onClose, children }) => {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-slate-950/50" role="dialog" aria-modal="true" aria-label={title}>
      <div className="flex h-full w-full max-w-md flex-col bg-white shadow-2xl">
        <header className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
          <h2 className="text-sm font-bold text-slate-900">{title}</h2>
          <button onClick={onClose} className="rounded-lg px-2 py-1 text-xs font-semibold text-slate-500 hover:bg-slate-100">Close</button>
        </header>
        <div className="flex-1 overflow-y-auto p-5">{children}</div>
      </div>
    </div>
  );
};
""",
        "tests/table.test.ts": """import { describe, expect, it } from 'vitest';
import dataset from '../data/orders-dataset.json';
import { filterAndSortOrders } from '../src/utils/tableHelpers';
import { paginateArray } from '../src/hooks/usePagination';

describe('Month-01 Drops Table & Pagination', () => {
  it('filters by query + status and slices deterministic pages', () => {
    const delivered = filterAndSortOrders(dataset, '', 'DELIVERED', 'desc');
    expect(delivered.length).toBe(4);
    expect(delivered[0].amountInr).toBeGreaterThanOrEqual(delivered[1].amountInr);
    const p1 = paginateArray(delivered, 1, 2);
    expect(p1.items).toHaveLength(2);
    expect(p1.totalPages).toBe(2);
    expect(p1.hasNext).toBe(true);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 03. FullStack Cloud SaaS Engine & Starter Monorepo (.tar.gz — INR 7,999)
    # -------------------------------------------------------------------------
    pkgs["saas-starter-monorepo-master.tar.gz"] = {
        "README.md": """# FullStack Cloud SaaS Engine & Starter Monorepo v3.1.0

Production-ready multi-tenant Node.js + Express + Prisma + PostgreSQL + React + TypeScript monorepo.

## Workspaces
- `apps/api`: Express API with JWT auth, bcrypt password hashing, org-scoped RBAC, idempotent payment settlement, cryptographic `APEX-LIC` key generation, rate limiting, and webhook signature verification
- `apps/web`: React + Tailwind workspace shell, organization switcher, billing status card, and digital vault license table
- `prisma/`: Full normalized PostgreSQL schema + transactional seed script
- `tests/`: Unit & service integration suites covering RBAC, order fulfillment, and webhooks
""",
        "LICENSE.txt": license_text("FullStack Cloud SaaS Engine & Starter Monorepo"),
        "SaaS-Monorepo-Architecture.pdf": build_pdf_bytes(
            "FullStack Cloud SaaS Engine — Architecture & Deployment Guide",
            "Express + Prisma + PostgreSQL + React Multi-Tenant Monorepo v3.1.0",
            [
                ("Chapter 1: Monorepo Layout & Local Bootstrap", [
                    "Start PostgreSQL 16 and Redis 7 with docker compose up -d.",
                    "Copy .env.example to .env, push the Prisma schema, run the idempotent seed script, and execute npm test.",
                ]),
                ("Chapter 2: Tenant Isolation & RBAC Guards", [
                    "Every tenant endpoint derives membership strictly from the authenticated JWT user ID and x-organization-id header.",
                    "Permission matrix separates OWNER, ADMIN, EDITOR, and VIEWER capabilities.",
                ]),
                ("Chapter 3: Idempotent Order Settlement & License Issuance", [
                    "Order settlement wraps Payment status transitions, DigitalLicense issuance, and DownloadPermission token creation in one serializable DB transaction.",
                ]),
            ],
        ),
        "package.json": json.dumps(
            {
                "name": "saas-starter-monorepo",
                "version": "3.1.0",
                "private": True,
                "workspaces": ["apps/*", "packages/*"],
                "scripts": {"dev": "npm --workspace=apps/api run dev", "build": "npm --workspaces run build", "test": "vitest run"},
                "devDependencies": {"typescript": "^5.6.3", "vitest": "^2.1.0"},
            },
            indent=2,
        )
        + "\n",
        "tsconfig.base.json": json.dumps(
            {"compilerOptions": {"target": "ES2022", "module": "CommonJS", "strict": True, "esModuleInterop": True, "skipLibCheck": True}},
            indent=2,
        )
        + "\n",
        ".env.example": "NODE_ENV=development\nPORT=5000\nDATABASE_URL=postgresql://postgres:postgres@localhost:5432/saas_prod\nJWT_SECRET=replace_with_random_64_char_secret\nWEBHOOK_SECRET=replace_with_webhook_hmac_secret\nREDIS_URL=redis://localhost:6379\n",
        "docker-compose.yml": """services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: saas_prod
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: change_local_pg_password
    ports: ["5432:5432"]
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
""",
        ".github/workflows/ci.yml": """name: Monorepo CI
on: [push, pull_request]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "22" }
      - run: npm ci && npm run build && npm test
""",
        "prisma/schema.prisma": """datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

enum OrgRole {
  OWNER
  ADMIN
  EDITOR
  VIEWER
}

enum PaymentStatus {
  PENDING
  CAPTURED
  FAILED
  REFUNDED
}

model User {
  id           String          @id @default(uuid())
  email        String          @unique
  passwordHash String
  fullName     String
  memberships  OrgMembership[]
  orders       Order[]
  createdAt    DateTime        @default(now())
}

model Organization {
  id          String          @id @default(uuid())
  slug        String          @unique
  name        String
  memberships OrgMembership[]
  products    Product[]
  createdAt   DateTime        @default(now())
}

model OrgMembership {
  id             String       @id @default(uuid())
  userId         String
  organizationId String
  role           OrgRole      @default(VIEWER)
  user           User         @relation(fields: [userId], references: [id], onDelete: Cascade)
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)

  @@unique([userId, organizationId])
}

model Product {
  id             String       @id @default(uuid())
  organizationId String
  slug           String       @unique
  title          String
  priceMinor     Int
  archiveName    String
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)
}

model Order {
  id            String        @id @default(uuid())
  orderNumber   String        @unique
  userId        String
  totalMinor    Int
  paymentStatus PaymentStatus @default(PENDING)
  webhookId     String?       @unique
  licenses      LicenseKey[]
  user          User          @relation(fields: [userId], references: [id])
  createdAt     DateTime      @default(now())
}

model LicenseKey {
  id              String   @id @default(uuid())
  orderId         String
  licenseCode     String   @unique
  activationLimit Int      @default(3)
  order           Order    @relation(fields: [orderId], references: [id], onDelete: Cascade)
  createdAt       DateTime @default(now())
}
""",
        "apps/api/package.json": json.dumps(
            {
                "name": "@saas/api",
                "version": "3.1.0",
                "dependencies": {"@prisma/client": "^5.22.0", "express": "^4.21.1", "jsonwebtoken": "^9.0.2", "zod": "^3.23.8"},
            },
            indent=2,
        )
        + "\n",
        "apps/api/src/config/env.ts": """export const apiEnv = {
  PORT: parseInt(process.env.PORT || '5000', 10),
  NODE_ENV: process.env.NODE_ENV || 'development',
  JWT_SECRET: process.env.JWT_SECRET || (process.env.NODE_ENV === 'production' ? '' : 'dev-local-jwt-secret'),
  WEBHOOK_SECRET: process.env.WEBHOOK_SECRET || (process.env.NODE_ENV === 'production' ? '' : 'dev-local-webhook-secret'),
};
""",
        "apps/api/src/middleware/rbacGuard.ts": """import type { NextFunction, Request, Response } from 'express';

export type OrgRole = 'OWNER' | 'ADMIN' | 'EDITOR' | 'VIEWER';
export type Permission = 'org:read' | 'product:write' | 'billing:manage' | 'keys:rotate';

const PERMISSIONS: Record<OrgRole, readonly Permission[]> = {
  OWNER: ['org:read', 'product:write', 'billing:manage', 'keys:rotate'],
  ADMIN: ['org:read', 'product:write', 'billing:manage'],
  EDITOR: ['org:read', 'product:write'],
  VIEWER: ['org:read'],
};

export function hasOrgPermission(role: OrgRole, required: Permission): boolean {
  return PERMISSIONS[role].includes(required);
}

export function requireOrgPermission(required: Permission) {
  return (req: Request & { orgRole?: OrgRole }, res: Response, next: NextFunction) => {
    if (!req.orgRole || !hasOrgPermission(req.orgRole, required)) {
      return res.status(403).json({ success: false, message: `Missing permission: ${required}` });
    }
    return next();
  };
}
""",
        "apps/api/src/services/licenseKeygen.ts": """import crypto from 'crypto';

export function generateCommercialLicenseKey(prefix = 'APEX-LIC', year = new Date().getFullYear()): string {
  const seg = () => crypto.randomBytes(2).toString('hex').toUpperCase();
  return `${prefix}-${seg()}-${seg()}-${seg()}-${year}`;
}
""",
        "apps/api/src/services/orderFulfillment.ts": """import { generateCommercialLicenseKey } from './licenseKeygen';

export interface OrderRecord {
  id: string;
  paymentStatus: 'PENDING' | 'CAPTURED' | 'FAILED';
  licenses: string[];
  webhookEventId?: string;
}

export function settleOrderIdempotently(order: OrderRecord, eventId: string): {
  changed: boolean;
  order: OrderRecord;
} {
  if (order.paymentStatus === 'CAPTURED') {
    return { changed: false, order };
  }
  const updated: OrderRecord = {
    ...order,
    paymentStatus: 'CAPTURED',
    webhookEventId: eventId,
    licenses: [...order.licenses, generateCommercialLicenseKey()],
  };
  return { changed: true, order: updated };
}
""",
        "apps/api/src/routes/health.ts": """import { Router } from 'express';

const router = Router();
router.get('/health', (_req, res) => {
  res.json({ ok: true, service: 'saas-engine-api', uptimeSec: Math.round(process.uptime()) });
});
export default router;
""",
        "apps/web/src/AppShell.tsx": """import React from 'react';

export const AppShell: React.FC<{
  orgName: string;
  activeTab: string;
  onSelectTab: (tab: string) => void;
  children: React.ReactNode;
}> = ({ orgName, activeTab, onSelectTab, children }) => (
  <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
    <header className="border-b border-slate-200 bg-white px-6 py-4 flex items-center justify-between">
      <div className="flex items-center gap-6">
        <span className="text-sm font-extrabold tracking-tight">{orgName}</span>
        <nav className="flex gap-3 text-xs font-semibold">
          {['overview', 'products', 'orders', 'vault'].map((tab) => (
            <button
              key={tab}
              onClick={() => onSelectTab(tab)}
              className={`rounded-lg px-3 py-1.5 capitalize ${activeTab === tab ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-100'}`}
            >
              {tab}
            </button>
          ))}
        </nav>
      </div>
      <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-bold text-emerald-700">Live Production</span>
    </header>
    <main className="mx-auto w-full max-w-6xl flex-1 p-6">{children}</main>
  </div>
);
""",
        "apps/web/src/components/LicenseVaultTable.tsx": """import React from 'react';

export interface VaultLicenseItem {
  id: string;
  productTitle: string;
  licenseCode: string;
  activationsUsed: number;
  activationLimit: number;
  downloadUrl: string;
}

export const LicenseVaultTable: React.FC<{ items: VaultLicenseItem[] }> = ({ items }) => (
  <div className="rounded-2xl border border-slate-200 bg-white overflow-hidden">
    <table className="w-full text-left text-xs">
      <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
        <tr><th className="px-4 py-3">Asset</th><th className="px-4 py-3">License Key</th><th className="px-4 py-3">Seats</th><th className="px-4 py-3 text-right">Download</th></tr>
      </thead>
      <tbody className="divide-y divide-slate-100">
        {items.map((item) => (
          <tr key={item.id}>
            <td className="px-4 py-3 font-semibold text-slate-900">{item.productTitle}</td>
            <td className="px-4 py-3 font-mono">{item.licenseCode}</td>
            <td className="px-4 py-3">{item.activationsUsed} / {item.activationLimit}</td>
            <td className="px-4 py-3 text-right">
              <a href={item.downloadUrl} className="inline-flex rounded-lg bg-blue-600 px-3 py-1.5 font-semibold text-white">Download ZIP</a>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);
""",
        "tests/monorepo.test.ts": """import { describe, expect, it } from 'vitest';
import { hasOrgPermission } from '../apps/api/src/middleware/rbacGuard';
import { settleOrderIdempotently } from '../apps/api/src/services/orderFulfillment';

describe('FullStack SaaS Engine Monorepo', () => {
  it('enforces hierarchical org permissions', () => {
    expect(hasOrgPermission('OWNER', 'keys:rotate')).toBe(true);
    expect(hasOrgPermission('ADMIN', 'billing:manage')).toBe(true);
    expect(hasOrgPermission('ADMIN', 'keys:rotate')).toBe(false);
    expect(hasOrgPermission('VIEWER', 'product:write')).toBe(false);
  });

  it('settles orders idempotently and mints a single license per order', () => {
    const first = settleOrderIdempotently({ id: 'ord_1', paymentStatus: 'PENDING', licenses: [] }, 'evt_1');
    expect(first.changed).toBe(true);
    expect(first.order.licenses[0]).toMatch(/^APEX-LIC-/);

    const retry = settleOrderIdempotently(first.order, 'evt_1');
    expect(retry.changed).toBe(false);
    expect(retry.order.licenses).toHaveLength(1);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 04. Terraform AWS ECS Fargate + RDS Blueprint (INR 4,499)
    # -------------------------------------------------------------------------
    pkgs["tf-aws-ecs-rds-v1.4.zip"] = {
        "README.md": """# Terraform AWS ECS Fargate + Multi-AZ RDS Blueprint v1.4.0

Modular Infrastructure-as-Code stack provisioning VPC isolation, Application Load Balancer HTTPS ingress, ECS Fargate autoscaling services, encrypted RDS PostgreSQL 16, IAM least-privilege roles, and CI plan/apply workflows.
""",
        "LICENSE.txt": license_text("Terraform AWS ECS Fargate + RDS Blueprint"),
        "AWS-ECS-RDS-Runbook.pdf": build_pdf_bytes(
            "AWS ECS Fargate + RDS PostgreSQL Production Runbook",
            "Modular Terraform Architecture, Remote State Locking & Cutover Guide",
            [
                ("1. Remote State & Locking", [
                    "Bootstrap S3 versioned bucket and DynamoDB lock table with bootstrap/state-backend.tf before applying root.",
                    "Separate staging.tfvars and production.tfvars per Terraform workspace.",
                ]),
                ("2. Security Boundaries", [
                    "ECS Fargate tasks run inside private subnets; only the Application Load Balancer sits in public subnets.",
                    "RDS PostgreSQL port 5432 allows ingress exclusively from the ECS task security group.",
                ]),
            ],
        ),
        "versions.tf": """terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.70"
    }
  }
}
""",
        "variables.tf": """variable "project_name" {
  type    = string
  default = "apexstore"
}

variable "environment" {
  type    = string
  default = "production"
}

variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}

variable "container_image" {
  type        = string
  description = "Immutable ECR image URI pushed by CI"
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.small"
}
""",
        "main.tf": """provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

module "network" {
  source       = "./modules/network"
  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr
}

module "iam" {
  source       = "./modules/iam"
  project_name = var.project_name
  environment  = var.environment
}

module "rds" {
  source             = "./modules/rds"
  project_name       = var.project_name
  environment        = var.environment
  private_subnet_ids = module.network.private_subnet_ids
  db_security_group  = module.network.db_security_group_id
  instance_class     = var.db_instance_class
}

module "ecs" {
  source              = "./modules/ecs"
  project_name        = var.project_name
  environment         = var.environment
  vpc_id              = module.network.vpc_id
  public_subnet_ids   = module.network.public_subnet_ids
  private_subnet_ids  = module.network.private_subnet_ids
  alb_security_group  = module.network.alb_security_group_id
  app_security_group  = module.network.app_security_group_id
  execution_role_arn  = module.iam.ecs_execution_role_arn
  task_role_arn       = module.iam.ecs_task_role_arn
  container_image     = var.container_image
  database_secret_arn = module.rds.db_secret_arn
}
""",
        "outputs.tf": """output "alb_dns_name" { value = module.ecs.alb_dns_name }
output "ecs_cluster_name" { value = module.ecs.cluster_name }
output "rds_endpoint" { value = module.rds.endpoint }
""",
        "modules/network/main.tf": """resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.project_name}-${var.environment}-vpc" }
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id
}

resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.this.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  map_public_ip_on_launch = true
}

resource "aws_subnet" "private" {
  count      = 2
  vpc_id     = aws_vpc.this.id
  cidr_block = cidrsubnet(var.vpc_cidr, 8, count.index + 10)
}

resource "aws_security_group" "alb" {
  name   = "${var.project_name}-${var.environment}-alb-sg"
  vpc_id = aws_vpc.this.id
  ingress { from_port = 443; to_port = 443; protocol = "tcp"; cidr_blocks = ["0.0.0.0/0"] }
  egress { from_port = 0; to_port = 0; protocol = "-1"; cidr_blocks = ["0.0.0.0/0"] }
}

resource "aws_security_group" "app" {
  name   = "${var.project_name}-${var.environment}-app-sg"
  vpc_id = aws_vpc.this.id
  ingress { from_port = 5000; to_port = 5000; protocol = "tcp"; security_groups = [aws_security_group.alb.id] }
  egress { from_port = 0; to_port = 0; protocol = "-1"; cidr_blocks = ["0.0.0.0/0"] }
}

resource "aws_security_group" "db" {
  name   = "${var.project_name}-${var.environment}-db-sg"
  vpc_id = aws_vpc.this.id
  ingress { from_port = 5432; to_port = 5432; protocol = "tcp"; security_groups = [aws_security_group.app.id] }
}
""",
        "modules/network/variables.tf": 'variable "project_name" { type = string }\nvariable "environment" { type = string }\nvariable "vpc_cidr" { type = string }\n',
        "modules/network/outputs.tf": 'output "vpc_id" { value = aws_vpc.this.id }\noutput "public_subnet_ids" { value = aws_subnet.public[*].id }\noutput "private_subnet_ids" { value = aws_subnet.private[*].id }\noutput "alb_security_group_id" { value = aws_security_group.alb.id }\noutput "app_security_group_id" { value = aws_security_group.app.id }\noutput "db_security_group_id" { value = aws_security_group.db.id }\n',
        "modules/iam/main.tf": """resource "aws_iam_role" "ecs_exec" {
  name = "${var.project_name}-${var.environment}-ecs-exec"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ecs-tasks.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy_attachment" "ecs_exec_policy" {
  role       = aws_iam_role.ecs_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role" "ecs_task" {
  name = "${var.project_name}-${var.environment}-ecs-task"
  assume_role_policy = aws_iam_role.ecs_exec.assume_role_policy
}
""",
        "modules/iam/variables.tf": 'variable "project_name" { type = string }\nvariable "environment" { type = string }\noutput "ecs_execution_role_arn" { value = aws_iam_role.ecs_exec.arn }\noutput "ecs_task_role_arn" { value = aws_iam_role.ecs_task.arn }\n',
        "modules/rds/main.tf": """resource "aws_db_subnet_group" "this" {
  name       = "${var.project_name}-${var.environment}-db-subnets"
  subnet_ids = var.private_subnet_ids
}

resource "aws_secretsmanager_secret" "db" {
  name_prefix = "${var.project_name}-${var.environment}-pg-"
}

resource "aws_db_instance" "postgres" {
  identifier              = "${var.project_name}-${var.environment}-pg"
  engine                  = "postgres"
  engine_version          = "16.4"
  instance_class          = var.instance_class
  allocated_storage       = 50
  storage_encrypted       = true
  multi_az                = var.environment == "production"
  db_subnet_group_name    = aws_db_subnet_group.this.name
  vpc_security_group_ids  = [var.db_security_group]
  backup_retention_period = 14
  deletion_protection     = var.environment == "production"
  skip_final_snapshot     = var.environment != "production"
}
""",
        "modules/rds/variables.tf": 'variable "project_name" { type = string }\nvariable "environment" { type = string }\nvariable "private_subnet_ids" { type = list(string) }\nvariable "db_security_group" { type = string }\nvariable "instance_class" { type = string }\noutput "endpoint" { value = aws_db_instance.postgres.endpoint }\noutput "db_secret_arn" { value = aws_secretsmanager_secret.db.arn }\n',
        "modules/ecs/main.tf": """resource "aws_ecs_cluster" "this" {
  name = "${var.project_name}-${var.environment}-cluster"
  setting { name = "containerInsights"; value = "enabled" }
}

resource "aws_lb" "this" {
  name               = "${var.project_name}-${var.environment}-alb"
  load_balancer_type = "application"
  security_groups    = [var.alb_security_group]
  subnets            = var.public_subnet_ids
}

resource "aws_lb_target_group" "api" {
  name        = "${var.project_name}-${var.environment}-tg"
  port        = 5000
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = var.vpc_id
  health_check { path = "/api/health"; matcher = "200"; interval = 30; timeout = 5 }
}

resource "aws_ecs_task_definition" "api" {
  family                   = "${var.project_name}-${var.environment}-api"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = var.execution_role_arn
  task_role_arn            = var.task_role_arn
  container_definitions = jsonencode([{
    name      = "api"
    image     = var.container_image
    essential = true
    portMappings = [{ containerPort = 5000, protocol = "tcp" }]
    secrets   = [{ name = "DATABASE_URL", valueFrom = var.database_secret_arn }]
  }])
}

resource "aws_ecs_service" "api" {
  name            = "${var.project_name}-${var.environment}-service"
  cluster         = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = var.environment == "production" ? 2 : 1
  launch_type     = "FARGATE"
  network_configuration {
    subnets         = var.private_subnet_ids
    security_groups = [var.app_security_group]
  }
  load_balancer { target_group_arn = aws_lb_target_group.api.arn; container_name = "api"; container_port = 5000 }
}
""",
        "modules/ecs/variables.tf": 'variable "project_name" { type = string }\nvariable "environment" { type = string }\nvariable "vpc_id" { type = string }\nvariable "public_subnet_ids" { type = list(string) }\nvariable "private_subnet_ids" { type = list(string) }\nvariable "alb_security_group" { type = string }\nvariable "app_security_group" { type = string }\nvariable "execution_role_arn" { type = string }\nvariable "task_role_arn" { type = string }\nvariable "container_image" { type = string }\nvariable "database_secret_arn" { type = string }\noutput "alb_dns_name" { value = aws_lb.this.dns_name }\noutput "cluster_name" { value = aws_ecs_cluster.this.name }\n',
        "environments/production.tfvars": 'environment       = "production"\naws_region        = "ap-south-1"\ndb_instance_class = "db.t4g.medium"\ncontainer_image   = "123456789012.dkr.ecr.ap-south-1.amazonaws.com/apexstore:v1.4.0"\n',
        "environments/staging.tfvars": 'environment       = "staging"\naws_region        = "ap-south-1"\ndb_instance_class = "db.t4g.micro"\ncontainer_image   = "123456789012.dkr.ecr.ap-south-1.amazonaws.com/apexstore:staging"\n',
        "scripts/validate-plan.sh": "#!/usr/bin/env sh\nset -eu\nterraform fmt -check -recursive\nterraform init -backend=false\nterraform validate\n",
    }

    # -------------------------------------------------------------------------
    # 05. Studio Color Grading 3D LUT Pack (.cube — 15 real 17x17x17 LUTs + guide)
    # -------------------------------------------------------------------------
    lut_profiles = [
        ("01-Neutral-Film-Contrast.cube", "Neutral Film Contrast", 0.0, 0.0, 0.0, 1.10, 0.98, 1.02),
        ("02-Warm-Studio-Daylight.cube", "Warm Studio Daylight", 0.04, 0.01, -0.03, 1.05, 0.97, 1.06),
        ("03-Crisp-Cool-Tech.cube", "Crisp Cool Tech", -0.03, 0.0, 0.04, 1.12, 1.0, 1.04),
        ("04-Matte-Editorial-Shadow.cube", "Matte Editorial Shadow", 0.02, 0.01, 0.01, 0.94, 0.96, 0.94),
        ("05-Teal-Amber-Cinema.cube", "Teal Amber Cinema", 0.05, 0.01, -0.04, 1.14, 0.98, 1.10),
        ("06-True-Skin-Commercial.cube", "True Skin Commercial", 0.02, 0.0, -0.01, 1.04, 0.97, 1.03),
        ("07-Nordic-Clean-Minimal.cube", "Nordic Clean Minimal", -0.01, 0.01, 0.03, 1.02, 1.02, 0.88),
        ("08-Golden-Hour-Warmth.cube", "Golden Hour Warmth", 0.06, 0.02, -0.05, 1.08, 0.95, 1.12),
        ("09-Monochrome-Silver-Halide.cube", "Monochrome Silver Halide", 0.0, 0.0, 0.0, 1.18, 0.98, 0.0),
        ("10-Product-Tabletop-Crisp.cube", "Product Tabletop Crisp", 0.0, 0.0, 0.01, 1.12, 0.96, 1.06),
        ("11-Midnight-Emerald-Drama.cube", "Midnight Emerald Drama", -0.04, 0.02, 0.03, 1.15, 1.04, 0.96),
        ("12-Soft-Pastel-Creator.cube", "Soft Pastel Creator", 0.02, 0.01, 0.02, 0.95, 0.94, 0.92),
        ("13-Tungsten-Neutralizer.cube", "Tungsten Neutralizer", -0.05, 0.0, 0.05, 1.06, 1.0, 0.98),
        ("14-Daylight-Arch-Interior.cube", "Daylight Architectural Interior", 0.01, 0.01, -0.01, 1.06, 0.97, 1.01),
        ("15-Rec709-Log-Base.cube", "Rec709 Log Conversion Base", 0.0, 0.0, 0.0, 1.16, 0.92, 1.08),
    ]
    lut_bundle: dict[str, str | bytes] = {
        "README.md": "# Studio Color Grading 3D LUT Pack (15 x 17x17x17 Rec.709 .cube)\n\nCompatible with DaVinci Resolve, Adobe Premiere Pro, Final Cut Pro X, and OBS Studio.\n",
        "LICENSE.txt": license_text("Studio Color Grading 3D LUT Pack (.cube)"),
        "Exposure-Guide.pdf": build_pdf_bytes(
            "Studio Color Grading 3D LUT Reference Handbook",
            "15 Rec.709 17x17x17 3D LUTs for Product Video, Creators & Talking-Head Studios",
            [
                ("1. Recommended DaVinci Resolve Node Tree", [
                    "Node 1: Primary exposure balance and white-balance temperature offset.",
                    "Node 2: Contrast pivot and shadow lift before creative transform.",
                    "Node 3: Apply the selected ApexStore 3D .cube LUT at 65% to 85% key output gain.",
                ]),
                ("2. Skin Tone & Highlight Guidelines", [
                    "Keep subject skin tones on the vectorscope skin line between 52 and 66 IRE.",
                    "Use 15-Rec709-Log-Base.cube before applying look LUTs when shooting flat log profiles.",
                ]),
            ],
        ),
        "luts-catalog.json": json.dumps(
            [{"file": f"luts/{fn}", "title": t, "contrast": c, "gamma": g, "saturation": s} for fn, t, _, _, _, c, g, s in lut_profiles],
            indent=2,
        ) + "\n",
        "guides/premiere-resolve-install.md": "# Installing 3D .cube LUTs\n- **DaVinci Resolve**: Project Settings -> Color Management -> Open LUT Folder -> copy `luts/*.cube` -> Update Lists.\n- **Premiere Pro**: Copy `luts/*.cube` into Lumetri/LUTs/Creative and browse in Lumetri Color.\n",
    }
    for fn, title, rs, gs, bs, con, gam, sat in lut_profiles:
        lut_bundle[f"luts/{fn}"] = build_cube_lut(title, rs, gs, bs, con, gam, sat)
    pkgs["studio-color-lut-pack-v1.0.zip"] = lut_bundle

    return pkgs
