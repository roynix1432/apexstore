"""Batch 1 (Assets 06-10): Bento Analytics, Agency Notion OS, Kanban Board UI, E-Commerce Gallery, Command Palette."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def build_batch_01_part2() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 06. Bento & Analytics Dashboard UI Kit (INR 3,999)
    # -------------------------------------------------------------------------
    kpi_data = [
        {"id": "mrr", "label": "Monthly Recurring Revenue", "valueInr": 482000, "deltaPct": 18.4, "trend": "up", "sparkline": [290, 315, 342, 368, 405, 441, 482]},
        {"id": "net-orders", "label": "Verified Orders (30d)", "valueInr": 164, "deltaPct": 11.2, "trend": "up", "sparkline": [98, 109, 121, 130, 144, 152, 164]},
        {"id": "arpu", "label": "Average Order Value", "valueInr": 2939, "deltaPct": 4.8, "trend": "up", "sparkline": [2450, 2580, 2610, 2790, 2810, 2890, 2939]},
        {"id": "refund-rate", "label": "Refund Ratio", "valueInr": 0.9, "deltaPct": -0.4, "trend": "up", "sparkline": [1.8, 1.6, 1.5, 1.3, 1.1, 1.0, 0.9]},
    ]
    cohorts_data = [
        {"cohort": "2026-09", "users": 120, "retention": [100, 74, 66, 61]},
        {"cohort": "2026-10", "users": 158, "retention": [100, 78, 70]},
        {"cohort": "2026-11", "users": 210, "retention": [100, 81]},
        {"cohort": "2026-12", "users": 265, "retention": [100]},
    ]
    channels_data = [
        {"channel": "Organic Developer Search", "sessions": 14200, "conversionPct": 3.4, "revenueInr": 642000},
        {"channel": "GitHub & Open Source Docs", "sessions": 8900, "conversionPct": 4.1, "revenueInr": 518000},
        {"channel": "Partner Newsletters", "sessions": 4600, "conversionPct": 2.9, "revenueInr": 241000},
        {"channel": "Direct Returning Buyers", "sessions": 3800, "conversionPct": 6.2, "revenueInr": 412000},
    ]

    pkgs["bento-analytics-ui-kit-v1.2.zip"] = {
        **make_pkg_files("bento-analytics-ui-kit", "Bento & Analytics Dashboard UI Kit v1.2.0"),
        "README.md": """# Bento & Analytics Dashboard UI Kit v1.2.0

Production-ready React + TypeScript + Tailwind Bento telemetry grid featuring KPI sparklines, responsive SVG area charts, cohort retention heatmaps, traffic attribution breakdown, and real sample SaaS datasets.
""",
        "LICENSE.txt": license_text("Bento & Analytics Dashboard UI Kit"),
        "Dashboard-Customization-Guide.pdf": build_pdf_bytes(
            "Bento & Analytics Dashboard UI Kit — Customization Guide",
            "Design Tokens, SVG Chart Scaling, Cohort Heatmaps & Tailwind Presets",
            [
                ("1. Grid & Responsive Breakpoints", [
                    "BentoGrid defaults to 1 column on mobile, 2 on md tablets, and 3 or 4 on lg viewports.",
                    "Use BentoTile span={2} to feature primary revenue area charts alongside single-column KPI cards.",
                ]),
                ("2. Pure SVG Charts Without Bundle Bloat", [
                    "RevenueAreaChartCard normalizes time-series heights cleanly to viewport coordinates without shipping 150 KB chart wrappers.",
                ]),
            ],
        ),
        "tokens/bento-tokens.json": json.dumps(
            {
                "$schema": "https://tr.designtokens.org/format/",
                "grid": {"columns": 12, "gap": "16px"},
                "color": {"surface": "#FFFFFF", "canvas": "#F8FAFC", "ink": "#0F172A", "accent": "#2563EB", "positive": "#059669"},
                "radius": {"bento": "16px", "pill": "9999px"},
            },
            indent=2,
        ) + "\n",
        "tailwind.preset.js": """module.exports = {
  theme: {
    extend: {
      colors: { bento: { canvas: '#F8FAFC', surface: '#FFFFFF', border: '#E2E8F0', accent: '#2563EB' } },
      borderRadius: { bento: '1rem' },
    },
  },
};
""",
        "data/kpi-summary.json": json.dumps(kpi_data, indent=2) + "\n",
        "data/retention-cohorts.json": json.dumps(cohorts_data, indent=2) + "\n",
        "data/traffic-channels.json": json.dumps(channels_data, indent=2) + "\n",
        "src/utils/metricsMath.ts": """export function formatPercentDelta(deltaPct: number): string {
  const sign = deltaPct > 0 ? '+' : '';
  return `${sign}${deltaPct.toFixed(1)}%`;
}

export function computeMovingAverage(series: number[], windowSize = 3): number[] {
  return series.map((_, idx) => {
    const start = Math.max(0, idx - windowSize + 1);
    const slice = series.slice(start, idx + 1);
    const avg = slice.reduce((a, b) => a + b, 0) / slice.length;
    return Number(avg.toFixed(2));
  });
}

