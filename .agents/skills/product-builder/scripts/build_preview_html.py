#!/usr/bin/env python3
"""Bundle a static site directory into a single self-contained HTML preview.

Reads ``<site_dir>/index.html``, inlines local stylesheets, scripts, and local
images as compact base64 data URIs (WebP for raster assets via Pillow when
available, or original MIME fallback), and strips only ``<meta http-equiv=
"Content-Security-Policy">`` from the preview copy so inline styles, scripts,
and ``data:`` images always render reliably inside remote Antigravity artifact
viewers while leaving ``workspace/<slug>/site/`` strictly CSP-pure.
"""

from __future__ import annotations

import argparse
import base64
import io
import mimetypes
import re
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover - optional optimization fallback
    Image = None

EXTERNAL_SCHEME_RE = re.compile(r"^(?:https?:|data:|mailto:|tel:|#|//)", re.IGNORECASE)
LINK_CSS_RE = re.compile(
    r"<link\b[^>]*\brel=[\"']stylesheet[\"'][^>]*\bhref=[\"']([^\"']+)[\"'][^>]*>"
    r"|<link\b[^>]*\bhref=[\"']([^\"']+)[\"'][^>]*\brel=[\"']stylesheet[\"'][^>]*>",
    re.IGNORECASE,
)
SCRIPT_SRC_RE = re.compile(
    r"<script\b([^>]*?)\bsrc=[\"']([^\"']+)[\"']([^>]*)>\s*</script>",
    re.IGNORECASE,
)
ASSET_ATTR_RE = re.compile(
    r"(\b(?:src|href)=[\"'])([^\"']+\.(?:png|jpe?g|webp|gif|svg|ico))([\"'])",
    re.IGNORECASE,
)
CSS_URL_RE = re.compile(
    r"(url\(\s*[\"']?)([^)\"']+\.(?:png|jpe?g|webp|gif|svg))([\"']?\s*\))",
    re.IGNORECASE,
)
META_CSP_RE = re.compile(
    r"\s*<meta\b[^>]*http-equiv=[\"']Content-Security-Policy[\"'][^>]*>\s*",
    re.IGNORECASE,
)


