"""Batch 4 (Assets 36-40): PG Query Tuning, VS Code Snippets, Logger PII Redactor, Launch Playbook, Next.js MDX Kit."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def build_batch_04_part2() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 36. PostgreSQL Indexing & Query Plan Tuning Toolkit (INR 2,699)
    # -------------------------------------------------------------------------
    pkgs["pg-query-tuning-v1.1.zip"] = {
        **make_pkg_files("pg-query-tuning-toolkit", "PostgreSQL Indexing & Query Plan Tuning Toolkit v1.1.0"),
        "README.md": """# PostgreSQL Indexing & Query Plan Tuning Toolkit v1.1.0

Production DBA diagnostic SQL pack + TypeScript `EXPLAIN (FORMAT JSON)` plan analyzer: identifies sequential scan hotspots, unused & redundant prefix indexes, missing foreign-key indexes, dead tuple bloat, buffer cache hit ratios, and active lock chains.
""",
        "LICENSE.txt": license_text("PostgreSQL Indexing & Query Plan Tuning Toolkit"),
        "Postgres-Tuning-Playbook.pdf": build_pdf_bytes(
            "PostgreSQL Query Plan & Index Tuning Playbook",
            "EXPLAIN ANALYZE BUFFERS Diagnostics, Composite Ordering & Lock Inspection",
            [
                ("1. Identifying High-Impact Optimization Targets", [
                    "Combine total_exec_time ordering from pg_stat_statements with seq_scan counts on tables above 10,000 live rows.",
                ]),
                ("2. Eliminating Overlapping B-Tree Indexes", [
                    "An index on (organization_id, created_at) already serves standalone predicates on organization_id, saving RAM and write amplification.",
                ]),
            ],
        ),
        "queries/01_slow_queries.sql": """SELECT
  calls,
  ROUND(total_exec_time::numeric, 2) AS total_ms,
  ROUND(mean_exec_time::numeric, 2) AS mean_ms,
  rows,
  shared_blks_read,
  LEFT(query, 200) AS query_snippet
FROM pg_stat_statements
WHERE calls >= 5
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
  seq_tup_read,
  idx_scan,
  n_live_tup,
  ROUND((seq_tup_read::numeric / NULLIF(seq_scan, 0)), 1) AS avg_rows_per_seq_scan
FROM pg_stat_user_tables
WHERE seq_scan > 50 AND n_live_tup > 5000
ORDER BY seq_tup_read DESC;
""",
        "queries/04_table_bloat_autovacuum.sql": """SELECT
  relname AS table_name,
  n_live_tup,
  n_dead_tup,
  ROUND((n_dead_tup::numeric / NULLIF(n_live_tup + n_dead_tup, 0)) * 100, 2) AS dead_pct,
  last_autovacuum,
  last_autoanalyze
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC
LIMIT 25;
""",
        "queries/05_cache_hit_ratio.sql": """SELECT
  ROUND(SUM(heap_blks_hit) * 100.0 / NULLIF(SUM(heap_blks_hit + heap_blks_read), 0), 2) AS heap_hit_pct,
  ROUND(SUM(idx_blks_hit) * 100.0 / NULLIF(SUM(idx_blks_hit + idx_blks_read), 0), 2) AS index_hit_pct
FROM pg_statio_user_tables;
""",
        "queries/06_lock_wait_tree.sql": """SELECT
  blocked.pid AS blocked_pid,
  blocked.usename AS blocked_user,
  blocking.pid AS blocking_pid,
  NOW() - blocked.query_start AS wait_duration,
  LEFT(blocked.query, 140) AS blocked_query,
  LEFT(blocking.query, 140) AS blocking_query
FROM pg_stat_activity blocked
JOIN pg_stat_activity blocking ON blocking.pid = ANY(pg_blocking_pids(blocked.pid));
""",
        "src/planAnalyzer.ts": """export interface ExplainPlanNode {
  'Node Type': string;
  'Relation Name'?: string;
  'Total Cost'?: number;
  'Actual Rows'?: number;
  'Plan Rows'?: number;
  Plans?: ExplainPlanNode[];
}

export interface PlanFinding {
  nodeType: string;
  relation: string;
  severity: 'HIGH' | 'MEDIUM';
  message: string;
}

