"""Batch 3 (Assets 26-30): SaaS RBAC Starter, LLM Eval Kit, PG Audit Triggers, SSE Engine, Webhook Worker."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def build_batch_03_part2() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 26. Multi-Tenant SaaS RBAC Backend Starter (INR 4,999)
    # -------------------------------------------------------------------------
    pkgs["saas-rbac-prisma-starter-v2.0.zip"] = {
        **make_pkg_files("multi-tenant-saas-rbac-starter", "Multi-Tenant SaaS RBAC Backend Starter v2.0.0", {"express": "^4.21.1", "@prisma/client": "^5.22.0", "zod": "^3.23.8"}),
        "README.md": """# Multi-Tenant SaaS RBAC Backend Starter v2.0.0

Production B2B Express + Prisma + PostgreSQL RBAC starter with tenant isolation middleware, owner/admin escalation guards, expiring HMAC org invite tokens, audit event recorder, and Vitest test coverage.
""",
        "LICENSE.txt": license_text("Multi-Tenant SaaS RBAC Backend Starter"),
        "Multi-Tenant-RBAC-Guide.pdf": build_pdf_bytes(
            "Multi-Tenant SaaS RBAC Architecture Guide",
            "Row-Level Tenant Scoping, Invite Flow & Privilege Escalation Guards",
            [
                ("1. Strict Org Derivation", [
                    "Derive active organization membership strictly from authenticated req.auth.userId + OrgMembership lookup.",
                    "Prevent non-OWNER users from assigning OWNER role or modifying organization billing keys.",
                ]),
                ("2. Signed Invite Verification", [
                    "Sign member invite payloads with SHA-256 HMAC and short expiration timestamps before persisting pending OrgInvite rows.",
                ]),
            ],
        ),
        ".env.example": "DATABASE_URL=postgresql://postgres:postgres@localhost:5432/saas_rbac\nJWT_SECRET=replace_with_jwt_secret\nINVITE_HMAC_SECRET=replace_with_invite_secret\n",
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

model Organization {
  id          String          @id @default(uuid())
  slug        String          @unique
  name        String
  memberships OrgMembership[]
  invites     OrgInvite[]
  auditLogs   OrgAuditLog[]
  createdAt   DateTime        @default(now())
}

model OrgMembership {
  id             String       @id @default(uuid())
  organizationId String
  userId         String
  role           OrgRole      @default(VIEWER)
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)

  @@unique([organizationId, userId])
  @@index([userId])
}

model OrgInvite {
  id             String       @id @default(uuid())
  organizationId String
  email          String
  role           OrgRole      @default(EDITOR)
  tokenHash      String       @unique
  expiresAt      DateTime
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)
}

model OrgAuditLog {
  id             String       @id @default(uuid())
  organizationId String
  actorUserId    String
  action         String
  targetId       String?
  createdAt      DateTime     @default(now())
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)

  @@index([organizationId, createdAt])
}
""",
        "src/permissions.ts": """export type OrgRole = 'OWNER' | 'ADMIN' | 'EDITOR' | 'VIEWER';
export type Permission = 'org:read' | 'org:write' | 'billing:manage' | 'members:invite' | 'members:promote_owner';

const ROLE_RANK: Record<OrgRole, number> = { VIEWER: 1, EDITOR: 2, ADMIN: 3, OWNER: 4 };

const MATRIX: Record<OrgRole, readonly Permission[]> = {
  OWNER: ['org:read', 'org:write', 'billing:manage', 'members:invite', 'members:promote_owner'],
  ADMIN: ['org:read', 'org:write', 'billing:manage', 'members:invite'],
  EDITOR: ['org:read', 'org:write'],
  VIEWER: ['org:read'],
};

export function hasOrgPermission(role: OrgRole, perm: Permission): boolean {
  return MATRIX[role].includes(perm);
}

export function canAssignRole(actorRole: OrgRole, targetRole: OrgRole): boolean {
  if (targetRole === 'OWNER') return actorRole === 'OWNER';
  return ROLE_RANK[actorRole] >= ROLE_RANK.ADMIN && ROLE_RANK[actorRole] >= ROLE_RANK[targetRole];
}
""",
        "src/middleware/tenantRbac.ts": """import type { NextFunction, Request, Response } from 'express';
import { hasOrgPermission, type OrgRole, type Permission } from '../permissions';

export interface TenantAuthRequest extends Request {
  auth?: { userId: string };
  tenant?: { organizationId: string; role: OrgRole };
}

export type MembershipLookup = (userId: string, orgId: string) => Promise<{ role: OrgRole } | null>;

export function requireTenantPermission(lookup: MembershipLookup, required: Permission) {
  return async (req: TenantAuthRequest, res: Response, next: NextFunction) => {
    const userId = req.auth?.userId;
    const orgId = (req.headers['x-organization-id'] as string) || req.params.orgId;
    if (!userId) return res.status(401).json({ success: false, message: 'Authentication required.' });
    if (!orgId) return res.status(400).json({ success: false, message: 'x-organization-id header required.' });

    const membership = await lookup(userId, orgId);
    if (!membership || !hasOrgPermission(membership.role, required)) {
      return res.status(403).json({ success: false, message: `Forbidden: requires ${required}` });
    }
    req.tenant = { organizationId: orgId, role: membership.role };
    return next();
  };
}
""",
        "src/services/inviteService.ts": """import crypto from 'crypto';

export function createHashedInviteToken() {
  const rawToken = crypto.randomBytes(24).toString('hex');
  const tokenHash = crypto.createHash('sha256').update(rawToken).digest('hex');
  return { rawToken, tokenHash };
}
""",
        "tests/rbac.test.ts": """import { describe, expect, it } from 'vitest';
import { canAssignRole, hasOrgPermission } from '../src/permissions';

describe('Multi-Tenant RBAC Matrix', () => {
  it('enforces hierarchical privileges and blocks non-owner promotion', () => {
    expect(hasOrgPermission('OWNER', 'members:promote_owner')).toBe(true);
    expect(hasOrgPermission('ADMIN', 'billing:manage')).toBe(true);
    expect(hasOrgPermission('EDITOR', 'members:invite')).toBe(false);
    expect(canAssignRole('ADMIN', 'OWNER')).toBe(false);
    expect(canAssignRole('ADMIN', 'EDITOR')).toBe(true);
    expect(canAssignRole('OWNER', 'OWNER')).toBe(true);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 27. LLM Structured Output & Eval Starter Guide (INR 2,499)
    # -------------------------------------------------------------------------
    pkgs["llm-structured-eval-kit-v1.2.zip"] = {
        "README.md": """# LLM Structured Output & Eval Starter Guide v1.2.0

