#!/usr/bin/env python3
"""
Generate bespoke 800x500 (16:10 Next.js card ratio) product-related vector SVG
showcase covers in client/public/product-covers/<slug>.svg for every digital &
subscription product in ApexStore.
"""

import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT_DIR = ROOT / "client" / "public" / "product-covers"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PALETTES = [
    ("#0F172A", "#1E293B", "#3B82F6", "#60A5FA", "#DBEAFE"),
    ("#111827", "#1F2937", "#6366F1", "#818CF8", "#E0E7FF"),
    ("#091522", "#13293D", "#0EA5E9", "#38BDF8", "#E0F2FE"),
    ("#131122", "#221F3B", "#8B5CF6", "#A78BFA", "#EDE9FE"),
    ("#0D1B1E", "#162C30", "#10B981", "#34D399", "#D1FAE5"),
    ("#18181B", "#27272A", "#F97316", "#FB923C", "#FFEDD5"),
]


def detect_motif(slug: str, category: str) -> str:
    s = slug.lower()
    if "sfx" in s or "audio" in s:
        return "audio"
    if "lut" in s or "color" in s:
        return "lut"
    if "kanban" in s:
        return "kanban"
    if "calendar" in s or "booking" in s:
        return "calendar"
    if "svg" in s or "icon" in s or "motion" in s:
        return "icons"
    if "webhook" in s or "security" in s or "owasp" in s or "rbac" in s or "pii" in s:
        return "security"
    if "postgres" in s or "sql" in s or "db-" in s:
        return "database"
    if "terraform" in s or "kubernetes" in s or "docker" in s or "cicd" in s or "nginx" in s or "otel" in s or "turbo" in s:
        return "devops"
    if "chart" in s or "bento" in s or "analytics" in s or "ledger" in s or "financial" in s:
        return "analytics"
    if "chat" in s or "llm" in s or "rag" in s:
        return "ai_chat"
    if "pdf" in s or "playbook" in s or "guide" in s or "handbook" in s or "sow" in s or "policy" in s or "workbook" in s or "runbook" in s or "writing" in s or "gst" in s or "notion" in s:
        return "document"
    if category == "ui-kits":
        return "ui_window"
    if category == "cloud-subscriptions":
        return "pass_card"
    return "code"


