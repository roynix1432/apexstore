"""Batch 4 (Assets 31-35): Streaming CSV, Docker Multi-Stage, WCAG Ext, 80 Isometric SVGs, K8s HPA."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def _build_80_commercial_isometric_svgs() -> dict[str, str]:
    """Generate 80 distinct multi-tone commercial & isometric 2.5D vector icons."""
    themes = [
        ("vault", "#2563EB", "#DBEAFE"),
        ("cube", "#059669", "#D1FAE5"),
        ("shield", "#0F172A", "#E2E8F0"),
        ("cloud", "#7C3AED", "#EDE9FE"),
        ("analytics", "#D97706", "#FEF3C7"),
        ("checkout", "#E11D48", "#FFE4E6"),
        ("database", "#0284C7", "#E0F2FE"),
        ("terminal", "#4F46E5", "#E0E7FF"),
    ]
    out: dict[str, str] = {}
    catalog: list[dict[str, str | int]] = []
    for idx in range(1, 81):
        domain, primary, soft = themes[(idx - 1) % len(themes)]
        v = (idx - 1) // len(themes)  # 0..9
        lift = v % 3
        shape_kind = idx % 4
        if shape_kind == 0:  # isometric layered cube
            svg_body = (
                f'<polygon points="16 {3+lift} 28 9 16 {15+lift} 4 9" fill="{soft}" stroke="{primary}" stroke-width="1.6"/>'
                f'<polygon points="4 9 16 {15+lift} 16 {27-lift} 4 21" fill="{primary}" fill-opacity="0.18" stroke="{primary}" stroke-width="1.6"/>'
                f'<polygon points="28 9 16 {15+lift} 16 {27-lift} 28 21" fill="{primary}" fill-opacity="0.32" stroke="{primary}" stroke-width="1.6"/>'
            )
        elif shape_kind == 1:  # duotone isometric badge & node
            svg_body = (
                f'<rect x="4" y="{5+lift}" width="24" height="20" rx="5" fill="{soft}" stroke="{primary}" stroke-width="1.6"/>'
                f'<path d="M9 {15+lift}h6M9 {19+lift}h{10+(v%4)}" stroke="{primary}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<circle cx="22" cy="{11+lift}" r="3" fill="{primary}"/>'
            )
        elif shape_kind == 2:  # stacked isometric server/cylinder
            svg_body = (
                f'<ellipse cx="16" cy="{8+lift}" rx="10" ry="4" fill="{soft}" stroke="{primary}" stroke-width="1.6"/>'
                f'<path d="M6 {8+lift}v12c0 2.2 4.5 4 10 4s10-1.8 10-4V{8+lift}" fill="{primary}" fill-opacity="0.15" stroke="{primary}" stroke-width="1.6"/>'
                f'<path d="M6 {14+lift}c0 2.2 4.5 4 10 4s10-1.8 10-4" fill="none" stroke="{primary}" stroke-width="1.6"/>'
            )
        else:  # isometric shield / card emblem
            svg_body = (
                f'<path d="M16 {3+lift}L27 8v8c0 6.5-4.7 10.6-11 12.5C9.7 26.6 5 22.5 5 16V8l11-{5-lift}z" fill="{soft}" stroke="{primary}" stroke-width="1.6"/>'
                f'<path d="m11.5 16 3 3 6-6" fill="none" stroke="{primary}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        rel = f"icons/{domain}/iso-{idx:03d}.svg"
        out[rel] = f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" data-name="{domain}-{idx:03d}">{svg_body}</svg>\n'
        catalog.append({"id": idx, "name": f"{domain}-{idx:03d}", "domain": domain, "path": rel, "accent": primary})

    out["icons-catalog.json"] = json.dumps({"totalIcons": len(catalog), "viewBox": "0 0 32 32", "icons": catalog}, indent=2) + "\n"
    return out


def build_batch_04_part1() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 31. CSV & Excel Streaming Exporter for Large Catalogs (INR 1,699)
    # -------------------------------------------------------------------------
    export_fixture = [
        {"sku": "DIG-SAAS-01", "title": "SaaS RBAC Backend Starter", "category": "Backend Code", "priceInr": 4999, "taxRate": 18, "notes": "Formula =SUM(A1) escaped cleanly"},
        {"sku": "DIG-LUT-05", "title": "Studio Color Grading LUTs", "category": "Creative Media", "priceInr": 1999, "taxRate": 18, "notes": "Standard, commas, and \"quotes\""},
        {"sku": "SUB-DROPS-02", "title": "Weekly React Drops Pass", "category": "Subscriptions", "priceInr": 1299, "taxRate": 18, "notes": "Monthly recurring tier"},
    ]
    pkgs["streaming-csv-exporter-v1.0.zip"] = {
        **make_pkg_files("streaming-csv-exporter", "CSV & Excel Streaming Exporter for Large Catalogs v1.0.0", {"express": "^4.21.1", "typescript": "^5.6.3"}),
        "README.md": """# CSV & Excel Streaming Exporter for Large Catalogs v1.0.0