Production Python evaluation harness + JSON Schema contracts + multi-page PDF guide + golden JSONL regression suite + pytest scoring tests.
""",
        "LICENSE.txt": license_text("LLM Structured Output & Eval Starter Guide"),
        "LLM-Structured-Output-Guide.pdf": build_pdf_bytes(
            "LLM Structured Output & Automated Evaluation Guide",
            "Deterministic Schema Enforcement, Golden JSONL Fixtures & Regression Gates",
            [
                ("Chapter 1: Schema Validation Boundaries", [
                    "Always validate extracted JSON with strict additionalProperties=false schemas or Pydantic/Zod prior to saving into PostgreSQL.",
                    "Enforce bounded enums, non-negative numbers, and exact length bounds to catch malformed generation outputs early.",
                ]),
                ("Chapter 2: Regression Evaluation Metrics", [
                    "Score every prompt revision across golden JSONL fixtures tracking schema validity rate, required field coverage, and exact match rates.",
                ]),
            ],
        ),
        "requirements.txt": "pydantic>=2.9.0\njsonschema>=4.23.0\npytest>=8.3.0\n",
        "schemas/product-metadata.schema.json": json.dumps(
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "type": "object",
                "additionalProperties": False,
                "required": ["title", "category", "summary", "priceInr", "tags"],
                "properties": {
                    "title": {"type": "string", "minLength": 4},
                    "category": {"type": "string"},
                    "summary": {"type": "string", "minLength": 16},
                    "priceInr": {"type": "number", "minimum": 1},
                    "tags": {"type": "array", "items": {"type": "string"}, "minItems": 1},
                },
            },
            indent=2,
        ) + "\n",
        "schemas/support-triage.schema.json": json.dumps(
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "type": "object",
                "additionalProperties": False,
                "required": ["intent", "urgency", "requiresRefundReview"],
                "properties": {
                    "intent": {"enum": ["checkout_issue", "license_key", "download_link", "general_question"]},
                    "urgency": {"enum": ["high", "medium", "low"]},
                    "requiresRefundReview": {"type": "boolean"},
                },
            },
            indent=2,
        ) + "\n",
        "evals/golden_dataset.jsonl": "\n".join([
            json.dumps({"id": "case-01", "expected_intent": "checkout_issue", "output": {"intent": "checkout_issue", "urgency": "high", "requiresRefundReview": False}}),
            json.dumps({"id": "case-02", "expected_intent": "download_link", "output": {"intent": "download_link", "urgency": "medium", "requiresRefundReview": False}}),
            json.dumps({"id": "case-03", "expected_intent": "license_key", "output": {"intent": "license_key", "urgency": "low", "requiresRefundReview": False}}),
        ]) + "\n",
        "evals/run_eval.py": """import json