def encode_asset(asset_path: Path, max_dim: int, webp_quality: int) -> str:
    suffix = asset_path.suffix.lower()
    raw = asset_path.read_bytes()

    if suffix == ".svg":
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:image/svg+xml;base64,{b64}"

    if Image is not None and suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        with Image.open(io.BytesIO(raw)) as im:
            has_alpha = im.mode in {"RGBA", "LA"} or (
                im.mode == "P" and "transparency" in im.info
            )
            converted = im.convert("RGBA" if has_alpha else "RGB")
            if max(converted.size) > max_dim:
                converted.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            converted.save(buf, format="WEBP", quality=webp_quality, method=6)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:image/webp;base64,{b64}"

    mime, _ = mimetypes.guess_type(str(asset_path))
    mime = mime or "application/octet-stream"
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def inline_site(site_dir: Path, max_dim: int = 1280, webp_quality: int = 80) -> str:
    index_path = site_dir / "index.html"
    if not index_path.is_file():
        raise FileNotFoundError(f"Missing {index_path}")

    html = index_path.read_text(encoding="utf-8")
    asset_cache: dict[Path, str] = {}

    def get_data_uri(rel_ref: str, base_dir: Path) -> str | None:
        if EXTERNAL_SCHEME_RE.match(rel_ref.strip()):
            return None
        resolved = (base_dir / rel_ref).resolve()
        try:
            resolved.relative_to(site_dir.resolve())
        except ValueError:
            return None
        if not resolved.is_file():
            raise FileNotFoundError(f"Referenced local asset not found: {resolved}")
        if resolved not in asset_cache:
            asset_cache[resolved] = encode_asset(resolved, max_dim=max_dim, webp_quality=webp_quality)
        return asset_cache[resolved]

    def replace_css_urls(css_text: str, css_dir: Path) -> str:
        def _sub(match: re.Match[str]) -> str:
            uri = get_data_uri(match.group(2), css_dir)
            return f"{match.group(1)}{uri}{match.group(3)}" if uri else match.group(0)

        return CSS_URL_RE.sub(_sub, css_text)

    # 1. Strip preview-blocking <meta> CSP (production site/ remains strictly CSP-pure)
    html = META_CSP_RE.sub("\n", html)

    # 2. Inline local stylesheets
    def _sub_css(match: re.Match[str]) -> str:
        href = match.group(1) or match.group(2)
        if not href or EXTERNAL_SCHEME_RE.match(href.strip()):
            return match.group(0)
        css_path = (site_dir / href).resolve()
        css_text = css_path.read_text(encoding="utf-8")
        css_text = replace_css_urls(css_text, css_path.parent)
        return f"<style>\n{css_text}\n</style>"

    html = LINK_CSS_RE.sub(_sub_css, html)

    # 3. Inline local scripts (collect deferred scripts cleanly at end of <body>)
    deferred_scripts: list[str] = []

    def _sub_script(match: re.Match[str]) -> str:
        before, src, after = match.group(1), match.group(2), match.group(3)
        if EXTERNAL_SCHEME_RE.match(src.strip()):
            return match.group(0)
        js_path = (site_dir / src).resolve()
        js_text = js_path.read_text(encoding="utf-8").replace("</script>", "<\\/script>")
        attrs = f"{before} {after}".lower()
        if "defer" in attrs:
            deferred_scripts.append(f"<script>\n{js_text}\n</script>")
            return ""
        return f"<script>\n{js_text}\n</script>"

    html = SCRIPT_SRC_RE.sub(_sub_script, html)
    if deferred_scripts:
        joined = "\n".join(deferred_scripts)
        if "</body>" in html:
            html = html.replace("</body>", f"{joined}\n</body>", 1)
        else:
            html += f"\n{joined}\n"

    # 4. Inline local raster/SVG assets in HTML attributes
    def _sub_asset(match: re.Match[str]) -> str:
        uri = get_data_uri(match.group(2), site_dir)
        return f"{match.group(1)}{uri}{match.group(3)}" if uri else match.group(0)

    html = ASSET_ATTR_RE.sub(_sub_asset, html)
    return html


def verify_self_contained(html: str) -> list[str]:
    issues: list[str] = []
    for m in LINK_CSS_RE.finditer(html):
        href = m.group(1) or m.group(2)
        if href and not EXTERNAL_SCHEME_RE.match(href.strip()):
            issues.append(f"Un-inlined stylesheet: {href}")
    for m in SCRIPT_SRC_RE.finditer(html):
        src = m.group(2)
        if src and not EXTERNAL_SCHEME_RE.match(src.strip()):
            issues.append(f"Un-inlined script: {src}")
    for m in ASSET_ATTR_RE.finditer(html):
        ref = m.group(2)
        if ref and not EXTERNAL_SCHEME_RE.match(ref.strip()):
            issues.append(f"Un-inlined image/asset: {ref}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a self-contained single-file HTML preview from a static site."
    )
    parser.add_argument("site_dir", type=Path, help="Path to workspace/<slug>/site directory")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output .html path")
    parser.add_argument("--max-dim", type=int, default=1280, help="Max pixel dimension for raster assets (default: 1280)")
    parser.add_argument("--quality", type=int, default=80, help="WebP quality 1-100 (default: 80)")
    args = parser.parse_args()

    bundled = inline_site(args.site_dir, max_dim=args.max_dim, webp_quality=args.quality)
    issues = verify_self_contained(bundled)
    if issues:
        for item in issues:
            print(f"ERROR: {item}", file=sys.stderr)
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(bundled, encoding="utf-8")
    print(f"OK: wrote self-contained preview {args.output} ({len(bundled):,} chars, 0 unresolved assets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
