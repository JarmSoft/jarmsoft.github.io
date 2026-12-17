(() => {
  'use strict';

  const SUPPORTED_LANGS = ['en', 'es', 'pt', 'fr'];
  const INDEX_SUPPORTED_LOCALES = [
    'es-ES', 'es-419',
    'en-US', 'en-GB', 'en-IN',
    'fr-FR', 'de-DE',
    'pt-BR', 'pt-PT',
    'it-IT',
  ];
  const STORAGE_LOCALE_DEFAULTS = {
    en: 'en-US',
    es: 'es-ES',
    pt: 'pt-BR',
    fr: 'fr-FR',
  };

  const UI_STRINGS = {
    en: {
      tagline: 'Useful, fast & thoughtfully crafted Android apps',
      home: 'Home',
      breadcrumbHome: 'Home',
      langLabel: 'Language',
      themeToLight: 'Switch to light mode',
      themeToDark: 'Switch to dark mode',
      privacy: 'Privacy Policy',
      terms: 'Terms of Use',
      generalPrivacy: 'General Privacy Policy',
      support: 'Support',
      tocTitle: 'On this page',
      allApps: 'All apps',
      developerLabel: 'Developer',
      updatedLabel: 'Last updated',
      navBreadcrumb: 'Breadcrumb',
      navLegalDocs: 'Legal documents',
      navLegalSupport: 'Legal and support',
    },
    es: {
      tagline: 'Apps Android útiles, rápidas y cuidadas al detalle',
      home: 'Inicio',
      breadcrumbHome: 'Inicio',
      langLabel: 'Idioma',
      themeToLight: 'Cambiar a modo claro',
      themeToDark: 'Cambiar a modo oscuro',
      privacy: 'Política de privacidad',
      terms: 'Términos de uso',
      generalPrivacy: 'Política de privacidad general',
      support: 'Soporte',
      tocTitle: 'En esta página',
      allApps: 'Todas las apps',
      developerLabel: 'Desarrollador',
      updatedLabel: 'Última actualización',
      navBreadcrumb: 'Ruta de navegación',
      navLegalDocs: 'Documentos legales',
      navLegalSupport: 'Legal y soporte',
    },
    pt: {
      tagline: 'Apps Android úteis, rápidas e cuidadas ao detalhe',
      home: 'Início',
      breadcrumbHome: 'Início',
      langLabel: 'Idioma',
      themeToLight: 'Mudar para modo claro',
      themeToDark: 'Mudar para modo escuro',
      privacy: 'Política de privacidade',
      terms: 'Termos de uso',
      generalPrivacy: 'Política de privacidade geral',
      support: 'Suporte',
      tocTitle: 'Nesta página',
      allApps: 'Todas as apps',
      developerLabel: 'Programador',
      updatedLabel: 'Última atualização',
      navBreadcrumb: 'Navegação estrutural',
      navLegalDocs: 'Documentos legais',
      navLegalSupport: 'Legal e suporte',
    },
    fr: {
      tagline: 'Des apps Android utiles, rapides et soignées',
      home: 'Accueil',
      breadcrumbHome: 'Accueil',
      langLabel: 'Langue',
      themeToLight: 'Passer en mode clair',
      themeToDark: 'Passer en mode sombre',
      privacy: 'Politique de confidentialité',
      terms: 'Conditions d’utilisation',
      generalPrivacy: 'Confidentialité générale',
      support: 'Support',
      tocTitle: 'Sur cette page',
      allApps: 'Toutes les apps',
      developerLabel: 'Développeur',
      updatedLabel: 'Dernière mise à jour',
      navBreadcrumb: 'Fil d’Ariane',
      navLegalDocs: 'Documents légaux',
      navLegalSupport: 'Mentions légales et support',
    },
  };

  function normalizeLegalLang(raw) {
    if (!raw || typeof raw !== 'string') return null;
    const base = raw.trim().replace(/_/g, '-').split('-')[0].toLowerCase();
    return SUPPORTED_LANGS.includes(base) ? base : null;
  }

  function resolveInitialLang(search, storedLocale, navLangs) {
    try {
      const params = new URLSearchParams(search || '');
      const fromUrl = normalizeLegalLang(params.get('lang') || params.get('locale'));
      if (fromUrl) return fromUrl;
    } catch (_) {}

    if (storedLocale && typeof storedLocale === 'string') {
      const fromStored = normalizeLegalLang(storedLocale);
      if (fromStored) return fromStored;
      if (INDEX_SUPPORTED_LOCALES.includes(storedLocale)) {
        return 'en';
      }
    }

    const list = Array.isArray(navLangs) ? navLangs : [];
    for (const candidate of list) {
      const norm = normalizeLegalLang(candidate);
      if (norm) return norm;
    }
    return 'en';
  }

  function localeToStorage(lang, currentStored) {
    const clean = normalizeLegalLang(lang) || 'en';
    if (
      currentStored &&
      typeof currentStored === 'string' &&
      INDEX_SUPPORTED_LOCALES.includes(currentStored) &&
      normalizeLegalLang(currentStored) === clean
    ) {
      return currentStored;
    }
    return STORAGE_LOCALE_DEFAULTS[clean] || 'en-US';
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      normalizeLegalLang,
      resolveInitialLang,
      localeToStorage,
    };
  }

  const els = {
    langSelect: document.getElementById('lang-select'),
    themeToggle: document.getElementById('theme-toggle'),
    tocList: document.getElementById('legal-toc-list'),
    tocDetails: document.getElementById('legal-toc'),
    updatedValue: document.getElementById('legal-updated-value'),
    docArticles: Array.from(document.querySelectorAll('article.legal-doc[data-lang]')),
  };

  if (!els.docArticles.length) {
    return;
  }

  let currentLang = 'en';

  function getStrings() {
    return UI_STRINGS[currentLang] || UI_STRINGS.en;
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    if (!els.themeToggle) return;
    const t = getStrings();
    const isDark = theme === 'dark';
    els.themeToggle.setAttribute('aria-pressed', String(isDark));
    els.themeToggle.setAttribute('aria-label', isDark ? t.themeToLight : t.themeToDark);
    els.themeToggle.setAttribute('title', isDark ? t.themeToLight : t.themeToDark);
  }

  function rebuildToc(activeArticle) {
    if (!els.tocList || !activeArticle) return;
    const headings = Array.from(activeArticle.querySelectorAll('h2[id]'));
    els.tocList.replaceChildren();
    for (const h of headings) {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = `#${h.id}`;
      a.textContent = h.textContent;
      li.appendChild(a);
      els.tocList.appendChild(li);
    }
  }

  function applyLang(lang) {
    const clean = normalizeLegalLang(lang) || 'en';
    currentLang = clean;
    const t = getStrings();

    document.documentElement.lang = clean;

    let activeArticle = null;
    for (const art of els.docArticles) {
      const match = art.getAttribute('data-lang') === clean;
      art.hidden = !match;
      if (match) activeArticle = art;
    }

    if (activeArticle) {
      const nextTitle = activeArticle.getAttribute('data-title');
      if (nextTitle) document.title = nextTitle;
      const nextDesc = activeArticle.getAttribute('data-description');
      const metaDesc = document.querySelector('meta[name="description"]');
      if (metaDesc && nextDesc) metaDesc.setAttribute('content', nextDesc);
      const nextUpdated = activeArticle.getAttribute('data-updated');
      if (els.updatedValue && nextUpdated) els.updatedValue.textContent = nextUpdated;
      rebuildToc(activeArticle);
    }

    const i18nNodes = document.querySelectorAll('[data-i18n]');
    for (const node of i18nNodes) {
      const key = node.getAttribute('data-i18n');
      if (key && Object.prototype.hasOwnProperty.call(t, key)) {
        node.textContent = t[key];
      }
    }

    const ariaNodes = document.querySelectorAll('[data-i18n-aria]');
    for (const node of ariaNodes) {
      const key = node.getAttribute('data-i18n-aria');
      if (key && Object.prototype.hasOwnProperty.call(t, key)) {
        node.setAttribute('aria-label', t[key]);
      }
    }

    if (els.langSelect) {
      els.langSelect.value = clean;
    }

    applyTheme(document.documentElement.getAttribute('data-theme') || 'light');
  }

  function bindEvents() {
    if (els.langSelect) {
      els.langSelect.addEventListener('change', (e) => {
        const nextLang = normalizeLegalLang(e.target.value) || 'en';
        try {
          const prev = localStorage.getItem('jarmsoft_locale');
          localStorage.setItem('jarmsoft_locale', localeToStorage(nextLang, prev));
        } catch (_) {}
        applyLang(nextLang);
      });
    }

    if (els.themeToggle) {
      els.themeToggle.addEventListener('click', () => {
        const cur = document.documentElement.getAttribute('data-theme') || 'light';
        const next = cur === 'dark' ? 'light' : 'dark';
        try {
          localStorage.setItem('jarmsoft_theme', next);
        } catch (_) {}
        applyTheme(next);
      });
    }

    if (els.tocDetails && window.matchMedia) {
      const desktopMq = window.matchMedia('(min-width: 960px)');
      const syncTocOpen = (isDesktop) => {
        if (isDesktop) {
          els.tocDetails.setAttribute('open', '');
        } else {
          els.tocDetails.removeAttribute('open');
        }
      };
      syncTocOpen(desktopMq.matches);
      if (typeof desktopMq.addEventListener === 'function') {
        desktopMq.addEventListener('change', (ev) => syncTocOpen(ev.matches));
      }
    }
  }

  function scrollToInitialHash() {
    if (!window.location || !window.location.hash || window.location.hash.length < 2) return;
    const rawId = window.location.hash.slice(1);
    if (!/^[a-z0-9_-]+$/i.test(rawId)) return;
    const target = document.getElementById(rawId);
    if (target && typeof target.scrollIntoView === 'function') {
      target.scrollIntoView();
    }
  }

  function init() {
    let stored = '';
    try {
      stored = localStorage.getItem('jarmsoft_locale') || '';
    } catch (_) {}
    const navLangs =
      navigator.languages && navigator.languages.length
        ? Array.from(navigator.languages)
        : [navigator.language || 'en'];
    const initial = resolveInitialLang(window.location.search, stored, navLangs);
    applyLang(initial);
    bindEvents();
    scrollToInitialHash();
  }

  init();
})();