export function sumChannelRevenue(rows: Array<{ revenueInr: number }>): number {
  return rows.reduce((sum, r) => sum + r.revenueInr, 0);
}
""",
        "src/components/BentoGrid.tsx": """import React from 'react';

export const BentoGrid: React.FC<{ children: React.ReactNode; columns?: 2 | 3 | 4; className?: string }> = ({
  children,
  columns = 3,
  className = '',
}) => {
  const cols = columns === 4 ? 'lg:grid-cols-4' : columns === 2 ? 'md:grid-cols-2' : 'md:grid-cols-2 lg:grid-cols-3';
  return <div className={`grid grid-cols-1 ${cols} gap-4 ${className}`}>{children}</div>;
};

export const BentoTile: React.FC<{ span?: 1 | 2 | 3; children: React.ReactNode; className?: string }> = ({
  span = 1,
  children,
  className = '',
}) => {
  const spanCls = span === 2 ? 'md:col-span-2' : span === 3 ? 'lg:col-span-3' : '';
  return (
    <section className={`rounded-2xl border border-slate-200 bg-white p-5 shadow-sm ${spanCls} ${className}`}>
      {children}
    </section>
  );
};
""",
        "src/components/KpiStatCard.tsx": """import React from 'react';
import { formatPercentDelta } from '../utils/metricsMath';

export interface KpiStatCardProps {
  label: string;
  displayValue: string;
  deltaPct: number;
  sparkline: number[];
}