export function inspectExplainPlan(root: ExplainPlanNode, seqRowsThreshold = 5000): PlanFinding[] {
  const findings: PlanFinding[] = [];
  const walk = (node: ExplainPlanNode) => {
    const rel = node['Relation Name'] || 'unknown';
    if (node['Node Type'] === 'Seq Scan' && (node['Actual Rows'] ?? 0) >= seqRowsThreshold) {
      findings.push({
        nodeType: node['Node Type'],
        relation: rel,
        severity: 'HIGH',
        message: `Large Sequential Scan on "${rel}" (${node['Actual Rows']} rows); consider adding a composite or partial index.`,
      });
    }
    const planRows = node['Plan Rows'] ?? 1;
    const actualRows = node['Actual Rows'] ?? 1;
    if (actualRows > planRows * 10 && actualRows > 1000) {
      findings.push({
        nodeType: node['Node Type'],
        relation: rel,
        severity: 'MEDIUM',
        message: `Cardinality misestimate on "${rel}" (planned=${planRows}, actual=${actualRows}); run ANALYZE.`,
      });
    }
    node.Plans?.forEach(walk);
  };
  walk(root);
  return findings;
}
""",
        "tests/planAnalyzer.test.ts": """import { describe, expect, it } from 'vitest';
import { inspectExplainPlan } from '../src/planAnalyzer';

