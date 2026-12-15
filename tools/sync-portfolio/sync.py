#!/usr/bin/env python3
"""Sincroniza el catálogo público hiperlocalizado de JarmSoft de forma autónoma (Google Play y/o PlayASO)."""

from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import io
import json
import os
import re
import shutil
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
PLAYASO_DB = (
    Path(os.environ["PLAYASO_DB"])
    if os.environ.get("PLAYASO_DB")
    else REPO_ROOT.parent / "PlayASO" / "data" / "playaso.db"
)
OVERRIDES_PATH = Path(__file__).resolve().parent / "overrides.json"
OUT_JSON = REPO_ROOT / "data" / "apps.json"
INDEX_HTML = REPO_ROOT / "index.html"
ASSETS_APPS_DIR = REPO_ROOT / "assets" / "apps"
OG_COVER_PATH = REPO_ROOT / "assets" / "brand" / "og-cover.png"

TARGET_LOCALES: dict[str, list[str]] = {
    "es-ES": ["es-ES", "es-419", "es-US"],
    "es-419": ["es-419", "es-US", "es-ES"],
    "en-US": ["en-US", "en-GB", "en-IN"],
    "en-GB": ["en-GB", "en-US", "en-IN"],
    "en-IN": ["en-IN", "en-GB", "en-US"],
    "fr-FR": ["fr-FR", "fr-CA"],
    "de-DE": ["de-DE"],
    "pt-BR": ["pt-BR", "pt-PT"],
    "pt-PT": ["pt-PT", "pt-BR"],
    "it-IT": ["it-IT"],
}

PLAY_LOCALE_PARAMS: dict[str, tuple[str, str]] = {
    "es-ES": ("es_ES", "ES"),
    "es-419": ("es_419", "MX"),
    "en-US": ("en_US", "US"),
    "en-GB": ("en_GB", "GB"),
    "en-IN": ("en_IN", "IN"),
    "fr-FR": ("fr_FR", "FR"),
    "de-DE": ("de_DE", "DE"),
    "pt-BR": ("pt_BR", "BR"),
    "pt-PT": ("pt_PT", "PT"),
    "it-IT": ("it_IT", "IT"),
}

ANDROID_ICON_FOLDERS: dict[str, list[str]] = {
    "es-ES": ["mipmap-es-rES-xxxhdpi", "mipmap-es-rES-xxhdpi"],
    "es-419": ["mipmap-es-rMX-xxxhdpi", "mipmap-es-r419-xxxhdpi", "mipmap-es-xxxhdpi", "mipmap-es-xxhdpi"],
    "en-US": ["mipmap-en-rUS-xxxhdpi", "mipmap-en-xxxhdpi", "mipmap-en-xxhdpi"],
    "en-GB": ["mipmap-en-rGB-xxxhdpi", "mipmap-en-xxxhdpi", "mipmap-en-xxhdpi"],
    "en-IN": ["mipmap-en-rIN-xxxhdpi", "mipmap-en-xxxhdpi", "mipmap-en-xxhdpi"],
    "fr-FR": ["mipmap-fr-rFR-xxxhdpi", "mipmap-fr-xxxhdpi", "mipmap-fr-xxhdpi"],
    "de-DE": ["mipmap-de-rDE-xxxhdpi", "mipmap-de-xxxhdpi", "mipmap-de-xxhdpi"],
    "pt-BR": ["mipmap-pt-rBR-xxxhdpi", "mipmap-pt-xxxhdpi", "mipmap-pt-xxhdpi"],
    "pt-PT": ["mipmap-pt-rPT-xxxhdpi", "mipmap-pt-xxxhdpi", "mipmap-pt-xxhdpi"],
    "it-IT": ["mipmap-it-rIT-xxxhdpi", "mipmap-it-xxxhdpi", "mipmap-it-xxhdpi"],
}

CATEGORY_ACCENTS: dict[str, str] = {
    "games": "#7C3AED",
    "health": "#0D9488",
    "finance": "#2563EB",
    "guides": "#16A34A",
    "productivity": "#4F46E5",
    "utilities": "#0284C7",
}

