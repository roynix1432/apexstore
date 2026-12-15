"""Substantive multi-page PDF handbooks/workbooks and Release #1 subscription bundles."""

import json
from typing import Callable
from vault_rich_assets import make_pkg_files


def _svg_badge(title: str, subtitle: str, accent: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="88" viewBox="0 0 320 88">\n'
        '  <rect x="1" y="1" width="318" height="86" rx="14" fill="#0F172A" stroke="#334155" stroke-width="1.5"/>\n'
        f'  <circle cx="36" cy="44" r="14" fill="{accent}" fill-opacity="0.2" stroke="{accent}" stroke-width="2"/>\n'
        f'  <path d="M30 44l4 4 8-8" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'  <text x="64" y="39" fill="#FFFFFF" font-family="Inter,system-ui,sans-serif" font-size="14" font-weight="700">{title}</text>\n'
        f'  <text x="64" y="58" fill="#94A3B8" font-family="Inter,system-ui,sans-serif" font-size="11">{subtitle}</text>\n'
        '</svg>\n'
    )


def build_docs_and_subs_packages(
    build_pdf_bytes: Callable[[str, str, list[tuple[str, list[str]]]], bytes],
    license_text: Callable[[str, str], str],
) -> dict[str, dict[str, str | bytes]]:
    """Build all 13 PDF handbook/workbook archives and all 9 subscription Release #1 bundles."""
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # --- 13 Multi-Page PDF Handbooks & Editable Engineering Workbooks ---
    handbook_defs: list[tuple[str, str, str, list[tuple[str, list[str]]], dict[str, str]]] = [
        (
            "postgresql-indexing-handbook-v1.5.zip",
            "Production PostgreSQL Indexing & Query Tuning Handbook",
            "PostgreSQL-Indexing-Handbook.pdf",
            [
                ("Chapter 1: Reading EXPLAIN (ANALYZE, BUFFERS)", [
                    "Always include BUFFERS alongside ANALYZE so you see shared cache hits vs disk reads.",
                    "Investigate Sequential Scans on tables above 50,000 rows whenever selectivity < 5%.",
                    "Compare estimated rows against actual rows to detect stale planner ANALYZE histograms.",
                    "Watch Sort Method: external merge Disk signals work_mem is too small for the active sort.",
                ]),
                ("Chapter 2: Composite, Covering & Partial Indexes", [
                    "Put equality columns before inequality/range columns: (tenant_id, status, created_at DESC).",
                    "Add INCLUDE (total_amount, currency) to satisfy frequent list projections via Index-Only Scan.",
                    "Partial indexes WHERE deleted_at IS NULL keep active lookup trees compact and hot in RAM.",
                    "Pair JSONB containment queries with GIN jsonb_path_ops instead of generic btree scans.",
                ]),
                ("Chapter 3: Zero-Lock Index Maintenance in Production", [
                    "Use CREATE INDEX CONCURRENTLY during deployment windows so writes are never blocked.",
                    "After deploying a replacement composite index, inspect pg_stat_user_indexes for dead indexes.",
                    "Track heap bloat and dead tuples with pg_stat_user_tables to tune per-table autovacuum.",
                ]),
            ],
            {
                "sql/01-composite-covering-index.sql": 'CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_user_status ON "Order" ("userId", "status") INCLUDE ("totalAmount", "createdAt");\n',
                "sql/02-partial-published-products.sql": 'CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_published_cat ON "Product" ("categoryId", "salesCount" DESC) WHERE "status" = \'PUBLISHED\';\n',
                "sql/03-unused-index-audit.sql": "SELECT relname AS table_name, indexrelname AS index_name, idx_scan, pg_size_pretty(pg_relation_size(indexrelid)) AS size FROM pg_stat_user_indexes WHERE idx_scan = 0 ORDER BY pg_relation_size(indexrelid) DESC;\n",
            },
        ),
        (
            "saas-security-auth-playbook-v1.3.zip",
            "Web App Security & Auth Hardening Playbook",
            "Web-App-Security-Playbook.pdf",
            [
                ("Chapter 1: Authentication, JWT & Password Storage", [
                    "Hash passwords with bcrypt (cost >= 10) or Argon2id; never log raw credentials or tokens.",
                    "Enforce short JWT access lifetimes and validate issuer/audience/role claims server-side.",
                    "Disable demo credential auto-fill panels in production builds prior to public release.",
                ]),
                ("Chapter 2: Payment & Webhook Integrity", [
                    "Never mark orders PAID or unlock digital downloads based solely on unverified client query strings.",
                    "Verify Standard Webhooks HMAC signatures (webhook-id.timestamp.rawBody) in constant time.",
                    "Protect replay windows (e.g., 300s clock skew) and wrap fulfillment inside idempotent transactions.",
                ]),
                ("Chapter 3: Transport, CORS & API Surface Hygiene", [
                    "Lock CORS origins strictly to verified deployment URLs and enforce Helmet security headers.",
                    "Validate request inputs with Zod schemas before touching Prisma queries or database writes.",
                ]),
            ],
            {
                "checklists/pre-launch-security.md": "# Production Security Pre-Launch Checklist\n- [ ] Rotate all JWT, webhook, and database secrets before production cutover\n- [ ] Verify timing-safe HMAC webhook verification returns 401 on tampered payloads\n- [ ] Verify uncaptured orders cannot resolve digital file downloads\n- [ ] Confirm Helmet HSTS, X-Content-Type-Options, and strict CORS allowlist\n",
                "src/verifyStandardWebhook.ts": "import crypto from 'crypto';\nexport function verifyWebhookHeader(secret: string, id: string, ts: string, raw: string, b64Sig: string): boolean {\n  const expected = crypto.createHmac('sha256', secret).update(`${id}.${ts}.${raw}`).digest('base64');\n  const clean = b64Sig.replace(/^v1,/, '').trim();\n  return clean.length === expected.length && crypto.timingSafeEqual(Buffer.from(clean), Buffer.from(expected));\n}\n",
            },
        ),
        (
            "llm-structured-eval-kit-v1.2.zip",
            "LLM Structured Output & Eval Starter Guide",
            "LLM-Structured-Output-Guide.pdf",
            [
                ("Chapter 1: Deterministic JSON Schema Contracts", [
                    "Constrain outputs with explicit JSON Schema required keys, enums, and max string lengths.",
                    "Validate model output with Zod or JSON Schema before writing records to PostgreSQL.",
                ]),
                ("Chapter 2: Automated Regression Evaluation", [
                    "Maintain versioned golden prompt test fixtures in Git and score every prompt edit.",
                    "Track schema parse rate, field completeness, and latency regressions per model release.",
                ]),
            ],
            {
                "schemas/product-metadata.schema.json": json.dumps({
                    "$schema": "https://json-schema.org/draft/2020-12/schema",
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["title", "category", "summary", "priceInr"],
                    "properties": {
                        "title": {"type": "string", "minLength": 5},
                        "category": {"type": "string"},
                        "summary": {"type": "string", "minLength": 20},
                        "priceInr": {"type": "number", "minimum": 1},
                    },
                }, indent=2) + "\n",
                "evals/golden_cases.jsonl": '{"id":"case-1","expected_keys":["title","category","summary","priceInr"]}\n{"id":"case-2","expected_keys":["title","category","summary","priceInr"]}\n',
                "evals/run_eval.py": "import json\ndef validate_record(rec: dict) -> tuple[bool, list[str]]:\n    required = ('title', 'category', 'summary', 'priceInr')\n    missing = [k for k in required if not rec.get(k)]\n    return len(missing) == 0, missing\n",
            },
        ),
        (
            "saas-launch-playbook-v1.0.zip",
            "SaaS Product Launch & Change Management Playbook",
            "Guide.pdf",
            [
                ("1. Pre-Launch Infrastructure Verification", [
                    "Verify production PostgreSQL backups, connection pooling limits, and migration status.",
                    "Confirm production payment webhook endpoints return HTTP 200 on live payment settlement.",
                ]),
                ("2. Cutover & Rollback Discipline", [
                    "Ensure every release supports single-command rollback and preserves database compatibility.",
                    "Audit customer-facing receipts, download links, and email delivery before announcement.",
                ]),
            ],
            {
                "launch-checklist.csv": "Phase,Task,Owner,VerificationMethod,Done\nDatabase,Verify Neon automated snapshots and indexes,Backend,CLI Describe Check,true\nCheckout,Confirm live hosted checkout redirect and return verification,Engineering,Live Integration Test,true\nAssets,Confirm all digital archive SHA checksums and sizes match catalog,Release,Manifest Sync Check,true\nAuth,Remove non-production quick-login helpers and rotate admin password,Security,Browser Inspection,true\n",
                "checklists/rollback-runbook.md": "# Production Rollback Runbook\n1. Re-point production deployment to prior immutable build artifact.\n2. Avoid destructive down-migrations unless forward column rollback is tested.\n3. Re-verify `/api/health` and live checkout redirect round-trip.\n",
            },
        ),
        (
            "system-design-guide-v2.1.zip",
            "System Design Interview & Production Architecture Guide",
            "Guide.pdf",
            [
                ("1. Back-of-the-Envelope Capacity Planning", [
                    "Estimate steady QPS = (DAU * avg requests) / 86400; provision headroom for 4x peak bursts.",
                    "Size PostgreSQL connection pools around active compute vCPU count to prevent lock thrashing.",
                ]),
                ("2. Idempotent Payment & Async Fulfillment", [
                    "Combine synchronous return verification with asynchronous signed webhook settlement.",
                    "Separate append-only ledger records from cached storefront projections.",
                ]),
            ],
            {
                "capacity-sheet.csv": "Metric,Formula,ExampleValue,Notes\nAverage_QPS,DAU * req_per_user / 86400,231.5,100k DAU * 200 reqs\nPeak_QPS,Average_QPS * burst_factor,926.0,4x peak launch factor\nArchive_Bandwidth_MBps,Downloads_per_sec * Avg_MB,18.4,Edge cached or pre-signed download links\n",
                "diagrams/fulfillment-architecture.md": "# Idempotent Payment & Delivery Architecture\n1. Store creates PENDING order + Checkout Configuration session.\n2. Hosted gateway executes payment and redirects to confirmation page + fires HMAC webhook.\n3. Transactional fulfillment increments salesCount, issues APEX-LIC key, and mints expiring DownloadPermission token.\n",
            },
        ),
        (
            "eng-onboarding-handbook-v1.2.zip",
            "Remote Engineering Onboarding & 30-60-90 Handbook",
            "Guide.pdf",
            [
                ("1. First 30 Days: Environment & Domain Fluency", [
                    "Clone repository, bootstrap PostgreSQL schema, execute test suite cleanly on Day 1.",
                    "Ship one well-scoped bugfix or telemetry improvement within Week 1.",
                ]),
                ("2. Days 60-90: Ownership & Incident Readiness", [
                    "Lead one architecture RFC, conduct zero-downtime migration review, and join on-call rotation.",
                ]),
            ],
            {
                "handbook/30-60-90-plan.md": "# 30-60-90 Day Engineering Onboarding Plan\n## Days 1-30\n- Set up local dev runtime, run migrations and full integration test suite.\n- Pair on checkout and digital delivery flows.\n## Days 31-60\n- Own a full feature slice from database schema through React UI and E2E tests.\n## Days 61-90\n- Author an Architecture Decision Record and lead release verification.\n",
                "handbook/pr-review-norms.md": "# Pull Request Review Norms\n- Verify automated tests cover failure paths as well as happy paths.\n- Confirm zero unredacted secrets, debug console logs, or UI regressions.\n",
            },
        ),
        (
            "saas-financial-model-v1.1.zip",
            "SaaS Unit Economics & Runway Spreadsheet Model",
            "Guide.pdf",
            [
                ("1. Core Unit Economics Definitions", [
                    "Track Net Dollar Retention (NDR), Gross Margin, Payback Period, and Monthly Churn explicitly.",
                    "Separate one-time license sales from recurring annual and monthly subscription cohorts.",
                ]),
                ("2. Scenario Sensitivity Planning", [
                    "Model conservative, baseline, and high-growth retention curves before increasing cloud fixed costs.",
                ]),
            ],
            {
                "model/unit-economics-12m.csv": "Month,NewCustomers,ActiveCustomers,AvgArpuInr,MRR_Inr,GrossMarginPct,MonthlyChurnPct\n1,25,25,1999,49975,88,2.5\n2,30,54,1999,107946,88,2.4\n3,38,91,1999,181909,89,2.2\n4,45,134,1999,267866,89,2.0\n",
                "docs/metrics-glossary.md": "# SaaS Financial Metrics Reference\n- **MRR**: Monthly Recurring Revenue from active subscriptions excluding one-time license fees.\n- **Gross Margin**: (Revenue - Payment Gateway Fees - Hosting COGS) / Revenue.\n",
            },
        ),
        (
            "incident-runbook-suite-v1.3.zip",
            "Blameless Postmortem & Incident Runbook Suite",
            "Guide.pdf",
            [
                ("1. Incident Triage & Severity Classification", [
                    "SEV-1: Production checkout outage, data corruption, or broken asset delivery.",
                    "Mitigate customer impact first (rollback or fail-open safely) before root-cause forensics.",
                ]),
                ("2. Blameless Postmortem Standards", [
                    "Document exact UTC timeline, contributing system gaps, and time-bound preventative engineering actions.",
                ]),
            ],
            {
                "runbooks/postmortem-template.md": "# Blameless Incident Postmortem\n## Executive Summary\nDescribe user-visible impact, duration, and resolution.\n## Exact Timeline (UTC)\n- HH:MM Detection alert triggered\n- HH:MM Mitigation deployed\n- HH:MM Service metrics verified healthy\n## Root Cause & Contributing Factors\nDocument systemic gaps rather than individual blame.\n## Preventative Engineering Actions\n- [ ] Add regression test covering failure condition\n",
                "runbooks/severity-matrix.csv": "Severity,Definition,ResponseSLA_Minutes,EscalationChannel\nSEV-1,Checkout or digital download outage,15,On-Call Lead + Engineering Manager\nSEV-2,Degraded latency or partial UI filter error,60,Product Engineering Team\nSEV-3,Non-critical visual polish or admin report delay,480,Next Sprint Triage\n",
            },
        ),
        (
            "freelance-sow-pack-v1.0.zip",
            "Freelance Client Proposal & Statement of Work Pack",
            "Guide.pdf",
            [
                ("1. Defining Unambiguous Acceptance Criteria", [
                    "Tie each billing milestone directly to verifiable deliverables and automated checks.",
                    "Include explicit change-order pricing rules for out-of-scope feature additions.",
                ]),
            ],
            {
                "docs/statement-of-work.md": "# Statement of Work Framework\n## 1. Scope & Deliverables\n- Responsive Storefront UI, REST API Integration, Production Database Deployment, Verification Report.\n## 2. Milestone Payment Schedule\n- Milestone 1 (40%): Architecture & Core Checkout Integration.\n- Milestone 2 (40%): Full Catalog, Digital Vault & Admin Controls.\n- Milestone 3 (20%): Production Cutover & Documentation Handover.\n## 3. Acceptance Window\nClient has 5 business days per milestone to test against agreed acceptance tests.\n",
                "docs/change-order-addendum.md": "# Change Order Addendum\n- **Requested Change**: [Summary]\n- **Impact on Timeline**: [Number of business days]\n- **Fixed Adjustment Fee**: [Amount]\n",
            },
        ),
        (
            "app-policy-starters-v1.0.zip",
            "Indie App Privacy & Terms Template Pack",
            "Guide.pdf",
            [
                ("1. Operational Privacy & Checkout Disclosures", [
                    "Document clearly what customer email, IP, and order metadata your storefront stores and why.",
                    "Specify digital refund policy clearly before hosted checkout capture (have qualified legal counsel review).",
                ]),
            ],
            {
                "templates/privacy-notice-framework.md": "# Privacy Policy Framework (Review with Legal Counsel)\n## 1. Information We Collect\n- Account identity (name, email), order billing totals, and digital delivery audit timestamps.\n- Payment card details are collected directly by our PCI-compliant hosted payment gateway and never stored on storefront servers.\n## 2. Data Retention & Deletion Requests\nContact support@yourdomain.com to export or erase personal profile data subject to statutory invoice retention rules.\n",
                "templates/digital-refund-policy.md": "# Digital License & Subscription Terms Framework\n- One-time software archives include commercial usage rights and 12 months of patch updates.\n- Recurring subscriptions may be canceled anytime prior to the next billing cycle renewal.\n",
            },
        ),
        (
            "tech-writing-calendar-v1.1.zip",
            "Developer Content Calendar & Technical Writing Kit",
            "Guide.pdf",
            [
                ("1. Problem-First Technical Tutorials", [
                    "Lead every article with exact production code, constraints, and reproducible benchmarks.",
                    "Avoid vague marketing fluff; pair architectural diagrams with copy-pasteable TypeScript or SQL.",
                ]),
            ],
            {
                "editorial-calendar.csv": "Week,Title,TargetAudience,PrimaryArtifact,Status\nW1,PostgreSQL Partial & Covering Indexes in Production,Backend Engineers,SQL Benchmarks,Scheduled\nW2,Idempotent Payment Webhooks with Standard HMAC Verification,Full-Stack Devs,TypeScript Verifier,Drafting\nW3,Bento Dashboard Grids with Zero Cumulative Layout Shift,Frontend Devs,React TSX Demo,Ready\n",
                "templates/release-changelog-template.md": "# Release vX.Y.Z Changelog\n## Added\n- New multi-tenant permission guard middleware.\n## Fixed\n- Hardened post-checkout return settlement verification.\n",
            },
        ),
        (
            "wcag-audit-workbook-v1.2.zip",
            "UI/UX Accessibility (WCAG 2.2 AA) Audit Workbook",
            "Guide.pdf",
            [
                ("1. Perceivable & Operable Storefront Checks", [
                    "Enforce >= 4.5:1 contrast for body copy and >= 3:1 for large headings and UI controls.",
                    "Verify complete keyboard tab reachability on navigation drawers, search modals, and checkout forms.",
                ]),
            ],
            {
                "wcag-2.2-aa-checklist.csv": "SuccessCriterion,Level,ComponentScope,VerificationRule,Severity\n1.4.3 Contrast (Minimum),AA,Buttons Badges Cards,Ensure contrast ratio >= 4.5:1 for normal text,High\n2.1.1 Keyboard,AA,Navigation Cart Checkout,All interactive controls operable without mouse,High\n2.4.7 Focus Visible,AA,Form Inputs & Links,Clear focus ring visible across all states,Medium\n",
                "scripts/check-contrast.mjs": "export function hexContrastRatio(hexA, hexB) {\n  const parse = (h) => h.replace('#', '').match(/.{2}/g).map((x) => parseInt(x, 16) / 255);\n  const lum = (rgb) => rgb.map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);\n  const [l1, l2] = [lum(parse(hexA)), lum(parse(hexB))].sort((a, b) => b - a);\n  return Number(((l1 + 0.05) / (l2 + 0.05)).toFixed(2));\n}\n",
            },
        ),
        (
            "db-migration-playbook-v1.1.zip",
            "Database Zero-Downtime Migration Checklist & Playbook",
            "Guide.pdf",
            [
                ("1. Expand-Contract Pattern for Live PostgreSQL Tables", [
                    "Step 1 (Expand): Add nullable columns or new tables without exclusive locks.",
                    "Step 2 (Dual Write & Backfill): Backfill in small batches (5,000 rows) with short pauses.",
                    "Step 3 (Validate & Contract): Add NOT NULL CHECK constraints NOT VALID then VALIDATE CONSTRAINT.",
                ]),
            ],
            {
                "sql/01_expand_nullable_column.sql": 'ALTER TABLE "Product" ADD COLUMN IF NOT EXISTS "checksumSha256" TEXT;\nCREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_checksum ON "Product" ("checksumSha256");\n',
                "sql/02_validate_constraint_safely.sql": '-- Add constraint without scanning the entire table under an AccessExclusiveLock\nALTER TABLE "Order" ADD CONSTRAINT chk_order_total_nonneg CHECK ("totalAmount" >= 0) NOT VALID;\nALTER TABLE "Order" VALIDATE CONSTRAINT chk_order_total_nonneg;\n',
                "checklists/zero-downtime-migration.md": "# Zero-Downtime Migration Checklist\n- [ ] Run migration against staging snapshot first\n- [ ] Ensure no `ALTER TABLE ... ADD COLUMN ... DEFAULT ... NOT NULL` rewrites on legacy versions\n- [ ] Confirm `CREATE INDEX CONCURRENTLY` runs outside multi-statement transaction block\n",
            },
        ),
    ]

    for fname, title, pdf_name, sections, extra_files in handbook_defs:
        pdf_bytes = build_pdf_bytes(title, "Original Engineering & Creator Production Edition", sections)
        bundle: dict[str, str | bytes] = {
            "README.md": f"# {title}\n\nIncludes full multi-section `{pdf_name}`, SQL/code implementations, checklists, and commercial license.\n",
            "LICENSE.txt": license_text(title, "Commercial Single/Team Use (Up to 12 Months Updates)"),
            pdf_name: pdf_bytes,
            **extra_files,
        }
        pkgs[fname] = bundle

    # --- 9 Recurring Subscription Release #1 Bundles ---
    sub_scope = "Active Monthly or Annual Subscription Term"
    pkgs.update(
        {
            "apex-cloud-api-pass-v1.0.zip": {
                **make_pkg_files("apex-cloud-api-pass-sdk", "Apex Cloud API & AI Studio Pass TypeScript SDK"),
                "README.md": "# Apex Cloud API & AI Studio Pass SDK v1.0.0\n\nTyped API client with jittered exponential retry backoff and rate-limit header parser.\n",
                "LICENSE.txt": license_text("Apex Cloud API & AI Studio Pass", sub_scope),
                ".env.example": "APEX_API_BASE_URL=https://api.apexstore.example\nAPEX_API_KEY=replace_with_issued_key\n",
                "src/rateLimitParser.ts": """export interface QuotaHeaders {
  limit: number;
  remaining: number;
  resetAfterSeconds: number;
}

export function parseQuotaHeaders(headers: Headers): QuotaHeaders {
  return {
    limit: parseInt(headers.get('x-ratelimit-limit') || '100000', 10),
    remaining: parseInt(headers.get('x-ratelimit-remaining') || '100000', 10),
    resetAfterSeconds: parseInt(headers.get('retry-after') || '0', 10),
  };
}
""",
                "src/client.ts": """export interface ApiRequestOptions {
  path: string;
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE';
  body?: unknown;
  maxRetries?: number;
}

export async function callApexApi<T>(baseUrl: string, apiKey: string, opts: ApiRequestOptions): Promise<T> {
  const maxRetries = opts.maxRetries ?? 3;
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    const res = await fetch(`${baseUrl.replace(/\\/$/, '')}${opts.path}`, {
      method: opts.method || 'GET',
      headers: { Authorization: `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
      body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
    });
    if (res.ok) return (await res.json()) as T;
    if (res.status !== 429 && res.status < 500) {
      throw new Error(`Apex API error ${res.status}`);
    }
    if (attempt < maxRetries) {
      await new Promise((r) => setTimeout(r, 150 * Math.pow(2, attempt)));
    }
  }
  throw new Error('Apex API retries exhausted');
}
""",
                "tests/rateLimitParser.test.ts": """import { describe, expect, it } from 'vitest';
import { parseQuotaHeaders } from '../src/rateLimitParser';

describe('Quota Header Parser', () => {
  it('parses rate limit and retry-after headers cleanly', () => {
    const headers = new Headers({ 'x-ratelimit-limit': '100000', 'x-ratelimit-remaining': '99420', 'retry-after': '12' });
    expect(parseQuotaHeaders(headers)).toEqual({ limit: 100000, remaining: 99420, resetAfterSeconds: 12 });
  });
});
""",
            },
            "monthly-ui-template-vault-pass-v1.0.zip": {
                **make_pkg_files("monthly-ui-template-vault", "Monthly UI & Component Drop Vault Release #01"),
                "README.md": "# Monthly UI & Component Drop Vault — Release #01\n\nIncludes full CommandPaletteModal + PricingComparisonGrid TSX components and tokens.\n",
                "LICENSE.txt": license_text("Monthly UI & Component Drop Vault Pass", sub_scope),
                "release-schedule.json": json.dumps({"release": "2026.12", "cadence": "Monthly", "components": ["CommandPaletteModal", "PricingComparisonGrid"]}, indent=2) + "\n",
                "src/components/CommandPaletteModal.tsx": """import React, { useMemo, useState } from 'react';

export interface PaletteItem {
  id: string;
  title: string;
  section: string;
  onSelect: () => void;
}

export const CommandPaletteModal: React.FC<{
  open: boolean;
  items: PaletteItem[];
  onClose: () => void;
}> = ({ open, items, onClose }) => {
  const [query, setQuery] = useState('');
  const filtered = useMemo(
    () => items.filter((i) => `${i.section} ${i.title}`.toLowerCase().includes(query.trim().toLowerCase())),
    [items, query]
  );

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-slate-950/50 p-6 pt-24">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white shadow-2xl overflow-hidden">
        <input
          autoFocus
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search commands, orders, or products..."
          className="w-full border-b border-slate-100 px-4 py-3 text-sm outline-none"
        />
        <ul className="max-h-72 overflow-y-auto p-2 space-y-1">
          {filtered.map((item) => (
            <li key={item.id}>
              <button
                onClick={() => { item.onSelect(); onClose(); }}
                className="w-full rounded-lg px-3 py-2 text-left text-xs font-medium text-slate-800 hover:bg-slate-100 flex justify-between"
              >
                <span>{item.title}</span>
                <span className="text-[10px] text-slate-400">{item.section}</span>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
""",
                "tests/vaultDrop.test.ts": """import { describe, expect, it } from 'vitest';
import { CommandPaletteModal } from '../src/components/CommandPaletteModal';

describe('Monthly UI Vault Release #01', () => {
  it('exports CommandPaletteModal component', () => {
    expect(typeof CommandPaletteModal).toBe('function');
  });
});
""",
            },
            "dev-architecture-community-pass-v1.0.zip": {
                "README.md": "# Developer Architecture & Code Review Pass — Release #01\n\nIncludes production ADR reference example, clean ADR & RFC templates, and backend review checklists.\n",
                "LICENSE.txt": license_text("Developer Architecture & Code Review Pass", sub_scope),
                "adr/ADR-001-idempotent-payment-settlement.md": """# ADR-001: Idempotent Order Settlement for Hosted Payment Redirects

## Status
Accepted

## Context
Customers returning from an external hosted payment gateway may reload the confirmation page or arrive concurrently with an asynchronous webhook event. Relying on a single unauthenticated query parameter creates race conditions and potential duplicate license issuance.

## Decision
1. Encapsulate payment capture inside a single PostgreSQL transaction `fulfillPaidOrder`.
2. Re-check `order.paymentStatus === 'CAPTURED'` first so repeated webhook or return calls return the settled state idempotently.
3. Gate digital archive downloads directly on `CAPTURED` status plus expiring `DownloadPermission` tokens.

## Consequences
Zero duplicate `DigitalLicense` records or `salesCount` increments even under concurrent redirect + webhook retries.
""",
                "rfc/RFC-TEMPLATE.md": """# RFC: [System Change Title]

## Problem Statement
State the measurable limitation, user impact, or bottleneck being addressed.

## Proposed Design
Summarize API boundaries, database schema changes, and failure handling.

## Rollback & Observability
Document backward-compatibility strategy, alerting thresholds, and feature flags.
""",
                "checklists/production-pr-review.md": """# Production Code Review Checklist
- [ ] All state-changing endpoints validate request payloads cleanly.
- [ ] Database transactions guard against concurrent duplicate fulfillment.
- [ ] Zero secrets or mock bypass flags exist in client or server runtime paths.
""",
            },
            "ts-react-drops-pass-v1.0.zip": {
                **make_pkg_files("ts-react-drops-release-01", "Weekly TypeScript & React Drops Pass — Drop #01"),
                "README.md": "# Weekly TypeScript & React Component Drops Pass — Drop #01\n\nProduction FilterableDataGrid + DropCard + useDebouncedValue hook.\n",
                "LICENSE.txt": license_text("Weekly TypeScript & React Component Drops Pass", sub_scope),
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
                "src/components/DropCard.tsx": """import React from 'react';

export interface DropCardProps {
  releaseTag: string;
  title: string;
  summary: string;
  onInspect: () => void;
}

export const DropCard: React.FC<DropCardProps> = ({ releaseTag, title, summary, onInspect }) => (
  <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm flex flex-col justify-between gap-4">
    <div>
      <span className="inline-block rounded-full bg-slate-900 px-2.5 py-0.5 text-[10px] font-bold uppercase text-white">
        {releaseTag}
      </span>
      <h3 className="mt-2.5 text-sm font-bold text-slate-900">{title}</h3>
      <p className="mt-1 text-xs leading-relaxed text-slate-600">{summary}</p>
    </div>
    <button onClick={onInspect} className="w-full rounded-lg border border-slate-200 py-2 text-xs font-semibold text-slate-800 hover:bg-slate-50">
      Inspect Package Files
    </button>
  </article>
);
""",
                "tests/dropCard.test.ts": """import { describe, expect, it } from 'vitest';
import { DropCard } from '../src/components/DropCard';

describe('TS React Drops Release #01', () => {
  it('exports DropCard component', () => {
    expect(typeof DropCard).toBe('function');
  });
});
""",
            },
            "devops-iac-pass-v1.0.zip": {
                "README.md": "# DevOps Terraform & Kubernetes Updates Pass — Release #01\n\nIncludes ECS ALB health check Terraform module, K8s PodDisruptionBudget manifest, and pre-deploy verification script.\n",
                "LICENSE.txt": license_text("DevOps Terraform & Kubernetes Blueprint Updates Pass", sub_scope),
                "release-manifest.json": json.dumps({"release": "2026.12.1", "modules": ["terraform/ecs-healthcheck.tf", "k8s/pod-disruption-budget.yaml"]}, indent=2) + "\n",
                "terraform/ecs-healthcheck.tf": """resource "aws_lb_target_group" "api" {
  name        = "apexstore-api-tg"
  port        = 5000
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = var.vpc_id

  health_check {
    path                = "/api/health"
    interval            = 30
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 3
    matcher             = "200"
  }
}
""",
                "k8s/pod-disruption-budget.yaml": """apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: apexstore-api-pdb
  namespace: production-apps
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: apexstore-api
""",
                "scripts/pre-deploy-check.sh": "#!/usr/bin/env sh\nset -eu\nterraform fmt -check -recursive\necho 'Terraform formatting check passed'\n",
            },
            "brand-svg-club-pass-v1.0.zip": {
                "README.md": "# Creative Brand Assets & SVG Illustration Club Pass — Release #01\n\nVector trust seals, digital license badges, and React wrapper component.\n",
                "LICENSE.txt": license_text("Creative Brand Assets & SVG Illustration Club Pass", sub_scope),
                "tokens/brand-palette.json": json.dumps({"ink": "#0F172A", "emerald": "#10B981", "blue": "#3B82F6", "amber": "#F59E0B"}, indent=2) + "\n",
                "badges/verified-checkout-seal.svg": _svg_badge("Verified Checkout", "Encrypted Gateway Protection", "#10B981"),
                "badges/instant-vault-delivery.svg": _svg_badge("Instant Vault Access", "Signed Archive + License Key", "#3B82F6"),
                "badges/commercial-ip-license.svg": _svg_badge("Commercial IP License", "12 Months Minor Patch Updates", "#F59E0B"),
                "react/TrustSealGrid.tsx": """import React from 'react';
export const TRUST_SEALS = [
  'badges/verified-checkout-seal.svg',
  'badges/instant-vault-delivery.svg',
  'badges/commercial-ip-license.svg',
] as const;
""",
            },
            "backend-security-pass-v1.0.zip": {
                **make_pkg_files("backend-security-digest-01", "Backend Security & API Hardening Digest Pass — Release #01"),
                "README.md": "# Backend Security & API Hardening Digest Pass — Release #01\n\nConstant-time signature comparator, timestamp tolerance validator, and HTTP security header middleware.\n",
                "LICENSE.txt": license_text("Backend Security & API Hardening Digest Pass", sub_scope),
                "src/timingSafeCompare.ts": """import crypto from 'crypto';

export function timingSafeHexCompare(aHex: string, bHex: string): boolean {
  if (!aHex || !bHex || aHex.length !== bHex.length) return false;
  try {
    return crypto.timingSafeEqual(Buffer.from(aHex, 'hex'), Buffer.from(bHex, 'hex'));
  } catch {
    return false;
  }
}

export function isTimestampWithinWindow(tsSeconds: number, toleranceSeconds = 300, nowSeconds = Math.floor(Date.now() / 1000)): boolean {
  return Number.isFinite(tsSeconds) && Math.abs(nowSeconds - tsSeconds) <= toleranceSeconds;
}
""",
                "checklists/security-checklist.md": "# API Hardening Audit Checklist\n- [ ] Verify timing-safe comparison on all webhook HMAC signatures.\n- [ ] Reject download tokens whenever order paymentStatus !== 'CAPTURED'.\n- [ ] Strip test credential autofill helpers before building client bundle.\n",
                "tests/security.test.ts": """import { describe, expect, it } from 'vitest';
import { isTimestampWithinWindow, timingSafeHexCompare } from '../src/timingSafeCompare';

describe('Security Pass Utilities', () => {
  it('validates replay tolerances and equal-length hex digests', () => {
    expect(isTimestampWithinWindow(1000, 300, 1200)).toBe(true);
    expect(isTimestampWithinWindow(1000, 300, 1400)).toBe(false);
    expect(timingSafeHexCompare('abcdef', 'abcdef')).toBe(true);
    expect(timingSafeHexCompare('abcdef', 'abcdee')).toBe(false);
  });
});
""",
            },
            "notion-club-pass-v1.0.zip": {
                "README.md": "# Creator Productivity & Notion Workspace Club Pass — Release #01\n\nImportable CSV sprint trackers, quarterly OKR planner, and launch retrospective templates.\n",
                "LICENSE.txt": license_text("Creator Productivity & Notion Workspace Club Pass", sub_scope),
                "templates/sprint-board.csv": "TaskID,Title,Track,Status,Owner,EstimateHours\nSP-101,Audit Digital Vault Archives,Engineering,In Progress,Platform Lead,4\nSP-102,Verify Live Hosted Checkout Redirects,QA,Ready,Release Engineer,3\nSP-103,Publish Monthly UI Component Drop,Design,Planned,Design Lead,6\n",
                "templates/quarterly-okr-board.csv": "Objective,KeyResult,Baseline,Target,Quarter\nCheckout Reliability,Checkout Return Settlement Success Rate,98.0%,99.9%,Q1\nCatalog Quality,Digital Packages With Full Tests & Docs,15%,100%,Q1\n",
                "templates/weekly-retrospective.md": "# Weekly Creator & Shipping Retrospective\n## Shipped This Week\n- Summarize shipped product improvements and customer outcomes.\n## Bottlenecks Observed\n- Identify slow steps or manual handoffs to automate next week.\n",
            },
            "sql-profiling-pass-v1.0.zip": {
                "README.md": "# Full-Stack Performance & SQL Profiling Lab Pass — Release #01\n\nDiagnostic queries for pg_stat_statements, buffer cache hit ratios, table bloat, and lock waits.\n",
                "LICENSE.txt": license_text("Full-Stack Performance & SQL Profiling Lab Pass", sub_scope),
                "sql/01_index_audit.sql": "SELECT schemaname, relname, indexrelname, idx_scan, pg_size_pretty(pg_relation_size(indexrelid)) AS index_size FROM pg_stat_user_indexes ORDER BY idx_scan ASC, pg_relation_size(indexrelid) DESC LIMIT 30;\n",
                "sql/02_cache_hit_ratio.sql": "SELECT SUM(heap_blks_hit) / NULLIF(SUM(heap_blks_hit + heap_blks_read), 0) AS heap_hit_ratio, SUM(idx_blks_hit) / NULLIF(SUM(idx_blks_hit + idx_blks_read), 0) AS idx_hit_ratio FROM pg_statio_user_tables;\n",
                "sql/03_blocking_locks.sql": "SELECT blocked.pid AS blocked_pid, blocking.pid AS blocking_pid, LEFT(blocked.query, 120) AS blocked_query, LEFT(blocking.query, 120) AS blocking_query FROM pg_stat_activity blocked JOIN pg_stat_activity blocking ON blocking.pid = ANY(pg_blocking_pids(blocked.pid));\n",
            },
        }
    )

    return pkgs