def render_motif(motif: str, p_mid: str, p_acc: str, p_hi: str, p_soft: str) -> str:
    if motif == "audio":
        bars = "".join(
            f'<rect x="{445 + i * 16}" y="{255 - h // 2}" width="9" height="{h}" rx="4" fill="{p_hi if i % 2 == 0 else p_acc}" opacity="{0.65 + (i % 3) * 0.12:.2f}"/>'
            for i, h in enumerate([36, 64, 96, 140, 82, 168, 120, 184, 92, 152, 110, 74, 130, 88, 52, 34])
        )
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <text x="448" y="158" font-family="ui-monospace, monospace" font-size="13" fill="{p_soft}">PCM 22.05kHz WAV</text>
        {bars}
        <circle cx="460" cy="348" r="14" fill="{p_acc}"/>
        <polygon points="456,341 468,348 456,355" fill="#FFFFFF"/>
        <rect x="488" y="344" width="232" height="8" rx="4" fill="#334155"/>
        <rect x="488" y="344" width="142" height="8" rx="4" fill="{p_hi}"/>
        """

    if motif == "lut":
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <circle cx="495" cy="215" r="42" fill="none" stroke="#F97316" stroke-width="6" opacity="0.85"/>
        <circle cx="585" cy="215" r="42" fill="none" stroke="#10B981" stroke-width="6" opacity="0.85"/>
        <circle cx="675" cy="215" r="42" fill="none" stroke="#38BDF8" stroke-width="6" opacity="0.85"/>
        <path d="M 455 346 Q 535 338 585 300 T 715 268" fill="none" stroke="{p_soft}" stroke-width="4" stroke-linecap="round"/>
        <text x="455" y="366" font-family="ui-monospace, monospace" font-size="12" fill="{p_hi}">3D .CUBE REC.709 SCOPE</text>
        """

    if motif == "kanban":
        cols = []
        for idx, (lbl, c) in enumerate([("BACKLOG", "#64748B"), ("ACTIVE", p_acc), ("SHIPPED", "#10B981")]):
            x = 435 + idx * 102
            cols.append(f"""
            <rect x="{x}" y="140" width="92" height="226" rx="10" fill="#0F172A" stroke="#334155"/>
            <rect x="{x+10}" y="154" width="44" height="8" rx="4" fill="{c}"/>
            <rect x="{x+10}" y="176" width="72" height="44" rx="6" fill="{p_mid}"/>
            <rect x="{x+10}" y="230" width="72" height="44" rx="6" fill="{p_mid}"/>
            <rect x="{x+10}" y="284" width="72" height="36" rx="6" fill="{p_mid}" opacity="0.75"/>
            """)
        return "".join(cols)

    if motif == "calendar":
        cells = "".join(
            f'<rect x="{448 + (i % 5) * 54}" y="{186 + (i // 5) * 40}" width="44" height="30" rx="6" fill="{p_acc if i in (3, 7, 11) else "#0F172A"}" stroke="#334155"/>'
            for i in range(20)
        )
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="448" y="148" width="140" height="16" rx="5" fill="{p_soft}" opacity="0.85"/>
        {cells}
        """

    if motif == "icons":
        tiles = []
        shapes = [
            '<circle cx="485" cy="195" r="18" fill="none" stroke="white" stroke-width="3"/>',
            '<rect x="557" y="177" width="36" height="36" rx="8" fill="none" stroke="white" stroke-width="3"/>',
            '<polygon points="665,177 685,213 645,213" fill="none" stroke="white" stroke-width="3"/>',
            f'<path d="M467 288h36M485 270v36" stroke="{p_hi}" stroke-width="3.5" stroke-linecap="round"/>',
            f'<path d="M560 290l11 11 22-22" fill="none" stroke="#34D399" stroke-width="3.5" stroke-linecap="round"/>',
            f'<circle cx="665" cy="288" r="16" fill="{p_acc}"/>',
        ]
        for i in range(6):
            tx = 446 + (i % 3) * 90
            ty = 156 + (i // 3) * 94
            tiles.append(f'<rect x="{tx}" y="{ty}" width="78" height="78" rx="14" fill="#0F172A" stroke="#334155"/>')
        return f'<rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>' + "".join(tiles) + "".join(shapes)

    if motif == "security":
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <path d="M585 156 L645 182 V246 C645 292 618 326 585 344 C552 326 525 292 525 246 V182 Z" fill="#0F172A" stroke="{p_hi}" stroke-width="3"/>
        <path d="M563 248 L579 264 L610 230" fill="none" stroke="#34D399" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="455" y="346" width="260" height="14" rx="7" fill="#0F172A"/>
        <rect x="455" y="346" width="180" height="14" rx="7" fill="{p_acc}"/>
        """

    if motif == "database":
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="448" y="154" width="120" height="92" rx="10" fill="#0F172A" stroke="{p_hi}"/>
        <rect x="462" y="168" width="70" height="10" rx="4" fill="{p_hi}"/>
        <rect x="462" y="190" width="92" height="8" rx="4" fill="#475569"/>
        <rect x="462" y="208" width="84" height="8" rx="4" fill="#475569"/>
        <rect x="602" y="218" width="122" height="92" rx="10" fill="#0F172A" stroke="#34D399"/>
        <rect x="616" y="232" width="76" height="10" rx="4" fill="#34D399"/>
        <rect x="616" y="254" width="94" height="8" rx="4" fill="#475569"/>
        <rect x="616" y="272" width="82" height="8" rx="4" fill="#475569"/>
        <path d="M568 200 H586 V264 H602" fill="none" stroke="{p_soft}" stroke-width="3"/>
        <text x="448" y="348" font-family="ui-monospace, monospace" font-size="13" fill="{p_soft}">SELECT * FROM pg_stat_statements</text>
        """

    if motif == "devops":
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="446" y="166" width="82" height="58" rx="10" fill="#0F172A" stroke="{p_hi}"/>
        <rect x="546" y="224" width="82" height="58" rx="10" fill="#0F172A" stroke="{p_acc}"/>
        <rect x="646" y="166" width="82" height="58" rx="10" fill="#0F172A" stroke="#34D399"/>
        <path d="M528 195 H538 V253 H546 M628 253 H638 V195 H646" fill="none" stroke="{p_soft}" stroke-width="2.5"/>
        <rect x="446" y="314" width="282" height="44" rx="8" fill="#0F172A"/>
        <text x="462" y="341" font-family="ui-monospace, monospace" font-size="13" fill="#34D399">status: healthy | replicas: auto</text>
        """

    if motif == "analytics":
        bars = "".join(
            f'<rect x="{448 + i * 32}" y="{325 - h}" width="20" height="{h}" rx="5" fill="{p_hi if i % 2 == 0 else p_acc}"/>'
            for i, h in enumerate([48, 76, 62, 106, 92, 134, 118, 152])
        )
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="448" y="148" width="90" height="12" rx="5" fill="{p_soft}" opacity="0.85"/>
        {bars}
        <line x1="444" y1="330" x2="722" y2="330" stroke="#334155" stroke-width="2"/>
        """

    if motif == "ai_chat":
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="498" y="150" width="222" height="42" rx="12" fill="{p_acc}"/>
        <rect x="518" y="166" width="160" height="10" rx="5" fill="#FFFFFF" opacity="0.9"/>
        <rect x="448" y="210" width="244" height="96" rx="12" fill="#0F172A" stroke="#334155"/>
        <rect x="466" y="228" width="180" height="10" rx="5" fill="{p_hi}"/>
        <rect x="466" y="248" width="206" height="9" rx="4" fill="#64748B"/>
        <rect x="466" y="266" width="150" height="9" rx="4" fill="#64748B"/>
        <rect x="448" y="324" width="272" height="36" rx="10" fill="#0F172A" stroke="{p_hi}" stroke-opacity="0.5"/>
        """

    if motif == "document":
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="458" y="148" width="196" height="216" rx="10" fill="#F8FAFC"/>
        <rect x="480" y="172" width="110" height="14" rx="4" fill="{p_acc}"/>
        <rect x="480" y="200" width="150" height="8" rx="4" fill="#94A3B8"/>
        <rect x="480" y="218" width="140" height="8" rx="4" fill="#CBD5E1"/>
        <rect x="480" y="246" width="14" height="14" rx="3" fill="#10B981"/>
        <rect x="504" y="249" width="112" height="8" rx="4" fill="#475569"/>
        <rect x="480" y="274" width="14" height="14" rx="3" fill="#10B981"/>
        <rect x="504" y="277" width="124" height="8" rx="4" fill="#475569"/>
        <rect x="480" y="302" width="14" height="14" rx="3" fill="{p_acc}"/>
        <rect x="504" y="305" width="96" height="8" rx="4" fill="#475569"/>
        """

    if motif in ("ui_window", "pass_card"):
        return f"""
        <rect x="425" y="128" width="320" height="252" rx="16" fill="{p_mid}" stroke="{p_hi}" stroke-opacity="0.28"/>
        <rect x="444" y="148" width="282" height="28" rx="8" fill="#0F172A"/>
        <circle cx="462" cy="162" r="5" fill="#F43F5E"/>
        <circle cx="478" cy="162" r="5" fill="#F59E0B"/>
        <circle cx="494" cy="162" r="5" fill="#10B981"/>
        <rect x="444" y="190" width="134" height="82" rx="10" fill="#0F172A" stroke="{p_hi}" stroke-opacity="0.4"/>
        <rect x="592" y="190" width="134" height="82" rx="10" fill="#0F172A" stroke="{p_acc}" stroke-opacity="0.5"/>
        <rect x="444" y="286" width="282" height="72" rx="10" fill="{p_acc}" opacity="0.22" stroke="{p_hi}" stroke-opacity="0.35"/>
        <rect x="462" y="306" width="146" height="12" rx="5" fill="{p_soft}"/>
        <rect x="462" y="328" width="96" height="9" rx="4" fill="{p_hi}" opacity="0.8"/>
        """

    # Default clean code editor motif
    return f"""
    <rect x="425" y="128" width="320" height="252" rx="16" fill="#090D16" stroke="{p_hi}" stroke-opacity="0.32"/>
    <circle cx="450" cy="150" r="5" fill="#F43F5E"/>
    <circle cx="466" cy="150" r="5" fill="#F59E0B"/>
    <circle cx="482" cy="150" r="5" fill="#10B981"/>
    <rect x="448" y="178" width="120" height="10" rx="5" fill="{p_hi}"/>
    <rect x="468" y="204" width="186" height="9" rx="4" fill="#34D399"/>
    <rect x="468" y="226" width="150" height="9" rx="4" fill="#94A3B8"/>
    <rect x="488" y="248" width="210" height="9" rx="4" fill="{p_acc}"/>
    <rect x="488" y="270" width="164" height="9" rx="4" fill="#CBD5E1"/>
    <rect x="468" y="292" width="110" height="9" rx="4" fill="#F59E0B"/>
    <rect x="448" y="326" width="84" height="10" rx="5" fill="{p_hi}" opacity="0.7"/>
    """


def wrap_title(title: str, max_len: int = 23) -> list[str]:
    words = title.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_len:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines[:3]


def render_svg(item: dict, idx: int) -> str:
    bg0, bg1, acc, hi, soft = PALETTES[idx % len(PALETTES)]
    title_lines = wrap_title(item["title"])
    title_svg = "".join(
        f'<text x="48" y="{178 + i * 38}" font-family="Inter, -apple-system, BlinkMacSystemFont, sans-serif" font-weight="800" font-size="29" fill="#FFFFFF">{html.escape(line)}</text>'
        for i, line in enumerate(title_lines)
    )
    cat_label = html.escape(item["categoryLabel"].upper())
    file_label = html.escape(item.get("fileLabel", "WHOP READY ARCHIVE"))
    motif_svg = render_motif(detect_motif(item["slug"], item["categorySlug"]), bg1, acc, hi, soft)
    y_after_title = 178 + len(title_lines) * 38 + 18

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500" fill="none">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="800" y2="500" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{bg0}"/>
      <stop offset="100%" stop-color="{bg1}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.75" cy="0.45" r="0.65">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{bg0}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="800" height="500" fill="url(#bg)"/>
  <rect width="800" height="500" fill="url(#glow)"/>
  <g opacity="0.08" stroke="#FFFFFF" stroke-width="1">
    <line x1="0" y1="100" x2="800" y2="100"/><line x1="0" y1="200" x2="800" y2="200"/>
    <line x1="0" y1="300" x2="800" y2="300"/><line x1="0" y1="400" x2="800" y2="400"/>
    <line x1="200" y1="0" x2="200" y2="500"/><line x1="400" y1="0" x2="400" y2="500"/>
    <line x1="600" y1="0" x2="600" y2="500"/>
  </g>
  <text x="48" y="128" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="700" font-size="13" letter-spacing="1.6" fill="{hi}">{cat_label}</text>
  {title_svg}
  <rect x="48" y="{y_after_title}" width="336" height="34" rx="8" fill="#FFFFFF" fill-opacity="0.07" stroke="{hi}" stroke-opacity="0.25"/>
  <text x="64" y="{y_after_title + 22}" font-family="ui-monospace, monospace" font-size="13" fill="{soft}">{file_label}</text>
  <rect x="48" y="422" width="160" height="32" rx="16" fill="{acc}" fill-opacity="0.22" stroke="{hi}" stroke-opacity="0.45"/>
  <text x="66" y="443" font-family="Inter, sans-serif" font-weight="600" font-size="12" fill="#FFFFFF">ApexStore Digital</text>
  {motif_svg}
</svg>
"""


