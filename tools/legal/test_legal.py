#!/usr/bin/env python3
"""Tests unitarios del sistema legal de JarmSoft."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS_LEGAL_DIR = Path(__file__).resolve().parent
if str(TOOLS_LEGAL_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_LEGAL_DIR))
LEGAL_CSS = REPO_ROOT / "assets" / "css" / "legal.css"
LEGAL_JS = REPO_ROOT / "assets" / "js" / "legal.js"
CLAUSES_JSON = REPO_ROOT / "tools" / "legal" / "clauses.json"
CATALOG_JSON = REPO_ROOT / "tools" / "legal" / "catalog.json"

EMOJI_RE = re.compile(
    r"[\U0001F000-\U0001FAFF\u2600-\u27BF\u2300-\u23FF\u2B00-\u2BFF\uFE0F\u200D]"
)
USER_PATH_RE = re.compile(r"[A-Za-z]:\\Users\\|/Users/|/home/[a-zA-Z0-9._-]+/", re.I)
EXPECTED_34_PATHS = {
    "privacy.html",
    "privacy-addmysteps.html",
    "terms-addmysteps.html",
    "privacy-bigtwo.html",
    "terms-bigtwo.html",
    "privacy-boxyield.html",
    "terms-boxyield.html",
    "privacy-crazyeights.html",
    "terms-crazyeights.html",
    "privacy-digiroll.html",
    "terms-digiroll.html",
    "privacy-gpxfitconverter.html",
    "terms-gpxfitconverter.html",
    "privacy-loancalculator.html",
    "loan_calculator/privacy_policy.html",
    "terms-loancalculator.html",
    "privacy-mindicoat.html",
    "terms-mindicoat.html",
    "privacy-mineanalyzer.html",
    "terms-mineanalyzer.html",
    "myvetlog/privacy/index.html",
    "myvetlog/terms/index.html",
    "privacy-presi.html",
    "terms-presi.html",
    "privacy-rewindsleeptimer.html",
    "terms-rewindsleeptimer.html",
    "privacy-terrakit.html",
    "terms-terrakit.html",
    "privacy-vinku.html",
    "terms-vinku.html",
    "privacy-walkingpadstepcounter.html",
    "terms-walkingpadstepcounter.html",
    "wipeshot/privacy/index.html",
    "wipeshot/terms/index.html",
}


class TestLegalAssets(unittest.TestCase):
    def test_assets_css_and_js_have_zero_emojis_and_no_leaks(self) -> None:
        self.assertTrue(LEGAL_CSS.exists(), "Falta assets/css/legal.css")
        self.assertTrue(LEGAL_JS.exists(), "Falta assets/js/legal.js")
        for path in (LEGAL_CSS, LEGAL_JS):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(
                EMOJI_RE.search(text),
                f"Emoji detectado en {path.relative_to(REPO_ROOT)}",
            )
            self.assertIsNone(
                USER_PATH_RE.search(text),
                f"Ruta de usuario detectada en {path.relative_to(REPO_ROOT)}",
            )

    def test_legal_js_normalize_and_storage_mapping(self) -> None:
        self.assertTrue(LEGAL_JS.exists(), "Falta assets/js/legal.js")
        js_path = str(LEGAL_JS).replace("\\", "\\\\")
        script = f"""
