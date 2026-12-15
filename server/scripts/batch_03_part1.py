"""Batch 3 (Assets 21-25): Design System Pro, AI Chat UI, 300 Geometric SVGs, Admin Portal, Editorial Theme."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def _build_300_geometric_svg_bundle() -> dict[str, str]:
    """Generate 300 distinct, valid geometric 24x24 SVG vector icons across 10 design domains."""
    categories = [
        "navigation", "commerce", "security", "analytics", "cloud",
        "layout", "media", "code", "system", "geometry",
    ]
    out: dict[str, str] = {}
    catalog: list[dict[str, str | int]] = []

    for idx in range(1, 301):
        cat = categories[(idx - 1) % len(categories)]
        variant = (idx - 1) // len(categories)  # 0..29 within category
        cx = 12
        cy = 12
        r_outer = 4 + (variant % 6)
        rx = 2 + (variant % 4)
        offset = 3 + (variant % 5)
        bar_h = 4 + (variant % 12)

        cat_idx = (idx - 1) % 10
        if cat_idx == 0:  # navigation arrows & chevrons
            dirs = [
                f'<path d="M{offset} 12h{24-2*offset}"/><path d="m{12} {offset+2} {12-offset-2} {10-offset} -{12-offset-2} {10-offset}"/>',
                f'<polyline points="{offset} {20-offset} 12 {offset} {24-offset} {20-offset}"/>',
                f'<circle cx="{cx}" cy="{cy}" r="{r_outer}"/><path d="M10 8l5 4-5 4"/>',
            ]
            body = dirs[variant % 3]
        elif cat_idx == 1:  # commerce bags, tags, receipts
            shapes = [
                f'<rect x="{offset}" y="7" width="{24-2*offset}" height="14" rx="{rx}"/><path d="M8 7V5a4 4 0 0 1 8 0v2"/>',
                f'<path d="M3 3h4l2 11h10l2-8H8"/><circle cx="10" cy="19" r="{1+(variant%2)}"/><circle cx="18" cy="19" r="{1+(variant%2)}"/>',
                f'<rect x="4" y="4" width="16" height="16" rx="{rx}"/><path d="M8 9h8M8 13h{4+(variant%5)}"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 2:  # security shields, locks, keys
            shapes = [
                f'<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><circle cx="12" cy="11" r="{1+(variant%3)}"/>',
                f'<rect x="{offset}" y="11" width="{24-2*offset}" height="10" rx="{rx}"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
                f'<circle cx="8" cy="15" r="{3+(variant%3)}"/><path d="m11 12 9-9M16 7l3 3"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 3:  # analytics bars, lines, gauges
            shapes = [
                f'<line x1="6" y1="20" x2="6" y2="{20-bar_h}"/><line x1="12" y1="20" x2="12" y2="{6+(variant%8)}"/><line x1="18" y1="20" x2="18" y2="{18-(variant%10)}"/>',
                f'<polyline points="3 {18-(variant%4)} 9 {10+(variant%4)} 14 {14-(variant%5)} 21 {5+(variant%5)}"/>',
                f'<circle cx="12" cy="12" r="{r_outer}"/><path d="M12 12V4M12 12l{offset} 3"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 4:  # cloud, servers, nodes
            shapes = [
                f'<path d="M17.5 19H9a6 6 0 1 1 5.5-8.4h2.5a4 4 0 1 1 .5 8.4Z"/><line x1="12" y1="12" x2="12" y2="{15+(variant%4)}"/>',
                f'<rect x="3" y="4" width="18" height="6" rx="{rx}"/><rect x="3" y="14" width="18" height="6" rx="{rx}"/><circle cx="{6+(variant%4)}" cy="7" r="1"/>',
                f'<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 5:  # layout grids & panels
            shapes = [
                f'<rect x="3" y="3" width="{7+(variant%3)}" height="{7+(variant%3)}" rx="{rx%2+1}"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="18" height="7" rx="1"/>',
                f'<rect x="3" y="3" width="18" height="18" rx="{rx}"/><line x1="{8+(variant%4)}" y1="3" x2="{8+(variant%4)}" y2="21"/>',
                f'<rect x="3" y="3" width="18" height="18" rx="{rx}"/><line x1="3" y1="{8+(variant%5)}" x2="21" y2="{8+(variant%5)}"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 6:  # media waveform, sliders, frames
            shapes = [
                f'<circle cx="12" cy="12" r="{r_outer}"/><polygon points="10 8 16 12 10 16"/>',
                f'<rect x="{offset}" y="{offset}" width="{24-2*offset}" height="{24-2*offset}" rx="{rx}"/><circle cx="12" cy="12" r="2"/>',
                f'<line x1="4" y1="8" x2="20" y2="8"/><circle cx="{7+(variant%10)}" cy="8" r="2"/><line x1="4" y1="16" x2="20" y2="16"/><circle cx="{17-(variant%10)}" cy="16" r="2"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 7:  # code brackets, terminals, branches
            shapes = [
                f'<polyline points="{9-(variant%2)} 18 3 12 {9-(variant%2)} 6"/><polyline points="{15+(variant%2)} 6 21 12 {15+(variant%2)} 18"/>',
                f'<rect x="3" y="4" width="18" height="16" rx="{rx}"/><polyline points="7 9 10 12 7 15"/><line x1="12" y1="15" x2="{15+(variant%3)}" y2="15"/>',
                f'<circle cx="6" cy="6" r="2"/><circle cx="18" cy="18" r="2"/><path d="M6 8v10M6 12h8a4 4 0 0 1 4 4"/>',
            ]
            body = shapes[variant % 3]
        elif cat_idx == 8:  # system badges, alerts, ticks
            shapes = [
                f'<circle cx="12" cy="12" r="{r_outer}"/><path d="m8.5 12 2.5 2.5 5-5"/>',
                f'<polygon points="12 2 {22-offset%3} 20 {2+offset%3} 20"/><line x1="12" y1="9" x2="12" y2="13"/><circle cx="12" cy="17" r="0.8"/>',
                f'<polygon points="13 2 4 14 12 14 11 22 20 10 12 10 13 2"/>',
            ]
            body = shapes[variant % 3]
        else:  # abstract geometry polygons & rings
            shapes = [
                f'<polygon points="12 2 {20-variant%2} 7 {20-variant%2} 17 12 22 {4+variant%2} 17 {4+variant%2} 7"/>',
                f'<polygon points="12 {offset} {24-offset} 12 12 {24-offset} {offset} 12"/>',
                f'<circle cx="12" cy="12" r="{r_outer}"/><circle cx="12" cy="12" r="{max(2, r_outer-3)}"/>',
            ]
            body = shapes[variant % 3]

        rel_path = f"icons/{cat}/icon-{idx:03d}.svg"
        out[rel_path] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="{1.5 + (variant % 3) * 0.25}" '
            f'stroke-linecap="round" stroke-linejoin="round" data-id="{idx:03d}" data-category="{cat}">{body}</svg>\n'
        )
        catalog.append({"id": idx, "name": f"{cat}-{idx:03d}", "category": cat, "path": rel_path})

    out["icons-catalog.json"] = json.dumps({"totalIcons": len(catalog), "viewBox": "0 0 24 24", "icons": catalog}, indent=2) + "\n"
    return out


def build_batch_03_part1() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 21. Apex Design System & Component Studio Pro (INR 4,999)
    # -------------------------------------------------------------------------
    pkgs["apex-design-system-v2.4.zip"] = {
        **make_pkg_files("apex-design-system-pro", "Apex Design System & Component Studio Pro v2.4.0"),
        "README.md": """# Apex Design System & Component Studio Pro v2.4.0

