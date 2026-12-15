"""Rich production-grade multi-file package builders for ApexStore digital archives."""

import json


def make_pkg_files(
    name: str,
    title: str,
    deps: dict[str, str] | None = None,
    dev_deps: dict[str, str] | None = None,
    extra_scripts: dict[str, str] | None = None,
) -> dict[str, str]:
    """Build standard package.json, tsconfig.json, and .env.example scaffolding."""
    scripts = {"typecheck": "tsc --noEmit", "test": "vitest run"}
    if extra_scripts:
        scripts.update(extra_scripts)

    pkg = {
        "name": name,
        "version": "1.2.0",
        "private": True,
        "description": title,
        "scripts": scripts,
        "dependencies": deps or {"react": "^18.3.1", "typescript": "^5.6.3"},
        "devDependencies": dev_deps or {"@types/node": "^22.0.0", "vitest": "^2.1.0"},
    }
    tsconfig = {
        "compilerOptions": {
            "target": "ES2022",
            "module": "ESNext",
            "moduleResolution": "bundler",
            "jsx": "react-jsx",
            "strict": True,
            "esModuleInterop": True,
            "skipLibCheck": True,
        },
        "include": ["src", "tests"],
    }
    return {
        "package.json": json.dumps(pkg, indent=2) + "\n",
        "tsconfig.json": json.dumps(tsconfig, indent=2) + "\n",
    }


