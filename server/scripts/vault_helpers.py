"""Shared PDF, package scaffold, 3D LUT, and PCM WAV synthesis utilities for ApexStore digital vault."""

import io
import json
import math
import struct
import textwrap


def make_pkg_files(
    name: str,
    title: str,
    deps: dict[str, str] | None = None,
    dev_deps: dict[str, str] | None = None,
    extra_scripts: dict[str, str] | None = None,
) -> dict[str, str]:
    """Build standard package.json and tsconfig.json scaffolding."""
    scripts = {"typecheck": "tsc --noEmit", "test": "vitest run"}
    if extra_scripts:
        scripts.update(extra_scripts)

    pkg = {
        "name": name,
        "version": "2.0.0",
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


def license_text(product_title: str, scope: str = "Commercial Single/Team Use (Up to 12 Months Updates)") -> str:
    return f"""APEXSTORE COMMERCIAL DIGITAL LICENSE
====================================
Product: {product_title}
License Scope: {scope}

Permitted Use:
- Use in unlimited personal or client web/mobile/backend applications depending on purchased tier.
- Modify source code, schemas, tokens, media assets, and documentation for internal or client delivery.

Restrictions:
- Do not redistribute, resell, sub-license, or publish the raw archive on template marketplaces.
- All intellectual property belongs to ApexDigital Studio / respective original authors.
"""


def build_pdf_bytes(title: str, subtitle: str, sections: list[tuple[str, list[str]]]) -> bytes:
    """Create a multi-page PDF 1.4 document with wrapped Helvetica typography."""
    lines: list[tuple[str, int, str]] = [
        ("F2", 18, title),
        ("F1", 10, subtitle),
        ("F1", 9, "ApexDigital Studio | Commercial Verified Digital Edition"),
        ("F1", 9, "-" * 84),
    ]
    for heading, body_lines in sections:
        lines.append(("F2", 12, ""))
        lines.append(("F2", 12, heading))
        for raw_line in body_lines:
            wrapped = textwrap.wrap(raw_line, width=84) or [""]
            for w in wrapped:
                lines.append(("F1", 10, w))

    page_chunks: list[list[tuple[str, int, str]]] = []
    current: list[tuple[str, int, str]] = []
    for item in lines:
        current.append(item)
        if len(current) >= 44:
            page_chunks.append(current)
            current = []
    if current:
        page_chunks.append(current)

    def esc(text: str) -> str:
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    pages_content: list[str] = []
    for idx, chunk in enumerate(page_chunks, start=1):
        stream_ops = ["BT"]
        y = 752
        for font, size, text in chunk:
            stream_ops.append(f"/{font} {size} Tf")
            stream_ops.append(f"1 0 0 1 52 {y} Tm")
            stream_ops.append(f"({esc(text)}) Tj")
            y -= max(14, size + 4)
        stream_ops.append(
            f"/F1 9 Tf 1 0 0 1 52 34 Tm (ApexStore Commercial Edition - Page {idx} of {len(page_chunks)}) Tj"
        )
        stream_ops.append("ET")
        pages_content.append("\n".join(stream_ops))

    num_pages = len(pages_content)
    page_obj_ids = [5 + i * 2 for i in range(num_pages)]
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{' '.join(f'{pid} 0 R' for pid in page_obj_ids)}] /Count {num_pages} >>".encode("ascii"),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    ]
    for i, stream_str in enumerate(pages_content):
        content_id = 6 + i * 2
        stream_bytes = stream_str.encode("latin-1", errors="replace")
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        objects.append(
            f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream"
        )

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


def build_cube_lut(
    title: str,
    r_shift: float = 0.0,
    g_shift: float = 0.0,
    b_shift: float = 0.0,
    contrast: float = 1.08,
    gamma: float = 1.0,
    sat: float = 1.05,
) -> str:
    """Generate a valid 17x17x17 3D LUT .cube file compatible with DaVinci Resolve, Premiere Pro & FCPX."""
    lines = [
        f'TITLE "{title}"',
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        "LUT_3D_SIZE 17",
        "",
    ]
    size = 17
    for b_i in range(size):
        b = b_i / (size - 1)
        for g_i in range(size):
            g = g_i / (size - 1)
            for r_i in range(size):
                r = r_i / (size - 1)
                rg = pow(max(0.0, min(1.0, r)), gamma)
                gg = pow(max(0.0, min(1.0, g)), gamma)
                bg = pow(max(0.0, min(1.0, b)), gamma)
                luma = 0.2126 * rg + 0.7152 * gg + 0.0722 * bg
                rs = luma + (rg - luma) * sat
                gs = luma + (gg - luma) * sat
                bs = luma + (bg - luma) * sat
                rc = max(0.0, min(1.0, (rs - 0.5) * contrast + 0.5 + r_shift))
                gc = max(0.0, min(1.0, (gs - 0.5) * contrast + 0.5 + g_shift))
                bc = max(0.0, min(1.0, (bs - 0.5) * contrast + 0.5 + b_shift))
                lines.append(f"{rc:.6f} {gc:.6f} {bc:.6f}")
    return "\n".join(lines) + "\n"


def build_wav_bytes(freq_hz: float, duration_ms: int = 180, amplitude: float = 0.35) -> bytes:
    """Synthesize a clean 16-bit PCM mono WAV audio cue."""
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
        b"RIFF", 36 + data_size, b"WAVE", b"fmt ", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16, b"data", data_size,
    )
    return header + bytes(frames)