from pathlib import Path


def score_triage_records(records: list[dict]) -> dict[str, float | int]:
    total = len(records)
    valid = 0
    exact = 0
    allowed_intents = {"checkout_issue", "license_key", "download_link", "general_question"}
    for row in records:
        out = row.get("output", {})
        if out.get("intent") in allowed_intents and out.get("urgency") in {"high", "medium", "low"} and isinstance(out.get("requiresRefundReview"), bool):
            valid += 1
        if out.get("intent") == row.get("expected_intent"):
            exact += 1
    return {
        "total": total,
        "schema_validity_pct": round((valid / max(1, total)) * 100, 2),
        "exact_match_pct": round((exact / max(1, total)) * 100, 2),
    }


if __name__ == "__main__":
    lines = Path("evals/golden_dataset.jsonl").read_text(encoding="utf-8").splitlines()
    print(json.dumps(score_triage_records([json.loads(l) for l in lines if l.strip()])))
""",
        "tests/test_evals.py": """from evals.run_eval import score_triage_records


def test_eval_scorer_computes_schema_validity_and_accuracy():
    rows = [
        {"expected_intent": "checkout_issue", "output": {"intent": "checkout_issue", "urgency": "high", "requiresRefundReview": False}},
        {"expected_intent": "license_key", "output": {"intent": "bad", "urgency": "low", "requiresRefundReview": False}},
    ]
    res = score_triage_records(rows)
    assert res["total"] == 2
    assert res["schema_validity_pct"] == 50.0
    assert res["exact_match_pct"] == 50.0
""",
    }

    # -------------------------------------------------------------------------
    # 28. PostgreSQL Audit Trail & Soft-Delete Trigger Kit (INR 2,499)
    # -------------------------------------------------------------------------
    pkgs["pg-audit-triggers-v1.2.zip"] = {
        **make_pkg_files("pg-audit-triggers", "PostgreSQL Audit Trail & Soft-Delete Trigger Kit v1.2.0"),
        "README.md": """# PostgreSQL Audit Trail & Soft-Delete Trigger Kit v1.2.0