CUSTOM_RICH_PACKAGES: dict[str, dict[str, str]] = {
    "bento-analytics-ui-kit-v1.2.zip": {
        **make_pkg_files("bento-analytics-ui-kit", "Responsive Bento Grid & KPI Dashboard UI Kit"),
        "tokens/bento-tokens.json": json.dumps(
            {
                "$schema": "https://tr.designtokens.org/format/",
                "grid": {"columns": 12, "gap": "16px", "breakpointMd": "768px"},
                "color": {"surface": "#FFFFFF", "canvas": "#F8FAFC", "ink": "#0F172A", "accent": "#2563EB", "positive": "#059669", "negative": "#E11D48"},
                "radius": {"bento": "16px", "pill": "9999px"},
            },
            indent=2,
        ),
        "tailwind.preset.js": """/** @type {import('tailwindcss').Config} */
module.exports = {
  theme: {
    extend: {
      colors: {
        bento: { canvas: '#F8FAFC', surface: '#FFFFFF', border: '#E2E8F0', accent: '#2563EB' },
      },
      borderRadius: { bento: '1rem' },
      boxShadow: { bento: '0 1px 3px rgba(15,23,42,0.06), 0 8px 24px -8px rgba(15,23,42,0.06)' },
    },
  },
};
""",
        "src/components/BentoGrid.tsx": """import React from 'react';

export interface BentoGridProps {
  children: React.ReactNode;
  columns?: 2 | 3 | 4;
  className?: string;
}

export const BentoGrid: React.FC<BentoGridProps> = ({ children, columns = 3, className = '' }) => {
  const colClass =
    columns === 4
      ? 'lg:grid-cols-4'
      : columns === 2
      ? 'md:grid-cols-2'
      : 'md:grid-cols-2 lg:grid-cols-3';

  return <div className={`grid grid-cols-1 ${colClass} gap-4 ${className}`}>{children}</div>;
};

export const BentoTile: React.FC<{
  span?: 1 | 2 | 3;
  children: React.ReactNode;
  className?: string;
}> = ({ span = 1, children, className = '' }) => {
  const spanClass = span === 2 ? 'md:col-span-2' : span === 3 ? 'lg:col-span-3' : '';
  return (
    <section
      className={`rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition-shadow hover:shadow-md ${spanClass} ${className}`}
    >
      {children}
    </section>
  );
};
""",
        "src/components/KpiStatCard.tsx": """import React from 'react';

export interface KpiStatCardProps {
  label: string;
  value: string;
  delta: string;
  trend?: 'up' | 'down' | 'neutral';
  sparkline?: number[];
}

export const KpiStatCard: React.FC<KpiStatCardProps> = ({
  label,
  value,
  delta,
  trend = 'up',
  sparkline = [32, 40, 38, 52, 64, 71, 88],
}) => {
  const max = Math.max(...sparkline, 1);
  const deltaColor =
    trend === 'up'
      ? 'bg-emerald-50 text-emerald-700'
      : trend === 'down'
      ? 'bg-rose-50 text-rose-700'
      : 'bg-slate-100 text-slate-600';

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{label}</span>
        <span className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${deltaColor}`}>{delta}</span>
      </div>
      <p className="mt-2 font-mono text-3xl font-extrabold tracking-tight text-slate-900">{value}</p>
      <div className="mt-4 flex h-10 items-end gap-1.5" aria-hidden="true">
        {sparkline.map((pt, i) => (
          <div
            key={i}
            style={{ height: `${Math.max(15, Math.round((pt / max) * 100))}%` }}
            className="flex-1 rounded-sm bg-blue-500/80 transition-all hover:bg-blue-600"
          />
        ))}
      </div>
    </div>
  );
};
""",
        "src/components/OverviewDemo.tsx": """import React from 'react';
import { BentoGrid, BentoTile } from './BentoGrid';
import { KpiStatCard } from './KpiStatCard';

export const AnalyticsOverviewDemo: React.FC = () => (
  <BentoGrid columns={3}>
    <KpiStatCard label="Net Revenue" value="$14,820" delta="+18.4%" trend="up" />
    <KpiStatCard label="Paid Orders" value="312" delta="+9.2%" trend="up" sparkline={[12, 18, 22, 19, 27, 34, 41]} />
    <KpiStatCard label="Fulfillment SLA" value="99.8%" delta="Stable" trend="neutral" sparkline={[99, 98, 99, 100, 99, 100, 100]} />
    <BentoTile span={2}>
      <h3 className="text-sm font-bold text-slate-900">Channel Conversion Breakdown</h3>
      <p className="mt-1 text-xs text-slate-500">Drop in your live API telemetry endpoint to hydrate multi-column metrics.</p>
    </BentoTile>
    <BentoTile>
      <h3 className="text-sm font-bold text-slate-900">Vault Deliveries</h3>
      <p className="mt-1 text-xs text-slate-500">Signed downloads verified per transaction.</p>
    </BentoTile>
  </BentoGrid>
);
""",
        "tests/bento.test.ts": """import { describe, expect, it } from 'vitest';
import { BentoGrid } from '../src/components/BentoGrid';
import { KpiStatCard } from '../src/components/KpiStatCard';

describe('Bento Analytics Kit exports', () => {
  it('exposes typed React components', () => {
    expect(typeof BentoGrid).toBe('function');
    expect(typeof KpiStatCard).toBe('function');
  });
});
""",
    },

    "kanban-project-board-ui-v1.1.zip": {
        **make_pkg_files("kanban-project-board-ui", "Modular Kanban & Sprint Board React TSX Kit"),
        "src/types/kanban.ts": """export type PriorityLevel = 'P1' | 'P2' | 'P3';

export interface KanbanTask {
  id: string;
  title: string;
  assignee: string;
  priority: PriorityLevel;
  tags: string[];
  dueDate?: string;
}

export interface KanbanColumn {
  id: string;
  title: string;
  wipLimit?: number;
  tasks: KanbanTask[];
}
""",
        "src/hooks/useKanbanBoard.ts": """import { useCallback, useState } from 'react';
import type { KanbanColumn, KanbanTask } from '../types/kanban';

export function useKanbanBoard(initialColumns: KanbanColumn[]) {
  const [columns, setColumns] = useState<KanbanColumn[]>(initialColumns);

  const moveTask = useCallback((taskId: string, fromColId: string, toColId: string) => {
    if (fromColId === toColId) return;
    setColumns((prev) => {
      let moved: KanbanTask | undefined;
      const stripped = prev.map((col) => {
        if (col.id !== fromColId) return col;
        moved = col.tasks.find((t) => t.id === taskId);
        return { ...col, tasks: col.tasks.filter((t) => t.id !== taskId) };
      });
      if (!moved) return prev;
      return stripped.map((col) =>
        col.id === toColId ? { ...col, tasks: [...col.tasks, moved!] } : col,
      );
    });
  }, []);

  const addTask = useCallback((colId: string, task: KanbanTask) => {
    setColumns((prev) =>
      prev.map((col) => (col.id === colId ? { ...col, tasks: [task, ...col.tasks] } : col)),
    );
  }, []);

  return { columns, moveTask, addTask };
}
""",
        "src/components/KanbanBoard.tsx": """import React from 'react';
import type { KanbanColumn } from '../types/kanban';

interface KanbanBoardProps {
  columns: KanbanColumn[];
  onMoveTask: (taskId: string, fromColId: string, toColId: string) => void;
}

const PRIORITY_BADGES: Record<string, string> = {
  P1: 'bg-rose-50 text-rose-700 border-rose-200',
  P2: 'bg-amber-50 text-amber-700 border-amber-200',
  P3: 'bg-slate-100 text-slate-700 border-slate-200',
};

export const KanbanBoard: React.FC<KanbanBoardProps> = ({ columns, onMoveTask }) => (
  <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
    {columns.map((col, colIndex) => {
      const nextCol = columns[colIndex + 1];
      return (
        <section key={col.id} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
          <header className="mb-3 flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">{col.title}</h3>
            <span className="rounded-full bg-white px-2 py-0.5 text-[11px] font-semibold text-slate-600 border border-slate-200">
              {col.tasks.length}{col.wipLimit ? ` / ${col.wipLimit}` : ''}
            </span>
          </header>
          <div className="space-y-2.5">
            {col.tasks.map((task) => (
              <article key={task.id} className="rounded-lg border border-slate-200 bg-white p-3 shadow-xs">
                <div className="flex items-center justify-between gap-2">
                  <span className={`rounded px-1.5 py-0.5 text-[10px] font-bold border ${PRIORITY_BADGES[task.priority]}`}>
                    {task.priority}
                  </span>
                  <span className="text-[11px] text-slate-500">{task.assignee}</span>
                </div>
                <p className="mt-1.5 text-sm font-semibold text-slate-900">{task.title}</p>
                {nextCol && (
                  <button
                    type="button"
                    onClick={() => onMoveTask(task.id, col.id, nextCol.id)}
                    className="mt-2 text-[11px] font-semibold text-blue-600 hover:underline"
                  >
                    Move to {nextCol.title} →
                  </button>
                )}
              </article>
            ))}
          </div>
        </section>
      );
    })}
  </div>
);
""",
        "tests/kanban.test.ts": """import { describe, expect, it } from 'vitest';
import type { KanbanColumn } from '../src/types/kanban';

describe('Kanban Column Model', () => {
  it('supports WIP limit and typed tasks', () => {
    const col: KanbanColumn = {
      id: 'in-progress',
      title: 'In Progress',
      wipLimit: 3,
      tasks: [{ id: 't1', title: 'Ship checkout verification', assignee: 'Alex', priority: 'P1', tags: ['api'] }],
    };
    expect(col.tasks).toHaveLength(1);
  });
});
""",
    },

    "saas-rbac-prisma-starter-v2.0.zip": {
        **make_pkg_files(
            "saas-rbac-prisma-starter",
            "Multi-Tenant SaaS RBAC Backend Starter",
            deps={"@prisma/client": "^5.22.0", "express": "^4.21.0", "zod": "^3.23.8"},
        ),
        ".env.example": "DATABASE_URL=\"postgresql://postgres:postgres@localhost:5432/saas_rbac?schema=public\"\nJWT_SECRET=\"replace-with-32-byte-secret\"\n",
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
  auditLogs   OrgAuditLog[]
  createdAt   DateTime        @default(now())
}

model OrgMembership {
  id             String       @id @default(uuid())
  organizationId String
  userId         String
  role           OrgRole      @default(VIEWER)
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)
  createdAt      DateTime     @default(now())

  @@unique([organizationId, userId])
  @@index([userId])
}

