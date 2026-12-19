#!/usr/bin/env python3
"""Generador estático de las 34 páginas legales de JarmSoft en 4 idiomas (EN, ES, PT, FR)."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent.parent
CLAUSES_PATH = TOOLS_DIR / "clauses.json"
CATALOG_PATH = TOOLS_DIR / "catalog.json"

ALLOWED_LANGUAGES = {"en", "es", "pt", "fr"}
ALLOWED_URL_SCHEMES = {"https", "mailto"}


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _safe_href(raw: str) -> str:
    value = raw.strip()
    if value.startswith("#"):
        return _esc(value)
    parsed = urlparse(value)
    if not parsed.scheme:
        if value.startswith("//"):
            raise ValueError(f"Protocol-relative URL not allowed: {raw}")
        return _esc(value)
    if parsed.scheme.lower() not in ALLOWED_URL_SCHEMES:
        raise ValueError(f"URL scheme not allowed: {raw}")
    return _esc(value)


def _safe_repo_path(repo_root: Path, rel_path: str) -> Path:
    root = repo_root.resolve()
    target = (root / rel_path).resolve()
    if not target.is_relative_to(root) or target == root:
        raise ValueError(f"Output path escapes repo root: {rel_path}")
    return target


def _prefix_for(rel_output_path: str) -> str:
    depth = len(Path(rel_output_path).parts) - 1
    return "../" * depth


def _format_text(text: str, app_name: str) -> str:
    return text.replace("{app_name}", app_name)


def _render_article(
    lang: str,
    doc_type: str,
    app_name: str,
    section_keys: list[str],
    clauses: dict[str, Any],
    site: dict[str, str],
) -> tuple[str, list[tuple[str, str]]]:
    ui = clauses["ui"][lang]
    updated = clauses["updated"][lang]
    is_general = doc_type == "general_privacy"
    is_privacy = doc_type in ("privacy", "general_privacy")

    if is_general:
        doc_title = f"{ui['general_privacy_doc']} — {site['developer']}"
        meta_desc = ui["meta_general_desc"]
        section_bank = clauses["privacy_sections"]
        display_name = ui["general_title"]
    elif is_privacy:
        doc_title = f"{ui['privacy_doc']} — {app_name} | {site['developer']}"
        meta_desc = _format_text(ui["meta_privacy_desc"], app_name)
        section_bank = clauses["privacy_sections"]
        display_name = app_name
    else:
        doc_title = f"{ui['terms_doc']} — {app_name} | {site['developer']}"
        meta_desc = _format_text(ui["meta_terms_desc"], app_name)
        section_bank = clauses["terms_sections"]
        display_name = app_name

    if lang not in ALLOWED_LANGUAGES:
        raise ValueError(f"Unsupported language code: {lang}")

    hidden_attr = "" if lang == "en" else " hidden"
    toc_entries: list[tuple[str, str]] = []
    sections_html: list[str] = []

    for idx, key in enumerate(section_keys, start=1):
        sec = section_bank[key][lang]
        sec_id = f"sec-{lang}-{idx}"
        heading_text = f"{idx}. {sec['title']}"
        toc_entries.append((sec_id, heading_text))

        parts: list[str] = [f'          <section aria-labelledby="{_esc(sec_id)}">']
        parts.append(f'            <h2 id="{_esc(sec_id)}">{_esc(heading_text)}</h2>')

        for p in sec.get("paragraphs", []):
            parts.append(f"            <p>{_esc(_format_text(p, display_name))}</p>")

        bullets = sec.get("bullets", [])
        if bullets:
            parts.append("            <ul>")
            for b in bullets:
                parts.append(f"              <li>{_esc(_format_text(b, display_name))}</li>")
            parts.append("            </ul>")

        links = sec.get("links", [])
        if links:
            parts.append("            <ul>")
            for link in links:
                parts.append(
                    f'              <li><a href="{_safe_href(link["href"])}" target="_blank" '
                    f'rel="noopener noreferrer">{_esc(link["label"])}</a></li>'
                )
            parts.append("            </ul>")

        if key == "contact":
            email = site["email"]
            parts.append('            <div class="legal-contact-card">')
            parts.append(f"              <p>{_esc(ui['contact_prompt'])}</p>")
            parts.append(
                f'              <a class="legal-contact-email" href="{_safe_href(f"mailto:{email}")}">'
                f"{_esc(email)}</a>"
            )
            parts.append("            </div>")

        parts.append("          </section>")
        sections_html.append("\n".join(parts))

    article_html = (
        f'        <article class="legal-doc" data-lang="{_esc(lang)}"{hidden_attr} '
        f'data-title="{_esc(doc_title)}" data-description="{_esc(meta_desc)}" '
        f'data-updated="{_esc(updated)}">\n'
        + "\n".join(sections_html)
        + "\n        </article>"
    )
    return article_html, toc_entries


def render_page(
    entry: dict[str, Any],
    doc_type: str,
    rel_output_path: str,
    clauses: dict[str, Any],
    site: dict[str, str],
) -> str:
    prefix = _prefix_for(rel_output_path)
    home_url = site["home_url"]
    dev_name = site["developer"]
    email = site["email"]
    play_dev_url = site["play_dev_url"]

    is_general = doc_type == "general_privacy"
    is_privacy = doc_type in ("privacy", "general_privacy")

    if is_general:
        app_name = clauses["ui"]["en"]["general_title"]
        section_keys = entry["sections"]
        eyebrow_key = "generalPrivacy"
        eyebrow_default = clauses["ui"]["en"]["general_privacy_doc"]
        hero_title = dev_name
        breadcrumb_tail_key = "generalPrivacy"
        breadcrumb_tail_default = clauses["ui"]["en"]["general_privacy_doc"]
        page_title_en = f"{clauses['ui']['en']['general_privacy_doc']} — {dev_name}"
        page_desc_en = clauses["ui"]["en"]["meta_general_desc"]
        switch_html = (
            f'          <a class="legal-tab" href="{_esc(home_url)}" data-i18n="allApps">All apps</a>'
        )
        footer_sibling_html = ""
    else:
        app_name = entry["name"]
        section_keys = entry["privacy_sections"] if is_privacy else entry["terms_sections"]
        eyebrow_key = "privacy" if is_privacy else "terms"
        eyebrow_default = (
            clauses["ui"]["en"]["privacy_doc"] if is_privacy else clauses["ui"]["en"]["terms_doc"]
        )
        hero_title = app_name
        breadcrumb_tail_key = eyebrow_key
        breadcrumb_tail_default = eyebrow_default
        page_title_en = f"{eyebrow_default} — {app_name} | {dev_name}"
        page_desc_en = _format_text(
            clauses["ui"]["en"]["meta_privacy_desc" if is_privacy else "meta_terms_desc"],
            app_name,
        )
        priv_href = f"{prefix}{entry['privacy_paths'][0]}"
        terms_href = f"{prefix}{entry['terms_path']}"
        if is_privacy:
            switch_html = (
                '          <span class="legal-tab" aria-current="page" data-i18n="privacy">Privacy Policy</span>\n'
                f'          <a class="legal-tab" href="{_esc(terms_href)}" data-i18n="terms">Terms of Use</a>'
            )
            footer_sibling_html = (
                f'          <a href="{_esc(terms_href)}" data-i18n="terms">Terms of Use</a>\n'
            )
        else:
            switch_html = (
                f'          <a class="legal-tab" href="{_esc(priv_href)}" data-i18n="privacy">Privacy Policy</a>\n'
                '          <span class="legal-tab" aria-current="page" data-i18n="terms">Terms of Use</span>'
            )
            footer_sibling_html = (
                f'          <a href="{_esc(priv_href)}" data-i18n="privacy">Privacy Policy</a>\n'
            )

    articles_html: list[str] = []
    en_toc: list[tuple[str, str]] = []
    for lang in clauses["langs"]:
        art_html, toc = _render_article(lang, doc_type, app_name, section_keys, clauses, site)
        articles_html.append(art_html)
        if lang == "en":
            en_toc = toc

    toc_items_html = "\n".join(
        f'              <li><a href="#{_esc(sec_id)}">{_esc(label)}</a></li>'
        for sec_id, label in en_toc
    )

    breadcrumb_middle = (
        ""
        if is_general
        else (
            '        <span class="legal-breadcrumb-sep" aria-hidden="true">/</span>\n'
            f"        <span>{_esc(app_name)}</span>\n"
        )
    )

    footer_general_html = (
        ""
        if is_general
        else (
            f'          <a href="{_esc(prefix)}privacy.html" data-i18n="generalPrivacy">'
            "General Privacy Policy</a>\n"
        )
    )

    updated_en = clauses["updated"]["en"]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{_esc(page_title_en)}</title>
  <meta name="description" content="{_esc(page_desc_en)}">
  <meta name="theme-color" content="#F7F8FA" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#0B101B" media="(prefers-color-scheme: dark)">

  <link rel="icon" type="image/svg+xml" href="{_esc(prefix)}assets/brand/favicon.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">

  <script>
    (function () {{
      try {{
        var saved = localStorage.getItem('jarmsoft_theme');
        var theme = saved === 'dark' || saved === 'light'
          ? saved
          : (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
        document.documentElement.setAttribute('data-theme', theme);
      }} catch (e) {{
        document.documentElement.setAttribute('data-theme', 'light');
      }}
    }})();
  </script>

  <link rel="stylesheet" href="{_esc(prefix)}assets/css/styles.css">
  <link rel="stylesheet" href="{_esc(prefix)}assets/css/legal.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{_esc(home_url)}">
        <img class="brand-logo" src="{_esc(prefix)}assets/brand/logo-jarmsoft.svg" alt="{_esc(dev_name)}" width="38" height="38">
        <div class="brand-text">
          <span class="brand-name">{_esc(dev_name)}</span>
          <span class="brand-tagline" data-i18n="tagline">Useful, fast &amp; thoughtfully crafted Android apps</span>
        </div>
      </a>

      <div class="header-actions">
        <a class="btn-home" href="{_esc(home_url)}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 10.5 12 3l9 7.5"/>
            <path d="M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5"/>
          </svg>
          <span data-i18n="home">Home</span>
        </a>

        <div class="lang-select-wrap">
          <select class="lang-select" id="lang-select" aria-label="Language" data-i18n-aria="langLabel">
            <option value="en">EN · English</option>
            <option value="es">ES · Español</option>
            <option value="pt">PT · Português</option>
            <option value="fr">FR · Français</option>
          </select>
        </div>

        <button type="button" class="theme-toggle" id="theme-toggle" aria-label="Switch theme" aria-pressed="false">
          <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>
          </svg>
          <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4"/>
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <main class="main-content legal-main">
    <div class="container legal-container">
      <nav class="legal-breadcrumb" aria-label="Breadcrumb" data-i18n-aria="navBreadcrumb">
        <a href="{_esc(home_url)}" data-i18n="breadcrumbHome">Home</a>
{breadcrumb_middle}        <span class="legal-breadcrumb-sep" aria-hidden="true">/</span>
        <span aria-current="page" data-i18n="{_esc(breadcrumb_tail_key)}">{_esc(breadcrumb_tail_default)}</span>
      </nav>

      <section class="legal-hero">
        <div class="legal-hero-copy">
          <span class="legal-eyebrow" data-i18n="{_esc(eyebrow_key)}">{_esc(eyebrow_default)}</span>
          <h1 class="legal-title">{_esc(hero_title)}</h1>
          <p class="legal-meta">
            <span><strong data-i18n="developerLabel">Developer</strong>: {_esc(dev_name)}</span>
            <span aria-hidden="true">·</span>
            <span><strong data-i18n="updatedLabel">Last updated</strong>: <span id="legal-updated-value">{_esc(updated_en)}</span></span>
          </p>
        </div>

        <nav class="legal-doc-switch" aria-label="Legal documents" data-i18n-aria="navLegalDocs">
{switch_html}
        </nav>
      </section>

      <div class="legal-layout">
        <aside class="legal-aside">
          <details class="legal-toc" id="legal-toc" open>
            <summary>
              <span data-i18n="tocTitle">On this page</span>
              <svg viewBox="0 0 20 20" aria-hidden="true">
                <path fill="currentColor" d="M5.3 7.3a1 1 0 0 1 1.4 0L10 10.6l3.3-3.3a1 1 0 1 1 1.4 1.4l-4 4a1 1 0 0 1-1.4 0l-4-4a1 1 0 0 1 0-1.4Z"/>
              </svg>
            </summary>
            <ol class="legal-toc-list" id="legal-toc-list">
{toc_items_html}
            </ol>
          </details>
        </aside>

        <div class="legal-card">
{chr(10).join(articles_html)}
        </div>
      </div>
    </div>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <span>© 2026 {_esc(dev_name)}</span>
        <nav class="footer-links" aria-label="Legal and support" data-i18n-aria="navLegalSupport">
          <a href="{_esc(home_url)}" data-i18n="home">Home</a>
{footer_sibling_html}{footer_general_html}          <a href="{_esc(play_dev_url)}" target="_blank" rel="noopener noreferrer">Google Play</a>
          <a href="mailto:{_esc(email)}" data-i18n="support">Support</a>
          <a href="mailto:{_esc(email)}">{_esc(email)}</a>
        </nav>
      </div>
    </div>
  </footer>

  <script src="{_esc(prefix)}assets/js/legal.js" defer></script>
</body>
</html>
"""