def main() -> None:
    node_script = """
    const { WHOP_COMPLIANT_DIGITAL_PRODUCTS } = require('./prisma/whopDigitalCatalog');
    const items = WHOP_COMPLIANT_DIGITAL_PRODUCTS.map((p) => ({
      slug: p.slug,
      title: p.title,
      categorySlug: p.categorySlug,
      categoryLabel: p.categorySlug.replace(/-/g, ' '),
      fileLabel: p.file.fileName,
    }));
    items.push(
      {
        slug: 'apex-design-system-component-studio-pro',
        title: 'Apex Design System & Component Studio Pro',
        categorySlug: 'ui-kits',
        categoryLabel: 'ui kits',
        fileLabel: 'apex-design-system-v2.4.zip',
      },
      {
        slug: 'fullstack-cloud-saas-engine-monorepo',
        title: 'FullStack Cloud SaaS Engine & Starter Monorepo',
        categorySlug: 'code-templates',
        categoryLabel: 'code templates',
        fileLabel: 'saas-starter-monorepo-master.tar.gz',
      },
      {
        slug: 'apex-cloud-api-ai-studio-pass',
        title: 'Apex Cloud API & AI Studio Pass',
        categorySlug: 'cloud-subscriptions',
        categoryLabel: 'cloud subscriptions',
        fileLabel: 'API Pass · 100k Req/Mo',
      }
    );
    process.stdout.write(JSON.stringify(items));
    """
    raw = subprocess.check_output(
        ["npx", "tsx", "-e", node_script],
        cwd=str(ROOT / "server"),
        text=True,
    )
    items = json.loads(raw)
    for idx, item in enumerate(items):
        svg = render_svg(item, idx)
        (OUT_DIR / f"{item['slug']}.svg").write_text(svg, encoding="utf-8")
    print(f"Generated {len(items)} bespoke 800x500 product SVG covers in {OUT_DIR}")


if __name__ == "__main__":
    main()