model OrgAuditLog {
  id             String       @id @default(uuid())
  organizationId String
  actorId        String
  action         String
  targetId       String?
  metadata       Json?
  organization   Organization @relation(fields: [organizationId], references: [id], onDelete: Cascade)
  createdAt      DateTime     @default(now())

  @@index([organizationId, createdAt])
}
""",
        "src/permissions.ts": """export type OrgRole = 'OWNER' | 'ADMIN' | 'EDITOR' | 'VIEWER';

export type Permission =
  | 'org:billing:manage'
  | 'org:members:invite'
  | 'org:members:remove'
  | 'resources:write'
  | 'resources:read';

const ROLE_MATRIX: Record<OrgRole, Set<Permission>> = {
  OWNER: new Set(['org:billing:manage', 'org:members:invite', 'org:members:remove', 'resources:write', 'resources:read']),
  ADMIN: new Set(['org:members:invite', 'org:members:remove', 'resources:write', 'resources:read']),
  EDITOR: new Set(['resources:write', 'resources:read']),
  VIEWER: new Set(['resources:read']),
};

export function hasOrgPermission(role: OrgRole, permission: Permission): boolean {
  return ROLE_MATRIX[role]?.has(permission) ?? false;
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
    if (!orgId) return res.status(400).json({ success: false, message: 'x-organization-id header is required.' });

    const membership = await lookup(userId, orgId);
    if (!membership || !hasOrgPermission(membership.role, required)) {
      return res.status(403).json({ success: false, message: `Missing permission: ${required}` });
    }

    req.tenant = { organizationId: orgId, role: membership.role };
    return next();
  };
}
""",
        "tests/rbac.test.ts": """import { describe, expect, it } from 'vitest';