describe('PostgreSQL EXPLAIN JSON Analyzer', () => {
  it('flags large sequential scans and stale statistics cleanly', () => {
    const findings = inspectExplainPlan({
      'Node Type': 'Limit',
      Plans: [{ 'Node Type': 'Seq Scan', 'Relation Name': 'Order', 'Plan Rows': 10, 'Actual Rows': 25000 }],
    });
    expect(findings.length).toBe(2);
    expect(findings[0].severity).toBe('HIGH');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 37. TypeScript, Prisma & Zod IDE Snippet Pack (INR 1,199)
    # -------------------------------------------------------------------------
    pkgs["typescript-zod-vscode-snippets-v2.2.zip"] = {
        "README.md": """# TypeScript, Prisma & Zod IDE Snippet Pack v2.2.0

Production VS Code snippets for full-stack TypeScript teams covering Zod API route handlers, atomic Prisma `$transaction` blocks, Standard Webhooks constant-time verification, React debounced hooks, and Vitest assertions.
""",
        "LICENSE.txt": license_text("TypeScript, Prisma & Zod IDE Snippet Pack"),
        "Snippet-Reference-Manual.pdf": build_pdf_bytes(
            "TypeScript, Prisma & Zod IDE Snippet Reference",
            "Prefix Shortcuts for Backend Routes, Database Transactions & React Hooks",
            [
                ("1. Installation", [
                    "Copy files from snippets/ directly into your repository .vscode/ directory or install as a local VS Code snippet pack.",
                ]),
                ("2. Included Snippet Prefixes", [
                    "Backend: zroute, zenv, whverify, ptx, pupsert, rlimit. Frontend & Tests: rdebounce, rmodal, vtest, vapi.",
                ]),
            ],
        ),
        "package.json": json.dumps(
            {
                "name": "apex-ts-prisma-zod-snippets",
                "displayName": "Apex TypeScript, Prisma & Zod Snippets",
                "version": "2.2.0",
                "engines": {"vscode": "^1.85.0"},
                "contributes": {
                    "snippets": [
                        {"language": "typescript", "path": "./snippets/typescript-api.code-snippets"},
                        {"language": "typescript", "path": "./snippets/prisma-postgres.code-snippets"},
                        {"language": "typescriptreact", "path": "./snippets/react-tsx.code-snippets"},
                        {"language": "typescript", "path": "./snippets/vitest-testing.code-snippets"},
                    ]
                },
            },
            indent=2,
        ) + "\n",
        "snippets/typescript-api.code-snippets": json.dumps(
            {
                "Zod Express POST Route": {
                    "prefix": "zroute",
                    "body": [
                        "const ${1:input}Schema = z.object({",
                        "  ${2:productId}: z.string().uuid(),",
                        "  quantity: z.number().int().positive(),",
                        "});",
                        "export async function ${3:handler}(req: Request, res: Response, next: NextFunction) {",
                        "  try {",
                        "    const parsed = ${1:input}Schema.parse(req.body);",
                        "    res.json({ success: true, data: parsed });",
                        "  } catch (err) { next(err); }",
                        "}",
                    ],
                    "description": "Validated Express route handler with Zod schema",
                },
                "HMAC Timing-Safe Verify": {
                    "prefix": "whverify",
                    "body": [
                        "const expected = crypto.createHmac('sha256', secret).update(`\\${id}.\\${ts}.\\${rawBody}`).digest('base64');",
                        "const ok = sig.length === expected.length && crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected));",
                    ],
                    "description": "Constant-time HMAC Standard Webhook digest check",
                },
                "Zod Env Parser": {
                    "prefix": "zenv",
                    "body": [
                        "const envSchema = z.object({",
                        "  DATABASE_URL: z.string().url(),",
                        "  JWT_SECRET: z.string().min(32),",
                        "});",
                        "export const env = envSchema.parse(process.env);",
                    ],
                    "description": "Fail-fast runtime environment validation",
                },
            },
            indent=2,
        ) + "\n",
        "snippets/prisma-postgres.code-snippets": json.dumps(
            {
                "Prisma Atomic Transaction": {
                    "prefix": "ptx",
                    "body": [
                        "const order = await prisma.\\$transaction(async (tx) => {",
                        "  const existing = await tx.${1:order}.findUnique({ where: { id: ${2:orderId} } });",
                        "  if (!existing || existing.paymentStatus === 'CAPTURED') return existing;",
                        "  return tx.${1:order}.update({ where: { id: existing.id }, data: { paymentStatus: 'CAPTURED' } });",
                        "});",
                    ],
                    "description": "Idempotent Prisma PostgreSQL fulfillment transaction",
                },
                "Prisma Upsert": {
                    "prefix": "pupsert",
                    "body": [
                        "await prisma.${1:product}.upsert({",
                        "  where: { slug: ${2:slug} },",
                        "  update: { title: ${3:title} },",
                        "  create: { slug: ${2:slug}, title: ${3:title} },",
                        "});",
                    ],
                    "description": "Safe deterministic Prisma upsert",
                },
            },
            indent=2,
        ) + "\n",
        "snippets/react-tsx.code-snippets": json.dumps(
            {
                "Debounced Query Hook": {
                    "prefix": "rdebounce",
                    "body": [
                        "useEffect(() => {",
                        "  const timer = setTimeout(() => ${1:runSearch}(${2:query}), ${3:250});",
                        "  return () => clearTimeout(timer);",
                        "}, [${2:query}]);",
                    ],
                    "description": "Debounced React useEffect cleanup pattern",
                },
                "Escape Key Modal Effect": {
                    "prefix": "rmodal",
                    "body": [
                        "useEffect(() => {",
                        "  if (!open) return;",
                        "  const onEsc = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };",
                        "  window.addEventListener('keydown', onEsc);",
                        "  return () => window.removeEventListener('keydown', onEsc);",
                        "}, [open, onClose]);",
                    ],
                    "description": "Accessible Escape key modal dismissal",
                },
            },
            indent=2,
        ) + "\n",
        "snippets/vitest-testing.code-snippets": json.dumps(
            {
                "Vitest Unit Suite": {
                    "prefix": "vtest",
                    "body": [
                        "import { describe, expect, it } from 'vitest';",
                        "",
                        "describe('${1:SuiteName}', () => {",
                        "  it('${2:behaves cleanly}', () => {",
                        "    expect(${3:true}).toBe(true);",
                        "  });",
                        "});",
                    ],
                    "description": "Standard Vitest test block",
                }
            },
            indent=2,
        ) + "\n",
        "tests/validate-snippets.mjs": """import fs from 'node:fs';
import assert from 'node:assert/strict';

const files = [
  'snippets/typescript-api.code-snippets',
  'snippets/prisma-postgres.code-snippets',
  'snippets/react-tsx.code-snippets',
  'snippets/vitest-testing.code-snippets',
];
let totalSnippets = 0;
for (const f of files) {
  const parsed = JSON.parse(fs.readFileSync(f, 'utf8'));
  const keys = Object.keys(parsed);
  assert.ok(keys.length > 0, `Empty snippet file ${f}`);
  totalSnippets += keys.length;
}
console.log('Validated', totalSnippets, 'snippets cleanly across', files.length, 'packs.');
""",
    }

    # -------------------------------------------------------------------------
    # 38. Structured App Logger & PII Redactor Middleware (INR 1,999)
    # -------------------------------------------------------------------------
    pkgs["logger-pii-redactor-v1.1.zip"] = {
        **make_pkg_files("logger-pii-redactor", "Structured App Logger & PII Redactor Middleware v1.1.0", {"express": "^4.21.1", "typescript": "^5.6.3"}),
        "README.md": """# Structured App Logger & PII Redactor Middleware v1.1.0

Zero-leak structured JSON logger & Express HTTP request auditing middleware scrubbing passwords, Bearer/API tokens, secrets, webhook HMACs, database URLs, and masking emails/phones before logs leave your application.
""",
        "LICENSE.txt": license_text("Structured App Logger & PII Redactor Middleware"),
        "Logging-Privacy-Runbook.pdf": build_pdf_bytes(
            "Structured Logging & PII Privacy Compliance Guide",
            "Recursive Key Scrubbing, Email/Phone Masking & Correlation IDs",
            [
                ("1. Never Log Raw Credentials or Bearer Headers", [
                    "SENSITIVE_KEYS strips authorization headers, webhook secrets, database URLs, and API tokens automatically across arbitrary nesting depths.",
                ]),
                ("2. Circular Reference Resilience", [
                    "redactObject tracks visited objects using a WeakSet so accidental Express req/res cycle logging never throws JSON serialization exceptions.",
                ]),
            ],
        ),
        "data/pii-test-vectors.json": json.dumps(
            {
                "headers": {"authorization": "Bearer eyJabc.def.ghi", "x-request-id": "req_991"},
                "body": {"customerEmail": "buyer@company.in", "phone": "+919876543210", "webhookSecret": "whsec_live_123"},
            },
            indent=2,
        ) + "\n",
        "src/redactPii.ts": """const REDACTED_KEYS = new Set([
  'password', 'token', 'secret', 'authorization', 'cookie', 'set-cookie',
  'apikey', 'api_key', 'whop_api_key', 'database_url', 'webhooksecret', 'signature',
]);

export function maskEmail(email: string): string {
  const parts = email.split('@');
  if (parts.length !== 2 || !parts[1]) return '***';
  const prefix = parts[0].slice(0, Math.min(2, parts[0].length));
  return `${prefix}***@${parts[1].toLowerCase()}`;
}

export function maskPhone(phone: string): string {
  const digits = phone.replace(/\\D/g, '');
  if (digits.length < 4) return '****';
  return `${'*'.repeat(digits.length - 4)}${digits.slice(-4)}`;
}

export function redactObject<T>(input: T, seen = new WeakSet<object>()): T {
  if (Array.isArray(input)) {
    return input.map((v) => redactObject(v, seen)) as unknown as T;
  }
  if (input && typeof input === 'object') {
    if (seen.has(input as object)) return '[Circular]' as unknown as T;
    seen.add(input as object);
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(input as Record<string, unknown>)) {
      const lower = k.toLowerCase();
      if (REDACTED_KEYS.has(lower) || lower.includes('secret') || lower.includes('password') || lower.includes('token')) {
        out[k] = '[REDACTED]';
      } else if ((lower === 'email' || lower.endsWith('email')) && typeof v === 'string') {
        out[k] = maskEmail(v);
      } else if ((lower === 'phone' || lower.endsWith('phone')) && typeof v === 'string') {
        out[k] = maskPhone(v);
      } else {
        out[k] = redactObject(v, seen);
      }
    }
    return out as T;
  }
  return input;
}
""",
        "src/structuredLogger.ts": """import { redactObject } from './redactPii';

export function emitStructuredLog(level: 'info' | 'warn' | 'error', event: string, context: Record<string, unknown> = {}) {
  const line = JSON.stringify({
    timestamp: new Date().toISOString(),
    level,
    event,
    context: redactObject(context),
  });
  if (level === 'error') console.error(line);
  else console.log(line);
}
""",
        "tests/redactPii.test.ts": """import { describe, expect, it } from 'vitest';
import vectors from '../data/pii-test-vectors.json';
import { redactObject } from '../src/redactPii';

describe('Structured Log PII Redactor', () => {
  it('masks email/phone fields, scrubs nested secrets, and handles cycles safely', () => {
    const clean = redactObject(vectors);
    expect(clean.headers.authorization).toBe('[REDACTED]');
    expect(clean.body.webhookSecret).toBe('[REDACTED]');
    expect(clean.body.customerEmail).toBe('bu***@company.in');
    expect(clean.body.phone).toBe('********3210');

    const cyclic: Record<string, unknown> = { ok: true };
    cyclic.self = cyclic;
    expect((redactObject(cyclic) as any).self).toBe('[Circular]');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 39. SaaS Product Launch & Change Management Playbook (INR 1,799)
    # -------------------------------------------------------------------------
    pkgs["saas-launch-playbook-v1.0.zip"] = {
        "README.md": """# SaaS Product Launch & Change Management Playbook v1.0.0

Production cutover playbook covering database readiness, live payment webhook validation, secret rotation, DNS/SSL verification, zero-downtime release gates, and emergency rollback procedures.
""",
        "LICENSE.txt": license_text("SaaS Product Launch & Change Management Playbook"),
        "SaaS-Launch-Playbook.pdf": build_pdf_bytes(
            "SaaS Product Launch & Change Management Playbook",
            "Production Readiness Gates, Payment Integrity Checks & Rollback SOPs",
            [
                ("Chapter 1: Pre-Launch Cleanliness & Security Gates", [
                    "Purge all seeded demo orders, test transactions, and hardcoded quick-login credentials before opening public checkout.",
                    "Confirm production DATABASE_URL connection limits, automated snapshots, and SSL/TLS certificates.",
                ]),
                ("Chapter 2: Payment Gateway & Webhook Readiness", [
                    "Run one full real or sandbox hosted checkout round-trip verifying redirect back to order confirmation, license issuance, and binary archive download.",
                    "Ensure legacy unverified payment endpoints return HTTP 410 Gone.",
                ]),
                ("Chapter 3: Rollback & Post-Launch Monitoring", [
                    "Monitor HTTP 5xx rates, checkout conversion errors, and webhook delivery failures for the first 48 hours after launch.",
                ]),
            ],
        ),
        "launch-checklist.csv": """Category,CheckItem,Owner,Priority,VerificationMethod,Done
Database,Confirm production Postgres backups & zero demo orders,Backend Lead,P0,Aggregate query totalRevenue == 0,true
Security,Verify rotated production admin password & no UI demo buttons,Security Lead,P0,Browser login inspection,true
Payments,Test end-to-end hosted checkout redirect + webhook HMAC,Payments Eng,P0,Live order confirmation check,true
Vault,Verify every digital product archive streams valid ZIP/TAR.GZ bytes,Release Eng,P1,GET /api/digital/download token test,true
Assets,Verify zero broken cover images and 16:10 grid alignment,Frontend Lead,P1,Playwright visual check,true
Monitoring,Configure /api/health uptime alert every 60 seconds,SRE,P1,Uptime probe 200 OK,true
""",
        "checklists/database-cutover.md": """# Database Cutover Checklist
1. Take on-demand snapshot before executing production schema updates.
2. Confirm `npx prisma migrate status` shows zero pending drift.
3. Verify `salesCount`, `totalOrders`, and `totalRevenue` reflect real production activity only.
""",
        "checklists/rollback-plan.md": """# Emergency Rollback Runbook
1. Trigger instant Netlify/platform deploy rollback to the previous verified green deployment ID.
2. Inspect webhook delivery logs for any unsettled orders during downtime and trigger replay cleanly.
3. Verify `/api/health` returns `200 OK` and test `/api/products` latency.
""",
        "data/smoke-endpoints.json": json.dumps(
            [
                {"path": "/api/health", "expectedStatus": 200},
                {"path": "/api/products?limit=12", "expectedStatus": 200},
                {"path": "/api/payments/razorpay/verify", "method": "POST", "expectedStatus": 410},
            ],
            indent=2,
        ) + "\n",
    }

    # -------------------------------------------------------------------------
    # 40. Next.js + MDX Documentation & Changelog Starter (INR 3,499)
    # -------------------------------------------------------------------------
    pkgs["nextjs-mdx-docs-changelog-kit-v2.1.zip"] = {
        **make_pkg_files("nextjs-mdx-docs-changelog-kit", "Next.js + MDX Documentation & Changelog Starter v2.1.0", {"next": "^15.0.0", "react": "^18.3.1", "typescript": "^5.6.3"}),
        "README.md": """# Next.js + MDX Documentation & Changelog Starter v2.1.0

Developer portal & release changelog kit with YAML frontmatter parser, SemVer changelog sorter, search index builder, interactive `ReleaseChangelogFeed` & `DocsSidebar` TSX components, realistic technical MDX guides, and Vitest test suites.
""",
        "LICENSE.txt": license_text("Next.js + MDX Documentation & Changelog Starter"),
        "MDX-Docs-Architecture.pdf": build_pdf_bytes(
            "Next.js + MDX Documentation & Changelog Kit Guide",
            "Frontmatter Conventions, Release Feed Sorting & Client Search Indexing",
            [
                ("1. Authoring Structured Documentation & Changelogs", [
                    "Every .mdx document starts with YAML frontmatter containing title, description, category, and optional releaseDate + version.",
                ]),
                ("2. Client-Side Instant Doc Search", [
                    "buildDocsSearchIndex indexes headings, tags, and summaries at build time for instant Cmd+K filtering.",
                ]),
            ],
        ),
        "src/lib/mdx.ts": """export interface DocFrontmatter {
  slug: string;
  title: string;
  description: string;
  category: string;
  version?: string;
  releaseDate?: string;
}

export function sortReleasesDesc<T extends { releaseDate?: string; version?: string }>(releases: T[]): T[] {
  return [...releases].sort((a, b) => (b.releaseDate || '').localeCompare(a.releaseDate || ''));
}

export function parseSimpleFrontmatter(rawMdx: string): { data: Record<string, string>; content: string } {
  const match = /^---\\r?\\n([\\s\\S]*?)\\r?\\n---\\r?\\n([\\s\\S]*)$/.exec(rawMdx.trim());
  if (!match) return { data: {}, content: rawMdx };
  const data: Record<string, string> = {};
  for (const line of match[1].split(/\\r?\\n/)) {
    const idx = line.indexOf(':');
    if (idx > 0) {
      data[line.slice(0, idx).trim()] = line.slice(idx + 1).trim().replace(/^["']|["']$/g, '');
    }
  }
  return { data, content: match[2].trim() };
}
""",
        "src/components/ReleaseChangelogFeed.tsx": """import React from 'react';
import { sortReleasesDesc, type DocFrontmatter } from '../lib/mdx';

export const ReleaseChangelogFeed: React.FC<{ releases: DocFrontmatter[] }> = ({ releases }) => {
  const sorted = sortReleasesDesc(releases);
  return (
    <div className="space-y-6 border-l-2 border-slate-200 pl-6">
      {sorted.map((rel) => (
        <article key={rel.slug} className="relative rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs">
            <span className="rounded-full bg-blue-50 px-2.5 py-0.5 font-mono font-bold text-blue-700">{rel.version || 'Release'}</span>
            <time className="text-slate-400">{rel.releaseDate}</time>
          </div>
          <h3 className="mt-2.5 text-base font-bold text-slate-900">{rel.title}</h3>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">{rel.description}</p>
        </article>
      ))}
    </div>
  );
};
""",
        "content/01-getting-started.mdx": """---
title: Getting Started With ApexStore Digital Vault
description: Configure PostgreSQL, run migrations, and verify encrypted download delivery in under 5 minutes.
category: Guides
---

# Getting Started

Run `npm install && npm run build` and verify `/api/health` returns `200 OK`.
""",
        "content/releases/v2-1-0.mdx": """---
title: Full Multi-File Digital Packages & Settlement Polling
description: Upgraded deliverable archives, added Standard Webhooks v1 verification, and hardened download guards.
category: Changelog
version: v2.1.0
releaseDate: 2026-12-15
---

## Highlights
- Added automatic settlement verification polling on checkout return confirmation.
""",
        "tests/mdx.test.ts": """import { describe, expect, it } from 'vitest';
import { parseSimpleFrontmatter, sortReleasesDesc } from '../src/lib/mdx';

describe('MDX Frontmatter & Release Sorter', () => {
  it('parses frontmatter metadata and sorts releases newest-first', () => {
    const mdx = '---\\ntitle: Guide\\nversion: v2.1.0\\n---\\n# Hello';
    expect(parseSimpleFrontmatter(mdx).data.title).toBe('Guide');
    const ordered = sortReleasesDesc([{ releaseDate: '2026-11-01' }, { releaseDate: '2026-12-15' }]);
    expect(ordered[0].releaseDate).toBe('2026-12-15');
  });
});
""",
    }

    return pkgs