DECORATION_RE = re.compile(r"^[━─═_*~\-=\s]{3,}$")
BULLET_RE = re.compile(r"^(?:[•●▪▫▸▹►✓✔✅★☆◆◇➤➔➜\-*]+|\d+[.)])\s*")
EMOJI_PREFIX_RE = re.compile(r"^[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\s]+")
SPACE_RE = re.compile(r"\s+")
LD_JSON_RE = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.S)
DESC_DIV_RE = re.compile(r'data-g-id="description"[^>]*>(.*?)</div>', re.S)
IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I)
ATTR_SRC_RE = re.compile(r'\bsrc="(https://play-lh\.googleusercontent\.com/[^"]+)"', re.I)
ATTR_ALT_RE = re.compile(r'\balt="([^"]*)"', re.I)
SHOT_ALT_RE = re.compile(r"Screenshot|Captura|Capture|Bildschirmfoto|Schermata|Imagem", re.I)
NOSCRIPT_BLOCK_RE = re.compile(
    r"(<!-- NOSCRIPT_APPS_START -->)(.*?)(<!-- NOSCRIPT_APPS_END -->)",
    re.S,
)


def load_overrides() -> dict[str, Any]:
    if OVERRIDES_PATH.exists():
        return json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
    return {
        "developer": {"name": "JarmSoft", "email": "jarmsoft@gmail.com", "devId": "7895326224582492458"},
        "packages": {},
    }


ALLOWED_HOSTS = ("play.google.com", "play-lh.googleusercontent.com", "lh3.googleusercontent.com")
MAX_DOWNLOAD_BYTES = 15 * 1024 * 1024


def validate_https_url(url: str) -> None:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"URL no permitida: {url}")
    host = (parsed.hostname or "").lower()
    if not any(host == h or host.endswith(f".{h}") for h in ALLOWED_HOSTS):
        raise ValueError(f"Dominio externo no permitido: {host}")


def fetch_url_bytes(url: str, timeout: float = 12.0, retries: int = 3) -> bytes:
    validate_https_url(url)
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read(MAX_DOWNLOAD_BYTES + 1)
                if len(data) > MAX_DOWNLOAD_BYTES:
                    raise ValueError(f"Respuesta demasiado grande (> {MAX_DOWNLOAD_BYTES} bytes)")
                return data
        except Exception as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(2.0)
    raise RuntimeError(f"Error al descargar {url}: {last_err}")


def fetch_text(url: str, timeout: float = 12.0, retries: int = 3) -> str:
    return fetch_url_bytes(url, timeout=timeout, retries=retries).decode("utf-8", "ignore")


def is_play_public(package: str, timeout: float = 6.0) -> bool:
    url = f"https://play.google.com/store/apps/details?id={package}"
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status == 200
        except urllib.error.HTTPError as exc:
            if exc.code == 405 and method == "HEAD":
                continue
            return False
        except Exception:
            return False
    return False


def discover_play_packages(dev_id: str) -> list[str]:
    url = f"https://play.google.com/store/apps/dev?id={dev_id}&hl=en_US&gl=US"
    body = fetch_text(url, timeout=14.0, retries=3)
    found = re.findall(r"/store/apps/details\?id=([a-zA-Z0-9_.]+)", body)
    pkgs = sorted({p for p in found if p.startswith("com.jarmsoft.")})
    return pkgs


def map_play_category(play_cat: str | None) -> str:
    if not play_cat:
        return "utilities"
    c = play_cat.upper()
    if c.startswith("GAME"):
        return "games"
    if any(k in c for k in ("HEALTH", "FITNESS", "SPORTS", "MEDICAL")):
        return "health"
    if any(k in c for k in ("FINANCE", "BUSINESS")):
        return "finance"
    if any(k in c for k in ("BOOKS", "EDUCATION", "ENTERTAINMENT")):
        return "guides"
    if "PRODUCTIVITY" in c:
        return "productivity"
    return "utilities"


def auto_slug(package: str) -> str:
    raw = package.split(".")[-1].lower()
    return re.sub(r"[^a-z0-9_-]", "", raw) or "app"


def resolve_legal_paths(slug: str, meta: dict[str, Any]) -> tuple[str, str | None]:
    privacy = meta.get("privacy")
    if not privacy or not (REPO_ROOT / privacy).exists():
        for cand in (f"privacy-{slug}.html", f"{slug}/privacy/index.html", f"{slug}/privacy_policy.html"):
            if (REPO_ROOT / cand).exists():
                privacy = cand
                break
        else:
            privacy = "privacy.html"

    terms = meta.get("terms")
    if terms and not (REPO_ROOT / terms).exists():
        terms = None
    if terms is None:
        for cand in (f"terms-{slug}.html", f"{slug}/terms/index.html"):
            if (REPO_ROOT / cand).exists():
                terms = cand
                break
    return privacy, terms