def build_all(
    repo_root: Path = REPO_ROOT,
    clauses_path: Path = CLAUSES_PATH,
    catalog_path: Path = CATALOG_PATH,
) -> list[Path]:
    clauses = json.loads(clauses_path.read_text(encoding="utf-8"))
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    site = catalog["site"]
    written: list[Path] = []

    gen_entry = catalog["general_privacy"]
    gen_rel = gen_entry["path"]
    gen_out = _safe_repo_path(repo_root, gen_rel)
    gen_out.parent.mkdir(parents=True, exist_ok=True)
    gen_out.write_text(
        render_page(gen_entry, "general_privacy", gen_rel, clauses, site),
        encoding="utf-8",
        newline="\n",
    )
    written.append(gen_out)

    for app in catalog["apps"]:
        for priv_rel in app["privacy_paths"]:
            priv_out = _safe_repo_path(repo_root, priv_rel)
            priv_out.parent.mkdir(parents=True, exist_ok=True)
            priv_out.write_text(
                render_page(app, "privacy", priv_rel, clauses, site),
                encoding="utf-8",
                newline="\n",
            )
            written.append(priv_out)

        terms_rel = app["terms_path"]
        terms_out = _safe_repo_path(repo_root, terms_rel)
        terms_out.parent.mkdir(parents=True, exist_ok=True)
        terms_out.write_text(
            render_page(app, "terms", terms_rel, clauses, site),
            encoding="utf-8",
            newline="\n",
        )
        written.append(terms_out)

    return written


def main() -> int:
    written = build_all()
    print(f"Generated {len(written)} legal pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