import { hasOrgPermission } from '../src/permissions';

describe('Multi-tenant RBAC permission matrix', () => {
  it('enforces least privilege by organization role', () => {
    expect(hasOrgPermission('OWNER', 'org:billing:manage')).toBe(true);
    expect(hasOrgPermission('ADMIN', 'org:billing:manage')).toBe(false);
    expect(hasOrgPermission('EDITOR', 'resources:write')).toBe(true);
    expect(hasOrgPermission('VIEWER', 'resources:write')).toBe(false);
  });
});
""",
    },

    "unified-webhook-verifier-v1.1.zip": {
        **make_pkg_files(
            "unified-webhook-verifier",
            "Unified Payment Webhook Verifier Toolkit",
            deps={"express": "^4.21.0"},
        ),
        "src/rawBodyMiddleware.ts": """import type { Request, Response } from 'express';
import express from 'express';

export interface RawBodyRequest extends Request {
  rawBody?: string;
}

export const jsonWithRawBody = express.json({
  verify: (req: RawBodyRequest, _res: Response, buf: Buffer) => {
    req.rawBody = buf.toString('utf8');
  },
});
""",
        "src/verifyWebhook.ts": """import crypto from 'crypto';

export interface StandardWebhookInput {
  secret: string;
  webhookId: string;
  webhookTimestamp: string;
  signatureHeader: string;
  rawBody: string;
  toleranceSeconds?: number;
  nowSeconds?: number;
}

export function verifyStandardWebhookSignature(input: StandardWebhookInput): boolean {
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
    return false;
  }

  const ts = parseInt(webhookTimestamp, 10);
  if (!Number.isFinite(ts) || Math.abs(nowSeconds - ts) > toleranceSeconds) {
    return false;
  }

  const expectedB64 = crypto
    .createHmac('sha256', secret)
    .update(`${webhookId}.${webhookTimestamp}.${rawBody}`)
    .digest('base64');

  for (const token of signatureHeader.split(/\\s+/)) {
    const clean = token.replace(/^v1,/, '').trim();
    const a = Buffer.from(expectedB64, 'utf8');
    const b = Buffer.from(clean, 'utf8');
    if (a.length === b.length && crypto.timingSafeEqual(a, b)) {
      return true;
    }
  }
  return false;
}

export function verifyHexHmacSignature(secret: string, signatureHex: string, rawBody: string): boolean {
  if (!secret || !signatureHex || !rawBody) return false;
  const expected = crypto.createHmac('sha256', secret).update(rawBody).digest('hex');
  const clean = signatureHex.replace(/^sha256=/i, '').trim();
  if (clean.length !== expected.length) return false;
  return crypto.timingSafeEqual(Buffer.from(expected, 'hex'), Buffer.from(clean, 'hex'));
}
""",
        "src/idempotencyStore.ts": """export class InMemoryEventGuard {
  private readonly seen = new Map<string, number>();

  constructor(private readonly ttlMs = 24 * 60 * 60 * 1000) {}

  tryAcquire(eventId: string, nowMs = Date.now()): boolean {
    const expires = this.seen.get(eventId);
    if (expires && expires > nowMs) return false;
    this.seen.set(eventId, nowMs + this.ttlMs);
    return true;
  }
}
""",
        "tests/webhook.test.ts": """import crypto from 'crypto';