const fs = require('fs');
const vm = require('vm');
const code = fs.readFileSync('{js_path}', 'utf8');
const sandbox = {{
  URLSearchParams,
  module: {{ exports: {{}} }},
  window: {{ location: {{ search: '' }}, matchMedia: () => ({{ matches: false }}) }},
  document: {{
    documentElement: {{ lang: 'en', getAttribute: () => 'light', setAttribute: () => {{}} }},
    getElementById: () => null,
    querySelector: () => null,
    querySelectorAll: () => [],
  }},
  navigator: {{ languages: ['en-US'], language: 'en-US' }},
  localStorage: {{ getItem: () => null, setItem: () => {{}} }},
}};
vm.runInNewContext(code, sandbox);
const api = sandbox.module.exports;
if (!api || !api.normalizeLegalLang) {{
  throw new Error('module.exports legal helpers not exported');
}}
const results = {{
  n_es419: api.normalizeLegalLang('es-419'),
  n_ptPT: api.normalizeLegalLang('pt-PT'),
  n_enIN: api.normalizeLegalLang('en-IN'),
  n_frCA: api.normalizeLegalLang('fr-CA'),
  n_deDE: api.normalizeLegalLang('de-DE'),
  r_url: api.resolveInitialLang('?lang=pt', 'es-ES', ['en-US']),
  r_stored: api.resolveInitialLang('', 'es-419', ['en-US']),
  r_unsupported_stored: api.resolveInitialLang('', 'de-DE', ['fr-FR']),
  r_nav: api.resolveInitialLang('', '', ['fr-FR', 'en-US']),
  r_fallback: api.resolveInitialLang('', '', ['ja-JP']),
  s_keep_region: api.localeToStorage('es', 'es-419'),
  s_pt: api.localeToStorage('pt', 'es-ES'),
  s_en: api.localeToStorage('en', ''),
  s_fr: api.localeToStorage('fr', ''),
}};
console.log(JSON.stringify(results));
"""
        proc = subprocess.run(
            ["node", "-e", script],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Node falló: {proc.stderr}")
        out = json.loads(proc.stdout.strip())
        self.assertEqual(out["n_es419"], "es")
        self.assertEqual(out["n_ptPT"], "pt")
        self.assertEqual(out["n_enIN"], "en")
        self.assertEqual(out["n_frCA"], "fr")
        self.assertIsNone(out["n_deDE"])
        self.assertEqual(out["r_url"], "pt")
        self.assertEqual(out["r_stored"], "es")
        self.assertEqual(out["r_unsupported_stored"], "en")
        self.assertEqual(out["r_nav"], "fr")
        self.assertEqual(out["r_fallback"], "en")
        self.assertEqual(out["s_keep_region"], "es-419")
        self.assertEqual(out["s_pt"], "pt-BR")
        self.assertEqual(out["s_en"], "en-US")
        self.assertEqual(out["s_fr"], "fr-FR")


class TestLegalData(unittest.TestCase):
    def test_catalog_covers_exact_34_output_paths(self) -> None:
        self.assertTrue(CATALOG_JSON.exists(), "Falta tools/legal/catalog.json")
        catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
        paths = [catalog["general_privacy"]["path"]]
        for app in catalog["apps"]:
            paths.extend(app["privacy_paths"])
            paths.append(app["terms_path"])
        self.assertEqual(len(paths), 34)
        self.assertEqual(set(paths), EXPECTED_34_PATHS)

    def test_clauses_complete_in_four_languages(self) -> None:
        self.assertTrue(CLAUSES_JSON.exists(), "Falta tools/legal/clauses.json")
        self.assertTrue(CATALOG_JSON.exists(), "Falta tools/legal/catalog.json")
        clauses = json.loads(CLAUSES_JSON.read_text(encoding="utf-8"))
        catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
        langs = ("en", "es", "pt", "fr")
        self.assertEqual(tuple(clauses["langs"]), langs)

        for lang in langs:
            self.assertTrue(clauses["updated"][lang].strip())
            for key in ("privacy_doc", "terms_doc", "general_privacy_doc", "general_title"):
                self.assertTrue(clauses["ui"][lang][key].strip(), f"Falta ui.{lang}.{key}")

        needed_privacy = set(catalog["general_privacy"]["sections"])
        needed_terms: set[str] = set()
        for app in catalog["apps"]:
            needed_privacy.update(app["privacy_sections"])
            needed_terms.update(app["terms_sections"])

        for sec_id in needed_privacy:
            self.assertIn(sec_id, clauses["privacy_sections"], f"Falta privacy_sections.{sec_id}")
            sec = clauses["privacy_sections"][sec_id]
            for lang in langs:
                self.assertIn(lang, sec, f"Falta idioma {lang} en privacy_sections.{sec_id}")
                self.assertTrue(sec[lang]["title"].strip())
                self.assertTrue(sec[lang].get("paragraphs") or sec[lang].get("bullets"))

        for sec_id in needed_terms:
            self.assertIn(sec_id, clauses["terms_sections"], f"Falta terms_sections.{sec_id}")
            sec = clauses["terms_sections"][sec_id]
            for lang in langs:
                self.assertIn(lang, sec, f"Falta idioma {lang} en terms_sections.{sec_id}")
                self.assertTrue(sec[lang]["title"].strip())
                self.assertTrue(sec[lang].get("paragraphs") or sec[lang].get("bullets"))

    def test_clauses_and_catalog_zero_emojis_and_zero_leaks(self) -> None:
        import verify_legal

        self.assertTrue(CLAUSES_JSON.exists(), "Falta tools/legal/clauses.json")
        self.assertTrue(CATALOG_JSON.exists(), "Falta tools/legal/catalog.json")
        terms = verify_legal.load_local_forbidden_terms(REPO_ROOT)
        for path in (CLAUSES_JSON, CATALOG_JSON):
            raw = path.read_text(encoding="utf-8")
            self.assertIsNone(EMOJI_RE.search(raw), f"Emoji detectado en {path.name}")
            self.assertIsNone(USER_PATH_RE.search(raw), f"Ruta local en {path.name}")
            low = raw.lower()
            for term in terms:
                self.assertNotIn(term, low, f"Término prohibido detectado en {path.name}")

    def test_app_legal_truthfulness(self) -> None:
        catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
        by_id = {app["id"]: app for app in catalog["apps"]}

        for no_ad_app in ("digiroll", "myvetlog"):
            self.assertIn("no_ads", by_id[no_ad_app]["privacy_sections"])
            self.assertNotIn("ads_admob", by_id[no_ad_app]["privacy_sections"])
            self.assertNotIn("ads_terms", by_id[no_ad_app]["terms_sections"])

        for health_app in ("addmysteps", "walkingpadstepcounter"):
            self.assertIn("health_connect", by_id[health_app]["privacy_sections"])
            self.assertIn("not_medical", by_id[health_app]["terms_sections"])

        self.assertIn("financial_policy", by_id["loancalculator"]["privacy_sections"])
        for fin_app in ("loancalculator", "boxyield", "vinku"):
            self.assertIn("not_financial", by_id[fin_app]["terms_sections"])

        self.assertIn("cloud_transient", by_id["myvetlog"]["privacy_sections"])
        self.assertIn("camera_media", by_id["myvetlog"]["privacy_sections"])
        self.assertIn("not_veterinary", by_id["myvetlog"]["terms_sections"])

        self.assertIn("not_affiliated_mojang", by_id["mineanalyzer"]["terms_sections"])
        self.assertIn("not_affiliated_relogic", by_id["terrakit"]["terms_sections"])

        for card_app in ("bigtwo", "crazyeights", "mindicoat", "presi"):
            self.assertIn("multiplayer", by_id[card_app]["privacy_sections"])
            self.assertIn("entertainment_only", by_id[card_app]["terms_sections"])

        self.assertIn("camera_media", by_id["wipeshot"]["privacy_sections"])
        self.assertIn("file_deletion", by_id["wipeshot"]["terms_sections"])

        # Rewind Sleep Timer (pruebas cerradas): sin internet, anuncios, analítica ni compras.
        rewind = by_id["rewindsleeptimer"]
        for sec in ("notification_media_control", "no_ads", "offline_retention", "rights_no_collection"):
            self.assertIn(sec, rewind["privacy_sections"])
        for sec in ("ads_admob", "firebase_core", "iap_billing", "retention_control", "rights_gdpr_ccpa"):
            self.assertNotIn(sec, rewind["privacy_sections"])
        self.assertIn("third_party_media_apps", rewind["terms_sections"])
        for sec in ("ads_terms", "iap_terms"):
            self.assertNotIn(sec, rewind["terms_sections"])

        # Hallazgos de cumplimiento real de Google Play (Critical 1, Important 1 y 2)
        self.assertIn("firebase_core", by_id["boxyield"]["privacy_sections"])
        self.assertIn("public_reference_data", by_id["boxyield"]["privacy_sections"])
        self.assertIn("firebase_core", by_id["mineanalyzer"]["privacy_sections"])
        for fb_app in (
            "addmysteps",
            "boxyield",
            "loancalculator",
            "mineanalyzer",
            "terrakit",
            "vinku",
            "wipeshot",
        ):
            self.assertIn("feedback_optional", by_id[fb_app]["privacy_sections"])

        clauses = json.loads(CLAUSES_JSON.read_text(encoding="utf-8"))
        for lang, kw in (("en", "qr"), ("es", "qr"), ("pt", "qr"), ("fr", "qr")):
            mp_text = " ".join(
                clauses["privacy_sections"]["multiplayer"][lang].get("paragraphs", [])
                + clauses["privacy_sections"]["multiplayer"][lang].get("bullets", [])
            ).lower()
            self.assertIn(kw, mp_text, f"Falta mención a escaneo QR/cámara en multiplayer.{lang}")

        for lang in ("en", "es", "pt", "fr"):
            ads_sec = clauses["privacy_sections"]["ads_admob"][lang]
            ads_text = " ".join(ads_sec.get("paragraphs", []) + ads_sec.get("bullets", [])).lower()
            ads_hrefs = [lnk["href"] for lnk in ads_sec.get("links", [])]
            self.assertIn("unity ads", ads_text, f"Falta mención a Unity Ads en ads_admob.{lang}")
            self.assertIn(
                "https://unity.com/legal/privacy-policy",
                ads_hrefs,
                f"Falta enlace a política de Unity en ads_admob.{lang}",
            )


class TestBuildLegal(unittest.TestCase):
    def test_build_legal_relative_prefixes_for_all_depths(self) -> None:
        import build_legal

        with tempfile.TemporaryDirectory() as tmp:
            out_root = Path(tmp)
            generated = build_legal.build_all(out_root)
            self.assertEqual(len(generated), 34)

            root_html = (out_root / "privacy-addmysteps.html").read_text(encoding="utf-8")
            self.assertIn('href="assets/css/styles.css"', root_html)
            self.assertIn('href="assets/css/legal.css"', root_html)
            self.assertIn('src="assets/js/legal.js"', root_html)
            self.assertIn('src="assets/brand/logo-jarmsoft.svg"', root_html)
            self.assertIn('href="https://jarmsoft.github.io/"', root_html)
            self.assertIn('href="terms-addmysteps.html"', root_html)

            depth1_html = (out_root / "loan_calculator/privacy_policy.html").read_text(encoding="utf-8")
            self.assertIn('href="../assets/css/styles.css"', depth1_html)
            self.assertIn('href="../assets/css/legal.css"', depth1_html)
            self.assertIn('src="../assets/js/legal.js"', depth1_html)
            self.assertIn('href="../terms-loancalculator.html"', depth1_html)
            self.assertIn('href="https://jarmsoft.github.io/"', depth1_html)

            depth2_priv = (out_root / "myvetlog/privacy/index.html").read_text(encoding="utf-8")
            self.assertIn('href="../../assets/css/styles.css"', depth2_priv)
            self.assertIn('src="../../assets/js/legal.js"', depth2_priv)
            self.assertIn('href="../../myvetlog/terms/index.html"', depth2_priv)
            self.assertIn('href="https://jarmsoft.github.io/"', depth2_priv)

            depth2_terms = (out_root / "wipeshot/terms/index.html").read_text(encoding="utf-8")
            self.assertIn('href="../../assets/css/styles.css"', depth2_terms)
            self.assertIn('href="../../wipeshot/privacy/index.html"', depth2_terms)

    def test_build_legal_default_english_visible_without_js(self) -> None:
        import build_legal

        with tempfile.TemporaryDirectory() as tmp:
            out_root = Path(tmp)
            build_legal.build_all(out_root)
            html_text = (out_root / "privacy-addmysteps.html").read_text(encoding="utf-8")
            self.assertIn('<article class="legal-doc" data-lang="en"', html_text)
            self.assertNotIn('<article class="legal-doc" data-lang="en" hidden', html_text)
            for lang in ("es", "pt", "fr"):
                self.assertIn(f'<article class="legal-doc" data-lang="{lang}" hidden', html_text)

    def test_build_legal_is_deterministic(self) -> None:
        import build_legal

        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            r1 = Path(tmp1)
            r2 = Path(tmp2)
            build_legal.build_all(r1)
            build_legal.build_all(r2)
            for rel in EXPECTED_34_PATHS:
                self.assertEqual(
                    (r1 / rel).read_bytes(),
                    (r2 / rel).read_bytes(),
                    f"Salida no determinista en {rel}",
                )


class TestVerifyLegal(unittest.TestCase):
    def test_verify_legal_passes_on_generated_site(self) -> None:
        import verify_legal

        errors = verify_legal.verify_all(REPO_ROOT)
        self.assertEqual(errors, [], f"Errores inesperados: {errors}")

    def test_verify_legal_rejects_emoji_injection(self) -> None:
        import build_legal
        import verify_legal

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._prepare_minimal_repo(root, build_legal)
            target = root / "privacy-addmysteps.html"
            target.write_text(
                target.read_text(encoding="utf-8").replace("AddMySteps", "AddMySteps \U0001F463", 1),
                encoding="utf-8",
            )
            errors = verify_legal.verify_all(root)
            self.assertTrue(any("emoji" in e.lower() for e in errors), f"No detectó emoji: {errors}")

    def test_build_legal_security_guards(self) -> None:
        import build_legal

        with self.assertRaises(ValueError):
            build_legal._safe_href("javascript:alert(1)")
        with self.assertRaises(ValueError):
            build_legal._safe_href("data:text/html,<h1>x</h1>")
        with self.assertRaises(ValueError):
            build_legal._safe_href("//evil.example/a")
        self.assertEqual(build_legal._safe_href("https://jarmsoft.github.io/"), "https://jarmsoft.github.io/")
        self.assertEqual(build_legal._safe_href("mailto:jarmsoft@gmail.com"), "mailto:jarmsoft@gmail.com")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                build_legal._safe_repo_path(root, "../outside.html")

    def test_verify_legal_rejects_leak_and_missing_home_link(self) -> None:
        import build_legal
        import verify_legal

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._prepare_minimal_repo(root, build_legal)
            (root / "tools" / "legal" / "forbidden_terms.local.txt").write_text(
                "internal_secret_marker\n",
                encoding="utf-8",
            )
            target = root / "privacy-vinku.html"
            broken = target.read_text(encoding="utf-8").replace("https://jarmsoft.github.io/", "#")
            broken = broken.replace("JarmSoft", "JarmSoft internal_secret_marker", 1)
            target.write_text(broken, encoding="utf-8")
            errors = verify_legal.verify_all(root)
            self.assertTrue(any("home" in e.lower() for e in errors), f"No detectó falta de Home: {errors}")
            self.assertTrue(any("fuga" in e.lower() for e in errors), f"No detectó fuga privada: {errors}")

    def test_verify_legal_detects_out_of_sync_html(self) -> None:
        import build_legal
        import verify_legal

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._prepare_minimal_repo(root, build_legal)
            target = root / "privacy-boxyield.html"
            target.write_text(
                target.read_text(encoding="utf-8").replace("BoxYield", "BoxYield Edited", 1),
                encoding="utf-8",
            )
            errors = verify_legal.verify_all(root)
            self.assertTrue(
                any("desincronizad" in e.lower() for e in errors),
                f"No detectó HTML desincronizado respecto al generador: {errors}",
            )

    @staticmethod
    def _prepare_minimal_repo(root: Path, build_legal: object) -> None:
        shutil.copytree(REPO_ROOT / "assets" / "css", root / "assets" / "css")
        shutil.copytree(REPO_ROOT / "assets" / "js", root / "assets" / "js")
        shutil.copytree(REPO_ROOT / "assets" / "brand", root / "assets" / "brand")
        shutil.copytree(REPO_ROOT / "tools" / "legal", root / "tools" / "legal")
        build_legal.build_all(root)


if __name__ == "__main__":
    unittest.main()
