#!/usr/bin/env python3
"""Verificador automático integral de las 34 páginas legales de JarmSoft."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent.parent

EMOJI_RE = re.compile(
    r"[\U0001F000-\U0001FAFF\u2600-\u27BF\u2300-\u23FF\u2B00-\u2BFF\uFE0F\u200D]"
)
USER_PATH_RE = re.compile(
    r"[A-Za-z]:\\Us" r"ers\\|/Us" r"ers/|/ho" r"me/[a-zA-Z0-9._-]+/",
    re.I,
)
LOCAL_REF_RE = re.compile(r'(?:href|src)="([^"]+)"', re.I)
ALLOWED_EXTERNAL_SCHEMES = {"https", "mailto"}


def load_local_forbidden_terms(repo_root: Path = REPO_ROOT) -> tuple[str, ...]:
    """Carga términos sensibles desde un fichero local ignorado por Git si existe."""
    env_file = os.environ.get("JARMSOFT_FORBIDDEN_TERMS_FILE", "").strip()
    candidates = [Path(env_file)] if env_file else []
    candidates.append(repo_root / "tools" / "legal" / "forbidden_terms.local.txt")
    for path in candidates:
        if path.is_file():
            terms = [
                line.strip().lower()
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.strip().startswith("#")
            ]
            return tuple(terms)
    return ()


def _check_text_safety(
    text: str,
    label: str,
    errors: list[str],
    forbidden_terms: tuple[str, ...] = (),
) -> None:
    if EMOJI_RE.search(text):
        errors.append(f"[EMOJI] Carácter emoji detectado en {label}")
    if USER_PATH_RE.search(text):
        errors.append(f"[PRIVACIDAD] Ruta de usuario detectada en {label}")
    low = text.lower()
    for term in forbidden_terms:
        if term in low:
            errors.append(f"[FUGA] Término privado/prohibido detectado en {label}")


def verify_all(repo_root: Path = REPO_ROOT) -> list[str]:
    errors: list[str] = []
    root_resolved = repo_root.resolve()
    catalog_path = repo_root / "tools" / "legal" / "catalog.json"
    clauses_path = repo_root / "tools" / "legal" / "clauses.json"

    if not catalog_path.exists():
        return [f"Falta {catalog_path.relative_to(repo_root)}"]
    if not clauses_path.exists():
        return [f"Falta {clauses_path.relative_to(repo_root)}"]

    forbidden_terms = load_local_forbidden_terms(repo_root)
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    clauses = json.loads(clauses_path.read_text(encoding="utf-8"))
    site = catalog["site"]
    home_url = site["home_url"]

    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    import build_legal

    for asset_rel in (
        "assets/css/styles.css",
        "assets/css/legal.css",
        "assets/js/legal.js",
        "tools/legal/clauses.json",
        "tools/legal/catalog.json",
        "tools/legal/build_legal.py",
        "tools/legal/verify_legal.py",
    ):
        asset_path = repo_root / asset_rel
        if not asset_path.exists():
            errors.append(f"Falta activo compartido: {asset_rel}")
            continue
        _check_text_safety(
            asset_path.read_text(encoding="utf-8"),
            asset_rel,
            errors,
            forbidden_terms,
        )

    pages: list[tuple[str, str | None, dict, str]] = [
        (catalog["general_privacy"]["path"], None, catalog["general_privacy"], "general_privacy")
    ]
    for app in catalog["apps"]:
        for priv_rel in app["privacy_paths"]:
            pages.append((priv_rel, app["id"], app, "privacy"))
        pages.append((app["terms_path"], app["id"], app, "terms"))

    if len(pages) != 34:
        errors.append(f"Se esperaban 34 páginas legales, se encontraron {len(pages)}")

    for rel, app_id, entry, doc_type in pages:
        page_path = repo_root / rel
        if not page_path.exists() or page_path.stat().st_size == 0:
            errors.append(f"Página legal inexistente o vacía: {rel}")
            continue

        text = page_path.read_text(encoding="utf-8")
        expected_text = build_legal.render_page(entry, doc_type, rel, clauses, site)
        if text != expected_text:
            errors.append(f"[SINCRONÍA] {rel} está desincronizado respecto a build_legal.py")
        _check_text_safety(text, rel, errors, forbidden_terms)

        if "assets/css/styles.css" not in text or "assets/css/legal.css" not in text:
            errors.append(f"[DISEÑO] Faltan hojas de estilo compartidas en {rel}")
        if "jarmsoft_theme" not in text:
            errors.append(f"[DISEÑO] Falta sincronización de tema claro/oscuro en {rel}")
        if text.count(f'href="{home_url}"') < 2:
            errors.append(f"[HOME] Faltan enlaces a Home ({home_url}) en cabecera y pie de {rel}")

        if '<article class="legal-doc" data-lang="en"' not in text:
            errors.append(f"[IDIOMAS] Falta bloque en inglés visible por defecto en {rel}")
        if '<article class="legal-doc" data-lang="en" hidden' in text:
            errors.append(f"[IDIOMAS] El bloque en inglés no debe ir oculto por defecto en {rel}")
        for lang in ("es", "pt", "fr"):
            if f'<article class="legal-doc" data-lang="{lang}" hidden' not in text:
                errors.append(f"[IDIOMAS] Falta bloque de idioma '{lang}' en {rel}")

        if app_id in ("digiroll", "myvetlog") and "admob" in text.lower():
            errors.append(f"[VERACIDAD] {rel} menciona AdMob pero la app no tiene anuncios")

        for ref in LOCAL_REF_RE.findall(text):
            clean_ref = ref.strip()
            if clean_ref.startswith("#"):
                continue
            parsed = urlparse(clean_ref)
            if parsed.scheme:
                if parsed.scheme.lower() not in ALLOWED_EXTERNAL_SCHEMES:
                    errors.append(f"[SEGURIDAD] Esquema URL no permitido en {rel}: {clean_ref}")
                continue
            if clean_ref.startswith("//"):
                errors.append(f"[SEGURIDAD] URL protocol-relative no permitida en {rel}: {clean_ref}")
                continue
            path_only = clean_ref.split("#", 1)[0].split("?", 1)[0]
            if not path_only:
                continue
            target = (page_path.parent / path_only).resolve()
            if not target.is_relative_to(root_resolved):
                errors.append(f"[SEGURIDAD] Ruta relativa fuera del repositorio en {rel}: {clean_ref}")
                continue
            if not target.exists():
                errors.append(f"[ENLACE ROTO] {rel} apunta a recurso inexistente: {clean_ref}")

    return errors


def main() -> int:
    errors = verify_all(REPO_ROOT)
    if errors:
        print("[ERRORES VERIFICACIÓN LEGAL]")
        for e in errors:
            print(" -", e)
        return 1
    print("[VERIFICACIÓN LEGAL COMPLETA EN VERDE] 34 páginas | 4 idiomas | 0 emojis | 0 fugas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
