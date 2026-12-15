#!/usr/bin/env python3
"""
Generate genuine, valid downloadable digital product archives (.zip, .tar.gz, .pdf)
in server/uploads/digital-vault/ for ApexStore.
"""

import io
import json
import os
import tarfile
import zipfile
from pathlib import Path
from vault_rich_assets import CUSTOM_RICH_PACKAGES, make_pkg_files
from vault_rich_assets_ui import UI_RICH_PACKAGES
from vault_rich_assets_backend import BACKEND_RICH_PACKAGES
from vault_rich_assets_docs_subs import build_docs_and_subs_packages

BASE_DIR = Path(__file__).resolve().parent.parent / "uploads" / "digital-vault"
BASE_DIR.mkdir(parents=True, exist_ok=True)


def build_pdf_bytes(title: str, subtitle: str, sections: list[tuple[str, list[str]]]) -> bytes:
    """Create a valid multi-page PDF 1.4 document with Helvetica typography."""
    pages_content: list[str] = []

    def esc(text: str) -> str:
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    # Page 1: Title + TOC + first sections
    lines: list[tuple[str, int, str]] = [
        ("F2", 20, title),
        ("F1", 11, subtitle),
        ("F1", 10, "Published by ApexDigital Studio | Commercial Verified Digital Edition"),
        ("F1", 10, "-" * 72),
    ]
    for heading, body_lines in sections:
        lines.append(("F2", 13, ""))
        lines.append(("F2", 13, heading))
        for b in body_lines:
            lines.append(("F1", 10, b))

    # Paginate ~42 lines per page
    page_chunks: list[list[tuple[str, int, str]]] = []
    current: list[tuple[str, int, str]] = []
    for item in lines:
        current.append(item)
        if len(current) >= 40:
            page_chunks.append(current)
            current = []
    if current:
        page_chunks.append(current)

    for idx, chunk in enumerate(page_chunks, start=1):
        stream_ops = ["BT"]
        y = 750
        for font, size, text in chunk:
            stream_ops.append(f"/{font} {size} Tf")
            stream_ops.append(f"1 0 0 1 54 {y} Tm")
            stream_ops.append(f"({esc(text)}) Tj")
            y -= max(14, size + 4)
        stream_ops.append(f"/F1 9 Tf 1 0 0 1 54 36 Tm (ApexStore Verified Digital Release - Page {idx} of {len(page_chunks)}) Tj")
        stream_ops.append("ET")
        pages_content.append("\n".join(stream_ops))

    objects: list[bytes] = []
    # 1: Catalog, 2: Pages, 3: F1, 4: F2, then pairs of (Page, Content)
    num_pages = len(pages_content)
    page_obj_ids = [5 + i * 2 for i in range(num_pages)]

    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{pid} 0 R" for pid in page_obj_ids)
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {num_pages} >>".encode("ascii"))
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    for i, stream_str in enumerate(pages_content):
        page_id = 5 + i * 2
        content_id = page_id + 1
        stream_bytes = stream_str.encode("latin-1", errors="replace")
        page_obj = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>"
        ).encode("ascii")
        content_obj = (
            f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream"
        )
        objects.append(page_obj)
        objects.append(content_obj)

    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = [0]
    for obj_num, obj_body in enumerate(objects, start=1):
        offsets.append(buf.tell())
        buf.write(f"{obj_num} 0 obj\n".encode("ascii"))
        buf.write(obj_body)
        buf.write(b"\nendobj\n")

    xref_pos = buf.tell()
    buf.write(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buf.write(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.write(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return buf.getvalue()


def _merge_rich_files(filename: str, base_files: dict[str, str | bytes]) -> dict[str, str | bytes]:
    if filename in CUSTOM_RICH_PACKAGES:
        merged = {k: v for k, v in base_files.items() if k in ("README.md", "ARCHITECTURE.md", "LICENSE.txt")}
        merged.update(CUSTOM_RICH_PACKAGES[filename])
        return merged
    return dict(base_files)


def write_zip(filename: str, files: dict[str, str | bytes]) -> int:
    merged = _merge_rich_files(filename, files)
    path = BASE_DIR / filename
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, content in merged.items():
            data = content.encode("utf-8") if isinstance(content, str) else content
            zf.writestr(arcname, data)
    return path.stat().st_size


def write_targz(filename: str, files: dict[str, str | bytes]) -> int:
    merged = _merge_rich_files(filename, files)
    path = BASE_DIR / filename
    with tarfile.open(path, "w:gz") as tf:
        for arcname, content in merged.items():
            data = content.encode("utf-8") if isinstance(content, str) else content
            info = tarfile.TarInfo(name=arcname)
            info.size = len(data)
            info.mode = 0o644
            tf.addfile(info, io.BytesIO(data))
    return path.stat().st_size


def license_text(product_title: str, scope: str = "Commercial Single/Team Use (Up to 12 Months Updates)") -> str:
    return f"""APEXSTORE COMMERCIAL DIGITAL LICENSE
====================================
Product: {product_title}
License Scope: {scope}

Permitted Use:
- Use in unlimited personal or client web/mobile applications depending on purchased tier.
- Modify source files, design tokens, and templates for internal or client delivery.

Restrictions:
- Do not redistribute, resell, sub-license, or publish the raw archive on template marketplaces.
- All intellectual property belongs to ApexDigital Studio / respective original authors.
- Governed by ApexStore Commercial Digital Software License terms.
"""


def human_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MB"
    return f"{max(1, round(num_bytes / 1024, 1))} KB"


def main() -> None:
    manifest: dict[str, dict[str, str | int]] = {}

    # Upgrade existing 2 seeded archives so they are genuine, valid packages too
    s_ds = write_zip(
        "apex-design-system-v2.4.zip",
        {
            "README.md": "# Apex Design System & Component Studio Pro v2.4.0\n\nIncludes W3C Design Tokens, Tailwind preset, and React components.\n",
            "LICENSE.txt": license_text("Apex Design System & Component Studio Pro"),
            "tokens/design-tokens.json": json.dumps(
                {
                    "color": {
                        "canvas": {"value": "#FBFBFD"},
                        "brand": {"500": "#2563EB", "600": "#1D4ED8"},
                        "surface": {"card": "#FFFFFF", "border": "#E2E8F0"},
                    },
                    "radius": {"card": "12px", "button": "8px"},
                },
                indent=2,
            ),
            "react/Button.tsx": "import React from 'react';\nexport const Button: React.FC<React.ButtonHTMLAttributes<HTMLButtonElement>> = ({ className = '', children, ...props }) => (\n  <button className={`inline-flex items-center justify-center rounded-lg px-4 py-2 text-sm font-semibold bg-slate-900 text-white hover:bg-slate-800 transition ${className}`} {...props}>{children}</button>\n);\n",
        },
    )
    manifest["apex-design-system-v2.4.zip"] = {"bytes": s_ds, "human": human_size(s_ds)}

    s_saas = write_targz(
        "saas-starter-monorepo-master.tar.gz",
        {
            "README.md": "# FullStack Cloud SaaS Engine & Starter Monorepo v3.1.0\n\nExpress + React + Prisma + Redis Queue boilerplate.\n",
            "LICENSE.txt": license_text("FullStack Cloud SaaS Engine & Starter Monorepo"),
            "package.json": json.dumps({"name": "saas-starter-monorepo", "version": "3.1.0", "workspaces": ["apps/*", "packages/*"]}, indent=2),
            "apps/api/src/health.ts": "export function healthCheck() {\n  return { ok: true, timestamp: new Date().toISOString() };\n}\n",
        },
    )
    manifest["saas-starter-monorepo-master.tar.gz"] = {"bytes": s_saas, "human": human_size(s_saas)}

    # 1. Bento & Analytics Dashboard UI Kit
    b1 = write_zip(
        "bento-analytics-ui-kit-v1.2.zip",
        {
            "README.md": "# Bento & Analytics Dashboard UI Kit v1.2.0\n\nResponsive Bento grid cards, KPI telemetry modules, and Tailwind design tokens.\n",
            "LICENSE.txt": license_text("Bento & Analytics Dashboard UI Kit"),
            "tokens/bento-tokens.json": json.dumps(
                {"grid": {"gap": "16px", "columns": 12}, "colors": {"accent": "#2563EB", "positive": "#059669", "surface": "#FFFFFF"}},
                indent=2,
            ),
            "components/BentoGrid.tsx": "import React from 'react';\nexport function BentoGrid({ children }: { children: React.ReactNode }) {\n  return <div className=\"grid grid-cols-1 md:grid-cols-3 gap-4\">{children}</div>;\n}\n",
            "components/KpiStatCard.tsx": "import React from 'react';\ninterface Props { label: string; value: string; delta: string; }\nexport function KpiStatCard({ label, value, delta }: Props) {\n  return (\n    <div className=\"rounded-2xl border border-slate-200 bg-white p-5 shadow-sm\">\n      <p className=\"text-xs font-medium text-slate-500\">{label}</p>\n      <div className=\"mt-2 flex items-baseline justify-between\">\n        <span className=\"text-2xl font-bold text-slate-900\">{value}</span>\n        <span className=\"text-xs font-semibold text-emerald-600\">{delta}</span>\n      </div>\n    </div>\n  );\n}\n",
            "tailwind.preset.js": "module.exports = { theme: { extend: { borderRadius: { bento: '1rem' } } } };\n",
        },
    )
    manifest["bento-analytics-ui-kit-v1.2.zip"] = {"bytes": b1, "human": human_size(b1)}

    # 2. Mobile Commerce App UI Kit
    b2 = write_zip(
        "mobile-commerce-ui-kit-v2.0.zip",
        {
            "README.md": "# Mobile Commerce App UI Kit (iOS & Android) v2.0.0\n\nReact Native / Expo commerce screens with accessible spacing tokens.\n",
            "LICENSE.txt": license_text("Mobile Commerce App UI Kit (iOS & Android)"),
            "theme/mobile-tokens.json": json.dumps({"spacing": {"xs": 4, "sm": 8, "md": 16, "lg": 24}, "radius": {"sheet": 20, "card": 14}}, indent=2),
            "screens/ProductCatalogScreen.tsx": "export const catalogScreenConfig = { columns: 2, cardAspectRatio: 0.8, showQuickAdd: true };\n",
            "screens/CartSheetScreen.tsx": "export function calculateCartTotal(items: { price: number; qty: number }[]) {\n  return items.reduce((sum, i) => sum + i.price * i.qty, 0);\n}\n",
        },
    )
    manifest["mobile-commerce-ui-kit-v2.0.zip"] = {"bytes": b2, "human": human_size(b2)}

    # 3. Commercial SVG & Isometric Icon Pack
    svg_files: dict[str, str | bytes] = {
        "README.md": "# Commercial SVG & Isometric Icon Pack v1.5.0\n\nClean 24x24 stroke-based vector icons for SaaS, fintech, and e-commerce.\n",
        "LICENSE.txt": license_text("Commercial SVG & Isometric Icon Pack"),
        "tokens/icon-grid.json": json.dumps({"viewBox": "0 0 24 24", "strokeWidth": 1.75, "strokeLinecap": "round"}, indent=2),
    }
    icon_paths = {
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
        "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
        "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
        "key": '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5 19 11"/>',
        "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
        "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
        "cart": '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>',
        "chart": '<line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/>',
    }
    for name, body in icon_paths.items():
        svg_files[f"icons/svg/{name}.svg"] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{body}</svg>\n'
        )
    svg_files["icons/index.ts"] = "\n".join(f"export const {n}Icon = 'icons/svg/{n}.svg';" for n in icon_paths) + "\n"
    b3 = write_zip("commercial-svg-3d-icon-pack-v1.5.zip", svg_files)
    manifest["commercial-svg-3d-icon-pack-v1.5.zip"] = {"bytes": b3, "human": human_size(b3)}

    # 4. Motion & Micro-Interaction Component Library
    b4 = write_zip(
        "motion-micro-interactions-pack-v1.3.zip",
        {
            "README.md": "# Motion & Micro-Interaction Component Library v1.3.0\n\nSpring-physics React + Framer Motion UI primitives.\n",
            "LICENSE.txt": license_text("Motion & Micro-Interaction Component Library"),
            "src/presets.ts": "export const springSnappy = { type: 'spring', stiffness: 380, damping: 28 };\nexport const fadeSlideUp = { initial: { opacity: 0, y: 12 }, animate: { opacity: 1, y: 0 } };\n",
            "src/HoverLiftCard.tsx": "import React from 'react';\nexport const HoverLiftCard: React.FC<{ children: React.ReactNode }> = ({ children }) => (\n  <div className=\"rounded-xl border border-slate-200 bg-white p-5 transition-transform duration-200 hover:-translate-y-1 hover:shadow-lg\">{children}</div>\n);\n",
        },
    )
    manifest["motion-micro-interactions-pack-v1.3.zip"] = {"bytes": b4, "human": human_size(b4)}

    # 5. Next.js + MDX Documentation & Changelog Starter
    b5 = write_zip(
        "nextjs-mdx-docs-changelog-kit-v2.1.zip",
        {
            "README.md": "# Next.js + MDX Documentation & Changelog Starter v2.1.0\n\nClean developer docs and release changelog starter.\n",
            "LICENSE.txt": license_text("Next.js + MDX Documentation & Changelog Starter"),
            "package.json": json.dumps({"name": "nextjs-mdx-docs-kit", "version": "2.1.0", "scripts": {"dev": "next dev", "build": "next build"}}, indent=2),
            "src/lib/mdx.ts": "export interface DocFrontmatter { title: string; description: string; version?: string; }\nexport function sortReleasesDesc(dates: string[]) { return [...dates].sort((a, b) => b.localeCompare(a)); }\n",
            "content/getting-started.mdx": "---\ntitle: Getting Started\ndescription: Quick installation guide\n---\n\n# Welcome\n\nRun `npm install` and `npm run dev` to preview your documentation portal.\n",
        },
    )
    manifest["nextjs-mdx-docs-changelog-kit-v2.1.zip"] = {"bytes": b5, "human": human_size(b5)}

    # 6. Webhook & Queue Worker Microservice Starter
    b6 = write_zip(
        "webhook-queue-worker-starter-v1.4.zip",
        {
            "README.md": "# Webhook & Queue Worker Microservice Starter v1.4.0\n\nHMAC-verified webhook ingestion + idempotent Redis queue worker template.\n",
            "LICENSE.txt": license_text("Webhook & Queue Worker Microservice Starter"),
            "package.json": json.dumps({"name": "webhook-queue-worker", "version": "1.4.0", "dependencies": {"bullmq": "^5.0.0", "ioredis": "^5.4.1"}}, indent=2),
            "src/webhookVerifier.ts": "import crypto from 'crypto';\nexport function verifyHmacSignature(payload: string, signature: string, secret: string): boolean {\n  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');\n  const a = Buffer.from(signature);\n  const b = Buffer.from(expected);\n  return a.length === b.length && crypto.timingSafeEqual(a, b);\n}\n",
            "docker-compose.yml": "services:\n  redis:\n    image: redis:7-alpine\n    ports: ['6379:6379']\n",
        },
    )
    manifest["webhook-queue-worker-starter-v1.4.zip"] = {"bytes": b6, "human": human_size(b6)}

    # 7. Self-Hosted Docs RAG Assistant Starter
    b7 = write_zip(
        "self-hosted-docs-rag-starter-v1.1.zip",
        {
            "README.md": "# Self-Hosted Docs RAG Assistant Starter v1.1.0\n\nFastAPI + pgvector hybrid search starter. Bring your own LLM API key.\n",
            "LICENSE.txt": license_text("Self-Hosted Docs RAG Assistant Starter"),
            "requirements.txt": "fastapi>=0.115.0\nuvicorn>=0.32.0\npsycopg[binary]>=3.2.0\n",
            "app/chunker.py": "def chunk_markdown(text: str, max_chars: int = 800, overlap: int = 120) -> list[str]:\n    chunks = []\n    start = 0\n    while start < len(text):\n        end = min(len(text), start + max_chars)\n        chunks.append(text[start:end])\n        if end == len(text):\n            break\n        start = max(0, end - overlap)\n    return chunks\n",
            "sql/init_pgvector.sql": "CREATE EXTENSION IF NOT EXISTS vector;\nCREATE TABLE IF NOT EXISTS doc_chunks (id SERIAL PRIMARY KEY, source TEXT NOT NULL, content TEXT NOT NULL, embedding vector(1536));\n",
        },
    )
    manifest["self-hosted-docs-rag-starter-v1.1.zip"] = {"bytes": b7, "human": human_size(b7)}

    # 8. PostgreSQL & Prisma Internal Admin Portal
    b8 = write_zip(
        "postgres-prisma-admin-portal-v2.0.zip",
        {
            "README.md": "# PostgreSQL & Prisma Internal Admin Portal v2.0.0\n\nRBAC middleware, CSV exporter, and audit log schema.\n",
            "LICENSE.txt": license_text("PostgreSQL & Prisma Internal Admin Portal"),
            "prisma/audit.prisma": "model AuditEvent {\n  id        String   @id @default(uuid())\n  actorId   String\n  action    String\n  createdAt DateTime @default(now())\n}\n",
            "src/csvExporter.ts": "export function toCsv(rows: Record<string, unknown>[]): string {\n  if (!rows.length) return '';\n  const headers = Object.keys(rows[0]);\n  const lines = [headers.join(',')];\n  for (const r of rows) {\n    lines.push(headers.map((h) => JSON.stringify(r[h] ?? '')).join(','));\n  }\n  return lines.join('\\n');\n}\n",
        },
    )
    manifest["postgres-prisma-admin-portal-v2.0.zip"] = {"bytes": b8, "human": human_size(b8)}

    # 9. SaaS Launch & Waitlist Conversion Template Pack
    b9 = write_zip(
        "saas-launch-waitlist-templates-v1.6.zip",
        {
            "README.md": "# SaaS Launch & Waitlist Conversion Template Pack v1.6.0\n\n10 modular React/Tailwind marketing sections for product launches.\n",
            "LICENSE.txt": license_text("SaaS Launch & Waitlist Conversion Template Pack"),
            "templates/PricingMatrix.tsx": "export const pricingTiers = [\n  { name: 'Starter', monthlyPrice: 19, features: ['1 Workspace', 'Email Support'] },\n  { name: 'Growth', monthlyPrice: 49, features: ['5 Workspaces', 'Priority Support', 'Audit Logs'] },\n];\n",
            "templates/HeroWaitlist.tsx": "export function formatWaitlistCopy(productName: string) {\n  return `Get early access to ${productName} and transparent release updates.`;\n}\n",
        },
    )
    manifest["saas-launch-waitlist-templates-v1.6.zip"] = {"bytes": b9, "human": human_size(b9)}

    # 10. GST & VAT PDF Invoice Generator Kit
    b10 = write_zip(
        "gst-vat-invoice-pdf-kit-v1.2.zip",
        {
            "README.md": "# GST & VAT PDF Invoice Generator Kit v1.2.0\n\nDeterministic line-item tax calculation and HTML-to-PDF invoice renderer.\n",
            "LICENSE.txt": license_text("GST & VAT PDF Invoice Generator Kit"),
            "src/taxCalculator.ts": "export function computeGstBreakup(subtotal: number, ratePercent = 18, sameState = true) {\n  const totalTax = Number(((subtotal * ratePercent) / 100).toFixed(2));\n  return sameState\n    ? { cgst: Number((totalTax / 2).toFixed(2)), sgst: Number((totalTax / 2).toFixed(2)), igst: 0, totalTax }\n    : { cgst: 0, sgst: 0, igst: totalTax, totalTax };\n}\n",
            "examples/sample-invoice.json": json.dumps({"invoiceNo": "INV-2026-001", "currency": "INR", "subtotal": 4999, "gstRate": 18}, indent=2),
        },
    )
    manifest["gst-vat-invoice-pdf-kit-v1.2.zip"] = {"bytes": b10, "human": human_size(b10)}

    # 11. Local DB Snapshot & PII Anonymizer CLI
    b11 = write_zip(
        "apex-devcli-db-snapshot-v1.0.zip",
        {
            "README.md": "# Local DB Snapshot & PII Anonymizer CLI v1.0.0\n\nSafely mask emails and phone numbers in staging SQL dumps.\n",
            "LICENSE.txt": license_text("Local DB Snapshot & PII Anonymizer CLI"),
            "package.json": json.dumps({"name": "apex-devcli-db-snapshot", "version": "1.0.0", "bin": {"db-snap": "./bin/db-snap.mjs"}}, indent=2),
            "bin/db-snap.mjs": "#!/usr/bin/env node\nconsole.log('Apex DevCLI v1.0.0 — Use --mask-pii to anonymize staging exports.');\n",
            "src/maskPii.ts": "export function maskEmail(email: string): string {\n  const [user, domain] = email.split('@');\n  if (!domain) return '***';\n  return `${user.slice(0, 2)}***@${domain}`;\n}\n",
        },
    )
    manifest["apex-devcli-db-snapshot-v1.0.zip"] = {"bytes": b11, "human": human_size(b11)}

    # 12. Webhook Inspector & Local Mock Server Toolkit
    b12 = write_zip(
        "webhook-inspector-mock-app-v1.4.zip",
        {
            "README.md": "# Webhook Inspector & Local Mock Server Toolkit v1.4.0\n\nTest Standard Webhooks v1, payment gateway settlement, and custom JSON webhook payloads locally before deploying.\n",
            "LICENSE.txt": license_text("Webhook Inspector & Local Mock Server Toolkit"),
            "ARCHITECTURE.md": "# Webhook Inspector Architecture\n\nIncludes HTTP dev listener, raw-body capture, replay protection timestamp checks, and HMAC-SHA256 verification examples.\n",
            "src/mockServer.ts": "import http from 'http';\nexport function startMockServer(port = 4040) {\n  return http.createServer((req, res) => {\n    res.writeHead(200, { 'Content-Type': 'application/json' });\n    res.end(JSON.stringify({ received: true, path: req.url }));\n  }).listen(port);\n}\n",
            "presets/payment-succeeded.json": json.dumps({"type": "payment.succeeded", "api_version": "v1", "data": {"id": "pay_mock_123", "status": "paid"}}, indent=2),
        },
    )
    manifest["webhook-inspector-mock-app-v1.4.zip"] = {"bytes": b12, "human": human_size(b12)}

    # 13. Browser Design Token & WCAG Contrast Auditor
    b13 = write_zip(
        "wcag-design-token-auditor-ext-v1.1.zip",
        {
            "README.md": "# Browser Design Token & WCAG Contrast Auditor v1.1.0\n\nLoad unpacked in Chrome/Edge via chrome://extensions.\n",
            "LICENSE.txt": license_text("Browser Design Token & WCAG Contrast Auditor"),
            "manifest.json": json.dumps({"manifest_version": 3, "name": "Design Token & WCAG Auditor", "version": "1.1.0", "action": {"default_popup": "popup.html"}}, indent=2),
            "src/contrast.js": "export function relativeLuminance(r, g, b) {\n  const [rs, gs, bs] = [r, g, b].map((c) => {\n    const s = c / 255;\n    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);\n  });\n  return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs;\n}\n",
            "popup.html": "<!doctype html><html><body><h3>WCAG Contrast Auditor</h3><p>Click Scan Page to check AA/AAA ratios.</p></body></html>\n",
        },
    )
    manifest["wcag-design-token-auditor-ext-v1.1.zip"] = {"bytes": b13, "human": human_size(b13)}

    # 14. TypeScript, Prisma & Zod IDE Snippet Pack
    b14 = write_zip(
        "typescript-zod-vscode-snippets-v2.2.zip",
        {
            "README.md": "# TypeScript, Prisma & Zod IDE Snippet Pack v2.2.0\n\nDrop into .vscode/ for instant typed API handlers and Zod validators.\n",
            "LICENSE.txt": license_text("TypeScript, Prisma & Zod IDE Snippet Pack"),
            "snippets/prisma-zod.json": json.dumps(
                {
                    "Zod Express Route": {
                        "prefix": "zroute",
                        "body": ["const schema = z.object({ id: z.string().uuid() });", "const parsed = schema.parse(req.body);"],
                        "description": "Typed Zod route validation block",
                    }
                },
                indent=2,
            ),
        },
    )
    manifest["typescript-zod-vscode-snippets-v2.2.zip"] = {"bytes": b14, "human": human_size(b14)}

    # 15. Production PostgreSQL Indexing & Query Tuning Handbook (with real PDF!)
    pg_pdf = build_pdf_bytes(
        "Production PostgreSQL Indexing & Query Tuning Handbook",
        "Version 1.5 | Practical B-Tree, GIN, Partial Indexes, and EXPLAIN ANALYZE",
        [
            ("Chapter 1: Reading EXPLAIN (ANALYZE, BUFFERS)", [
                "Always inspect shared hit vs read buffers alongside actual execution time.",
                "Look for Sequential Scans on large tables (>50k rows) with selective predicates.",
                "Compare estimated rows vs actual rows to detect stale planner statistics.",
            ]),
            ("Chapter 2: Composite & Covering Indexes", [
                "Order equality columns first, range/sort columns second: (tenant_id, created_at DESC).",
                "Use INCLUDE (total_amount, status) for index-only scans on hot order queries.",
                "Use partial indexes WHERE status = 'PUBLISHED' to shrink index footprint.",
            ]),
            ("Chapter 3: Safe Production Index Creation", [
                "Run CREATE INDEX CONCURRENTLY during low-traffic windows to avoid write locks.",
                "Monitor pg_stat_user_indexes for unused indexes before dropping redundant keys.",
            ]),
        ],
    )
    b15 = write_zip(
        "postgresql-indexing-handbook-v1.5.zip",
        {
            "README.md": "# Production PostgreSQL Indexing & Query Tuning Handbook v1.5.0\n\nIncludes full PDF handbook and reproducible SQL benchmark scripts.\n",
            "LICENSE.txt": license_text("Production PostgreSQL Indexing & Query Tuning Handbook"),
            "PostgreSQL-Indexing-Handbook.pdf": pg_pdf,
            "sql/01-composite-covering-index.sql": "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_user_status ON \"Order\" (\"userId\", \"status\") INCLUDE (\"totalAmount\", \"createdAt\");\n",
        },
    )
    manifest["postgresql-indexing-handbook-v1.5.zip"] = {"bytes": b15, "human": human_size(b15)}

    # 16. Web App Security & Auth Hardening Playbook (with real PDF!)
    sec_pdf = build_pdf_bytes(
        "Web App Security & Auth Hardening Playbook",
        "Version 1.3 | JWT, RBAC, Rate Limiting, and Webhook Signature Verification",
        [
            ("1. Authentication & Token Hygiene", [
                "Keep JWT expiry short and verify audience/issuer claims explicitly.",
                "Hash passwords with bcrypt (cost >= 10) or Argon2id; never log secrets.",
                "Enforce RBAC checks server-side on every administrative or tenant route.",
            ]),
            ("2. Payment & Webhook Integrity", [
                "Never grant digital entitlements from untrusted browser query parameters alone.",
                "Verify HMAC SHA-256 webhook signatures using timing-safe equality.",
                "Make fulfillment transactions idempotent so duplicate webhooks never double-issue keys.",
            ]),
        ],
    )
    b16 = write_zip(
        "saas-security-auth-playbook-v1.3.zip",
        {
            "README.md": "# Web App Security & Auth Hardening Playbook v1.3.0\n\nPDF security guide, launch checklist, and HMAC webhook verification sample.\n",
            "LICENSE.txt": license_text("Web App Security & Auth Hardening Playbook"),
            "Web-App-Security-Playbook.pdf": sec_pdf,
            "checklists/pre-launch-security.md": "# Pre-Launch Security Checklist\n- [ ] Verify HMAC webhook secrets in env\n- [ ] Enforce Helmet & strict CORS origins\n- [ ] Validate all inputs with Zod schemas\n",
        },
    )
    manifest["saas-security-auth-playbook-v1.3.zip"] = {"bytes": b16, "human": human_size(b16)}

    # 17. Freelancer & Agency Operations Workspace Kit
    b17 = write_zip(
        "freelancer-agency-notion-os-v3.0.zip",
        {
            "README.md": "# Freelancer & Agency Operations Workspace Kit v3.0.0\n\nMarkdown & CSV templates ready to import directly into Notion or Linear.\n",
            "LICENSE.txt": license_text("Freelancer & Agency Operations Workspace Kit"),
            "templates/Client-Onboarding-Checklist.md": "# Client Onboarding Checklist\n1. Kickoff call & scope sign-off\n2. Asset & repository access\n3. Milestone delivery schedule\n",
            "templates/Milestone-Tracker.csv": "Milestone,Owner,Status,DueDays,Deliverable\nDiscovery,Lead,Planned,3,Architecture Spec\nMVP Build,Engineering,Planned,14,Staging App\nHandover,Operations,Planned,21,Docs & Training\n",
        },
    )
    manifest["freelancer-agency-notion-os-v3.0.zip"] = {"bytes": b17, "human": human_size(b17)}

    # 18. LLM Structured Output & Eval Starter Guide
    llm_pdf = build_pdf_bytes(
        "LLM Structured Output & Eval Starter Guide",
        "Version 1.2 | JSON Schema Contracts, Prompt Regression Suites, and Evaluation",
        [
            ("1. Deterministic Schema Enforcement", [
                "Define strict JSON Schema outputs with explicit enums and required fields.",
                "Validate every model response with Zod or Pydantic before persistence.",
            ]),
            ("2. Automated Eval Suites", [
                "Track exact-match, schema validity rate, and latency across prompt revisions.",
                "Never make unverified financial or guaranteed-ROI claims in AI product copy.",
            ]),
        ],
    )
    b18 = write_zip(
        "llm-structured-eval-kit-v1.2.zip",
        {
            "README.md": "# LLM Structured Output & Eval Starter Guide v1.2.0\n\nPDF guide + JSON schemas + Python evaluation script.\n",
            "LICENSE.txt": license_text("LLM Structured Output & Eval Starter Guide"),
            "LLM-Structured-Output-Guide.pdf": llm_pdf,
            "schemas/product-metadata.schema.json": json.dumps({"type": "object", "required": ["title", "category", "summary"]}, indent=2),
            "evals/run_eval.py": "import json\ndef validate_record(rec: dict) -> bool:\n    return all(k in rec and bool(rec[k]) for k in ('title', 'category', 'summary'))\n",
        },
    )
    manifest["llm-structured-eval-kit-v1.2.zip"] = {"bytes": b18, "human": human_size(b18)}

    # 19. Monthly UI & Component Drop Vault Pass (SUBSCRIPTION)
    b19 = write_zip(
        "monthly-ui-template-vault-pass-v1.0.zip",
        {
            "README.md": "# Monthly UI & Component Drop Vault Pass\n\nActive monthly/annual subscription onboarding kit. Includes initial UI drop.\n",
            "LICENSE.txt": license_text("Monthly UI & Component Drop Vault Pass", "Active Monthly or Annual Subscription Term"),
            "starter-drop/CommandPalette.tsx": "export const commandShortcut = 'Cmd+K';\n",
            "schedule.json": json.dumps({"cadence": "Monthly", "nextDrop": "1st of each billing cycle"}, indent=2),
        },
    )
    manifest["monthly-ui-template-vault-pass-v1.0.zip"] = {"bytes": b19, "human": human_size(b19)}

    # 20. Developer Architecture & Code Review Community Pass (SUBSCRIPTION)
    b20 = write_zip(
        "dev-architecture-community-pass-v1.0.zip",
        {
            "README.md": "# Developer Architecture & Code Review Pass\n\nMonthly/annual engineering review & ADR template kit.\n",
            "LICENSE.txt": license_text("Developer Architecture & Code Review Pass", "Active Monthly or Annual Subscription Term"),
            "adr-template.md": "# ADR-001: Title\n## Status\nProposed\n## Context\n...\n## Decision\n...\n## Consequences\n...\n",
            "pr-review-checklist.md": "# Code Review Checklist\n- Correctness & edge cases\n- Schema migrations & backward compatibility\n- Security & auth guards\n",
        },
    )
    manifest["dev-architecture-community-pass-v1.0.zip"] = {"bytes": b20, "human": human_size(b20)}

    # 21. Apex Cloud API & AI Studio Pass Onboarding Kit (Product #6 in seed.ts)
    b_api_pass = write_zip(
        "apex-cloud-api-pass-v1.0.zip",
        {
            "README.md": "# Apex Cloud API & AI Studio Pass SDK v1.0.0\n\nTypeScript client SDK, exponential retry backoff utility, and rate-limit header parser.\n",
            "ARCHITECTURE.md": "# SDK Architecture\n\n1. Supply your issued API credential via environment variable APEX_API_KEY.\n2. Automatic retries apply jittered backoff only on 429/5xx transient responses.\n",
            "LICENSE.txt": license_text("Apex Cloud API & AI Studio Pass", "Active Monthly or Annual Subscription Term"),
            "src/client.ts": "export interface RequestOpts { path: string; method?: string; body?: unknown }\nexport async function callApexApi(baseUrl: string, apiKey: string, opts: RequestOpts) {\n  return fetch(baseUrl + opts.path, { method: opts.method || 'GET', headers: { Authorization: `Bearer ${apiKey}`, 'Content-Type': 'application/json' }, body: opts.body ? JSON.stringify(opts.body) : undefined });\n}\n",
        },
    )
    manifest["apex-cloud-api-pass-v1.0.zip"] = {"bytes": b_api_pass, "human": human_size(b_api_pass)}

    manifest_path = BASE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} core digital packages in {BASE_DIR}")


def build_architecture_doc(title: str, deliver_path: str) -> str:
    return f"""# {title} — Engineering Architecture & Quickstart

## Package Contents
- `README.md`: Setup, prerequisites, and integration notes
- `{deliver_path}`: Core implementation module / template artifact
- `LICENSE.txt`: Commercial software terms (up to 3 active team/device activations)

## Quickstart Verification
1. Unpack this archive inside your project workspace (`unzip <archive>.zip -d ./vendor/`).
2. Inspect `{deliver_path}` and adapt tokens, environment variables, or schema names to your app.
3. Run your project typecheck and unit test suite before deploying to staging or production.
"""


def build_wav_bytes(freq_hz: float, duration_ms: int = 180, amplitude: float = 0.35) -> bytes:
    """Synthesize a clean 16-bit PCM mono WAV chime for UI micro-interaction kits."""
    import math, struct
    sample_rate = 22050
    num_samples = int(sample_rate * duration_ms / 1000)
    frames = bytearray()
    for i in range(num_samples):
        env = math.exp(-5.5 * (i / max(1, num_samples)))
        val = int(max(-1.0, min(1.0, amplitude * env * math.sin(2.0 * math.pi * freq_hz * i / sample_rate))) * 32767)
        frames.extend(struct.pack("<h", val))
    data_size = len(frames)
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_size,
        b"WAVE",
        b"fmt ",
        16,
        1,
        1,
        sample_rate,
        sample_rate * 2,
        2,
        16,
        b"data",
        data_size,
    )
    return header + bytes(frames)