def clean_line(text: str) -> str:
    return SPACE_RE.sub(" ", html_lib.unescape(text or "")).strip()


def truncate_sentence(text: str, max_len: int = 235) -> str:
    text = clean_line(text)
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    for sep in (". ", "! ", "? ", "; "):
        idx = cut.rfind(sep)
        if idx >= 100:
            return cut[: idx + 1].strip()
    idx = cut.rfind(" ")
    return (cut[:idx] if idx > 80 else cut).rstrip(" ,;:") + "…"


def extract_summary_and_highlights(full_description: str, short_desc: str) -> tuple[str, list[str]]:
    raw_lines = [clean_line(line) for line in (full_description or "").splitlines()]
    lines: list[str] = []
    for line in raw_lines:
        if not line or DECORATION_RE.match(line):
            continue
        if re.search(r"\s+[•●▪▫▸▹►✔✅]\s+", line):
            parts = [p.strip() for p in re.split(r"(?=\s*[•●▪▫▸▹►✔✅]\s+)", line) if p.strip()]
            lines.extend(parts)
        else:
            lines.append(line)

    summary = ""
    for line in lines:
        if BULLET_RE.match(line):
            continue
        if len(line) >= 55:
            summary = truncate_sentence(line, 235)
            break
    if not summary:
        summary = clean_line(short_desc)

    highlights: list[str] = []
    seen_lower: set[str] = set()
    for line in lines:
        is_bullet = bool(BULLET_RE.match(line))
        cleaned = BULLET_RE.sub("", line)
        cleaned = EMOJI_PREFIX_RE.sub("", cleaned).strip(" :-–—")
        if not cleaned or len(cleaned) < 16 or len(cleaned) > 130:
            continue
        low = cleaned.lower()
        if any(skip in low for skip in ("mojang", "re-logic", "not an official", "no es un producto oficial", "no es un banco", "not a bank", "disclaimer")):
            continue
        if is_bullet and low not in seen_lower:
            seen_lower.add(low)
            highlights.append(cleaned[0].upper() + cleaned[1:])
            if len(highlights) >= 4:
                break

    if len(highlights) < 3:
        for line in lines:
            cleaned = BULLET_RE.sub("", line)
            cleaned = EMOJI_PREFIX_RE.sub("", cleaned).strip(" :-–—")
            if 22 <= len(cleaned) <= 125 and cleaned != summary:
                low = cleaned.lower()
                if low not in seen_lower:
                    seen_lower.add(low)
                    highlights.append(cleaned[0].upper() + cleaned[1:])
                    if len(highlights) >= 4:
                        break

    return summary, highlights[:4]