import { describe, expect, it } from 'vitest';
import { verifyStandardWebhookSignature, verifyHexHmacSignature } from '../src/verifyWebhook';
import { InMemoryEventGuard } from '../src/idempotencyStore';

describe('Unified Webhook Verification', () => {
  it('validates Standard Webhooks v1 base64 HMAC and rejects expired timestamps', () => {
    const secret = 'ws_test_secret_123';
    const rawBody = JSON.stringify({ type: 'payment.succeeded', data: { id: 'pay_123' } });
    const now = 1_765_000_000;
    const msgId = 'msg_abc123';
    const sig = crypto.createHmac('sha256', secret).update(`${msgId}.${now}.${rawBody}`).digest('base64');

    expect(
      verifyStandardWebhookSignature({
        secret,
        webhookId: msgId,
        webhookTimestamp: String(now),
        signatureHeader: `v1,${sig}`,
        rawBody,
        nowSeconds: now + 30,
      }),
    ).toBe(true);

    expect(
      verifyStandardWebhookSignature({
        secret,
        webhookId: msgId,
        webhookTimestamp: String(now),
        signatureHeader: `v1,${sig}`,
        rawBody,
        nowSeconds: now + 900,
      }),
    ).toBe(false);
  });

  it('prevents duplicate event replay via idempotency store', () => {
    const guard = new InMemoryEventGuard(60_000);
    expect(guard.tryAcquire('msg_1', 1000)).toBe(true);
    expect(guard.tryAcquire('msg_1', 2000)).toBe(false);
  });

  it('verifies hex HMAC signatures', () => {
    const sig = crypto.createHmac('sha256', 'sec').update('body').digest('hex');
    expect(verifyHexHmacSignature('sec', `sha256=${sig}`, 'body')).toBe(true);
  });
});
""",
    },

    "tf-aws-ecs-rds-v1.4.zip": {
        "versions.tf": """terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
  }
}
""",
        "variables.tf": """variable "project_name" {
  type        = string
  description = "Application prefix for AWS resources"
  default     = "apexstore"
}

variable "environment" {
  type        = string
  default     = "production"
}

variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}

variable "container_image" {
  type        = string
  description = "ECR container image URI for ECS service"
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
""",
        "main.tf": """resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.project_name}-${var.environment}-vpc" }
}

resource "aws_ecs_cluster" "api" {
  name = "${var.project_name}-${var.environment}-cluster"
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

resource "aws_cloudwatch_log_group" "ecs" {
  name              = "/ecs/${var.project_name}-${var.environment}"
  retention_in_days = 30
}

resource "aws_ecs_task_definition" "api" {
  family                   = "${var.project_name}-${var.environment}-api"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  container_definitions = jsonencode([
    {
      name         = "api"
      image        = var.container_image
      essential    = true
      portMappings = [{ containerPort = 5000, protocol = "tcp" }]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.ecs.name
          awslogs-region        = "us-east-1"
          awslogs-stream-prefix = "api"
        }
      }
    }
  ])
}

resource "aws_db_instance" "postgres" {
  identifier             = "${var.project_name}-${var.environment}-pg"
  engine                 = "postgres"
  engine_version         = "16.4"
  instance_class         = var.db_instance_class
  allocated_storage      = 20
  storage_encrypted      = true
  backup_retention_period = 7
  skip_final_snapshot    = false
}
""",
        "outputs.tf": """output "vpc_id" {
  value = aws_vpc.main.id
}

output "ecs_cluster_arn" {
  value = aws_ecs_cluster.api.arn
}