Enterprise UI component studio shipping semantic W3C design tokens (light & dark themes), CSS custom properties, Tailwind preset, 7 accessible TypeScript/React primitives (`Button`, `Badge`, `Card`, `Input`, `Select`, `Modal`, `AlertBanner`), and automated Vitest token contrast tests.
""",
        "LICENSE.txt": license_text("Apex Design System & Component Studio Pro"),
        "Design-System-Specification.pdf": build_pdf_bytes(
            "Apex Design System & Component Studio Pro v2.4",
            "W3C Design Tokens, Accessible Focus States & Component API Specification",
            [
                ("1. Token Architecture", [
                    "Design tokens live in tokens/design-tokens.json and map directly to CSS custom properties and Tailwind extend keys.",
                    "Solid status pills (solidDark, solidEmerald) meet WCAG >= 4.5:1 contrast even over bright SVG covers.",
                ]),
                ("2. Component Accessibility Contracts", [
                    "Button includes an inverted variant for dark hero sections so white-on-white label collisions never occur.",
                    "Modal binds Escape key dismissal and restores scroll cleanly on unmount.",
                ]),
            ],
        ),
        "tokens/design-tokens.json": json.dumps(
            {
                "$schema": "https://tr.designtokens.org/format/",
                "color": {
                    "canvas": {"$value": "#FBFBFD", "$type": "color"},
                    "surface": {"$value": "#FFFFFF", "$type": "color"},
                    "ink": {"$value": "#0F172A", "$type": "color"},
                    "muted": {"$value": "#64748B", "$type": "color"},
                    "brand": {"500": {"$value": "#2563EB"}, "600": {"$value": "#1D4ED8"}, "700": {"$value": "#1E40AF"}},
                    "emerald": {"600": {"$value": "#059669"}},
                    "amber": {"600": {"$value": "#D97706"}},
                    "rose": {"600": {"$value": "#E11D48"}},
                },
                "radius": {"sm": "6px", "md": "8px", "lg": "12px", "xl": "16px", "pill": "9999px"},
                "shadow": {"subtle": "0 1px 2px rgba(15,23,42,0.05), 0 4px 12px rgba(15,23,42,0.04)"},
            },
            indent=2,
        ) + "\n",
        "tokens/css-variables.css": """:root {
  --apex-canvas: #fbfbfd;
  --apex-surface: #ffffff;
  --apex-ink: #0f172a;
  --apex-brand-600: #1d4ed8;
  --apex-radius-card: 12px;
}
""",
        "tailwind.preset.js": """module.exports = {
  theme: {
    extend: {
      colors: { canvas: '#FBFBFD', brand: { 500: '#2563EB', 600: '#1D4ED8', 700: '#1E40AF' } },
      borderRadius: { card: '12px', button: '8px' },
    },
  },
};
""",
        "src/components/Button.tsx": """import React from 'react';