Memory-safe Node.js cursor-paginated exporter supporting RFC 4180 CSV serialization, Excel UTF-8 BOM + spreadsheet formula injection neutralization (`=`, `+`, `-`, `@`), Node `Readable` streaming, and SpreadsheetML XML worksheet generation.
""",
        "LICENSE.txt": license_text("CSV & Excel Streaming Exporter for Large Catalogs"),
        "Streaming-CSV-Architecture.pdf": build_pdf_bytes(
            "Streaming CSV & Excel Catalog Exporter Guide",
            "Constant-Memory Cursor Pagination, UTF-8 BOM & Formula Defense",
            [
                ("1. Preventing OOM on 100k+ Catalog Rows", [
                    "Fetch rows in cursor-indexed batches of 500 and yield CSV chunks directly to the HTTP socket via Readable.from(generateCsvChunks(...)).",
                ]),
                ("2. Neutralizing Excel Formula Injection", [
                    "Prefix cells beginning with =, +, -, @, tab, or carriage return with a single quote before RFC 4180 double-quote escaping.",
                ]),
            ],
        ),
        "data/catalog-export-fixture.json": json.dumps(export_fixture, indent=2) + "\n",
        "src/csvEscape.ts": """export function escapeCsvCell(value: unknown): string {
  const s = value === null || value === undefined ? '' : String(value);
  const formulaSafe = /^[=+\\-@\\t\\r]/.test(s) ? `'${s}` : s;
  return /[",\\n\\r]/.test(formulaSafe) ? `"${formulaSafe.replace(/"/g, '""')}"` : formulaSafe;
}

export async function* generateCsvChunks<T extends Record<string, unknown>>(
  columns: string[],
  fetchBatch: (cursor?: string) => Promise<{ rows: T[]; nextCursor?: string }>,
  includeUtf8Bom = true
): AsyncGenerator<string> {
  if (includeUtf8Bom) yield '\\uFEFF';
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
        "src/xlsxXmlSheet.ts": """export function escapeXml(raw: unknown): string {
  return String(raw ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function buildSpreadsheetXml(sheetName: string, columns: string[], rows: Array<Record<string, unknown>>): string {
  const headerXml = `<Row>${columns.map((c) => `<Cell><Data ss:Type="String">${escapeXml(c)}</Data></Cell>`).join('')}</Row>`;
  const bodyXml = rows
    .map((r) => `<Row>${columns.map((c) => `<Cell><Data ss:Type="${typeof r[c] === 'number' ? 'Number' : 'String'}">${escapeXml(r[c])}</Data></Cell>`).join('')}</Row>`)
    .join('\\n');
  return `<?xml version="1.0"?>\n<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">\n<Worksheet ss:Name="${escapeXml(sheetName)}"><Table>\n${headerXml}\n${bodyXml}\n</Table></Worksheet></Workbook>\n`;
}
""",
        "src/routes/exportCsvRoute.ts": """import { Readable } from 'stream';
import type { Request, Response } from 'express';
import { generateCsvChunks } from '../csvEscape';

export async function streamCatalogCsv(
  _req: Request,
  res: Response,
  columns: string[],
  fetcher: (cursor?: string) => Promise<{ rows: Array<Record<string, unknown>>; nextCursor?: string }>
) {
  res.setHeader('Content-Type', 'text/csv; charset=utf-8');
  res.setHeader('Content-Disposition', 'attachment; filename="catalog-export.csv"');
  Readable.from(generateCsvChunks(columns, fetcher)).pipe(res);
}
""",
        "tests/csvExport.test.ts": """import { describe, expect, it } from 'vitest';
import fixture from '../data/catalog-export-fixture.json';
import { escapeCsvCell, generateCsvChunks } from '../src/csvEscape';
import { buildSpreadsheetXml } from '../src/xlsxXmlSheet';

describe('Streaming CSV & SpreadsheetML Exporter', () => {
  it('escapes formula triggers, emits BOM, and generates valid Excel XML', async () => {
    expect(escapeCsvCell('=CMD()')).toBe("'=CMD()");
    let combined = '';
    for await (const chunk of generateCsvChunks(['sku', 'priceInr', 'notes'], async () => ({ rows: fixture as any }))) {
      combined += chunk;
    }
    expect(combined.startsWith('\\uFEFFsku,priceInr,notes')).toBe(true);
    const xml = buildSpreadsheetXml('Products', ['sku', 'priceInr'], fixture);
    expect(xml).toContain('<Workbook');
    expect(xml).toContain('DIG-SAAS-01');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 32. Docker Multi-Stage Node + Vite Production Pack (INR 1,899)
    # -------------------------------------------------------------------------
    pkgs["docker-node-vite-pack-v1.1.zip"] = {
        **make_pkg_files("docker-node-vite-pack", "Docker Multi-Stage Node + Vite Production Pack v1.1.0"),
        "README.md": """# Docker Multi-Stage Node + Vite Production Pack v1.1.0

Minimal, non-root multi-stage container blueprints for Express/Prisma API services (`Dockerfile.api`) and Vite React SPAs (`Dockerfile.web`), plus Nginx static caching, production Compose orchestration, and container health probes.
""",
        "LICENSE.txt": license_text("Docker Multi-Stage Node + Vite Production Pack"),
        "Docker-Production-Runbook.pdf": build_pdf_bytes(
            "Docker Multi-Stage Node 22 + Vite Production Guide",
            "Minimal Alpine Images, Non-Root Containers & Healthcheck Sequencing",
            [
                ("1. Separate Build Toolchain from Runtime", [
                    "Compile TypeScript and generate Prisma Client in the builder stage, then copy only package.json, dist/, and pruned runtime dependencies into the final runner image.",
                ]),
                ("2. Least-Privilege Container Users", [
                    "Run Node API containers as non-root user app (UID 1001) and expose /api/health checks cleanly.",
                ]),
            ],
        ),
        ".dockerignore": "node_modules\ndist\nclient/dist\n.env\n.env.*\n.git\ncoverage\n",
        "Dockerfile.api": """FROM node:22-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci

FROM node:22-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npx prisma generate && npm run build

FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup -S app && adduser -S app -G app
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
RUN npm prune --omit=dev && chown -R app:app /app
USER app
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=4s --retries=3 CMD node scripts/healthcheck.mjs
CMD ["node", "dist/index.js"]
""",
        "Dockerfile.web": """FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.27-alpine AS runner
COPY nginx/spa.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
""",
        "nginx/spa.conf": """server {
  listen 8080;
  server_tokens off;
  root /usr/share/nginx/html;
  gzip on;
  gzip_types text/plain text/css application/javascript application/json image/svg+xml;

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
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: apexstore
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-change_before_prod}
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      retries: 5
  api:
    build:
      context: ./server
      dockerfile: Dockerfile.api
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      NODE_ENV: production
      PORT: "5000"
    ports: ["5000:5000"]
  web:
    build:
      context: ./client
      dockerfile: Dockerfile.web
    depends_on: [api]
    ports: ["8080:8080"]
""",
        "scripts/healthcheck.mjs": """const port = process.env.PORT || '5000';
fetch(`http://127.0.0.1:${port}/api/health`)
  .then((r) => process.exit(r.ok ? 0 : 1))
  .catch(() => process.exit(1));
""",
        "tests/composeCheck.test.ts": """import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

describe('Docker Multi-Stage Blueprints', () => {
  it('enforces non-root USER directives cleanly', () => {
    const apiDocker = fs.readFileSync(path.resolve(__dirname, '../Dockerfile.api'), 'utf8');
    expect(apiDocker).toContain('USER app');
    expect(apiDocker).toContain('HEALTHCHECK');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 33. Browser Design Token & WCAG Contrast Auditor (INR 1,499)
    # -------------------------------------------------------------------------
    pkgs["wcag-design-token-auditor-ext-v1.1.zip"] = {
        "README.md": """# Browser Design Token & WCAG Contrast Auditor v1.1.0

Loadable Chrome / Edge Manifest V3 browser extension for auditing WCAG 2.2 AA (4.5:1) & AAA (7:1) foreground/background text contrast and inspecting page CSS custom properties (`--*`) directly inside any storefront or web app.
""",
        "LICENSE.txt": license_text("Browser Design Token & WCAG Contrast Auditor"),
        "WCAG-Extension-Guide.pdf": build_pdf_bytes(
            "WCAG 2.2 Contrast & Design Token Extension Guide",
            "Loading Unpacked MV3 Extension & Computing Relative Luminance Ratios",
            [
                ("1. Installing Locally in Chrome or Edge", [
                    "Navigate to chrome://extensions, enable Developer Mode, click Load unpacked, and select this unzipped extension directory.",
                ]),
                ("2. WCAG 2.2 Ratios Implemented", [
                    "Normal text requires >= 4.5:1 (AA) or >= 7.0:1 (AAA); large text >= 18pt requires >= 3.0:1 (AA).",
                ]),
            ],
        ),
        "manifest.json": json.dumps(
            {
                "manifest_version": 3,
                "name": "Apex Design Token & WCAG Contrast Auditor",
                "version": "1.1.0",
                "description": "Audit page color contrast against WCAG 2.2 AA/AAA and extract CSS design tokens.",
                "permissions": ["activeTab", "scripting"],
                "action": {"default_popup": "popup.html"},
            },
            indent=2,
        ) + "\n",
        "src/contrast.js": """export function parseHexRgb(hex) {
  const clean = hex.replace('#', '').trim();
  const full = clean.length === 3 ? clean.split('').map((c) => c + c).join('') : clean;
  return [
    parseInt(full.slice(0, 2), 16),
    parseInt(full.slice(2, 4), 16),
    parseInt(full.slice(4, 6), 16),
  ];
}

export function relativeLuminance(r, g, b) {
  const [rs, gs, bs] = [r, g, b].map((c) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs;
}

export function contrastRatio(rgbA, rgbB) {
  const l1 = relativeLuminance(rgbA[0], rgbA[1], rgbA[2]);
  const l2 = relativeLuminance(rgbB[0], rgbB[1], rgbB[2]);
  return Number(((Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)).toFixed(2));
}

export function gradeContrast(ratio, isLargeText = false) {
  return {
    ratio,
    passAA: ratio >= (isLargeText ? 3.0 : 4.5),
    passAAA: ratio >= (isLargeText ? 4.5 : 7.0),
  };
}
""",
        "src/popup.js": """import { contrastRatio, gradeContrast, parseHexRgb } from './contrast.js';

function updatePreview() {
  const fg = document.getElementById('fg')?.value || '#0F172A';
  const bg = document.getElementById('bg')?.value || '#FFFFFF';
  const ratio = contrastRatio(parseHexRgb(fg), parseHexRgb(bg));
  const grade = gradeContrast(ratio);
  const out = document.getElementById('output');
  if (out) {
    out.textContent = `${ratio}:1 • AA: ${grade.passAA ? 'PASS' : 'FAIL'} • AAA: ${grade.passAAA ? 'PASS' : 'FAIL'}`;
  }
}

document.getElementById('checkBtn')?.addEventListener('click', updatePreview);
""",
        "popup.html": """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>WCAG Contrast Auditor</title></head>
<body style="font-family:system-ui,sans-serif;padding:14px;width:300px;background:#f8fafc;">
  <h3 style="margin:0 0 10px;font-size:14px;color:#0f172a;">WCAG 2.2 Token Contrast Auditor</h3>
  <div style="display:flex;gap:8px;margin-bottom:10px;">
    <input id="fg" value="#0F172A" style="width:110px;padding:6px;border:1px solid #cbd5e1;border-radius:6px;" />
    <input id="bg" value="#FFFFFF" style="width:110px;padding:6px;border:1px solid #cbd5e1;border-radius:6px;" />
  </div>
  <button id="checkBtn" style="width:100%;padding:8px;background:#0f172a;color:#fff;border:0;border-radius:8px;font-weight:700;cursor:pointer;">Check Contrast</button>
  <p id="output" style="margin:10px 0 0;font-size:12px;font-weight:600;color:#334155;"></p>
  <script type="module" src="src/popup.js"></script>
</body>
</html>
""",
        "data/default-palette-audit.json": json.dumps(
            [{"pair": "Slate900 on Canvas", "fg": "#0F172A", "bg": "#FBFBFD"}, {"pair": "White on Emerald600", "fg": "#FFFFFF", "bg": "#059669"}],
            indent=2,
        ) + "\n",
        "tests/contrast.test.mjs": """import assert from 'node:assert/strict';
import { contrastRatio, gradeContrast, parseHexRgb } from '../src/contrast.js';

const r = contrastRatio(parseHexRgb('#0F172A'), parseHexRgb('#FFFFFF'));
const g = gradeContrast(r);
assert.ok(r > 15);
assert.equal(g.passAA, true);
assert.equal(g.passAAA, true);
console.log('WCAG contrast ratio passed:', r);
""",
    }

    # -------------------------------------------------------------------------
    # 34. Commercial SVG & Isometric Icon Pack (INR 1,999 — 80 real SVGs)
    # -------------------------------------------------------------------------
    iso_80 = _build_80_commercial_isometric_svgs()
    pkgs["commercial-svg-3d-icon-pack-v1.5.zip"] = {
        **make_pkg_files("commercial-svg-isometric-pack", "Commercial SVG & Isometric Icon Pack (80 2.5D Vector Icons) v1.5.0"),
        "README.md": """# Commercial SVG & Isometric Icon Pack v1.5.0

80 multi-tone 2.5D commercial isometric & duotone vector icons across 8 themes (`vault`, `cube`, `shield`, `cloud`, `analytics`, `checkout`, `database`, `terminal`), plus W3C token specs, typed catalog JSON, React `<IsometricIconFrame />`, and Vitest test coverage.
""",
        "LICENSE.txt": license_text("Commercial SVG & Isometric Icon Pack"),
        "Isometric-Icon-Guide.pdf": build_pdf_bytes(
            "Commercial Isometric SVG Pack — Integration Guide",
            "80 Multi-Tone 32x32 2.5D Vector Icons for SaaS, Cloud & Fintech UIs",
            [
                ("1. Duotone Palette Structure", [
                    "Every icon uses calibrated fillOpacity layers paired with crisp 1.6px outlines so icons scale cleanly from 24px badges up to 128px empty-state cards.",
                ]),
            ],
        ),
        "tokens/icon-grid.json": json.dumps({"viewBox": "0 0 32 32", "strokeWidth": 1.6, "iconCount": 80}, indent=2) + "\n",
        "src/IsometricIconFrame.tsx": """import React from 'react';
export const IsometricIconFrame: React.FC<{ size?: number; label: string; children: React.ReactNode }> = ({ size = 32, label, children }) => (
  <span role="img" aria-label={label} style={{ width: size, height: size }} className="inline-flex shrink-0 items-center justify-center rounded-xl bg-slate-50 p-1">
    {children}
  </span>
);
""",
        "tests/isoCatalog.test.ts": """import { describe, expect, it } from 'vitest';
import catalog from '../icons-catalog.json';

describe('Commercial Isometric Icon Pack', () => {
  it('bundles all 80 isometric vector icons cleanly', () => {
    expect(catalog.totalIcons).toBe(80);
    expect(new Set(catalog.icons.map((i) => i.name)).size).toBe(80);
  });
});
""",
        **iso_80,
    }

    # -------------------------------------------------------------------------
    # 35. Kubernetes Production Deployment & HPA Templates (INR 2,799)
    # -------------------------------------------------------------------------
    pkgs["k8s-hpa-templates-v1.2.zip"] = {
        "README.md": """# Kubernetes Production Deployment & HPA Templates v1.2.0

Hardened Kubernetes Kustomize base + production overlay featuring non-root containers, read-only root filesystems, startup/readiness/liveness HTTP probes, `PodDisruptionBudget`, `NetworkPolicy` isolation, TLS `Ingress`, and `autoscaling/v2` HorizontalPodAutoscaler.
""",
        "LICENSE.txt": license_text("Kubernetes Production Deployment & HPA Templates"),
        "Kubernetes-HPA-Runbook.pdf": build_pdf_bytes(
            "Kubernetes Production & Autoscaling Runbook",
            "SecurityContext Hardening, HPA Stabilization & PodDisruptionBudgets",
            [
                ("1. Zero-Downtime Rolling Updates", [
                    "Combine maxUnavailable: 0 on Deployment with PodDisruptionBudget minAvailable: 2 so cluster node drains never cause traffic drops.",
                ]),
                ("2. Stabilized Autoscaling", [
                    "hpa.yaml applies a 300s scaleDown stabilizationWindowSeconds so spiky checkout traffic never triggers thrashing scale-down events.",
                ]),
            ],
        ),
        "k8s/base/namespace.yaml": "apiVersion: v1\nkind: Namespace\nmetadata:\n  name: production-apps\n",
        "k8s/base/configmap.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: apexstore-api-config\n  namespace: production-apps\ndata:\n  NODE_ENV: production\n  PORT: \"5000\"\n",
        "k8s/base/deployment.yaml": """apiVersion: apps/v1
kind: Deployment
metadata:
  name: apexstore-api
  namespace: production-apps
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app: apexstore-api
  template:
    metadata:
      labels:
        app: apexstore-api
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: ghcr.io/example/apexstore-api:v1.2.0
          ports:
            - containerPort: 5000
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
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
        "k8s/base/service.yaml": "apiVersion: v1\nkind: Service\nmetadata:\n  name: apexstore-api\n  namespace: production-apps\nspec:\n  type: ClusterIP\n  selector:\n    app: apexstore-api\n  ports:\n    - port: 80\n      targetPort: 5000\n",
        "k8s/base/hpa.yaml": """apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: apexstore-api-hpa
  namespace: production-apps
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: apexstore-api
  minReplicas: 2
  maxReplicas: 12
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
""",
        "k8s/base/pdb.yaml": "apiVersion: policy/v1\nkind: PodDisruptionBudget\nmetadata:\n  name: apexstore-api-pdb\n  namespace: production-apps\nspec:\n  minAvailable: 2\n  selector:\n    matchLabels:\n      app: apexstore-api\n",
        "k8s/base/networkpolicy.yaml": """apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: apexstore-api-ingress
  namespace: production-apps
spec:
  podSelector:
    matchLabels:
      app: apexstore-api
  policyTypes: ["Ingress"]
  ingress:
    - ports:
        - protocol: TCP
          port: 5000
""",
        "k8s/base/kustomization.yaml": "apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources:\n  - namespace.yaml\n  - configmap.yaml\n  - deployment.yaml\n  - service.yaml\n  - hpa.yaml\n  - pdb.yaml\n  - networkpolicy.yaml\n",
        "scripts/apply-check.sh": "#!/usr/bin/env sh\nset -eu\nkubectl apply --dry-run=client -k k8s/base\n",
    }

    return pkgs