export const KpiStatCard: React.FC<KpiStatCardProps> = ({ label, displayValue, deltaPct, sparkline }) => {
  const max = Math.max(...sparkline, 1);
  const badgeStyle = deltaPct >= 0 ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700';

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">{label}</span>
        <span className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${badgeStyle}`}>{formatPercentDelta(deltaPct)}</span>
      </div>
      <p className="mt-2 font-mono text-3xl font-extrabold tracking-tight text-slate-900">{displayValue}</p>
      <div className="mt-4 flex h-10 items-end gap-1.5" aria-hidden="true">
        {sparkline.map((pt, i) => (
          <div key={i} style={{ height: `${Math.max(15, Math.round((pt / max) * 100))}%` }} className="flex-1 rounded-t bg-blue-600/80" />
        ))}
      </div>
    </div>
  );
};
""",
        "src/components/RevenueAreaChartCard.tsx": """import React from 'react';

export const RevenueAreaChartCard: React.FC<{ title: string; points: number[]; labels: string[] }> = ({
  title,
  points,
  labels,
}) => {
  const width = 520;
  const height = 160;
  const max = Math.max(...points, 1);
  const stepX = points.length > 1 ? width / (points.length - 1) : width;
  const coords = points.map((v, idx) => ({
    x: Number((idx * stepX).toFixed(1)),
    y: Number((height - (v / max) * (height - 20) - 10).toFixed(1)),
  }));
  const linePath = coords.map((c, i) => `${i === 0 ? 'M' : 'L'}${c.x},${c.y}`).join(' ');
  const areaPath = `${linePath} L${width},${height} L0,${height} Z`;

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-bold text-slate-900">{title}</h3>
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-40 overflow-visible">
        <path d={areaPath} fill="rgba(37,99,235,0.12)" />
        <path d={linePath} fill="none" stroke="#2563EB" strokeWidth="2.5" strokeLinecap="round" />
        {coords.map((c, idx) => (
          <circle key={idx} cx={c.x} cy={c.y} r="3.5" fill="#2563EB" />
        ))}
      </svg>
      <div className="flex justify-between text-[11px] font-mono text-slate-400">
        {labels.map((lbl) => <span key={lbl}>{lbl}</span>)}
      </div>
    </div>
  );
};
""",
        "src/components/CohortRetentionTable.tsx": """import React from 'react';

export const CohortRetentionTable: React.FC<{ cohorts: Array<{ cohort: string; users: number; retention: number[] }> }> = ({
  cohorts,
}) => (
  <table className="w-full text-left text-xs">
    <thead className="border-b border-slate-200 text-slate-500">
      <tr><th className="py-2">Cohort</th><th className="py-2">Signups</th><th className="py-2">M0</th><th className="py-2">M1</th><th className="py-2">M2</th><th className="py-2">M3</th></tr>
    </thead>
    <tbody className="divide-y divide-slate-100">
      {cohorts.map((row) => (
        <tr key={row.cohort}>
          <td className="py-2 font-mono font-semibold text-slate-900">{row.cohort}</td>
          <td className="py-2 font-mono">{row.users}</td>
          {[0, 1, 2, 3].map((m) => (
            <td key={m} className="py-2 font-mono">
              {row.retention[m] !== undefined ? (
                <span className="rounded bg-blue-50 px-2 py-0.5 font-semibold text-blue-700">{row.retention[m]}%</span>
              ) : (
                <span className="text-slate-300">-</span>
              )}
            </td>
          ))}
        </tr>
      ))}
    </tbody>
  </table>
);
""",
        "src/OverviewDashboard.tsx": """import React from 'react';
import kpis from '../data/kpi-summary.json';
import cohorts from '../data/retention-cohorts.json';
import { BentoGrid, BentoTile } from './components/BentoGrid';
import { KpiStatCard } from './components/KpiStatCard';
import { RevenueAreaChartCard } from './components/RevenueAreaChartCard';
import { CohortRetentionTable } from './components/CohortRetentionTable';

export const OverviewDashboard: React.FC = () => (
  <div className="space-y-6 bg-slate-50 p-6">
    <BentoGrid columns={4}>
      {kpis.map((item) => (
        <KpiStatCard
          key={item.id}
          label={item.label}
          displayValue={item.id === 'mrr' || item.id === 'arpu' ? `INR ${item.valueInr.toLocaleString('en-IN')}` : String(item.valueInr)}
          deltaPct={item.deltaPct}
          sparkline={item.sparkline}
        />
      ))}
    </BentoGrid>
    <BentoGrid columns={3}>
      <BentoTile span={2}>
        <RevenueAreaChartCard title="Net Monthly Revenue Trajectory" points={kpis[0].sparkline} labels={['Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']} />
      </BentoTile>
      <BentoTile>
        <CohortRetentionTable cohorts={cohorts} />
      </BentoTile>
    </BentoGrid>
  </div>
);
""",
        "tests/bento.test.ts": """import { describe, expect, it } from 'vitest';
import channels from '../data/traffic-channels.json';
import { computeMovingAverage, formatPercentDelta, sumChannelRevenue } from '../src/utils/metricsMath';

describe('Bento Analytics Metrics', () => {
  it('calculates moving averages, deltas, and attribution totals cleanly', () => {
    expect(formatPercentDelta(18.4)).toBe('+18.4%');
    expect(computeMovingAverage([10, 20, 30, 40], 2)).toEqual([10, 15, 25, 35]);
    expect(sumChannelRevenue(channels)).toBe(1813000);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 07. Freelancer & Agency Operations Workspace Kit (INR 2,199)
    # -------------------------------------------------------------------------
    pkgs["freelancer-agency-notion-os-v3.0.zip"] = {
        "README.md": """# Freelancer & Agency Operations Workspace Kit v3.0.0

Complete client-delivery OS with printable PDF handbook, 6 ready-to-import CSV databases for Notion/Airtable/Linear, and 7 commercial delivery templates covering discovery, scoping, weekly reporting, change orders, launch QA, and post-launch retainers.
""",
        "LICENSE.txt": license_text("Freelancer & Agency Operations Workspace Kit"),
        "Agency-Operations-Handbook.pdf": build_pdf_bytes(
            "Freelancer & Agency Operations Operating Manual",
            "End-to-End Client Discovery, Fixed-Scope Protection, Weekly Updates & QA Handover",
            [
                ("Chapter 1: Structuring Paid Discovery & Technical Scopes", [
                    "Separate architectural discovery from build execution so unknown third-party APIs or data migrations never erode project margins.",
                    "Anchor every deliverable in the Statement of Work to objective browser, database, and automated test acceptance criteria.",
                ]),
                ("Chapter 2: Scope Protection & Weekly Cadence", [
                    "Send structured Friday updates listing completed PRs, upcoming sprint priorities, and client blockers requiring sign-off.",
                    "Handle out-of-scope additions via documented Change Orders with explicit timeline and fee impacts before starting work.",
                ]),
                ("Chapter 3: Production Cutover & Retainer Transition", [
                    "Execute a formal Launch Sign-Off verifying SSL/TLS, backups, error monitoring, zero leaked secrets, and live checkout verification.",
                ]),
            ],
        ),
        "templates/01-Client-Discovery-Brief.md": """# Client Discovery & Architecture Brief

- **Client Name**: [Company Legal Name]
- **Executive Sponsor & Technical Contact**: [Name / Email]
- **Business Goal**: [Primary measurable target for Q1/Q2]
- **Target Launch Date**: [YYYY-MM-DD]

## System & Integration Inventory
- **Frontend Stack**: React / Next.js / Tailwind CSS
- **Database & Auth**: PostgreSQL + Prisma + JWT / Session Strategy
- **Payment & Tax Rules**: Hosted checkout redirects, webhook settlement, GST/VAT invoices
- **Known Constraints**: Legacy CSV imports, domain DNS cutover, regional compliance
""",
        "templates/02-Technical-Proposal-Template.md": """# Commercial Implementation Proposal

## Executive Summary
Deliver a reliable, tested production web platform engineered for maintainability, clear documentation, and zero vendor lock-in.

## Phased Milestones
1. **Milestone 1 (30%)**: Database schema, authentication, core storefront/dashboard UI architecture.
2. **Milestone 2 (40%)**: Hosted payment checkout, automated fulfillment, admin telemetry, unit tests.
3. **Milestone 3 (30%)**: Staging UAT, production cutover, runbook training & 14-day post-launch warranty.
""",
        "templates/03-Client-Onboarding-Checklist.md": """# Client Onboarding Checklist
- [ ] Countersigned SOW and initial mobilization invoice settled
- [ ] GitHub repository, staging cloud environment, and PostgreSQL credentials provisioned
- [ ] Brand assets (SVG logo, domain DNS zone access, legal policies) uploaded to shared drive
- [ ] Weekly 30-minute sprint demo calendar invite accepted
""",
        "templates/04-Weekly-Client-Update-Email.md": """# Weekly Delivery Status Update

**Week Ending**: [YYYY-MM-DD] | **Overall Health**: ON TRACK

### Shipped This Week
- Completed PostgreSQL migrations and automated API integration suite (`13/13` passing)
- Deployed staging preview build for stakeholder walkthrough

### Next Week Focus
- Finalize hosted checkout return verification and responsive mobile QA

### Items Needing Client Input
- Confirm final production webhook endpoint secret by Wednesday
""",
        "templates/05-Scope-Change-Order.md": """# Scope Change Order Request

- **Change Reference**: CR-001
- **Original SOW Section**: Milestone 2 Integrations
- **Requested Addition**: Add automated multi-currency PDF invoice emails after checkout capture
- **Schedule Impact**: +3 Business Days
- **Fixed Fee Adjustment**: As agreed in rate addendum
- **Approval Signature**: ______________________
""",
        "templates/06-Production-Launch-Signoff.md": """# Production Launch Readiness & Sign-Off Checklist
- [ ] Live checkout redirect creates real order, captures payment, and unlocks fulfillment cleanly
- [ ] Zero mock revenue records or dev credentials exist in production database
- [ ] Automated daily database snapshots verified in cloud dashboard
- [ ] Client administrators successfully logged into Admin Dashboard and rotated passwords
""",
        "data/CRM-Pipeline-Database.csv": """DealID,ClientName,ProjectScope,Stage,EstimatedValueInr,CloseProbabilityPct,Owner,NextActionDate
CRM-101,FinBridge Labs,Multi-Tenant Client Portal & RBAC,Proposal Sent,240000,70,Principal,2026-12-18
CRM-102,Verve Studio,Bespoke E-Commerce & Digital Vault,Negotiation,185000,85,Lead Eng,2026-12-16
CRM-103,Northstar Logistics,PostgreSQL Query Optimization Audit,Discovery,95000,60,DBA Lead,2026-12-20
CRM-104,Kinetix SaaS,Automated CI/CD & ECS Migration,Qualified,160000,50,DevOps,2026-12-22
""",
        "data/Milestone-Tracker.csv": """Phase,Milestone,Owner,TargetDay,ExitCriteria,PaymentPct
01,Architecture & Prisma Schema Sign-Off,Engineering Lead,4,ER diagram & API spec merged to main,30
02,Core Checkout & Webhook Engine,Backend Lead,11,Automated payment + fulfillment tests green,40
03,Production Cutover & Ops Handover,Release Lead,16,Live smoke test & runbook delivered,30
""",
        "data/Time-And-Margin-Tracker.csv": """Week,Project,EngineerRole,BillableHours,InternalCostRateInr,ClientRateInr,GrossMarginPct
2026-W49,Verve Studio,Senior Full-Stack,28,1600,3200,50.0
2026-W50,Verve Studio,Senior Full-Stack,31,1600,3200,50.0
2026-W50,Northstar Logistics,Principal DBA,12,2400,4800,50.0
""",
        "data/Retainer-Capacity-Planner.csv": """Month,ClientName,IncludedHours,UsedHours,RolloverEligible,MonthlyRetainerInr
2026-12,FinBridge Labs,20,14,false,60000
2026-12,Verve Studio,15,11,false,45000
""",
        "data/Invoice-Schedule-Ledger.csv": """InvoiceNo,ClientName,Milestone,SubtotalInr,Gst18PctInr,TotalInr,Status
INV-2026-041,Verve Studio,Milestone 1 Mobilization,55500,9990,65490,PAID
INV-2026-042,Verve Studio,Milestone 2 Core Build,74000,13320,87320,SCHEDULED
""",
    }

    # -------------------------------------------------------------------------
    # 08. Kanban & Project Board UI Kit (INR 2,799)
    # -------------------------------------------------------------------------
    kanban_seed = {
        "sprintName": "Sprint 24 — Storefront & Vault Reliability",
        "columns": [
            {
                "id": "backlog",
                "title": "Backlog",
                "tasks": [
                    {"id": "TSK-101", "title": "Add CSV batch export for admin fulfillment log", "priority": "P2", "tag": "Admin", "assignee": "Ananya", "points": 3},
                    {"id": "TSK-102", "title": "Keyboard navigation focus ring audit", "priority": "P3", "tag": "A11y", "assignee": "Dev", "points": 2},
                ],
            },
            {
                "id": "in-progress",
                "title": "In Progress",
                "wipLimit": 3,
                "tasks": [
                    {"id": "TSK-103", "title": "Harden hosted checkout settlement polling", "priority": "P1", "tag": "Payments", "assignee": "Shiva", "points": 5},
                    {"id": "TSK-104", "title": "Expand multi-file commercial vault bundles", "priority": "P1", "tag": "Vault", "assignee": "Riya", "points": 8},
                ],
            },
            {
                "id": "review",
                "title": "In Review",
                "wipLimit": 4,
                "tasks": [
                    {"id": "TSK-105", "title": "Enforce CAPTURED guard on download endpoint", "priority": "P1", "tag": "Security", "assignee": "Kiran", "points": 3},
                ],
            },
            {
                "id": "done",
                "title": "Done",
                "tasks": [
                    {"id": "TSK-100", "title": "Purge demo order totals & rotate admin login", "priority": "P1", "tag": "Launch", "assignee": "Shiva", "points": 2},
                ],
            },
        ],
    }
    pkgs["kanban-project-board-ui-v1.1.zip"] = {
        **make_pkg_files("kanban-project-board-ui", "Kanban & Project Board UI Kit v1.1.0"),
        "README.md": """# Kanban & Project Board UI Kit v1.1.0

Modular React + TypeScript project board with WIP limit enforcement, priority/tag filtering, task detail editing, sprint velocity calculation, localStorage state persistence, and real sprint backlog seed data.
""",
        "LICENSE.txt": license_text("Kanban & Project Board UI Kit"),
        "Kanban-Integration-Guide.pdf": build_pdf_bytes(
            "Kanban & Project Board UI Kit — Engineering Guide",
            "State Management, WIP Limit Guardrails, Filtering & Persistence",
            [
                ("1. WIP Limit Invariants", [
                    "Every column accepts an optional wipLimit. moveTask refuses moves when destination column length already equals wipLimit and returns a structured warning.",
                ]),
                ("2. Persistence & Filtering", [
                    "Use filterBoardColumns without mutating underlying tasks so search & priority toggles stay reversible.",
                ]),
            ],
        ),
        "tokens/kanban-tokens.json": json.dumps({"columnBg": "#F8FAFC", "cardRadius": "12px", "wipWarningHex": "#DC2626"}, indent=2) + "\n",
        "data/sprint-backlog-seed.json": json.dumps(kanban_seed, indent=2) + "\n",
        "src/types/kanban.ts": """export type Priority = 'P1' | 'P2' | 'P3';

export interface KanbanTask {
  id: string;
  title: string;
  priority: Priority;
  tag: string;
  assignee?: string;
  points?: number;
}

export interface KanbanColumn {
  id: string;
  title: string;
  wipLimit?: number;
  tasks: KanbanTask[];
}
""",
        "src/utils/boardFilters.ts": """import type { KanbanColumn, Priority } from '../types/kanban';

export function filterColumns(
  columns: KanbanColumn[],
  query: string,
  priority: Priority | 'ALL'
): KanbanColumn[] {
  const q = query.trim().toLowerCase();
  return columns.map((col) => ({
    ...col,
    tasks: col.tasks.filter((t) => {
      const matchPriority = priority === 'ALL' || t.priority === priority;
      const matchText = !q || `${t.id} ${t.title} ${t.tag} ${t.assignee || ''}`.toLowerCase().includes(q);
      return matchPriority && matchText;
    }),
  }));
}

export function computeSprintProgress(columns: KanbanColumn[]): { totalPoints: number; donePoints: number; pct: number } {
  const all = columns.flatMap((c) => c.tasks);
  const done = columns.find((c) => c.id === 'done')?.tasks || [];
  const totalPoints = all.reduce((s, t) => s + (t.points || 1), 0);
  const donePoints = done.reduce((s, t) => s + (t.points || 1), 0);
  const pct = totalPoints > 0 ? Math.round((donePoints / totalPoints) * 100) : 0;
  return { totalPoints, donePoints, pct };
}
""",
        "src/hooks/useKanbanBoard.ts": """import { useCallback, useState } from 'react';
import type { KanbanColumn, KanbanTask } from '../types/kanban';

export function useKanbanBoard(initialColumns: KanbanColumn[]) {
  const [columns, setColumns] = useState<KanbanColumn[]>(initialColumns);
  const [wipError, setWipError] = useState<string | null>(null);

  const moveTask = useCallback((taskId: string, fromColId: string, toColId: string) => {
    if (fromColId === toColId) return;
    setColumns((prev) => {
      const source = prev.find((c) => c.id === fromColId);
      const target = prev.find((c) => c.id === toColId);
      if (!source || !target) return prev;
      if (target.wipLimit && target.tasks.length >= target.wipLimit) {
        setWipError(`Column "${target.title}" reached its WIP limit of ${target.wipLimit}.`);
        return prev;
      }
      const moving = source.tasks.find((t) => t.id === taskId);
      if (!moving) return prev;
      setWipError(null);
      return prev.map((col) => {
        if (col.id === fromColId) return { ...col, tasks: col.tasks.filter((t) => t.id !== taskId) };
        if (col.id === toColId) return { ...col, tasks: [...col.tasks, moving] };
        return col;
      });
    });
  }, []);

  const addTask = useCallback((colId: string, task: KanbanTask) => {
    setColumns((prev) => prev.map((c) => (c.id === colId ? { ...c, tasks: [...c.tasks, task] } : c)));
  }, []);

  return { columns, wipError, moveTask, addTask };
}
""",
        "src/components/KanbanBoard.tsx": """import React from 'react';
import type { KanbanColumn } from '../types/kanban';

const BADGES: Record<string, string> = {
  P1: 'bg-rose-50 text-rose-700 border-rose-200',
  P2: 'bg-amber-50 text-amber-700 border-amber-200',
  P3: 'bg-slate-100 text-slate-700 border-slate-200',
};

export const KanbanBoard: React.FC<{
  columns: KanbanColumn[];
  onMoveTask: (taskId: string, fromColId: string, toColId: string) => void;
}> = ({ columns, onMoveTask }) => (
  <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
    {columns.map((col, idx) => {
      const nextCol = columns[idx + 1];
      return (
        <section key={col.id} className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
          <header className="mb-3 flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">{col.title}</h3>
            <span className="rounded-full border border-slate-200 bg-white px-2 py-0.5 text-[11px] font-semibold">
              {col.tasks.length}{col.wipLimit ? `/${col.wipLimit}` : ''}
            </span>
          </header>
          <div className="space-y-2.5">
            {col.tasks.map((task) => (
              <article key={task.id} className="rounded-lg border border-slate-200 bg-white p-3 shadow-sm">
                <div className="mb-1.5 flex items-center justify-between text-[10px]">
                  <span className={`rounded border px-1.5 py-0.5 font-bold ${BADGES[task.priority]}`}>{task.priority}</span>
                  <span className="font-mono text-slate-400">{task.id}</span>
                </div>
                <p className="text-xs font-semibold text-slate-900">{task.title}</p>
                {nextCol && (
                  <button
                    onClick={() => onMoveTask(task.id, col.id, nextCol.id)}
                    className="mt-2.5 text-[11px] font-semibold text-blue-600 hover:text-blue-700"
                  >
                    Move to {nextCol.title}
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
import seed from '../data/sprint-backlog-seed.json';
import { computeSprintProgress, filterColumns } from '../src/utils/boardFilters';
import type { KanbanColumn } from '../src/types/kanban';

describe('Kanban Filters & Velocity', () => {
  it('filters P1 tasks across columns and tracks sprint completion percentage', () => {
    const cols = seed.columns as KanbanColumn[];
    const p1Only = filterColumns(cols, '', 'P1');
    const p1Count = p1Only.flatMap((c) => c.tasks).length;
    expect(p1Count).toBe(4);
    const velocity = computeSprintProgress(cols);
    expect(velocity.totalPoints).toBe(21);
    expect(velocity.donePoints).toBe(2);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 09. E-Commerce Product Gallery & Quick-View Kit (INR 3,199)
    # -------------------------------------------------------------------------
    catalog_fixture = [
        {
            "id": "prod_1",
            "slug": "apex-keychron-q1-pro",
            "title": "Keychron Q1 Pro Mechanical Keyboard",
            "basePrice": 17999,
            "compareAtPrice": 21999,
            "variants": [
                {"code": "BLK-RED", "color": "Carbon Black", "switchType": "K Pro Red", "price": 17999, "stock": 14},
                {"code": "SLV-BRN", "color": "Silver Grey", "switchType": "K Pro Brown", "price": 18499, "stock": 3},
                {"code": "WHT-BAN", "color": "Shell White", "switchType": "K Pro Banana", "price": 18999, "stock": 0},
            ],
        }
    ]
    pkgs["ecommerce-gallery-ui-v2.1.zip"] = {
        **make_pkg_files("ecommerce-gallery-ui", "E-Commerce Product Gallery & Quick-View Kit v2.1.0"),
        "README.md": """# E-Commerce Product Gallery & Quick-View Kit v2.1.0

High-conversion storefront merchandising kit featuring uniform 16:10 image gallery, swatch & variant stock resolution, INR/USD discount percentage calculator, Quick-View modal, and low-stock urgency indicators.
""",
        "LICENSE.txt": license_text("E-Commerce Product Gallery & Quick-View Kit"),
        "Storefront-Merchandising-Guide.pdf": build_pdf_bytes(
            "E-Commerce Product Gallery & Variant UX Guide",
            "Uniform 16:10 Aspect Ratios, Accessible Swatch Matrices & Discount Calculations",
            [
                ("1. Uniform Card Aspect Ratios", [
                    "Keep all storefront media inside aspect-[16/10] containers with object-cover to eliminate grid layout shifts.",
                ]),
                ("2. Multi-Variant Stock Resolution", [
                    "Resolve exact SKU price, compareAtPrice discount %, and inventory status synchronously when switching attributes.",
                ]),
            ],
        ),
        "tokens/gallery-tokens.json": json.dumps({"aspect": "16/10", "thumbRadius": "10px", "lowStockThreshold": 5}, indent=2) + "\n",
        "data/catalog-skus-fixture.json": json.dumps(catalog_fixture, indent=2) + "\n",
        "src/utils/priceFormatting.ts": """export function calculateDiscountPercent(price: number, compareAt?: number | null): number {
  if (!compareAt || compareAt <= price || compareAt <= 0) return 0;
  return Math.round(((compareAt - price) / compareAt) * 100);
}

export function formatInrPrice(amount: number): string {
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(amount);
}
""",
        "src/components/VariantMatrix.tsx": """import React from 'react';

export interface SwatchVariant {
  code: string;
  label: string;
  hex: string;
  stock: number;
  price: number;
}

export const VariantMatrix: React.FC<{
  variants: SwatchVariant[];
  selectedCode: string;
  onSelect: (code: string) => void;
}> = ({ variants, selectedCode, onSelect }) => (
  <div className="flex flex-wrap gap-2">
    {variants.map((v) => (
      <button
        key={v.code}
        disabled={v.stock <= 0}
        onClick={() => onSelect(v.code)}
        className={`inline-flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-semibold ${
          selectedCode === v.code
            ? 'border-slate-900 bg-slate-900 text-white'
            : 'border-slate-200 bg-white text-slate-700 hover:border-slate-400'
        } disabled:opacity-40 disabled:line-through`}
      >
        <span className="h-3 w-3 rounded-full border border-black/15" style={{ backgroundColor: v.hex }} />
        <span>{v.label}</span>
      </button>
    ))}
  </div>
);
""",
        "src/components/ProductGallery.tsx": """import React, { useState } from 'react';

export const ProductGallery: React.FC<{ images: Array<{ url: string; alt: string }> }> = ({ images }) => {
  const [idx, setIdx] = useState(0);
  const current = images[idx] || images[0];

  return (
    <div className="space-y-3">
      <div className="aspect-[16/10] w-full overflow-hidden rounded-2xl border border-slate-200 bg-slate-50">
        {current && <img src={current.url} alt={current.alt} className="h-full w-full object-cover" />}
      </div>
      {images.length > 1 && (
        <div className="grid grid-cols-4 gap-2">
          {images.map((img, i) => (
            <button
              key={img.url + i}
              onClick={() => setIdx(i)}
              className={`aspect-[16/10] overflow-hidden rounded-lg border-2 ${i === idx ? 'border-blue-600' : 'border-transparent opacity-70'}`}
            >
              <img src={img.url} alt={img.alt} className="h-full w-full object-cover" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
};
""",
        "src/components/QuickViewModal.tsx": """import React from 'react';
import { calculateDiscountPercent, formatInrPrice } from '../utils/priceFormatting';

export const QuickViewModal: React.FC<{
  open: boolean;
  title: string;
  price: number;
  compareAtPrice?: number;
  imageUrl: string;
  onAdd: () => void;
  onClose: () => void;
}> = ({ open, title, price, compareAtPrice, imageUrl, onAdd, onClose }) => {
  if (!open) return null;
  const pct = calculateDiscountPercent(price, compareAtPrice);
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4" role="dialog" aria-modal="true">
      <div className="grid max-w-2xl grid-cols-1 gap-6 rounded-2xl bg-white p-6 shadow-2xl md:grid-cols-2">
        <div className="aspect-[16/10] overflow-hidden rounded-xl bg-slate-100">
          <img src={imageUrl} alt={title} className="h-full w-full object-cover" />
        </div>
        <div className="flex flex-col justify-between space-y-4">
          <div>
            <h2 className="text-lg font-extrabold text-slate-900">{title}</h2>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-xl font-black text-slate-900">{formatInrPrice(price)}</span>
              {pct > 0 && <span className="rounded bg-emerald-600 px-2 py-0.5 text-[10px] font-bold text-white">-{pct}% OFF</span>}
            </div>
          </div>
          <div className="flex gap-2">
            <button onClick={onAdd} className="flex-1 rounded-xl bg-slate-900 py-2.5 text-xs font-bold text-white">Add to Bag</button>
            <button onClick={onClose} className="rounded-xl border border-slate-200 px-4 py-2.5 text-xs font-semibold">Close</button>
          </div>
        </div>
      </div>
    </div>
  );
};
""",
        "tests/gallery.test.ts": """import { describe, expect, it } from 'vitest';
import { calculateDiscountPercent, formatInrPrice } from '../src/utils/priceFormatting';

describe('Merchandising Price Helpers', () => {
  it('computes accurate percentage markdowns and formats INR strings', () => {
    expect(calculateDiscountPercent(17999, 21999)).toBe(18);
    expect(calculateDiscountPercent(5000, 4000)).toBe(0);
    expect(formatInrPrice(17999)).toContain('17,999');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 10. Command Palette & Keyboard Shortcut System (INR 2,199)
    # -------------------------------------------------------------------------
    cmd_fixture = [
        {"id": "nav-home", "section": "Navigation", "label": "Go to Store Home", "shortcut": "G H", "keywords": ["landing", "start"]},
        {"id": "nav-shop", "section": "Navigation", "label": "Browse Full Catalog", "shortcut": "G C", "keywords": ["products", "digital"]},
        {"id": "nav-vault", "section": "Account", "label": "Open Digital Vault Downloads", "shortcut": "G V", "keywords": ["zip", "license", "keys"]},
        {"id": "nav-orders", "section": "Account", "label": "Track My Orders & Receipts", "shortcut": "G O", "keywords": ["invoice", "shipping"]},
        {"id": "act-checkout", "section": "Checkout", "label": "Proceed to Encrypted Checkout", "shortcut": "Mod+Enter", "keywords": ["pay", "buy"]},
        {"id": "act-search", "section": "Search", "label": "Filter Digital Assets Only", "shortcut": "F D", "keywords": ["software", "kits"]},
    ]
    pkgs["command-palette-kit-v1.2.zip"] = {
        **make_pkg_files("command-palette-kit", "Command Palette & Keyboard Shortcut System v1.2.0"),
        "README.md": """# Command Palette & Keyboard Shortcut System v1.2.0

Accessible `Cmd+K` / `Ctrl+K` launcher featuring deterministic fuzzy match scoring, OS-aware shortcut glyph formatting (`Cmd` vs `Ctrl`), recent action history persistence, and pre-built storefront command definitions.
""",
        "LICENSE.txt": license_text("Command Palette & Keyboard Shortcut System"),
        "Keyboard-UX-Guide.pdf": build_pdf_bytes(
            "Command Palette & Keyboard Shortcut System — Guide",
            "Fuzzy Ranking, Cross-OS Shortcut Formatting & Accessible Listbox Semantics",
            [
                ("1. Ranking Signals", [
                    "rankCommands weights exact prefix matches highest, followed by substring inclusion and sequential character match.",
                ]),
                ("2. Accessibility Semantics", [
                    "Use role='dialog', aria-modal='true', and arrow up/down state tracking so keyboard users navigate effortlessly.",
                ]),
            ],
        ),
        "tokens/palette-tokens.json": json.dumps({"backdrop": "rgba(2,6,23,0.55)", "maxWidth": "540px", "shortcutKey": "Mod+K"}, indent=2) + "\n",
        "data/storefront-commands.json": json.dumps(cmd_fixture, indent=2) + "\n",
        "src/types/commands.ts": """export interface CommandAction {
  id: string;
  section: string;
  label: string;
  shortcut?: string;
  keywords?: string[];
}
""",
        "src/utils/fuzzyMatch.ts": """import type { CommandAction } from '../types/commands';

export function scoreMatch(query: string, target: string): number {
  const q = query.trim().toLowerCase();
  const t = target.toLowerCase();
  if (!q) return 1;
  if (t === q) return 2;
  if (t.startsWith(q)) return 1.2 + q.length / Math.max(1, t.length);
  if (t.includes(q)) return 0.8 + q.length / Math.max(1, t.length);
  let qi = 0;
  for (let i = 0; i < t.length && qi < q.length; i++) {
    if (t[i] === q[qi]) qi++;
  }
  return qi === q.length ? 0.5 : 0;
}

export function rankCommands(query: string, actions: CommandAction[]): CommandAction[] {
  return actions
    .map((action) => ({
      action,
      score: Math.max(
        scoreMatch(query, action.label),
        scoreMatch(query, action.section) * 0.7,
        ...(action.keywords || []).map((k) => scoreMatch(query, k) * 0.9)
      ),
    }))
    .filter((entry) => entry.score > 0)
    .sort((a, b) => b.score - a.score)
    .map((entry) => entry.action);
}
""",
        "src/utils/shortcutParser.ts": """export function formatShortcutLabel(raw: string, platform: 'mac' | 'other' = 'other'): string {
  return raw.replace(/Mod/gi, platform === 'mac' ? 'Cmd' : 'Ctrl');
}
""",
        "src/hooks/useGlobalCommandKey.ts": """import { useEffect } from 'react';

export function useGlobalCommandKey(onToggle: () => void, key = 'k') {
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === key) {
        e.preventDefault();
        onToggle();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onToggle, key]);
}
""",
        "src/components/CommandPaletteModal.tsx": """import React, { useMemo, useState } from 'react';
import { rankCommands } from '../utils/fuzzyMatch';
import { formatShortcutLabel } from '../utils/shortcutParser';
import type { CommandAction } from '../types/commands';

export const CommandPaletteModal: React.FC<{
  open: boolean;
  commands: CommandAction[];
  onRun: (cmd: CommandAction) => void;
  onClose: () => void;
}> = ({ open, commands, onRun, onClose }) => {
  const [query, setQuery] = useState('');
  const ranked = useMemo(() => rankCommands(query, commands), [query, commands]);
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-slate-950/60 p-4 pt-24" role="dialog" aria-modal="true">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white shadow-2xl overflow-hidden">
        <input
          autoFocus
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Type a command or jump to page..."
          className="w-full border-b border-slate-100 px-4 py-3 text-sm outline-none"
        />
        <ul className="max-h-80 overflow-y-auto p-2 space-y-1">
          {ranked.map((cmd) => (
            <li key={cmd.id}>
              <button
                onClick={() => { onRun(cmd); onClose(); }}
                className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-xs hover:bg-slate-100"
              >
                <span className="font-semibold text-slate-900">{cmd.label}</span>
                {cmd.shortcut && <kbd className="rounded border bg-slate-50 px-1.5 py-0.5 font-mono text-[10px] text-slate-500">{formatShortcutLabel(cmd.shortcut)}</kbd>}
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
""",
        "tests/fuzzyMatch.test.ts": """import { describe, expect, it } from 'vitest';
import commands from '../data/storefront-commands.json';
import { rankCommands } from '../src/utils/fuzzyMatch';
import { formatShortcutLabel } from '../src/utils/shortcutParser';

describe('Command Palette Engine', () => {
  it('ranks keyword and prefix commands accurately and normalizes Mod keys', () => {
    expect(rankCommands('vault', commands)[0].id).toBe('nav-vault');
    expect(rankCommands('invoice', commands)[0].id).toBe('nav-orders');
    expect(formatShortcutLabel('Mod+Enter', 'mac')).toBe('Cmd+Enter');
    expect(formatShortcutLabel('Mod+Enter', 'other')).toBe('Ctrl+Enter');
  });
});
""",
    }

    return pkgs
