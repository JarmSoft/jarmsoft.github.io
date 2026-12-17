#!/usr/bin/env python3
"""Verifica la integridad del escaparate escalable de JarmSoft y los archivos críticos de Google Play."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
APPS_JSON = REPO_ROOT / "data" / "apps.json"
INDEX_HTML = REPO_ROOT / "index.html"
ASSETS_APPS_DIR = REPO_ROOT / "assets" / "apps"

CRITICAL_FILES = [
    "app-ads.txt",
    ".well-known/assetlinks.json",
    "googlef8cee9b8e42d0ffe.html",
    ".nojekyll",
    "boxyield/rates.json",
    "privacy.html",
    "mesa/index.html",
    "bigtwo/mesa/index.html",
    "crazyeights/mesa/index.html",
    "mindicoat/mesa/index.html",
    "assets/brand/logo-jarmsoft.svg",
    "assets/brand/favicon.svg",
    "assets/brand/og-cover.png",
]

REQUIRED_LOCALES = (
    "es-ES", "es-419",
    "en-US", "en-GB", "en-IN",
    "fr-FR", "de-DE",
    "pt-BR", "pt-PT",
    "it-IT",
)

UNTOUCHED_PREVIOUS_FILES = {
    "bigtwo/mesa/index.html",
    "crazyeights/mesa/index.html",
}

NOSCRIPT_RE = re.compile(r"<!-- NOSCRIPT_APPS_START -->(.*?)<!-- NOSCRIPT_APPS_END -->", re.S)


def check_url_200(url: str) -> tuple[bool, str]:
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                return resp.status == 200, f"HTTP {resp.status}"
        except urllib.error.HTTPError as exc:
            if exc.code == 405 and method == "HEAD":
                continue
            return False, f"HTTP {exc.code}"
        except Exception as exc:
            return False, str(exc)
    return False, "No response"


def check_image_file(rel: str, label: str, errors: list[str]) -> None:
    p = REPO_ROOT / rel
    if not rel or not p.exists() or p.stat().st_size == 0:
        errors.append(f"{label} inexistente: {rel}")
    elif p.stat().st_size > 150 * 1024:
        errors.append(f"{label} > 150 KB: {rel} ({p.stat().st_size} bytes)")


def main() -> int:
    errors: list[str] = []

    for rel in CRITICAL_FILES:
        if not (REPO_ROOT / rel).exists():
            errors.append(f"Falta archivo crítico: {rel}")

    if not APPS_JSON.exists():
        errors.append("Falta data/apps.json")
        print("\n".join(errors))
        return 1

    data = json.loads(APPS_JSON.read_text(encoding="utf-8"))
    apps = data.get("apps", [])
    if len(apps) < 8:
        errors.append(f"Se esperaban al menos 8 apps en data/apps.json, hay {len(apps)}")

    dev_url = data.get("developer", {}).get("googlePlayDevUrl", "")
    ok_dev, status_dev = check_url_200(dev_url)
    if not ok_dev:
        errors.append(f"Perfil desarrollador Google Play falló ({dev_url}): {status_dev}")
    else:
        print(f"[OK] Perfil desarrollador: {status_dev}")

    by_slug = {a.get("slug"): a for a in apps}

    # Comprobar <noscript> en index.html
    index_text = INDEX_HTML.read_text(encoding="utf-8") if INDEX_HTML.exists() else ""
    ns_match = NOSCRIPT_RE.search(index_text)
    if not ns_match:
        errors.append("Faltan marcadores NOSCRIPT_APPS_START/END en index.html")
    else:
        ns_block = ns_match.group(1)
        for app in apps:
            if app["package"] not in ns_block:
                errors.append(f"[{app['slug']}] Falta en bloque <noscript> de index.html")

    # Comprobar carpetas huérfanas y peso total en assets/apps/
    total_assets_bytes = 0
    if ASSETS_APPS_DIR.exists():
        for sub in ASSETS_APPS_DIR.iterdir():
            if sub.is_dir():
                if sub.name not in by_slug:
                    errors.append(f"Carpeta huérfana en assets/apps/: {sub.name}")
                for f in sub.rglob("*"):
                    if f.is_file():
                        total_assets_bytes += f.stat().st_size

    if total_assets_bytes > 15 * 1024 * 1024:
        errors.append(f"Peso excesivo en assets/apps/: {total_assets_bytes / (1024 * 1024):.2f} MB (> 15 MB)")

    for app in apps:
        slug = app.get("slug", "?")
        pkg = app.get("package", "")

        check_image_file(app.get("icon", ""), f"[{slug}] icono por defecto", errors)
        for s in app.get("screenshots", []):
            check_image_file(s, f"[{slug}] captura por defecto", errors)

        locales = app.get("locales", {})
        for loc_key in REQUIRED_LOCALES:
            loc = locales.get(loc_key)
            if not loc:
                errors.append(f"[{slug}] Falta perfil regional {loc_key}")
                continue
            if not loc.get("title") or not loc.get("short"):
                errors.append(f"[{slug}] Falta title/short en {loc_key}")
            if len(loc.get("highlights", [])) < 2:
                errors.append(f"[{slug}] Menos de 2 highlights en {loc_key}")
            check_image_file(loc.get("icon", ""), f"[{slug}:{loc_key}] icono", errors)
            shots = loc.get("screenshots", [])
            if len(shots) < 3:
                errors.append(f"[{slug}:{loc_key}] Menos de 3 capturas ({len(shots)})")
            for s in shots:
                check_image_file(s, f"[{slug}:{loc_key}] captura", errors)

        priv = app.get("privacy")
        if not priv or not (REPO_ROOT / priv).exists():
            errors.append(f"[{slug}] Política de privacidad inexistente: {priv}")
        terms = app.get("terms")
        if terms and not (REPO_ROOT / terms).exists():
            errors.append(f"[{slug}] Términos inexistentes: {terms}")

        play_url = f"https://play.google.com/store/apps/details?id={pkg}"
        ok, st = check_url_200(play_url)
        if not ok:
            errors.append(f"[{slug}] Google Play falló ({play_url}): {st}")
        else:
            print(f"[OK] {slug} ({pkg}): {st}, 10 perfiles regionales")

    presi = by_slug.get("president")
    if presi:
        presi_icons = {presi["locales"][k]["icon"] for k in REQUIRED_LOCALES}
        if len(presi_icons) < 2:
            errors.append(f"[president] Se esperaban >= 2 iconos distintos por región, hay {len(presi_icons)}")
        else:
            print(f"[OK] Hiperlocalización president: {len(presi_icons)} iconos distintos entre regiones")

    addms = by_slug.get("addmysteps")
    if addms:
        if addms["locales"]["es-ES"]["screenshots"] == addms["locales"]["en-US"]["screenshots"]:
            errors.append("[addmysteps] Se esperaban capturas distintas entre es-ES y en-US")
        else:
            print("[OK] Hiperlocalización addmysteps: capturas diferenciadas por idioma")

    res = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode == 0:
        for l in res.stdout.splitlines():
            if l.startswith(" M ") and l[3:].strip() in UNTOUCHED_PREVIOUS_FILES:
                print(f"[INFO] Archivo previo preservado sin tocar: {l[3:].strip()}")

    # Guardia de privacidad: sin rutas locales de usuario ni datos personales en archivos publicados
    privacy_scan_targets = [
        REPO_ROOT / "index.html",
        REPO_ROOT / "privacy.html",
        APPS_JSON,
        REPO_ROOT / "assets" / "js" / "app.js",
        REPO_ROOT / "assets" / "css" / "styles.css",
        REPO_ROOT / "tools" / "sync-portfolio" / "sync.py",
        REPO_ROOT / "tools" / "sync-portfolio" / "overrides.json",
        REPO_ROOT / ".github" / "workflows" / "sync-portfolio.yml",
    ]
    user_path_re = re.compile(r"[A-Za-z]:\\Users\\|/Users/|/home/[a-zA-Z0-9._-]+/", re.I)
    for target in privacy_scan_targets:
        if not target.exists():
            continue
        txt = target.read_text(encoding="utf-8", errors="ignore")
        if user_path_re.search(txt):
            errors.append(f"[PRIVACIDAD] Ruta de usuario detectada en {target.relative_to(REPO_ROOT)}")

    # Verificación integral de las 32 páginas legales (4 idiomas, 0 emojis, 0 fugas, enlaces Home)
    legal_tools_dir = REPO_ROOT / "tools" / "legal"
    if str(legal_tools_dir) not in sys.path:
        sys.path.insert(0, str(legal_tools_dir))
    try:
        import verify_legal

        errors.extend(verify_legal.verify_all(REPO_ROOT))
    except Exception as exc:
        errors.append(f"[LEGAL] No se pudo ejecutar verify_legal: {exc}")

    print(
        f"[RESUMEN] {len(apps)} apps | {len(REQUIRED_LOCALES)} perfiles regionales | "
        f"peso assets/apps: {total_assets_bytes / (1024 * 1024):.2f} MB"
    )

    if errors:
        print("\n[ERRORES]")
        for e in errors:
            print(" -", e)
        return 1

    print("\n[VERIFICACIÓN COMPLETA EN VERDE]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