def build_cube_lut(title: str, warmth: float = 0.04, contrast: float = 1.08) -> str:
    """Generate a valid standard 17x17x17 3D LUT .cube file compatible with DaVinci Resolve & Premiere."""
    lines = [f'TITLE "{title}"', "LUT_3D_SIZE 17", ""]
    size = 17
    for b_i in range(size):
        b = b_i / (size - 1)
        for g_i in range(size):
            g = g_i / (size - 1)
            for r_i in range(size):
                r = r_i / (size - 1)
                rc = max(0.0, min(1.0, (r - 0.5) * contrast + 0.5 + warmth))
                gc = max(0.0, min(1.0, (g - 0.5) * contrast + 0.5))
                bc = max(0.0, min(1.0, (b - 0.5) * contrast + 0.5 - warmth))
                lines.append(f"{rc:.6f} {gc:.6f} {bc:.6f}")
    return "\n".join(lines) + "\n"


def generate_extended_50() -> None:
    """Generate 50 additional commercial digital packages (#21-#70) and merge manifest."""
    manifest_path = BASE_DIR / "manifest.json"
    manifest: dict[str, dict[str, str | int]] = (
        json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    )

    ui_specs = [
        ("kanban-project-board-ui-v1.1.zip", "Kanban & Project Board UI Kit", "ColumnBoard.tsx",
         "export type Column = { id: string; title: string; cards: { id: string; title: string; priority: 'P1'|'P2'|'P3' }[] };\nexport const defaultCols: Column[] = [{ id: 'todo', title: 'Backlog', cards: [] }];\n"),
        ("ai-chat-workspace-ui-v1.3.zip", "Dark-First AI Chat Workspace UI Kit", "ChatStreamMessage.tsx",
         "export interface ChatMessage { id: string; role: 'user'|'assistant'; markdown: string; citations?: string[] }\nexport const tokenTheme = { surface: '#0B1020', border: '#1E293B', accent: '#3B82F6' };\n"),
        ("fintech-ledger-ui-v1.2.zip", "Ledger & Expense Table UI System", "LedgerTable.tsx",
         "export interface LedgerRow { id: string; postedAt: string; category: string; amountMinor: number; currency: string }\nexport const tabularClass = 'font-mono tabular-nums text-right';\n"),
        ("calendar-booking-kit-v1.0.zip", "Interactive Calendar & Booking Scheduler Kit", "slotUtils.ts",
         "export function buildSlots(startHour = 9, endHour = 17): string[] {\n  return Array.from({ length: endHour - startHour }, (_, i) => `${String(startHour + i).padStart(2, '0')}:00`);\n}\n"),
        ("ecommerce-gallery-ui-v2.1.zip", "E-Commerce Product Gallery & Quick-View Kit", "VariantMatrix.tsx",
         "export interface SwatchOption { code: string; label: string; hex: string; inStock: boolean }\nexport const galleryAspect = 'aspect-[4/5]';\n"),
        ("onboarding-form-flow-v1.0.zip", "Multi-Step Onboarding & Account Form Flow Kit", "stepperSchema.json",
         json.dumps({"steps": ["Profile", "Workspace", "BillingPreferences", "Verify"], "strictValidation": True}, indent=2)),
        ("editorial-typography-pack-v1.1.zip", "Tailwind Typography & Fluid Editorial Theme Pack", "editorial-scale.css",
         ":root {\n  --text-display: clamp(2.25rem, 4vw, 3.75rem);\n  --text-body: clamp(1rem, 1.1vw, 1.125rem);\n  --measure-prose: 65ch;\n}\n"),
        ("command-palette-kit-v1.2.zip", "Command Palette & Keyboard Shortcut System", "fuzzyMatch.ts",
         "export function scoreMatch(query: string, target: string): number {\n  const q = query.trim().toLowerCase(); const t = target.toLowerCase();\n  if (!q) return 1; return t.includes(q) ? q.length / t.length : 0;\n}\n"),
        ("chart-palette-bundle-v1.0.zip", "Colorblind-Safe Chart Theme & Palette Bundle", "palettes.json",
         json.dumps({"okabeIto": ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]}, indent=2)),
    ]

    for fname, title, code_name, code_body in ui_specs:
        slug_name = fname.removesuffix(".zip")
        scaffold = make_pkg_files(slug_name, title)
        sz = write_zip(fname, {
            **scaffold,
            "README.md": f"# {title}\n\n## Overview\nProduction-ready React TSX & W3C design token package.\n\n## Quickstart\n1. Install dependencies: `npm install`\n2. Run typecheck & tests: `npm run typecheck && npm test`\n3. Import components from `src/` into your React + Tailwind app.\n",
            "ARCHITECTURE.md": build_architecture_doc(title, f"src/{code_name}"),
            "LICENSE.txt": license_text(title),
            f"src/{code_name}": code_body,
            "tokens/theme.tokens.json": json.dumps({"$schema": "https://tr.designtokens.org/format/", "brand": title, "radii": {"card": "12px", "pill": "9999px"}}, indent=2),
        })
        manifest[fname] = {"bytes": sz, "human": human_size(sz)}

    # SVG icon pack (#27)
    svg_files = {
        "README.md": "# 300 Minimalist Geometric Brand SVG Icons\n\nTree-shakeable 24x24 geometric icons with React TypeScript wrapper.\n",
        "LICENSE.txt": license_text("Minimalist Geometric Brand SVG Icons"),
        "react/IconWrap.tsx": "import React from 'react';\nexport const IconBox: React.FC<{ children: React.ReactNode }> = ({ children }) => <span className='inline-flex items-center justify-center w-5 h-5'>{children}</span>;\n",
    }
    for idx, shape in enumerate(["circle cx='12' cy='12' r='8'", "rect x='4' y='4' width='16' height='16' rx='3'", "polygon points='12,3 21,19 3,19'", "path d='M4 12h16M12 4v16'", "path d='M5 12l4 4L19 6'"], start=1):
        svg_files[f"svg/icon-{idx:02d}.svg"] = f"<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><{shape}/></svg>\n"
    sz_svg = write_zip("geometric-svg-icons-v1.4.zip", svg_files)
    manifest["geometric-svg-icons-v1.4.zip"] = {"bytes": sz_svg, "human": human_size(sz_svg)}

    code_specs = [
        ("saas-rbac-prisma-starter-v2.0.zip", "Multi-Tenant SaaS RBAC Backend Starter", "src/rbacMiddleware.ts",
         "export function requireOrgRole(allowed: string[], userRole: string): boolean {\n  return allowed.includes(userRole);\n}\n"),
        ("unified-webhook-verifier-v1.1.zip", "Unified Payment Webhook Verifier Toolkit", "src/verifySignature.ts",
         "import crypto from 'crypto';\nexport function verifyStandardHmac(secret: string, id: string, ts: string, raw: string, sig: string): boolean {\n  const expected = crypto.createHmac('sha256', secret).update(`${id}.${ts}.${raw}`).digest('base64');\n  return sig.includes(expected);\n}\n"),
        ("pg-audit-triggers-v1.2.zip", "PostgreSQL Audit Trail & Soft-Delete Trigger Kit", "migrations/001_audit_trigger.sql",
         "CREATE TABLE IF NOT EXISTS audit_events (id bigserial PRIMARY KEY, tbl text NOT NULL, op text NOT NULL, changed_at timestamptz DEFAULT now());\n"),
        ("express-rate-limiter-v1.0.zip", "Express + Redis Sliding-Window Rate Limiter Pack", "lua/sliding_window.lua",
         "local key = KEYS[1]\nlocal limit = tonumber(ARGV[1])\nlocal count = redis.call('INCR', key)\nif count == 1 then redis.call('EXPIRE', key, tonumber(ARGV[2])) end\nreturn count <= limit and 1 or 0\n"),
        ("graphql-pothos-starter-v1.1.zip", "GraphQL Pothos + Prisma Type-Safe API Starter", "src/pagination.ts",
         "export function decodeCursor(cursor?: string): number { return cursor ? Math.max(0, parseInt(cursor, 10) || 0) : 0; }\n"),
        ("sse-progress-engine-v1.0.zip", "Server-Sent Events (SSE) Real-Time Progress Engine", "src/sseStream.ts",
         "export function formatSseEvent(event: string, data: unknown): string {\n  return `event: ${event}\\ndata: ${JSON.stringify(data)}\\n\\n`;\n}\n"),
        ("cf-worker-signed-proxy-v1.1.zip", "Cloudflare Worker Edge Redirect & Signed URL Proxy", "src/worker.ts",
         "export default { async fetch(req: Request): Promise<Response> { const url = new URL(req.url); return Response.json({ ok: true, path: url.pathname }); } };\n"),
        ("playwright-e2e-harness-v1.3.zip", "Playwright Visual & Checkout E2E Test Harness", "tests/checkout.spec.ts",
         "// Page object pattern fixture for checkout smoke verification\nexport const checkoutPaths = { cart: '/cart', checkout: '/checkout' };\n"),
        ("streaming-csv-exporter-v1.0.zip", "CSV & Excel Streaming Exporter for Large Catalogs", "src/csvEscape.ts",
         "export function escapeCsvCell(value: string | number): string {\n  const s = String(value);\n  return /[\",\\n\\r]/.test(s) ? `\"${s.replace(/\"/g, '\"\"')}\"` : s;\n}\n"),
        ("fastapi-job-queue-v1.2.zip", "Python FastAPI Async Job Queue Blueprint", "app/worker.py",
         "import asyncio\nasync def run_job(job_id: str) -> dict:\n    await asyncio.sleep(0)\n    return {'job_id': job_id, 'status': 'completed'}\n"),
        ("docker-node-vite-pack-v1.1.zip", "Docker Multi-Stage Node + Vite Production Pack", "Dockerfile",
         "FROM node:22-alpine AS build\nWORKDIR /app\nCOPY package*.json ./\nRUN npm ci --omit=dev\nUSER node\nCMD [\"node\", \"dist/server.js\"]\n"),
        ("i18n-currency-kit-v1.0.zip", "Internationalization Currency & Locale Formatter Kit", "src/formatCurrency.ts",
         "export function formatMoney(amount: number, currency = 'INR', locale = 'en-IN'): string {\n  return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(amount);\n}\n"),
    ]

    for fname, title, code_name, code_body in code_specs:
        slug_name = fname.removesuffix(".zip")
        scaffold = make_pkg_files(slug_name, title) if code_name.endswith((".ts", ".tsx", ".mjs")) else {}
        sz = write_zip(fname, {
            **scaffold,
            "README.md": f"# {title}\n\n## Overview\nProduction module ready for TypeScript/Python/PostgreSQL backend integration.\n\n## Included Entrypoint\n- `{code_name}`\n",
            "ARCHITECTURE.md": build_architecture_doc(title, code_name),
            "LICENSE.txt": license_text(title),
            code_name: code_body,
        })
        manifest[fname] = {"bytes": sz, "human": human_size(sz)}

    devops_specs = [
        ("tf-aws-ecs-rds-v1.4.zip", "Terraform AWS ECS Fargate + RDS Blueprint", "main.tf",
         'terraform {\n  required_version = ">= 1.7.0"\n}\nvariable "environment" { type = string default = "production" }\n'),
        ("gh-actions-cicd-pack-v2.0.zip", "GitHub Actions Zero-Downtime CI/CD Matrix Pack", ".github/workflows/ci.yml",
         "name: CI\non: [push, pull_request]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: npm test\n"),
        ("k8s-hpa-templates-v1.2.zip", "Kubernetes Production Deployment & HPA Templates", "k8s/hpa.yaml",
         "apiVersion: autoscaling/v2\nkind: HorizontalPodAutoscaler\nmetadata:\n  name: app-api\nspec:\n  minReplicas: 2\n  maxReplicas: 10\n"),
        ("otel-tracing-starter-v1.0.zip", "OpenTelemetry Express & Postgres Tracing Starter", "src/tracing.ts",
         "export const otelConfig = { serviceName: 'apexstore-api', sampleRate: 0.25 };\n"),
        ("pg-query-tuning-v1.1.zip", "PostgreSQL Indexing & Query Plan Tuning Toolkit", "queries/slow_queries.sql",
         "SELECT query, calls, total_exec_time FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 20;\n"),
        ("owasp-prelaunch-audit-v1.2.zip", "Defensive OWASP Web App Pre-Launch Audit CLI", "scripts/check_headers.mjs",
         "export const requiredHeaders = ['strict-transport-security', 'x-content-type-options', 'content-security-policy'];\n"),
        ("json-zod-contract-kit-v1.0.zip", "JSON-to-TypeScript & Zod Contract Generator Kit", "src/apiEnvelope.ts",
         "export type ApiEnvelope<T> = { success: true; data: T } | { success: false; message: string };\n"),
        ("logger-pii-redactor-v1.1.zip", "Structured App Logger & PII Redactor Middleware", "src/redactPii.ts",
         "export function maskEmail(email: string): string {\n  const [u, d] = email.split('@'); return d ? `${u.slice(0, 2)}***@${d}` : '***';\n}\n"),
        ("nginx-hardened-pack-v1.0.zip", "Nginx Hardened Security Headers & Compression Pack", "nginx/security.conf",
         "add_header X-Content-Type-Options \"nosniff\" always;\nadd_header X-Frame-Options \"SAMEORIGIN\" always;\n"),
        ("turborepo-workspace-starter-v1.3.zip", "Monorepo Turborepo + pnpm Workspace Starter", "turbo.json",
         json.dumps({"$schema": "https://turbo.build/schema.json", "tasks": {"build": {"dependsOn": ["^build"]}, "test": {}}}, indent=2)),
    ]

    for fname, title, code_name, code_body in devops_specs:
        sz = write_zip(fname, {
            "README.md": f"# {title}\n\nVerified defensive/DevOps engineering bundle ready for staging and production teams.\n",
            "ARCHITECTURE.md": build_architecture_doc(title, code_name),
            "LICENSE.txt": license_text(title),
            code_name: code_body,
        })
        manifest[fname] = {"bytes": sz, "human": human_size(sz)}

    docs_and_media_specs = [
        ("saas-launch-playbook-v1.0.zip", "SaaS Product Launch & Change Management Playbook", "launch-checklist.csv",
         "Phase,Task,Owner,Complete\nPre-Launch,Configure backups & alerts,Ops,false\nLaunch,Verify webhook secret & live checkout,Eng,false\n"),
        ("system-design-guide-v2.1.zip", "System Design Interview & Production Architecture Guide", "capacity-sheet.csv",
         "Metric,Formula,Notes\nQPS,DAU * req_per_user / 86400,Estimate peak 3x average\n"),
        ("eng-onboarding-handbook-v1.2.zip", "Remote Engineering Onboarding & 30-60-90 Handbook", "handbook/30-60-90.md",
         "# 30-60-90 Engineering Plan\n- Days 1-30: Ship first PR & shadow on-call\n- Days 31-60: Own a service milestone\n"),
        ("saas-financial-model-v1.1.zip", "SaaS Unit Economics & Runway Spreadsheet Model", "model/unit-economics.csv",
         "Metric,Month1,Month2,Month3\nMRR,1000,1500,2200\nChurnPct,3.0,2.8,2.5\n"),
        ("incident-runbook-suite-v1.3.zip", "Blameless Postmortem & Incident Runbook Suite", "runbooks/postmortem-template.md",
         "# Incident Postmortem\n## Impact Summary\n## Root Cause\n## Corrective Actions\n"),
        ("freelance-sow-pack-v1.0.zip", "Freelance Client Proposal & Statement of Work Pack", "docs/statement-of-work.md",
         "# Statement of Work\n1. Deliverables\n2. Acceptance Criteria\n3. Payment Schedule\n"),
        ("app-policy-starters-v1.0.zip", "Indie App Privacy & Terms Template Pack", "templates/privacy-template.md",
         "# Privacy Policy Draft (Informational Template — Have Legal Counsel Review Before Publishing)\n"),
        ("tech-writing-calendar-v1.1.zip", "Developer Content Calendar & Technical Writing Kit", "editorial-calendar.csv",
         "Week,Topic,TargetPersona,DraftStatus\nW1,PostgreSQL Indexing Deep Dive,Backend Engineers,Ready\n"),
        ("wcag-audit-workbook-v1.2.zip", "UI/UX Accessibility (WCAG 2.2 AA) Audit Workbook", "wcag-2.2-aa-checklist.csv",
         "Criterion,Check,Severity\n1.4.3 Contrast Minimum,Verify >= 4.5:1 body text ratio,High\n2.1.1 Keyboard,All interactive controls focusable,High\n"),
        ("db-migration-playbook-v1.1.zip", "Database Zero-Downtime Migration Checklist & Playbook", "sql/expand_contract_example.sql",
         "-- Step 1: Add nullable column without locking writes\nALTER TABLE products ADD COLUMN IF NOT EXISTS external_ref text;\n"),
    ]

    for fname, title, extra_name, extra_body in docs_and_media_specs:
        pdf_bytes = build_pdf_bytes(title, "Original Engineering & Creator Edition", [
            ("1. Overview", ["Actionable checklists, structured templates, and source examples.", "Built for clear commercial and internal engineering team adoption."]),
            ("2. Usage License", ["Permitted for internal team or personal client projects under 12-month update terms."]),
        ])
        sz = write_zip(fname, {
            "README.md": f"# {title}\n\nIncludes printable PDF guide (`Guide.pdf`) and editable source assets (`{extra_name}`).\n",
            "ARCHITECTURE.md": build_architecture_doc(title, extra_name),
            "LICENSE.txt": license_text(title),
            "Guide.pdf": pdf_bytes,
            extra_name: extra_body,
        })
        manifest[fname] = {"bytes": sz, "human": human_size(sz)}

    # #62 Color Grading LUT pack (5 x 17x17x17 .cube) + #63 UI Micro-Interaction SFX pack (6 x WAV)
    lut_pdf = build_pdf_bytes(
        "Studio Color Grading 3D LUT Field Guide",
        "Rec.709 17-Point 3D LUT Calibration & Exposure Reference",
        [
            ("1. Color Management Pipeline", ["Expose skin tones around 55-65 IRE before applying any 3D transform.", "Place creative LUTs at the end of your node tree after primary white-balance adjustments."]),
            ("2. Included Profiles", ["Neutral Film Contrast, Warm Studio Daylight, Crisp Cool Tech, Matte Editorial Shadow, Teal Amber Cinema."]),
        ],
    )
    sz_lut = write_zip("studio-color-lut-pack-v1.0.zip", {
        "README.md": "# Studio Color Grading 3D LUT Pack (17x17x17 .cube)\n\nCompatible with DaVinci Resolve, Adobe Premiere Pro, and Final Cut Pro.\n",
        "LICENSE.txt": license_text("Studio Color Grading 3D LUT Pack"),
        "Exposure-Guide.pdf": lut_pdf,
        "luts/Neutral-Film-Contrast.cube": build_cube_lut("Neutral Film Contrast", 0.0, 1.08),
        "luts/Warm-Studio-Daylight.cube": build_cube_lut("Warm Studio Daylight", 0.05, 1.05),
        "luts/Crisp-Cool-Tech.cube": build_cube_lut("Crisp Cool Tech", -0.04, 1.10),
        "luts/Matte-Editorial-Shadow.cube": build_cube_lut("Matte Editorial Shadow", 0.02, 0.96),
        "luts/Teal-Amber-Cinema.cube": build_cube_lut("Teal Amber Cinema", 0.06, 1.12),
    })
    manifest["studio-color-lut-pack-v1.0.zip"] = {"bytes": sz_lut, "human": human_size(sz_lut)}

    sz_sfx = write_zip("ui-sfx-pack-v1.0.zip", {
        "README.md": "# UI Micro-Interaction Sound Effects Pack (16-bit PCM WAV)\n\n6 royalty-free synthesized interface cues for web, desktop, and mobile apps.\n",
        "LICENSE.txt": license_text("UI Micro-Interaction Sound Effects Pack"),
        "cues.json": json.dumps([
            {"file": "wav/click-soft.wav", "hz": 780, "ms": 70, "use": "Primary button tap"},
            {"file": "wav/toggle-on.wav", "hz": 920, "ms": 95, "use": "Switch enabled"},
            {"file": "wav/toggle-off.wav", "hz": 620, "ms": 95, "use": "Switch disabled"},
            {"file": "wav/success-chime.wav", "hz": 1046.5, "ms": 220, "use": "Checkout confirmed"},
            {"file": "wav/notification-ping.wav", "hz": 880, "ms": 160, "use": "Toast alert"},
            {"file": "wav/error-tone.wav", "hz": 310, "ms": 190, "use": "Validation warning"},
        ], indent=2),
        "wav/click-soft.wav": build_wav_bytes(780, 70, 0.25),
        "wav/toggle-on.wav": build_wav_bytes(920, 95, 0.25),
        "wav/toggle-off.wav": build_wav_bytes(620, 95, 0.24),
        "wav/success-chime.wav": build_wav_bytes(1046.5, 220, 0.35),
        "wav/notification-ping.wav": build_wav_bytes(880, 160, 0.30),
        "wav/error-tone.wav": build_wav_bytes(310, 190, 0.30),
    })
    manifest["ui-sfx-pack-v1.0.zip"] = {"bytes": sz_sfx, "human": human_size(sz_sfx)}

    # #65-#70 Recurring subscription onboarding kits
    sub_specs = [
        ("ts-react-drops-pass-v1.0.zip", "Weekly TypeScript & React Component Drops Pass", "DropCard.tsx"),
        ("devops-iac-pass-v1.0.zip", "DevOps Terraform & Kubernetes Blueprint Updates Pass", "release-manifest.json"),
        ("brand-svg-club-pass-v1.0.zip", "Creative Brand Assets & SVG Illustration Club Pass", "badge.svg"),
        ("backend-security-pass-v1.0.zip", "Backend Security & API Hardening Digest Pass", "security-checklist.md"),
        ("notion-club-pass-v1.0.zip", "Creator Productivity & Notion Workspace Club Pass", "sprint-board.csv"),
        ("sql-profiling-pass-v1.0.zip", "Full-Stack Performance & SQL Profiling Lab Pass", "index-audit.sql"),
    ]
    for fname, title, sample_file in sub_specs:
        sz = write_zip(fname, {
            "README.md": f"# {title}\n\nRecurring monthly/annual pass onboarding archive. Cancel anytime prior to renewal.\n",
            "LICENSE.txt": license_text(title, "Active Monthly or Annual Subscription Term"),
            f"starter/{sample_file}": f"// Onboarding starter asset for {title}\n",
        })
        manifest[fname] = {"bytes": sz, "human": human_size(sz)}

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} total genuine digital packages in {BASE_DIR}")


def register_all_rich_packages() -> None:
    CUSTOM_RICH_PACKAGES.update(UI_RICH_PACKAGES)
    CUSTOM_RICH_PACKAGES.update(BACKEND_RICH_PACKAGES)
    CUSTOM_RICH_PACKAGES.update(build_docs_and_subs_packages(build_pdf_bytes, license_text))


if __name__ == "__main__":
    register_all_rich_packages()
    main()
    generate_extended_50()