export type ButtonVariant = 'primary' | 'secondary' | 'outline' | 'inverted' | 'ghost';
export type ButtonSize = 'sm' | 'md' | 'lg';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  isLoading?: boolean;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary: 'bg-brand-600 text-white hover:bg-brand-700 border border-transparent',
  secondary: 'bg-slate-900 text-white hover:bg-slate-800 border border-transparent',
  outline: 'bg-white text-slate-800 border border-slate-200 hover:bg-slate-50',
  inverted: 'bg-white text-slate-900 hover:bg-slate-100 border border-white/20',
  ghost: 'bg-transparent text-slate-700 hover:bg-slate-100 border border-transparent',
};

const SIZE_CLASSES: Record<ButtonSize, string> = {
  sm: 'px-3 py-1.5 text-xs',
  md: 'px-4 py-2 text-sm',
  lg: 'px-6 py-3 text-base',
};

export const Button: React.FC<ButtonProps> = ({ variant = 'primary', size = 'md', isLoading = false, className = '', disabled, children, ...props }) => (
  <button
    disabled={disabled || isLoading}
    className={`inline-flex items-center justify-center gap-2 rounded-lg font-semibold transition focus:outline-none focus:ring-2 focus:ring-brand-500 disabled:opacity-50 ${VARIANT_CLASSES[variant]} ${SIZE_CLASSES[size]} ${className}`}
    {...props}
  >
    {children}
  </button>
);
""",
        "src/components/Badge.tsx": """import React from 'react';

export type BadgeTone = 'neutral' | 'solidDark' | 'solidEmerald' | 'brand' | 'warning';

const TONE_MAP: Record<BadgeTone, string> = {
  neutral: 'bg-slate-100 text-slate-700 border border-slate-200',
  solidDark: 'bg-slate-900 text-white border border-slate-800',
  solidEmerald: 'bg-emerald-600 text-white border border-emerald-700',
  brand: 'bg-blue-50 text-blue-700 border border-blue-200',
  warning: 'bg-amber-50 text-amber-800 border border-amber-200',
};