output "rds_endpoint" {
  value = aws_db_instance.postgres.endpoint
}
""",
        "terraform.tfvars.example": 'project_name = "apexstore"\nenvironment = "production"\ncontainer_image = "123456789012.dkr.ecr.us-east-1.amazonaws.com/api:latest"\n',
    },

    "ai-chat-workspace-ui-v1.3.zip": {
        **make_pkg_files("ai-chat-workspace-ui", "Dark-First AI Chat Workspace UI Kit"),
        "tokens/dark-theme.json": json.dumps(
            {"surface": "#0B1020", "panel": "#111827", "border": "#1E293B", "accent": "#3B82F6", "text": "#F8FAFC"},
            indent=2,
        ),
        "src/types/chat.ts": """export interface CitationSource {
  id: string;
  title: string;
  url: string;
  snippet: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  createdAt: string;
  citations?: CitationSource[];
}
""",
        "src/components/ChatThread.tsx": """import React from 'react';
import type { ChatMessage } from '../types/chat';

export const ChatThread: React.FC<{ messages: ChatMessage[] }> = ({ messages }) => (
  <div className="space-y-4 rounded-2xl bg-slate-950 p-6 text-slate-100">
    {messages.map((msg) => (
      <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
        <div
          className={`max-w-xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${
            msg.role === 'user' ? 'bg-blue-600 text-white' : 'border border-slate-800 bg-slate-900 text-slate-100'
          }`}
        >
          <p className="whitespace-pre-line">{msg.content}</p>
          {msg.citations && msg.citations.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1.5 border-t border-slate-800 pt-2">
              {msg.citations.map((c) => (
                <a
                  key={c.id}
                  href={c.url}
                  className="rounded-md bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-blue-300 hover:bg-slate-700"
                >
                  [{c.title}]
                </a>
              ))}
            </div>
          )}
        </div>
      </div>
    ))}
  </div>
);
""",
        "src/components/PromptComposer.tsx": """import React, { useState } from 'react';

interface Props {
  onSend: (prompt: string) => void;
  disabled?: boolean;
}

export const PromptComposer: React.FC<Props> = ({ onSend, disabled }) => {
  const [value, setValue] = useState('');
  const submit = () => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue('');
  };
  return (
    <div className="flex items-end gap-2 rounded-xl border border-slate-800 bg-slate-900 p-2">
      <textarea
        rows={2}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            submit();
          }
        }}
        placeholder="Ask a technical question..."
        className="w-full resize-none bg-transparent px-2 py-1 text-sm text-white placeholder-slate-500 focus:outline-none"
      />
      <button
        type="button"
        onClick={submit}
        disabled={disabled || !value.trim()}
        className="rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-500 disabled:opacity-40"
      >
        Send
      </button>
    </div>
  );
};
""",
        "tests/chat.test.ts": "import { describe, expect, it } from 'vitest';\nimport { ChatThread } from '../src/components/ChatThread';\ndescribe('AI Chat Kit', () => { it('exports ChatThread', () => expect(typeof ChatThread).toBe('function')); });\n",
    },

    "nextjs-mdx-docs-changelog-kit-v2.1.zip": {
        **make_pkg_files(
            "nextjs-mdx-docs-changelog-kit",
            "Next.js + MDX Documentation & Changelog Starter",
            deps={"next": "^15.0.0", "react": "^18.3.1", "zod": "^3.23.8"},
        ),
        "src/lib/frontmatter.ts": """import { z } from 'zod';

export const DocFrontmatterSchema = z.object({
  title: z.string().min(1),
  description: z.string().min(1),
  version: z.string().optional(),
  publishedAt: z.string().regex(/^\\d{4}-\\d{2}-\\d{2}$/),
  tags: z.array(z.string()).default([]),
});

export type DocFrontmatter = z.infer<typeof DocFrontmatterSchema>;

export function sortReleasesDescending<T extends { publishedAt: string }>(entries: T[]): T[] {
  return [...entries].sort((a, b) => b.publishedAt.localeCompare(a.publishedAt));
}
""",
        "content/changelog/v2-1-0.mdx": """---
title: Hosted Gateway & Vault Delivery v2.1
description: Unified checkout settlement and checksum-verified vault streams.
version: 2.1.0
publishedAt: 2026-12-01
tags: [releases, security]
---

# Release 2.1.0

- Enforced timing-safe webhook verification across all digital deliveries.
- Added 16:10 design tokens and dark-mode documentation callouts.
""",
        "content/docs/quickstart.mdx": """---