def encode_webp_icon(raw_bytes: bytes) -> bytes:
    with Image.open(io.BytesIO(raw_bytes)) as img:
        rgba = img.convert("RGBA").resize((192, 192), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        rgba.save(buf, format="WEBP", quality=88, method=6)
        return buf.getvalue()


def encode_webp_screenshot(raw_bytes: bytes, max_width: int = 440) -> bytes:
    with Image.open(io.BytesIO(raw_bytes)) as img:
        rgb = img.convert("RGB")
        w, h = rgb.size
        if w > max_width:
            new_h = max(1, round(h * (max_width / w)))
            rgb = rgb.resize((max_width, new_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        rgb.save(buf, format="WEBP", quality=82, method=6)
        return buf.getvalue()


def write_dedup_webp(webp_bytes: bytes, slug: str, prefix: str) -> str:
    if not re.fullmatch(r"[a-z0-9_-]+", slug):
        raise ValueError(f"Slug inválido: {slug}")
    h = hashlib.sha256(webp_bytes).hexdigest()[:10]
    rel = f"assets/apps/{slug}/{prefix}-{h}.webp"
    dest = (REPO_ROOT / rel).resolve()
    if not dest.is_relative_to(ASSETS_APPS_DIR.resolve()):
        raise ValueError(f"Ruta fuera de assets/apps: {dest}")
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(webp_bytes)
    return rel


def normalize_play_img_url(url: str, size_suffix: str) -> str:
    base = url.split("=")[0]
    return f"{base}={size_suffix}"


def fetch_play_locale(package: str, hl: str, gl: str) -> dict[str, Any] | None:
    url = f"https://play.google.com/store/apps/details?id={package}&hl={hl}&gl={gl}"
    try:
        page = fetch_text(url, timeout=12.0, retries=2)
    except Exception:
        return None

    ld_match = LD_JSON_RE.search(page)
    if not ld_match:
        return None
    try:
        ld = json.loads(ld_match.group(1))
    except Exception:
        return None

    title = clean_line(ld.get("name") or "")
    short = clean_line(ld.get("description") or "")
    play_cat = ld.get("applicationCategory")
    icon_url = ld.get("image") or ""
    if icon_url:
        icon_url = normalize_play_img_url(icon_url, "s256")

    rating_val: float | None = None
    agg = ld.get("aggregateRating")
    if isinstance(agg, dict):
        rv = agg.get("ratingValue")
        try:
            num = float(rv)
            if num >= 4.0:
                rating_val = round(num, 1)
        except Exception:
            pass

    desc_m = DESC_DIV_RE.search(page)
    full_desc = ""
    if desc_m:
        raw_desc = re.sub(r"<br\s*/?>", "\n", desc_m.group(1), flags=re.I)
        full_desc = html_lib.unescape(re.sub(r"<[^>]+>", "", raw_desc))

    shot_urls: list[str] = []
    seen_bases: set[str] = set()
    for tag in IMG_TAG_RE.findall(page):
        alt_m = ATTR_ALT_RE.search(tag)
        src_m = ATTR_SRC_RE.search(tag)
        if not src_m or not alt_m:
            continue
        if not SHOT_ALT_RE.search(alt_m.group(1)):
            continue
        norm = normalize_play_img_url(src_m.group(1), "w640")
        base = norm.split("=")[0]
        if base not in seen_bases:
            seen_bases.add(base)
            shot_urls.append(norm)
            if len(shot_urls) >= 4:
                break

    summary, highlights = extract_summary_and_highlights(full_desc, short)
    return {
        "title": title,
        "short": short,
        "summary": summary,
        "highlights": highlights,
        "playCategory": play_cat,
        "rating": rating_val,
        "iconUrl": icon_url,
        "shotUrls": shot_urls,
    }


def load_image_states_map(cur: sqlite3.Cursor, package: str, image_type: str) -> dict[str, list[str]]:
    rows = cur.execute(
        "SELECT language, items_json FROM image_states WHERE package=? AND image_type=?",
        (package, image_type),
    ).fetchall()
    result: dict[str, list[str]] = {}
    for r in rows:
        items = json.loads(r["items_json"] or "[]")
        shas = [
            it.get("sha256") if isinstance(it, dict) else it
            for it in items
        ]
        clean = [s for s in shas if isinstance(s, str) and s]
        if clean:
            result[r["language"]] = clean
    return result


def pick_from_map(by_lang: dict[str, list[str]], priority: list[str]) -> list[str]:
    for lang in priority:
        if lang in by_lang:
            return by_lang[lang]
    return next(iter(by_lang.values()), [])


def find_local_android_icon(project_path: str | None, locale_key: str) -> bytes | None:
    if not project_path:
        return None
    res_dir = Path(project_path) / "android" / "app" / "src" / "main" / "res"
    if not res_dir.exists():
        return None
    for folder in ANDROID_ICON_FOLDERS.get(locale_key, []):
        candidate = res_dir / folder / "ic_launcher.png"
        if candidate.exists():
            return candidate.read_bytes()
    return None


def generate_og_cover(apps_data: list[dict[str, Any]]) -> None:
    OG_COVER_PATH.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1200, 630
    img = Image.new("RGBA", (w, h), (15, 23, 42, 255))
    draw = ImageDraw.Draw(img)

    for y in range(h):
        t = y / h
        r = int(15 + (24 - 15) * t)
        g = int(23 + (33 - 23) * t)
        b = int(42 + (61 - 42) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b, 255))

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((-120, -180, 680, 520), fill=(37, 99, 235, 55))
    gdraw.ellipse((620, 140, 1340, 820), fill=(79, 70, 229, 45))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    badge_x, badge_y, badge_s = 88, 84, 82
    draw.rounded_rectangle(
        [badge_x, badge_y, badge_x + badge_s, badge_y + badge_s],
        radius=22,
        fill=(37, 99, 235, 255),
    )
    draw.line([(badge_x + 49, badge_y + 22), (badge_x + 49, badge_y + 47)], fill=(255, 255, 255, 255), width=8)
    draw.arc([badge_x + 22, badge_y + 33, badge_x + 49, badge_y + 60], start=0, end=165, fill=(255, 255, 255, 255), width=8)
    draw.ellipse([badge_x + 56, badge_y + 18, badge_x + 65, badge_y + 27], fill=(147, 197, 253, 255))

    def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        candidates = (
            [
                "C:/Windows/Fonts/segoeuib.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            ]
            if bold
            else [
                "C:/Windows/Fonts/segoeui.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]
        )
        for path in candidates:
            if Path(path).exists():
                return ImageFont.truetype(path, size=size)
        return ImageFont.load_default()

    font_brand = load_font(66, bold=True)
    font_sub = load_font(30, bold=False)
    font_pill = load_font(22, bold=True)

    draw.text((192, 86), "JarmSoft", font=font_brand, fill=(248, 250, 252, 255))
    draw.text(
        (88, 198),
        "Useful, fast & thoughtfully crafted Android apps.",
        font=font_sub,
        fill=(203, 213, 225, 255),
    )

    draw.rounded_rectangle([88, 260, 420, 310], radius=25, fill=(30, 41, 59, 230), outline=(71, 85, 105, 255), width=2)
    draw.text((114, 272), f"{len(apps_data)} Apps on Google Play", font=font_pill, fill=(147, 197, 253, 255))

    # Fila inferior adaptable hasta 8 iconos visibles
    shown = apps_data[:8]
    icon_size = 110
    gap = 22
    start_x = 88
    icon_y = 418
    for idx, app in enumerate(shown):
        icon_path = REPO_ROOT / app["icon"]
        if not icon_path.exists():
            continue
        with Image.open(icon_path) as ic:
            ic_rgba = ic.convert("RGBA").resize((icon_size, icon_size), Image.Resampling.LANCZOS)
        mask = Image.new("L", (icon_size, icon_size), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.rounded_rectangle([0, 0, icon_size, icon_size], radius=26, fill=255)
        x = start_x + idx * (icon_size + gap)
        draw.rounded_rectangle(
            [x - 2, icon_y - 2, x + icon_size + 2, icon_y + icon_size + 2],
            radius=28,
            outline=(255, 255, 255, 45),
            width=2,
        )
        img.paste(ic_rgba, (x, icon_y), mask)

    img.convert("RGB").save(OG_COVER_PATH, format="PNG", optimize=True)


def update_noscript_in_index(apps_data: list[dict[str, Any]]) -> bool:
    if not INDEX_HTML.exists():
        return False
    content = INDEX_HTML.read_text(encoding="utf-8")
    m = NOSCRIPT_BLOCK_RE.search(content)
    if not m:
        return False

    lines = ["\n          <ul>"]
    for app in apps_data:
        loc = app["locales"].get("es-ES") or app["locales"].get("en-US") or next(iter(app["locales"].values()))
        title = html_lib.escape(loc["title"])
        pkg = html_lib.escape(app["package"])
        priv = html_lib.escape(app["privacy"])
        lines.append(
            f'            <li><a href="https://play.google.com/store/apps/details?id={pkg}">{title}</a> — <a href="{priv}">Privacidad</a></li>'
        )
    lines.append("          </ul>\n          ")
    new_block = "\n".join(lines)
    updated = content[: m.start(2)] + new_block + content[m.end(2) :]
    if updated != content:
        INDEX_HTML.write_text(updated, encoding="utf-8")
        return True
    return False


def cleanup_app_images(slug: str, referenced_rels: set[str]) -> None:
    app_dir = ASSETS_APPS_DIR / slug
    if not app_dir.exists():
        return
    for p in app_dir.glob("*.webp"):
        rel = f"assets/apps/{slug}/{p.name}"
        if rel not in referenced_rels:
            p.unlink()


def sync(source: str = "auto", skip_http: bool = False) -> None:
    overrides = load_overrides()
    dev_cfg = overrides.get("developer", {})
    dev_id = dev_cfg.get("devId", "7895326224582492458")
    dev_url = f"https://play.google.com/store/apps/dev?id={dev_id}"
    pkg_overrides: dict[str, Any] = overrides.get("packages", {})

    effective_source = source
    if effective_source == "auto":
        effective_source = "hybrid" if PLAYASO_DB.exists() else "play"
    if effective_source == "hybrid" and not PLAYASO_DB.exists():
        effective_source = "play"

    prev_data: dict[str, Any] = {}
    prev_by_pkg: dict[str, dict[str, Any]] = {}
    if OUT_JSON.exists():
        prev_data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        prev_by_pkg = {a["package"]: a for a in prev_data.get("apps", []) if "package" in a}

    # 1. Descubrimiento de paquetes públicos
    if skip_http and effective_source == "hybrid":
        packages = sorted(prev_by_pkg.keys() or pkg_overrides.keys())
    else:
        packages = discover_play_packages(dev_id)

    prev_count = len(prev_by_pkg)
    if prev_count >= 4 and len(packages) < max(1, prev_count // 2):
        raise RuntimeError(
            f"Escudo anti-vacío activado: se esperaban ~{prev_count} apps y Google Play devolvió {len(packages)}"
        )
    if not packages:
        raise RuntimeError("No se descubrió ninguna app pública en Google Play")

    print(f"[DISCOVER] modo={effective_source} | apps={len(packages)}")

    conn: sqlite3.Connection | None = None
    cur: sqlite3.Cursor | None = None
    db_apps: dict[str, sqlite3.Row] = {}
    if effective_source == "hybrid" and PLAYASO_DB.exists():
        conn = sqlite3.connect(f"file:{PLAYASO_DB}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        for r in cur.execute("SELECT package, nombre, default_language, project_path FROM apps").fetchall():
            db_apps[r["package"]] = r

    url_webp_cache: dict[str, bytes] = {}
    result_apps: list[dict[str, Any]] = []

    try:
        for pkg in packages:
            meta = pkg_overrides.get(pkg, {})
            prev_app = prev_by_pkg.get(pkg, {})
            slug = meta.get("slug") or prev_app.get("slug") or auto_slug(pkg)
            if not re.fullmatch(r"[a-z0-9_-]+", slug):
                raise ValueError(f"Slug inválido para {pkg}: {slug}")

            db_row = db_apps.get(pkg)
            def_lang = (db_row["default_language"] if db_row else None) or "en-US"
            project_path = db_row["project_path"] if db_row else None

            # Datos de PlayASO si estamos en hybrid y la app está en playaso.db
            db_listings: dict[str, sqlite3.Row] = {}
            icons_by_lang: dict[str, list[str]] = {}
            shots_by_lang: dict[str, list[str]] = {}
            db_rating: float | None = None
            if cur is not None and db_row is not None:
                for lr in cur.execute(
                    "SELECT language, title, short_description, full_description FROM listings WHERE package=?",
                    (pkg,),
                ).fetchall():
                    db_listings[lr["language"]] = lr
                icons_by_lang = load_image_states_map(cur, pkg, "icon")
                shots_by_lang = load_image_states_map(cur, pkg, "phoneScreenshots")
                h_row = cur.execute("SELECT payload_json FROM app_health WHERE package=?", (pkg,)).fetchone()
                if h_row and h_row["payload_json"]:
                    hp = json.loads(h_row["payload_json"])
                    raw_r = hp.get("ratings", {}).get("current_total")
                    if isinstance(raw_r, (int, float)) and float(raw_r) >= 4.0:
                        db_rating = round(float(raw_r), 1)

            # En modo play (o para apps no presentes en db_apps), consultamos Google Play por perfil regional
            play_locales_cache: dict[str, dict[str, Any]] = {}
            need_play_fetch = (effective_source == "play") or (db_row is None)
            if need_play_fetch:
                for loc_key, (hl, gl) in PLAY_LOCALE_PARAMS.items():
                    fetched = fetch_play_locale(pkg, hl, gl)
                    if fetched:
                        play_locales_cache[loc_key] = fetched
                if not play_locales_cache:
                    raise RuntimeError(f"No se pudo obtener ninguna ficha pública para {pkg}")

            # Determinar categoría y textos legales
            sample_play = (
                play_locales_cache.get("en-US")
                or play_locales_cache.get("es-ES")
                or next(iter(play_locales_cache.values()), {})
            )
            category = meta.get("category") or prev_app.get("category") or map_play_category(sample_play.get("playCategory"))
            privacy, terms = resolve_legal_paths(slug, meta)
            accent = meta.get("accent") or prev_app.get("accent") or CATEGORY_ACCENTS.get(category, "#2563EB")
            order = meta.get("order") if isinstance(meta.get("order"), int) else prev_app.get("order", 100)
            aliases = meta.get("aliases") if isinstance(meta.get("aliases"), list) else prev_app.get("aliases", [])

            # Resolver icono y capturas por defecto
            referenced_rels: set[str] = set()
            default_icon_url = sample_play.get("iconUrl")
            default_icon_rel = ""
            default_shots_rel: list[str] = []

            if cur is not None and db_row is not None and icons_by_lang:
                def_ic_shas = pick_from_map(icons_by_lang, [def_lang, "en-US", "es-ES", "en-GB", "en-IN"])
                ic_u = cur.execute("SELECT url FROM image_urls WHERE sha256=?", (def_ic_shas[0],)).fetchone()
                if ic_u:
                    raw = fetch_url_bytes(ic_u["url"])
                    default_icon_rel = write_dedup_webp(encode_webp_icon(raw), slug, "icon")

                def_sh_shas = pick_from_map(shots_by_lang, [def_lang, "en-US", "es-ES", "en-GB", "en-IN"])[:4]
                for sha in def_sh_shas:
                    su = cur.execute("SELECT url FROM image_urls WHERE sha256=?", (sha,)).fetchone()
                    if su:
                        raw = fetch_url_bytes(su["url"])
                        default_shots_rel.append(write_dedup_webp(encode_webp_screenshot(raw), slug, "shot"))
            else:
                if default_icon_url:
                    if default_icon_url not in url_webp_cache:
                        url_webp_cache[default_icon_url] = encode_webp_icon(fetch_url_bytes(default_icon_url))
                    default_icon_rel = write_dedup_webp(url_webp_cache[default_icon_url], slug, "icon")
                for surl in sample_play.get("shotUrls", [])[:4]:
                    if surl not in url_webp_cache:
                        url_webp_cache[surl] = encode_webp_screenshot(fetch_url_bytes(surl))
                    default_shots_rel.append(write_dedup_webp(url_webp_cache[surl], slug, "shot"))

            if not default_icon_rel or not default_shots_rel:
                raise RuntimeError(f"Faltan imágenes por defecto para {pkg}")

            referenced_rels.add(default_icon_rel)
            referenced_rels.update(default_shots_rel)

            # Valoración
            play_rating = next((v["rating"] for v in play_locales_cache.values() if v.get("rating") is not None), None)
            rating_val = db_rating if db_rating is not None else (play_rating if play_rating is not None else prev_app.get("rating"))

            locales_out: dict[str, dict[str, Any]] = {}
            unique_icons: set[str] = {default_icon_rel}
            unique_shots: set[str] = set(default_shots_rel)

            for loc_key, candidates in TARGET_LOCALES.items():
                if cur is not None and db_row is not None and db_listings:
                    chosen = next((db_listings[c] for c in candidates if c in db_listings), None)
                    if not chosen:
                        chosen = db_listings.get(def_lang) or next(iter(db_listings.values()))
                    title = clean_line(chosen["title"] or db_row["nombre"])
                    short = clean_line(chosen["short_description"] or "")
                    summary, highlights = extract_summary_and_highlights(chosen["full_description"] or "", short)

                    play_icon_cands = [loc_key] + (["es-US"] if loc_key == "es-419" else [])
                    loc_ic_shas = next((icons_by_lang[c] for c in play_icon_cands if c in icons_by_lang), None)
                    if loc_ic_shas:
                        ic_u = cur.execute("SELECT url FROM image_urls WHERE sha256=?", (loc_ic_shas[0],)).fetchone()
                        loc_icon_rel = write_dedup_webp(encode_webp_icon(fetch_url_bytes(ic_u["url"])), slug, "icon") if ic_u else default_icon_rel
                    else:
                        local_bytes = find_local_android_icon(project_path, loc_key)
                        loc_icon_rel = write_dedup_webp(encode_webp_icon(local_bytes), slug, "icon") if local_bytes else default_icon_rel

                    loc_sh_shas = next((shots_by_lang[c] for c in candidates if c in shots_by_lang), None)
                    if loc_sh_shas:
                        loc_shots_rel = []
                        for sha in loc_sh_shas[:4]:
                            su = cur.execute("SELECT url FROM image_urls WHERE sha256=?", (sha,)).fetchone()
                            if su:
                                loc_shots_rel.append(write_dedup_webp(encode_webp_screenshot(fetch_url_bytes(su["url"])), slug, "shot"))
                        if not loc_shots_rel:
                            loc_shots_rel = default_shots_rel
                    else:
                        loc_shots_rel = default_shots_rel
                else:
                    p_loc = play_locales_cache.get(loc_key) or sample_play
                    title = p_loc["title"]
                    short = p_loc["short"]
                    summary = p_loc["summary"]
                    highlights = p_loc["highlights"]
                    # Si Google Play no expuso >= 2 highlights en este idioma, intentar con respaldo
                    if len(highlights) < 2 and len(sample_play.get("highlights", [])) >= 2:
                        highlights = sample_play["highlights"]

                    ic_url = p_loc.get("iconUrl") or default_icon_url
                    if ic_url:
                        if ic_url not in url_webp_cache:
                            url_webp_cache[ic_url] = encode_webp_icon(fetch_url_bytes(ic_url))
                        loc_icon_rel = write_dedup_webp(url_webp_cache[ic_url], slug, "icon")
                    else:
                        loc_icon_rel = default_icon_rel

                    # Conservar icono hiperlocalizado previo si Google Play devolvió el icono genérico
                    prev_loc_icon = prev_app.get("locales", {}).get(loc_key, {}).get("icon")
                    if (
                        loc_icon_rel == default_icon_rel
                        and prev_loc_icon
                        and prev_loc_icon != prev_app.get("icon")
                        and (REPO_ROOT / prev_loc_icon).exists()
                    ):
                        loc_icon_rel = prev_loc_icon

                    s_urls = p_loc.get("shotUrls") or []
                    if s_urls:
                        loc_shots_rel = []
                        for surl in s_urls[:4]:
                            if surl not in url_webp_cache:
                                url_webp_cache[surl] = encode_webp_screenshot(fetch_url_bytes(surl))
                            loc_shots_rel.append(write_dedup_webp(url_webp_cache[surl], slug, "shot"))
                    else:
                        loc_shots_rel = default_shots_rel

                referenced_rels.add(loc_icon_rel)
                referenced_rels.update(loc_shots_rel)
                unique_icons.add(loc_icon_rel)
                unique_shots.update(loc_shots_rel)

                locales_out[loc_key] = {
                    "title": title,
                    "short": short,
                    "summary": summary,
                    "highlights": highlights,
                    "icon": loc_icon_rel,
                    "screenshots": loc_shots_rel,
                }

            cleanup_app_images(slug, referenced_rels)
            print(f"[SYNC] {pkg} -> {slug} ({category}) | iconos={len(unique_icons)} | capturas={len(unique_shots)}")

            result_apps.append(
                {
                    "slug": slug,
                    "package": pkg,
                    "category": category,
                    "order": order,
                    "accent": accent,
                    "rating": rating_val,
                    "icon": default_icon_rel,
                    "screenshots": default_shots_rel,
                    "privacy": privacy,
                    "terms": terms,
                    "aliases": aliases,
                    "locales": locales_out,
                }
            )
    finally:
        if conn is not None:
            conn.close()

    result_apps.sort(key=lambda item: (item["order"], -(item["rating"] or 0), item["slug"]))

    # Limpiar carpetas de apps retiradas
    valid_slugs = {a["slug"] for a in result_apps}
    if ASSETS_APPS_DIR.exists():
        for sub in ASSETS_APPS_DIR.iterdir():
            if sub.is_dir() and sub.name not in valid_slugs:
                shutil.rmtree(sub)
                print(f"[CLEAN] Eliminada carpeta de app retirada: {sub.name}")

    developer_obj = {
        "name": dev_cfg.get("name", "JarmSoft"),
        "email": dev_cfg.get("email", "jarmsoft@gmail.com"),
        "googlePlayDevUrl": dev_url,
    }

    changed_catalog = (
        prev_data.get("apps") != result_apps
        or prev_data.get("developer") != developer_obj
    )

    if changed_catalog or not OUT_JSON.exists():
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "developer": developer_obj,
            "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "apps": result_apps,
        }
        OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        generate_og_cover(result_apps)
        print(f"\n[UPDATED] {len(result_apps)} apps actualizadas en {OUT_JSON}")
    else:
        if not OG_COVER_PATH.exists():
            generate_og_cover(result_apps)
        print(f"\n[UNCHANGED] Sin cambios reales en las {len(result_apps)} apps; data/apps.json intacto.")

    if update_noscript_in_index(result_apps):
        print("[UPDATED] Bloque <noscript> actualizado en index.html")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincroniza el catálogo hiperlocalizado de JarmSoft.")
    parser.add_argument(
        "--source",
        choices=("auto", "play", "hybrid"),
        default="auto",
        help="Origen de datos: auto (hybrid si existe playaso.db, si no play), play (solo Google Play), hybrid (Play + PlayASO).",
    )
    parser.add_argument("--skip-http", action="store_true", help="Omite consulta a dev?id= usando lista previa (solo hybrid).")
    args = parser.parse_args()
    sync(source=args.source, skip_http=args.skip_http)
    return 0


if __name__ == "__main__":
    sys.exit(main())