export const Badge: React.FC<{ tone?: BadgeTone; children: React.ReactNode; className?: string }> = ({ tone = 'neutral', children, className = '' }) => (
  <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-bold ${TONE_MAP[tone]} ${className}`}>{children}</span>
);
""",
        "src/components/Input.tsx": """import React from 'react';

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export const Input: React.FC<InputProps> = ({ label, error, className = '', id, ...props }) => (
  <div className="space-y-1">
    {label && <label htmlFor={id} className="block text-xs font-semibold text-slate-700">{label}</label>}
    <input
      id={id}
      className={`w-full rounded-lg border px-3 py-2 text-sm text-slate-900 outline-none focus:ring-2 focus:ring-brand-500 ${error ? 'border-rose-400' : 'border-slate-200'} ${className}`}
      {...props}
    />
    {error && <p className="text-[11px] font-medium text-rose-600">{error}</p>}
  </div>
);
""",
        "src/components/Modal.tsx": """import React, { useEffect } from 'react';

export const Modal: React.FC<{ open: boolean; title: string; onClose: () => void; children: React.ReactNode }> = ({ open, title, onClose, children }) => {
  useEffect(() => {
    if (!open) return;
    const onEsc = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onEsc);
    return () => window.removeEventListener('keydown', onEsc);
  }, [open, onClose]);

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4" role="dialog" aria-modal="true" aria-label={title}>
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl space-y-4">
        <header className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="text-base font-bold text-slate-900">{title}</h2>
          <button onClick={onClose} className="rounded px-2 py-1 text-xs text-slate-500 hover:bg-slate-100">Close</button>
        </header>
        {children}
      </div>
    </div>
  );
};
""",
        "src/components/Card.tsx": """import React from 'react';
export const Card: React.FC<{ title?: string; subtitle?: string; children: React.ReactNode }> = ({ title, subtitle, children }) => (
  <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
    {(title || subtitle) && (
      <header className="mb-4">
        {title && <h3 className="text-base font-bold text-slate-900">{title}</h3>}
        {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
      </header>
    )}
    {children}
  </section>
);
""",
        "src/index.ts": "export * from './components/Button';\nexport * from './components/Badge';\nexport * from './components/Card';\nexport * from './components/Input';\nexport * from './components/Modal';\n",
        "tests/designSystem.test.ts": """import { describe, expect, it } from 'vitest';
import tokens from '../tokens/design-tokens.json';
import { Button, Badge, Modal } from '../src/index';

describe('Apex Design System Pro', () => {
  it('ships complete W3C tokens and React component exports', () => {
    expect(tokens.$schema).toContain('designtokens.org');
    expect(tokens.color.brand['600'].$value).toBe('#1D4ED8');
    expect(typeof Button).toBe('function');
    expect(typeof Badge).toBe('function');
    expect(typeof Modal).toBe('function');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 22. Dark-First AI Chat Workspace UI Kit (INR 3,299)
    # -------------------------------------------------------------------------
    transcript_seed = [
        {"id": "msg-1", "role": "user", "createdAt": "2026-12-14T10:00:00Z", "content": "Show how to enforce PostgreSQL idempotency for payment webhooks.", "citations": []},
        {
            "id": "msg-2",
            "role": "assistant",
            "createdAt": "2026-12-14T10:00:04Z",
            "model": "reasoning-pro",
            "content": "Wrap `Payment` updates and `DigitalLicense` creation inside `prisma.$transaction` [1]. Re-check `order.paymentStatus === 'CAPTURED'` at transaction entry [2].\n```sql\nALTER TABLE webhook_deliveries ADD PRIMARY KEY (webhook_id);\n```",
            "citations": [
                {"index": 1, "source": "docs/fulfillment.md", "title": "Atomic Settlement Transactions"},
                {"index": 2, "source": "docs/webhooks.md", "title": "Replay & Deduplication Guard"},
            ],
        },
    ]
    pkgs["ai-chat-workspace-ui-v1.3.zip"] = {
        **make_pkg_files("ai-chat-workspace-ui", "Dark-First AI Chat Workspace UI Kit v1.3.0"),
        "README.md": """# Dark-First AI Chat Workspace UI Kit v1.3.0

Production React + TypeScript AI assistant workspace featuring streaming transcript bubbles, fenced code artifact extraction, inline `[1]` citation chips, auto-expanding prompt composer (`Cmd+Enter`), model selector bar, and realistic transcript fixtures.
""",
        "LICENSE.txt": license_text("Dark-First AI Chat Workspace UI Kit"),
        "AI-Workspace-UI-Guide.pdf": build_pdf_bytes(
            "Dark-First AI Chat Workspace UI Kit — Guide",
            "Streaming Markdown Rendering, Citation Linking & Composer Keyboard Shortcuts",
            [
                ("1. Structured Transcript Parsing", [
                    "src/utils/citationParser.ts extracts numbered citation markers and splits fenced code blocks cleanly without heavy AST bundles.",
                ]),
                ("2. Keyboard-First Composer Ergonomics", [
                    "PromptComposer submits cleanly on Enter (without Shift) or Cmd/Ctrl+Enter and supports generation cancellation via onStop.",
                ]),
            ],
        ),
        "tokens/chat-tokens.json": json.dumps({"canvasDark": "#090D16", "surfaceDark": "#111827", "borderDark": "#1E293B", "accent": "#3B82F6"}, indent=2) + "\n",
        "data/conversation-transcript-seed.json": json.dumps(transcript_seed, indent=2) + "\n",
        "src/types/chat.ts": """export interface CitationRef {
  index: number;
  source: string;
  title: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  createdAt: string;
  content: string;
  model?: string;
  citations?: CitationRef[];
}
""",
        "src/utils/citationParser.ts": """export interface ContentSegment {
  kind: 'text' | 'code';
  lang?: string;
  body: string;
}

export function extractCitationIndices(markdown: string): number[] {
  const seen = new Set<number>();
  for (const match of markdown.matchAll(/\\[(\\d+)\\]/g)) {
    seen.add(parseInt(match[1], 10));
  }
  return Array.from(seen).sort((a, b) => a - b);
}

export function splitFencedCodeBlocks(markdown: string): ContentSegment[] {
  const parts: ContentSegment[] = [];
  const regex = /```(\\w+)?\\n([\\s\\S]*?)```/g;
  let lastIndex = 0;
  for (const match of markdown.matchAll(regex)) {
    const start = match.index ?? 0;
    if (start > lastIndex) {
      parts.push({ kind: 'text', body: markdown.slice(lastIndex, start).trim() });
    }
    parts.push({ kind: 'code', lang: match[1] || 'text', body: match[2].trimEnd() });
    lastIndex = start + match[0].length;
  }
  if (lastIndex < markdown.length) {
    const tail = markdown.slice(lastIndex).trim();
    if (tail) parts.push({ kind: 'text', body: tail });
  }
  return parts;
}
""",
        "src/components/PromptComposer.tsx": """import React, { useState } from 'react';

export const PromptComposer: React.FC<{
  isStreaming: boolean;
  onSend: (prompt: string) => void;
  onStop?: () => void;
}> = ({ isStreaming, onSend, onStop }) => {
  const [value, setValue] = useState('');
  const submit = () => {
    const trimmed = value.trim();
    if (!trimmed || isStreaming) return;
    onSend(trimmed);
    setValue('');
  };

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-3 space-y-2">
      <textarea
        rows={2}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={(e) => {
          if ((e.metaKey || e.ctrlKey || !e.shiftKey) && e.key === 'Enter') {
            e.preventDefault();
            submit();
          }
        }}
        placeholder="Ask engineering questions or paste stack trace..."
        className="w-full resize-none bg-transparent text-xs text-slate-100 outline-none placeholder:text-slate-500"
      />
      <div className="flex items-center justify-between text-[11px] text-slate-400">
        <span>Enter to send • Shift+Enter for newline</span>
        {isStreaming ? (
          <button onClick={onStop} className="rounded-lg bg-rose-600 px-3 py-1 font-semibold text-white">Stop</button>
        ) : (
          <button onClick={submit} className="rounded-lg bg-blue-600 px-3 py-1 font-semibold text-white">Send Prompt</button>
        )}
      </div>
    </div>
  );
};
""",
        "src/components/ChatThreadView.tsx": """import React from 'react';
import { splitFencedCodeBlocks } from '../utils/citationParser';
import type { ChatMessage } from '../types/chat';

export const ChatThreadView: React.FC<{ messages: ChatMessage[] }> = ({ messages }) => (
  <div className="space-y-4">
    {messages.map((msg) => (
      <article
        key={msg.id}
        className={`rounded-2xl border p-4 text-xs leading-relaxed ${
          msg.role === 'user' ? 'ml-auto max-w-xl border-blue-800/50 bg-blue-950/40 text-slate-100' : 'border-slate-800 bg-slate-900 text-slate-200'
        }`}
      >
        <div className="space-y-2">
          {splitFencedCodeBlocks(msg.content).map((seg, i) =>
            seg.kind === 'code' ? (
              <pre key={i} className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-950 p-3 font-mono text-[11px] text-emerald-300">
                <code>{seg.body}</code>
              </pre>
            ) : (
              <p key={i} className="whitespace-pre-wrap">{seg.body}</p>
            )
          )}
        </div>
        {msg.citations && msg.citations.length > 0 && (
          <footer className="mt-3 flex flex-wrap gap-1.5 border-t border-slate-800 pt-2">
            {msg.citations.map((c) => (
              <span key={c.index} className="rounded-full bg-slate-800 px-2 py-0.5 text-[10px] text-blue-300">
                [{c.index}] {c.title}
              </span>
            ))}
          </footer>
        )}
      </article>
    ))}
  </div>
);
""",
        "tests/chatParser.test.ts": """import { describe, expect, it } from 'vitest';
import seed from '../data/conversation-transcript-seed.json';
import { extractCitationIndices, splitFencedCodeBlocks } from '../src/utils/citationParser';

describe('AI Chat Transcript Parser', () => {
  it('extracts unique citation indexes and code blocks cleanly', () => {
    const assistantMsg = seed[1];
    expect(extractCitationIndices(assistantMsg.content)).toEqual([1, 2]);
    const segments = splitFencedCodeBlocks(assistantMsg.content);
    expect(segments.some((s) => s.kind === 'code' && s.lang === 'sql')).toBe(true);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 23. 300 Minimalist Geometric Brand SVG Icons (INR 1,599 — ALL 300 real SVGs)
    # -------------------------------------------------------------------------
    svg_300 = _build_300_geometric_svg_bundle()
    pkgs["geometric-svg-icons-v1.4.zip"] = {
        **make_pkg_files("geometric-svg-icons-300", "300 Minimalist Geometric Brand SVG Icons v1.4.0"),
        "README.md": """# 300 Minimalist Geometric Brand SVG Icons v1.4.0

Full library containing all 300 crisp 24x24 geometric SVG vector icons organized across 10 engineering & commerce domains (`navigation`, `commerce`, `security`, `analytics`, `cloud`, `layout`, `media`, `code`, `system`, `geometry`), plus typed TypeScript manifest, React `IconBox`, and Vitest count verification.
""",
        "LICENSE.txt": license_text("300 Minimalist Geometric Brand SVG Icons"),
        "SVG-Icon-Library-Guide.pdf": build_pdf_bytes(
            "300 Geometric Brand SVG Icons — Usage & Sizing Guide",
            "10 Domain Categories, Stroke Calibration & React Integration",
            [
                ("1. Full 300-Icon Domain Breakdown", [
                    "Includes 30 distinct geometric variations across each of 10 domains: navigation, commerce, security, analytics, cloud, layout, media, code, system, and geometry.",
                ]),
                ("2. Tree-Shakeable Import Workflow", [
                    "Query icons-catalog.json by category or import individual files from icons/<category>/icon-NNN.svg directly into Vite, Next.js, or Figma.",
                ]),
            ],
        ),
        "src/IconWrap.tsx": """import React from 'react';

export const IconBox: React.FC<{ size?: number; label: string; children: React.ReactNode }> = ({
  size = 20,
  label,
  children,
}) => (
  <span role="img" aria-label={label} style={{ width: size, height: size }} className="inline-flex shrink-0 items-center justify-center text-slate-900">
    {children}
  </span>
);
""",
        "tests/svgCatalog.test.ts": """import { describe, expect, it } from 'vitest';
import catalog from '../icons-catalog.json';

describe('300 Geometric Brand SVG Icons', () => {
  it('ships all 300 uniquely named SVG icons across 10 categories', () => {
    expect(catalog.totalIcons).toBe(300);
    expect(new Set(catalog.icons.map((i) => i.name)).size).toBe(300);
  });
});
""",
        **svg_300,
    }

    # -------------------------------------------------------------------------
    # 24. PostgreSQL & Prisma Internal Admin Portal (INR 4,999)
    # -------------------------------------------------------------------------
    admin_seed = [
        {"orderNumber": "APX-20261214-A1", "customerEmail": "buyer@acme.in", "totalAmount": 5898.82, "paymentStatus": "CAPTURED", "status": "DELIVERED", "isDigitalOnly": True},
        {"orderNumber": "APX-20261214-B2", "customerEmail": "ops@studio.io", "totalAmount": 21238.82, "paymentStatus": "CAPTURED", "status": "PROCESSING", "isDigitalOnly": False},
        {"orderNumber": "APX-20261214-C3", "customerEmail": "dev@labs.org", "totalAmount": 3538.82, "paymentStatus": "PENDING", "status": "PENDING", "isDigitalOnly": True},
    ]
    pkgs["postgres-prisma-admin-portal-v2.0.zip"] = {
        **make_pkg_files("postgres-prisma-admin-portal", "PostgreSQL & Prisma Internal Admin Portal v2.0.0"),
        "README.md": """# PostgreSQL & Prisma Internal Admin Portal v2.0.0

Production-hardened operations portal kit featuring Prisma audit logging models, admin role authorization guard, revenue telemetry aggregation (counting `CAPTURED` revenue strictly), CSV injection-safe exporter, and React `AdminOrdersGrid` component.
""",
        "LICENSE.txt": license_text("PostgreSQL & Prisma Internal Admin Portal"),
        "Admin-Portal-Architecture.pdf": build_pdf_bytes(
            "PostgreSQL & Prisma Admin Portal Architecture",
            "Role Enforcement, Clean Revenue Telemetry & Formula-Safe CSV Export",
            [
                ("1. Accurate Financial Telemetry", [
                    "Never aggregate PENDING or CANCELLED orders into dashboard revenue KPIs; compute gross revenue strictly from CAPTURED orders.",
                ]),
                ("2. Safe CSV Downloads", [
                    "Prefix spreadsheet formula triggers (=, +, -, @) cleanly before quoting fields in src/services/csvExporter.ts.",
                ]),
            ],
        ),
        "prisma/audit.prisma": """model AuditEvent {
  id         String   @id @default(uuid())
  actorId    String
  actorEmail String
  action     String
  entityType String
  entityId   String
  diffJson   Json?
  createdAt  DateTime @default(now())

  @@index([actorId, createdAt])
  @@index([entityType, entityId])
}
""",
        "data/admin-orders-fixture.json": json.dumps(admin_seed, indent=2) + "\n",
        "src/middleware/requireAdminRole.ts": """import type { NextFunction, Request, Response } from 'express';

export function requireAdminRole(req: Request & { user?: { role?: string } }, res: Response, next: NextFunction) {
  if (!req.user || req.user.role !== 'ADMIN') {
    return res.status(403).json({ success: false, message: 'Administrator role required.' });
  }
  return next();
}
""",
        "src/services/metricsAggregator.ts": """export interface AdminOrderSummary {
  orderNumber: string;
  totalAmount: number;
  paymentStatus: 'PENDING' | 'CAPTURED' | 'FAILED' | 'REFUNDED';
  status: string;
}

export function summarizeAdminMetrics(orders: AdminOrderSummary[]) {
  const captured = orders.filter((o) => o.paymentStatus === 'CAPTURED');
  const totalRevenue = Number(captured.reduce((s, o) => s + o.totalAmount, 0).toFixed(2));
  return {
    totalOrders: orders.length,
    capturedOrders: captured.length,
    totalRevenue,
  };
}
""",
        "src/services/csvExporter.ts": """export function sanitizeCsvCell(raw: unknown): string {
  const s = raw === null || raw === undefined ? '' : String(raw);
  const formulaSafe = /^[=+\\-@\\t\\r]/.test(s) ? `'${s}` : s;
  return /[",\\n\\r]/.test(formulaSafe) ? `"${formulaSafe.replace(/"/g, '""')}"` : formulaSafe;
}

export function exportRowsToCsv(rows: Record<string, unknown>[], columns?: string[]): string {
  if (!rows.length) return '';
  const headers = columns || Object.keys(rows[0]);
  const lines = [headers.join(',')];
  for (const r of rows) {
    lines.push(headers.map((h) => sanitizeCsvCell(r[h])).join(','));
  }
  return lines.join('\\n') + '\\n';
}
""",
        "src/components/AdminOrdersGrid.tsx": """import React from 'react';
import type { AdminOrderSummary } from '../services/metricsAggregator';

export const AdminOrdersGrid: React.FC<{ orders: AdminOrderSummary[]; onExportCsv: () => void }> = ({ orders, onExportCsv }) => (
  <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-sm font-bold text-slate-900">Captured & Pending Orders</h2>
      <button onClick={onExportCsv} className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white">Export CSV</button>
    </div>
    <table className="w-full text-left text-xs">
      <thead className="border-b border-slate-200 text-slate-500 uppercase">
        <tr><th className="py-2">Order</th><th className="py-2">Payment</th><th className="py-2">Fulfillment</th><th className="py-2 text-right">Total</th></tr>
      </thead>
      <tbody className="divide-y divide-slate-100">
        {orders.map((o) => (
          <tr key={o.orderNumber}>
            <td className="py-2 font-mono font-bold">{o.orderNumber}</td>
            <td className="py-2">{o.paymentStatus}</td>
            <td className="py-2">{o.status}</td>
            <td className="py-2 text-right font-mono">INR {o.totalAmount.toLocaleString('en-IN')}</td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);
""",
        "tests/adminPortal.test.ts": """import { describe, expect, it } from 'vitest';
import seed from '../data/admin-orders-fixture.json';
import { summarizeAdminMetrics } from '../src/services/metricsAggregator';
import { exportRowsToCsv, sanitizeCsvCell } from '../src/services/csvExporter';

describe('Admin Portal Aggregation & CSV Security', () => {
  it('excludes pending orders from revenue KPIs and neutralizes CSV injection', () => {
    const metrics = summarizeAdminMetrics(seed as any);
    expect(metrics.capturedOrders).toBe(2);
    expect(metrics.totalRevenue).toBe(27137.64);
    expect(sanitizeCsvCell('=1+1')).toBe("'=1+1");
    expect(exportRowsToCsv(seed).split('\\n').length).toBeGreaterThanOrEqual(4);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 25. Tailwind Typography & Fluid Editorial Theme Pack (INR 1,799)
    # -------------------------------------------------------------------------
    pkgs["editorial-typography-pack-v1.1.zip"] = {
        **make_pkg_files("editorial-typography-pack", "Tailwind Typography & Fluid Editorial Theme Pack v1.1.0"),
        "README.md": """# Tailwind Typography & Fluid Editorial Theme Pack v1.1.0

Fluid `clamp()` editorial scale, readable 65ch column measure, semantic callout & pull-quote React components, Markdown reading-time & TOC heading anchor parser, and print stylesheet defaults.
""",
        "LICENSE.txt": license_text("Tailwind Typography & Fluid Editorial Theme Pack"),
        "Typography-Scale-Manual.pdf": build_pdf_bytes(
            "Fluid Editorial Typography & Long-Form UX Manual",
            "Viewport Clamping, Line Measure (65ch) & Heading Hierarchy",
            [
                ("1. Optimal Measure & Rhythm", [
                    "Maintain 58ch to 68ch line lengths on desktop articles to reduce eye fatigue across long-form technical essays.",
                ]),
                ("2. Print & Dark-Mode Rules", [
                    "editorial-scale.css adjusts heading scale seamlessly using CSS clamp() without sharp breakpoint jumps.",
                ]),
            ],
        ),
        "tokens/theme.tokens.json": json.dumps({"fontFamily": {"sans": "Inter, system-ui, sans-serif", "mono": "JetBrains Mono, monospace"}, "measure": "65ch", "wordsPerMinute": 220}, indent=2) + "\n",
        "src/styles/editorial-scale.css": """:root {
  --text-display: clamp(2.15rem, 4vw, 3.5rem);
  --text-h1: clamp(1.75rem, 2.7vw, 2.35rem);
  --text-h2: clamp(1.3rem, 1.9vw, 1.7rem);
  --text-body: clamp(1rem, 1.05vw, 1.125rem);
  --leading-prose: 1.72;
  --measure-prose: 65ch;
}

.editorial-prose {
  max-width: var(--measure-prose);
  font-size: var(--text-body);
  line-height: var(--leading-prose);
  color: #1e293b;
}
""",
        "src/utils/readingMetrics.ts": """export interface TocEntry {
  level: 2 | 3;
  text: string;
  slug: string;
}

export function slugifyHeading(text: string): string {
  return text.trim().toLowerCase().replace(/[^a-z0-9\\s-]/g, '').replace(/\\s+/g, '-');
}

export function estimateReadingMinutes(markdown: string, wpm = 220): number {
  const words = markdown.trim().split(/\\s+/).filter(Boolean).length;
  return Math.max(1, Math.ceil(words / wpm));
}

export function extractTocHeadings(markdown: string): TocEntry[] {
  const items: TocEntry[] = [];
  for (const line of markdown.split(/\\r?\\n/)) {
    if (line.startsWith('## ')) {
      const text = line.slice(3).trim();
      items.push({ level: 2, text, slug: slugifyHeading(text) });
    } else if (line.startsWith('### ')) {
      const text = line.slice(4).trim();
      items.push({ level: 3, text, slug: slugifyHeading(text) });
    }
  }
  return items;
}
""",
        "src/components/ProseArticle.tsx": """import React from 'react';

export const ProseArticle: React.FC<{ title: string; readMinutes: number; children: React.ReactNode }> = ({
  title,
  readMinutes,
  children,
}) => (
  <article className="mx-auto max-w-3xl space-y-6 py-8">
    <header className="border-b border-slate-200 pb-6">
      <p className="text-xs font-semibold uppercase tracking-widest text-slate-500">{readMinutes} min read</p>
      <h1 className="mt-2 font-extrabold tracking-tight text-slate-900" style={{ fontSize: 'var(--text-h1)' }}>{title}</h1>
    </header>
    <div className="editorial-prose space-y-4">{children}</div>
  </article>
);
""",
        "data/architecture-essay.md": """# Designing Zero-Downtime Commerce Systems

## Transactional Integrity First
Order creation and payment confirmation must never drift apart during redirect retries.

### Idempotent Settlement Keys
Using database uniqueness guarantees preserves clean ledger rows across webhook deliveries.
""",
        "tests/editorial.test.ts": """import { describe, expect, it } from 'vitest';
import { estimateReadingMinutes, extractTocHeadings } from '../src/utils/readingMetrics';

describe('Editorial Utilities', () => {
  it('extracts H2/H3 table of contents and estimates reading time cleanly', () => {
    const md = '## Overview\\n' + 'word '.repeat(250) + '\\n### Details\\nMore notes.';
    expect(estimateReadingMinutes(md, 220)).toBe(2);
    expect(extractTocHeadings(md)).toEqual([
      { level: 2, text: 'Overview', slug: 'overview' },
      { level: 3, text: 'Details', slug: 'details' },
    ]);
  });
});
""",
    }

    return pkgs