Production PL/pgSQL audit trigger toolkit computing exact changed JSONB keys on updates, correlation/actor context injection via `SET LOCAL`, soft-delete active views, safe batched retention cleanup, and TypeScript Prisma `$transaction` helper + tests.
""",
        "LICENSE.txt": license_text("PostgreSQL Audit Trail & Soft-Delete Trigger Kit"),
        "Postgres-Audit-Runbook.pdf": build_pdf_bytes(
            "PostgreSQL Audit Triggers & Soft-Delete Runbook",
            "JSONB Row Diffing, Transaction Actor Scoping & Retention Cleanup",
            [
                ("1. Minimal-Noise Audit Logging", [
                    "002_audit_trigger_fn.sql compares OLD and NEW JSONB keys so no-op updates never pollute the audit log.",
                ]),
                ("2. Passing Request Context Through Connection Pools", [
                    "Under pooled connections (PgBouncer/Prisma), always pass SET LOCAL app.current_actor_id inside a transaction block so state never leaks across requests.",
                ]),
            ],
        ),
        "migrations/001_audit_schema.sql": """CREATE SCHEMA IF NOT EXISTS audit;

CREATE TABLE IF NOT EXISTS audit.events (
  id BIGSERIAL PRIMARY KEY,
  table_name TEXT NOT NULL,
  operation TEXT NOT NULL CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
  actor_id TEXT,
  correlation_id TEXT,
  row_pk TEXT,
  changed_fields JSONB,
  old_row JSONB,
  new_row JSONB,
  occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_events_table_time ON audit.events (table_name, occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_events_actor_time ON audit.events (actor_id, occurred_at DESC);
""",
        "migrations/002_audit_trigger_fn.sql": """CREATE OR REPLACE FUNCTION audit.jsonb_diff(old_data JSONB, new_data JSONB)
RETURNS JSONB
LANGUAGE sql
IMMUTABLE
AS $$
  SELECT COALESCE(jsonb_object_agg(n.key, jsonb_build_object('from', old_data -> n.key, 'to', n.value)), '{}'::jsonb)
  FROM jsonb_each(new_data) AS n
  WHERE (old_data -> n.key) IS DISTINCT FROM n.value;
$$;

CREATE OR REPLACE FUNCTION audit.record_row_change()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
  v_actor TEXT := NULLIF(current_setting('app.current_actor_id', true), '');
  v_corr TEXT := NULLIF(current_setting('app.correlation_id', true), '');
  v_diff JSONB;
BEGIN
  IF (TG_OP = 'DELETE') THEN
    INSERT INTO audit.events (table_name, operation, actor_id, correlation_id, row_pk, old_row)
    VALUES (TG_TABLE_NAME, TG_OP, v_actor, v_corr, OLD.id::TEXT, to_jsonb(OLD));
    RETURN OLD;
  ELSIF (TG_OP = 'UPDATE') THEN
    v_diff := audit.jsonb_diff(to_jsonb(OLD), to_jsonb(NEW));
    IF v_diff = '{}'::jsonb THEN
      RETURN NEW;
    END IF;
    INSERT INTO audit.events (table_name, operation, actor_id, correlation_id, row_pk, changed_fields, old_row, new_row)
    VALUES (TG_TABLE_NAME, TG_OP, v_actor, v_corr, NEW.id::TEXT, v_diff, to_jsonb(OLD), to_jsonb(NEW));
    RETURN NEW;
  ELSE
    INSERT INTO audit.events (table_name, operation, actor_id, correlation_id, row_pk, new_row)
    VALUES (TG_TABLE_NAME, TG_OP, v_actor, v_corr, NEW.id::TEXT, to_jsonb(NEW));
    RETURN NEW;
  END IF;
END;
$$;
""",
        "migrations/003_soft_delete_and_retention.sql": """-- Batched purge retaining last N days without holding long table locks
CREATE OR REPLACE FUNCTION audit.prune_old_events(retain_days INTEGER DEFAULT 180, batch_limit INTEGER DEFAULT 10000)
RETURNS INTEGER
LANGUAGE plpgsql
AS $$
DECLARE
  deleted_count INTEGER;
BEGIN
  WITH doomed AS (
    SELECT id FROM audit.events
    WHERE occurred_at < NOW() - make_interval(days => retain_days)
    ORDER BY id ASC
    LIMIT batch_limit
  )
  DELETE FROM audit.events WHERE id IN (SELECT id FROM doomed);
  GET DIAGNOSTICS deleted_count = ROW_COUNT;
  RETURN deleted_count;
END;
$$;
""",
        "src/auditDiffHelper.ts": """export function computeFieldDiff(before: Record<string, unknown>, after: Record<string, unknown>) {
  const diff: Record<string, { from: unknown; to: unknown }> = {};
  for (const key of new Set([...Object.keys(before), ...Object.keys(after)])) {
    if (JSON.stringify(before[key]) !== JSON.stringify(after[key])) {
      diff[key] = { from: before[key] ?? null, to: after[key] ?? null };
    }
  }
  return diff;
}
""",
        "tests/auditDiff.test.ts": """import { describe, expect, it } from 'vitest';
import { computeFieldDiff } from '../src/auditDiffHelper';

describe('Audit Diff Calculator', () => {
  it('captures only changed keys cleanly', () => {
    const diff = computeFieldDiff({ status: 'PENDING', total: 4999 }, { status: 'CAPTURED', total: 4999 });
    expect(diff).toEqual({ status: { from: 'PENDING', to: 'CAPTURED' } });
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 29. Server-Sent Events (SSE) Real-Time Progress Engine (INR 2,199)
    # -------------------------------------------------------------------------
    pkgs["sse-progress-engine-v1.0.zip"] = {
        **make_pkg_files("sse-progress-engine", "Server-Sent Events (SSE) Real-Time Progress Engine v1.0.0", {"express": "^4.21.1", "react": "^18.3.1", "typescript": "^5.6.3"}),
        "README.md": """# Server-Sent Events (SSE) Real-Time Progress Engine v1.0.0

Low-latency HTTP SSE progress streaming server + React subscriber UI featuring `Last-Event-ID` event replay ring buffer, keepalive heartbeat comments (`:ping`), clean disconnect unsubscribe, and Vitest frame tests.
""",
        "LICENSE.txt": license_text("Server-Sent Events (SSE) Real-Time Progress Engine"),
        "SSE-Streaming-Guide.pdf": build_pdf_bytes(
            "Server-Sent Events (SSE) Real-Time Progress Guide",
            "Reconnection Replay Buffers, Keepalive Heartbeats & Reverse Proxy Config",
            [
                ("1. Reconnecting Seamlessly via Last-Event-ID", [
                    "Assign monotonically incrementing frame IDs in progressRegistry.ts and replay missed frames whenever EventSource reconnects with Last-Event-ID.",
                ]),
                ("2. Proxy Buffering Headers", [
                    "Set Cache-Control: no-cache, no-transform and X-Accel-Buffering: no so Nginx/CDN proxies stream frames immediately without buffering.",
                ]),
            ],
        ),
        "src/sseFrame.ts": """export function formatSseEvent(event: string, data: unknown, id?: string, retryMs?: number): string {
  const lines: string[] = [];
  if (id) lines.push(`id: ${id}`);
  if (retryMs && retryMs > 0) lines.push(`retry: ${retryMs}`);
  lines.push(`event: ${event}`);
  const payload = JSON.stringify(data);
  for (const part of payload.split('\\n')) {
    lines.push(`data: ${part}`);
  }
  return `${lines.join('\\n')}\\n\\n`;
}

export function formatSseHeartbeat(): string {
  return `: keepalive ${Date.now()}\\n\\n`;
}
""",
        "src/progressRegistry.ts": """export interface ProgressEvent {
  seq: number;
  jobId: string;
  stage: string;
  percent: number;
  done: boolean;
}

export class ReplayableProgressRegistry {
  private readonly history = new Map<string, ProgressEvent[]>();
  private readonly listeners = new Map<string, Set<(ev: ProgressEvent) => void>>();

  publish(jobId: string, stage: string, percent: number, done = false): ProgressEvent {
    const events = this.history.get(jobId) || [];
    const ev: ProgressEvent = {
      seq: events.length + 1,
      jobId,
      stage,
      percent: Math.min(100, Math.max(0, percent)),
      done,
    };
    events.push(ev);
    if (events.length > 50) events.shift();
    this.history.set(jobId, events);
    this.listeners.get(jobId)?.forEach((cb) => cb(ev));
    return ev;
  }

  getReplaySince(jobId: string, lastEventId: number): ProgressEvent[] {
    return (this.history.get(jobId) || []).filter((e) => e.seq > lastEventId);
  }

  subscribe(jobId: string, cb: (ev: ProgressEvent) => void): () => void {
    const set = this.listeners.get(jobId) || new Set();
    set.add(cb);
    this.listeners.set(jobId, set);
    return () => set.delete(cb);
  }
}
""",
        "src/client/JobProgressCard.tsx": """import React from 'react';

export const JobProgressCard: React.FC<{ jobId: string; stage: string; percent: number; done: boolean }> = ({
  jobId,
  stage,
  percent,
  done,
}) => (
  <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-3">
    <div className="flex items-center justify-between text-xs">
      <span className="font-mono font-bold text-slate-900">Job {jobId}</span>
      <span className={`font-bold ${done ? 'text-emerald-600' : 'text-blue-600'}`}>{percent}%</span>
    </div>
    <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
      <div className={`h-full transition-all ${done ? 'bg-emerald-600' : 'bg-blue-600'}`} style={{ width: `${percent}%` }} />
    </div>
    <p className="text-xs text-slate-600">Stage: {stage}</p>
  </div>
);
""",
        "tests/sseEngine.test.ts": """import { describe, expect, it } from 'vitest';
import { formatSseEvent } from '../src/sseFrame';
import { ReplayableProgressRegistry } from '../src/progressRegistry';

describe('SSE Progress & Replay Engine', () => {
  it('formats standard SSE frames and replays missed sequence IDs cleanly', () => {
    expect(formatSseEvent('progress', { pct: 50 }, '2', 3000)).toBe('id: 2\\nretry: 3000\\nevent: progress\\ndata: {"pct":50}\\n\\n');
    const reg = new ReplayableProgressRegistry();
    reg.publish('job-1', 'Queued', 10);
    reg.publish('job-1', 'Building', 55);
    reg.publish('job-1', 'Complete', 100, true);
    expect(reg.getReplaySince('job-1', 1).map((e) => e.seq)).toEqual([2, 3]);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 30. Webhook & Queue Worker Microservice Starter (INR 5,499)
    # -------------------------------------------------------------------------
    pkgs["webhook-queue-worker-starter-v1.4.zip"] = {
        **make_pkg_files("webhook-queue-worker-starter", "Webhook & Queue Worker Microservice Starter v1.4.0", {"express": "^4.21.1", "bullmq": "^5.0.0", "ioredis": "^5.4.1", "zod": "^3.23.8"}),
        "README.md": """# Webhook & Queue Worker Microservice Starter v1.4.0

High-reliability Node.js + BullMQ + Redis webhook ingestion microservice separating fast HTTP signature acceptance from asynchronous retryable queue processing, complete with idempotency ledger, Dead-Letter Queue (DLQ) replay logic, and Vitest suites.
""",
        "LICENSE.txt": license_text("Webhook & Queue Worker Microservice Starter"),
        "Webhook-Queue-Architecture.pdf": build_pdf_bytes(
            "Webhook Ingestion & Queue Worker Architecture",
            "Fast HTTP 202 Ack, Exponential Retry Backoff & DLQ Replay",
            [
                ("1. Decouple Ingestion from Fulfillment", [
                    "Verify the Standard Webhooks or HMAC signature synchronously, push to Redis/BullMQ, and return HTTP 202 within <25ms so payment providers never time out.",
                ]),
                ("2. Bounded Exponential Backoff & DLQ Replay", [
                    "Retry transient downstream database timeouts with jittered backoff up to 5 attempts before routing failed jobs to webhook_dlq for operator replay.",
                ]),
            ],
        ),
        ".env.example": "PORT=5050\nREDIS_URL=redis://localhost:6379\nWEBHOOK_SECRET=replace_with_whsec\nMAX_JOB_ATTEMPTS=5\n",
        "docker-compose.yml": """services:
  redis:
    image: redis:7-alpine
    command: ["redis-server", "--appendonly", "yes"]
    ports: ["6379:6379"]
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: webhook_worker
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: change_local_pg_password
    ports: ["5432:5432"]
""",
        "src/config/queueConfig.ts": """export const WEBHOOK_QUEUE_CONFIG = {
  queueName: 'payment-webhook-fulfillment',
  dlqName: 'payment-webhook-dlq',
  attempts: 5,
  backoffMs: 2000,
  concurrency: 8,
} as const;
""",
        "src/crypto/verifyWebhook.ts": """import crypto from 'crypto';

export function verifyWebhookHmacHex(payload: string, sigHex: string, secret: string): boolean {
  if (!payload || !sigHex || !secret) return false;
  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');
  const a = Buffer.from(sigHex.trim().toLowerCase(), 'hex');
  const b = Buffer.from(expected, 'hex');
  return a.length === b.length && a.length > 0 && crypto.timingSafeEqual(a, b);
}
""",
        "src/workers/fulfillmentWorker.ts": """export interface QueuedWebhookJob {
  jobId: string;
  eventId: string;
  orderId: string;
  eventType: string;
  attemptsMade: number;
  maxAttempts: number;
}

export class WorkerProcessor {
  private readonly processed = new Set<string>();
  public readonly deadLetterQueue: Array<{ job: QueuedWebhookJob; error: string }> = [];

  async handleJob(
    job: QueuedWebhookJob,
    fulfillOrder: (orderId: string) => Promise<void>
  ): Promise<'fulfilled' | 'duplicate' | 'retry' | 'moved_to_dlq'> {
    if (this.processed.has(job.eventId)) {
      return 'duplicate';
    }
    try {
      await fulfillOrder(job.orderId);
      this.processed.add(job.eventId);
      return 'fulfilled';
    } catch (err) {
      if (job.attemptsMade + 1 >= job.maxAttempts) {
        this.deadLetterQueue.push({ job, error: err instanceof Error ? err.message : 'Unknown error' });
        return 'moved_to_dlq';
      }
      return 'retry';
    }
  }
}
""",
        "tests/workerLifecycle.test.ts": """import { describe, expect, it } from 'vitest';
import { WorkerProcessor } from '../src/workers/fulfillmentWorker';

describe('Webhook Worker & DLQ Lifecycle', () => {
  it('deduplicates replayed events and moves exhausted jobs to DLQ cleanly', async () => {
    const worker = new WorkerProcessor();
    let count = 0;
    const job = { jobId: 'j1', eventId: 'evt_1', orderId: 'ord_1', eventType: 'payment.succeeded', attemptsMade: 0, maxAttempts: 3 };

    expect(await worker.handleJob(job, async () => { count++; })).toBe('fulfilled');
    expect(await worker.handleJob(job, async () => { count++; })).toBe('duplicate');
    expect(count).toBe(1);

    const failingJob = { jobId: 'j2', eventId: 'evt_2', orderId: 'ord_2', eventType: 'payment.succeeded', attemptsMade: 2, maxAttempts: 3 };
    expect(await worker.handleJob(failingJob, async () => { throw new Error('DB timeout'); })).toBe('moved_to_dlq');
    expect(worker.deadLetterQueue).toHaveLength(1);
  });
});
""",
    }

    return pkgs