title: Quickstart Guide
description: Configure your MDX documentation portal in five minutes.
publishedAt: 2026-11-15
tags: [docs, setup]
---

# Quickstart

1. Install dependencies with `npm install`.
2. Add your markdown releases under `content/changelog/`.
3. Validate frontmatter schemas before deployment via `npm run typecheck`.
""",
        "tests/frontmatter.test.ts": """import { describe, expect, it } from 'vitest';
import { DocFrontmatterSchema, sortReleasesDescending } from '../src/lib/frontmatter';

describe('MDX Changelog Helper', () => {
  it('parses valid frontmatter and sorts releases newest-first', () => {
    const parsed = DocFrontmatterSchema.parse({
      title: 'v2.1.0',
      description: 'Notes',
      publishedAt: '2026-12-01',
    });
    expect(parsed.title).toBe('v2.1.0');
    const sorted = sortReleasesDescending([{ publishedAt: '2026-01-01' }, { publishedAt: '2026-12-01' }]);
    expect(sorted[0].publishedAt).toBe('2026-12-01');
  });
});
""",
    },

    "k8s-hpa-templates-v1.2.zip": {
        "k8s/namespace.yaml": "apiVersion: v1\nkind: Namespace\nmetadata:\n  name: production-apps\n",
        "k8s/deployment.yaml": """apiVersion: apps/v1
kind: Deployment
metadata:
  name: apex-api
  namespace: production-apps
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app: apex-api
  template:
    metadata:
      labels:
        app: apex-api
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: api
          image: ghcr.io/example/apex-api:v1.2.0
          ports:
            - containerPort: 5000
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "1000m"
              memory: "512Mi"
          readinessProbe:
            httpGet:
              path: /api/health
              port: 5000
            initialDelaySeconds: 5
            periodSeconds: 10
          livenessProbe:
            httpGet:
              path: /api/health
              port: 5000
            initialDelaySeconds: 15
            periodSeconds: 20
""",
        "k8s/service.yaml": """apiVersion: v1
kind: Service
metadata:
  name: apex-api
  namespace: production-apps
spec:
  selector:
    app: apex-api
  ports:
    - port: 80
      targetPort: 5000
  type: ClusterIP
""",
        "k8s/hpa.yaml": """apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: apex-api-hpa
  namespace: production-apps
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: apex-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
""",
        "k8s/pdb.yaml": """apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: apex-api-pdb
  namespace: production-apps
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: apex-api
""",
    },

    "playwright-e2e-harness-v1.3.zip": {
        **make_pkg_files(
            "playwright-checkout-e2e-harness",
            "Playwright Visual & Checkout E2E Test Harness",
            deps={"@playwright/test": "^1.49.0"},
        ),
        "playwright.config.ts": """import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  timeout: 30_000,
  retries: process.env.CI ? 2 : 0,
  use: {
    baseURL: process.env.E2E_BASE_URL || 'http://localhost:5173',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
});
""",
        "src/pages/StorefrontPage.ts": """import type { Page } from '@playwright/test';

export class StorefrontPage {
  constructor(private readonly page: Page) {}

  async gotoCatalog() {
    await this.page.goto('/?view=shop');
  }

  async openProductBySlug(slug: string) {
    await this.page.goto(`/?view=product-detail&slug=${encodeURIComponent(slug)}`);
  }

  async addToBagAndOpenCheckout() {
    await this.page.getByRole('button', { name: /add to bag/i }).click();
    await this.page.goto('/?view=checkout');
  }
}
""",
        "tests/checkout-smoke.spec.ts": """import { test, expect } from '@playwright/test';
import { StorefrontPage } from '../src/pages/StorefrontPage';

test('catalog loads and checkout displays single encrypted gateway', async ({ page }) => {
  const store = new StorefrontPage(page);
  await store.openProductBySlug('unified-payment-webhook-verifier-toolkit');
  await expect(page.getByRole('button', { name: /buy now/i })).toBeVisible();
  await store.addToBagAndOpenCheckout();
  await expect(page.getByText(/Encrypted Hosted Checkout/i)).toBeVisible();
});
""",
    },
}
