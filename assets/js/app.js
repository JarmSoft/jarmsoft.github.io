(() => {
  'use strict';

  const SUPPORTED_LOCALES = [
    'es-ES', 'es-419',
    'en-US', 'en-GB', 'en-IN',
    'fr-FR', 'de-DE',
    'pt-BR', 'pt-PT',
    'it-IT',
  ];
  const SUPPORTED_BASE_LANGS = ['es', 'en', 'fr', 'de', 'pt', 'it'];
  const CATEGORY_ORDER = ['all', 'games', 'health', 'finance', 'guides', 'productivity', 'utilities'];

  const UI_STRINGS = {
    es: {
      pageTitle: 'JarmSoft — Aplicaciones Android',
      pageDescription: 'Catálogo oficial de aplicaciones Android de JarmSoft: juegos de cartas, salud y deporte, finanzas y guías.',
      tagline: 'Apps Android útiles, rápidas y cuidadas al detalle',
      playProfile: 'Google Play',
      promoText: '¿Buscas otra app de JarmSoft? Aquí tienes el resto de nuestro catálogo.',
      promoReset: 'Ver orden normal',
      all: 'Todas',
      categories: {
        games: 'Juegos de cartas',
        health: 'Salud y deporte',
        finance: 'Finanzas',
        guides: 'Guías gaming',
        productivity: 'Productividad',
        utilities: 'Utilidades',
      },
      searchPlaceholder: 'Buscar app...',
      noResults: 'No hay apps que coincidan con tu búsqueda.',
      clearFilters: 'Mostrar todas',
      viewScreenshots: 'Ver capturas',
      getOnPlayShort: 'Google Play',
      getOnPlay: 'Obtener en Google Play',
      cameFromHere: 'Desde aquí llegaste',
      privacy: 'Política de privacidad',
      terms: 'Términos de uso',
      support: 'Soporte',
      legalDirectoryTitle: 'Políticas de privacidad y términos por app',
      generalPrivacy: 'Política de privacidad general',
      close: 'Cerrar',
      themeToLight: 'Cambiar a modo claro',
      themeToDark: 'Cambiar a modo oscuro',
      langLabel: 'Idioma y región',
      zoomImage: 'Ampliar captura',
    },
    en: {
      pageTitle: 'JarmSoft — Android Apps',
      pageDescription: 'Official Android app portfolio by JarmSoft: offline card games, health & fitness, finance tools, and gaming guides.',
      tagline: 'Useful, fast & thoughtfully crafted Android apps',
      playProfile: 'Google Play',
      promoText: 'Looking for another JarmSoft app? Explore the rest of our catalog.',
      promoReset: 'Reset order',
      all: 'All',
      categories: {
        games: 'Card games',
        health: 'Health & fitness',
        finance: 'Finance',
        guides: 'Gaming guides',
        productivity: 'Productivity',
        utilities: 'Utilities',
      },
      searchPlaceholder: 'Search apps...',
      noResults: 'No apps match your search.',
      clearFilters: 'Show all',
      viewScreenshots: 'Screenshots',
      getOnPlayShort: 'Google Play',
      getOnPlay: 'Get it on Google Play',
      cameFromHere: 'You came from here',
      privacy: 'Privacy Policy',
      terms: 'Terms of Use',
      support: 'Support',
      legalDirectoryTitle: 'Privacy policies & terms by app',
      generalPrivacy: 'General Privacy Policy',
      close: 'Close',
      themeToLight: 'Switch to light mode',
      themeToDark: 'Switch to dark mode',
      langLabel: 'Language & region',
      zoomImage: 'Enlarge screenshot',
    },
    fr: {
      pageTitle: 'JarmSoft — Applications Android',
      pageDescription: 'Catalogue officiel des applications Android de JarmSoft : jeux de cartes, sport et santé, finance et guides.',
      tagline: 'Des apps Android utiles, rapides et soignées',
      playProfile: 'Google Play',
      promoText: 'Envie de découvrir une autre app JarmSoft ? Voici le reste du catalogue.',
      promoReset: 'Ordre normal',
      all: 'Toutes',
      categories: {
        games: 'Jeux de cartes',
        health: 'Santé & sport',
        finance: 'Finance',
        guides: 'Guides gaming',
        productivity: 'Productivité',
        utilities: 'Utilitaires',
      },
      searchPlaceholder: 'Rechercher...',
      noResults: 'Aucune application trouvée.',
      clearFilters: 'Tout afficher',
      viewScreenshots: 'Aperçu',
      getOnPlayShort: 'Google Play',
      getOnPlay: 'Télécharger sur Google Play',
      cameFromHere: 'Vous venez d’ici',
      privacy: 'Confidentialité',
      terms: 'Conditions',
      support: 'Support',
      legalDirectoryTitle: 'Politiques de confidentialité et conditions par app',
      generalPrivacy: 'Politique de confidentialité générale',
      close: 'Fermer',
      themeToLight: 'Passer en mode clair',
      themeToDark: 'Passer en mode sombre',
      langLabel: 'Langue et région',
      zoomImage: 'Agrandir la capture',
    },
    de: {
      pageTitle: 'JarmSoft — Android-Apps',
      pageDescription: 'Offizielles Android-App-Portfolio von JarmSoft: Kartenspiele, Gesundheit & Fitness, Finanzen und Gaming-Guides.',
      tagline: 'Nützliche, schnelle & sorgfältig entwickelte Android-Apps',
      playProfile: 'Google Play',
      promoText: 'Auf der Suche nach einer weiteren JarmSoft-App? Entdecke unseren Katalog.',
      promoReset: 'Standardreihenfolge',
      all: 'Alle',
      categories: {
        games: 'Kartenspiele',
        health: 'Gesundheit & Fitness',
        finance: 'Finanzen',
        guides: 'Gaming-Guides',
        productivity: 'Produktivität',
        utilities: 'Dienstprogramme',
      },
      searchPlaceholder: 'App suchen...',
      noResults: 'Keine passenden Apps gefunden.',
      clearFilters: 'Alle anzeigen',
      viewScreenshots: 'Screenshots',
      getOnPlayShort: 'Google Play',
      getOnPlay: 'Bei Google Play laden',
      cameFromHere: 'Von hier gestartet',
      privacy: 'Datenschutz',
      terms: 'Nutzungsbedingungen',
      support: 'Support',
      legalDirectoryTitle: 'Datenschutz & Bedingungen pro App',
      generalPrivacy: 'Allgemeine Datenschutzerklärung',
      close: 'Schließen',
      themeToLight: 'Hellen Modus aktivieren',
      themeToDark: 'Dunklen Modus aktivieren',
      langLabel: 'Sprache & Region',
      zoomImage: 'Screenshot vergrößern',
    },
    pt: {
      pageTitle: 'JarmSoft — Aplicações Android',
      pageDescription: 'Portfólio oficial de apps Android da JarmSoft: jogos de cartas, saúde e desporto, finanças e guias.',
      tagline: 'Apps Android úteis, rápidas e cuidadas ao detalhe',
      playProfile: 'Google Play',
      promoText: 'À procura de outra app da JarmSoft? Descubra o resto do catálogo.',
      promoReset: 'Ordem normal',
      all: 'Todas',
      categories: {
        games: 'Jogos de cartas',
        health: 'Saúde e fitness',
        finance: 'Finanças',
        guides: 'Guias gaming',
        productivity: 'Produtividade',
        utilities: 'Utilitários',
      },
      searchPlaceholder: 'Procurar app...',
      noResults: 'Nenhuma app encontrada.',
      clearFilters: 'Mostrar todas',
      viewScreenshots: 'Ver ecrãs',
      getOnPlayShort: 'Google Play',
      getOnPlay: 'Obter no Google Play',
      cameFromHere: 'Veio daqui',
      privacy: 'Privacidade',
      terms: 'Termos de uso',
      support: 'Suporte',
      legalDirectoryTitle: 'Políticas de privacidade e termos por app',
      generalPrivacy: 'Política de privacidade geral',
      close: 'Fechar',
      themeToLight: 'Mudar para modo claro',
      themeToDark: 'Mudar para modo escuro',
      langLabel: 'Idioma e região',
      zoomImage: 'Ampliar captura',
    },
    it: {
      pageTitle: 'JarmSoft — App Android',
      pageDescription: 'Catalogo ufficiale delle app Android JarmSoft: giochi di carte, salute e fitness, finanza e guide.',
      tagline: 'App Android utili, veloci e curate nei dettagli',
      playProfile: 'Google Play',
      promoText: 'Cerchi un’altra app JarmSoft? Scopri il resto del catalogo.',
      promoReset: 'Ordine normale',
      all: 'Tutte',
      categories: {
        games: 'Giochi di carte',
        health: 'Salute e fitness',
        finance: 'Finanza',
        guides: 'Guide gaming',
        productivity: 'Produttività',
        utilities: 'Utilità',
      },
      searchPlaceholder: 'Cerca app...',
      noResults: 'Nessuna app trovata.',
      clearFilters: 'Mostra tutte',
      viewScreenshots: 'Anteprima',
      getOnPlayShort: 'Google Play',
      getOnPlay: 'Scarica su Google Play',
      cameFromHere: 'Sei arrivato da qui',
      privacy: 'Privacy',
      terms: 'Termini d’uso',
      support: 'Supporto',
      legalDirectoryTitle: 'Informative sulla privacy e termini per app',
      generalPrivacy: 'Informativa sulla privacy generale',
      close: 'Chiudi',
      themeToLight: 'Passa alla modalità chiara',
      themeToDark: 'Passa alla modalità scura',
      langLabel: 'Lingua e regione',
      zoomImage: 'Ingrandisci schermata',
    },
  };

  const state = {
    data: null,
    locale: 'en-US',
    category: 'all',
    query: '',
    forceSearch: false,
    fromSlug: null,
    activeAppSlug: null,
    lastTrigger: null,
  };

  const els = {
    tagline: document.getElementById('brand-tagline'),
    playProfileLink: document.getElementById('play-profile-link'),
    playProfileLabel: document.getElementById('play-profile-label'),
    langSelect: document.getElementById('lang-select'),
    themeToggle: document.getElementById('theme-toggle'),
    promoBanner: document.getElementById('promo-banner'),
    promoText: document.getElementById('promo-text'),
    promoReset: document.getElementById('promo-reset'),
    filtersBar: document.getElementById('filters-bar'),
    searchWrap: document.getElementById('search-wrap'),
    searchInput: document.getElementById('search-input'),
    appsGrid: document.getElementById('apps-grid'),
    sheetBackdrop: document.getElementById('sheet-backdrop'),
    sheetClose: document.getElementById('sheet-close'),
    sheetIcon: document.getElementById('sheet-icon'),
    sheetTitle: document.getElementById('sheet-title'),
    sheetMeta: document.getElementById('sheet-meta'),
    sheetGallery: document.getElementById('sheet-gallery'),
    sheetSummary: document.getElementById('sheet-summary'),
    sheetHighlights: document.getElementById('sheet-highlights'),
    sheetLegalLinks: document.getElementById('sheet-legal-links'),
    sheetCta: document.getElementById('sheet-cta'),
    lightbox: document.getElementById('lightbox'),
    lightboxImg: document.getElementById('lightbox-img'),
    lightboxClose: document.getElementById('lightbox-close'),
    footerPrivacy: document.getElementById('footer-privacy'),
    footerSupport: document.getElementById('footer-support'),
    legalSummary: document.getElementById('legal-directory-summary'),
    legalGrid: document.getElementById('legal-directory-grid'),
  };

  function getTimezoneSafe() {
    try {
      return Intl.DateTimeFormat().resolvedOptions().timeZone || '';
    } catch (_) {
      return '';
    }
  }

  function resolveRegionFromTimezone(baseLang) {
    const tz = getTimezoneSafe();
    if (baseLang === 'es') {
      return tz.startsWith('America/') ? 'es-419' : 'es-ES';
    }
    if (baseLang === 'en') {
      if (tz === 'Europe/London' || tz === 'Europe/Belfast') return 'en-GB';
      if (tz === 'Asia/Kolkata' || tz === 'Asia/Calcutta') return 'en-IN';
      return 'en-US';
    }
    if (baseLang === 'pt') {
      if (tz === 'Europe/Lisbon' || tz === 'Atlantic/Azores' || tz === 'Atlantic/Madeira') return 'pt-PT';
      return 'pt-BR';
    }
    if (baseLang === 'fr') return 'fr-FR';
    if (baseLang === 'de') return 'de-DE';
    if (baseLang === 'it') return 'it-IT';
    return 'en-US';
  }

  function normalizeLocale(raw) {
    if (!raw || typeof raw !== 'string') return null;
    const parts = raw.trim().replace(/_/g, '-').split('-').filter(Boolean);
    if (!parts.length) return null;
    const base = parts[0].toLowerCase();
    if (!SUPPORTED_BASE_LANGS.includes(base)) return null;

    if (parts.length === 1) {
      return resolveRegionFromTimezone(base);
    }

    const region = parts[parts.length - 1].toUpperCase();
    if (base === 'es') {
      return region === 'ES' ? 'es-ES' : 'es-419';
    }
    if (base === 'en') {
      if (region === 'GB' || region === 'UK' || region === 'AU' || region === 'IE' || region === 'NZ') return 'en-GB';
      if (region === 'IN') return 'en-IN';
      return 'en-US';
    }
    if (base === 'pt') {
      return region === 'PT' ? 'pt-PT' : 'pt-BR';
    }
    if (base === 'fr') return 'fr-FR';
    if (base === 'de') return 'de-DE';
    if (base === 'it') return 'it-IT';
    return 'en-US';
  }

  function detectInitialLocale(params) {
    const fromUrl = normalizeLocale(params.get('locale') || params.get('lang'));
    if (fromUrl) return fromUrl;
    try {
      const saved = localStorage.getItem('jarmsoft_locale');
      if (saved && SUPPORTED_LOCALES.includes(saved)) return saved;
    } catch (_) {}
    const langs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
    for (const l of langs) {
      const norm = normalizeLocale(l);
      if (norm) return norm;
    }
    return 'en-US';
  }

  function getUiStrings() {
    const base = state.locale.split('-')[0];
    return UI_STRINGS[base] || UI_STRINGS.en;
  }

  function safeRelPath(raw) {
    if (!raw || typeof raw !== 'string') return '';
    const trimmed = raw.trim();
    if (!trimmed || trimmed.includes(':') || trimmed.startsWith('//') || trimmed.includes('..')) {
      return '';
    }
    return trimmed;
  }

  function getAppLocaleData(app) {
    const loc = (app.locales && (app.locales[state.locale] || app.locales['en-US'])) || {};
    const rawShots = (Array.isArray(loc.screenshots) && loc.screenshots.length) ? loc.screenshots : app.screenshots;
    return {
      title: loc.title || app.slug,
      short: loc.short || '',
      summary: loc.summary || '',
      highlights: Array.isArray(loc.highlights) ? loc.highlights : [],
      icon: safeRelPath(loc.icon || app.icon),
      screenshots: (rawShots || []).map(safeRelPath).filter(Boolean),
    };
  }

  function resolveFromSlug(rawFrom, apps) {
    if (!rawFrom || !apps) return null;
    const clean = rawFrom.trim().toLowerCase();
    for (const app of apps) {
      if (app.slug === clean || app.package.toLowerCase() === clean) return app.slug;
      if (Array.isArray(app.aliases) && app.aliases.includes(clean)) return app.slug;
    }
    return null;
  }

  function buildPlayUrl(pkg) {
    const campaign = state.fromSlug ? state.fromSlug : 'direct';
    const medium = state.fromSlug ? 'cross_promo' : 'portfolio';
    const referrer = `utm_source=jarmsoft_web&utm_medium=${medium}&utm_campaign=${campaign}`;
    return `https://play.google.com/store/apps/details?id=${encodeURIComponent(pkg)}&referrer=${encodeURIComponent(referrer)}`;
  }

  function playSvg() {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('fill', 'currentColor');
    path.setAttribute('d', 'M3.6 2.3a1.5 1.5 0 0 0-.6 1.2v17a1.5 1.5 0 0 0 .6 1.2l.1.1 9.5-9.5v-.2L3.7 2.2l-.1.1Zm12.7 12.8-3.1-3.1v-.2l3.1-3.1.1.1 3.7 2.1c1.1.6 1.1 1.6 0 2.2l-3.7 2.1-.1-.1Zm-3.2 3.2-9.2 5.2c.4.1.9 0 1.4-.3l10.9-6.2-3.1 1.3Zm0-12.6 3.1 1.3L5.3.8C4.8.5 4.3.4 3.9.5l9.2 5.2Z');
    svg.appendChild(path);
    return svg;
  }

  function checkSvg() {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 20 20');
    svg.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('fill', 'currentColor');
    path.setAttribute('d', 'M16.7 5.3a1 1 0 0 1 0 1.4l-7.5 7.5a1 1 0 0 1-1.4 0l-3.5-3.5a1 1 0 1 1 1.4-1.4l2.8 2.8 6.8-6.8a1 1 0 0 1 1.4 0Z');
    svg.appendChild(path);
    return svg;
  }

  function getOrderedApps() {
    const apps = [...state.data.apps];
    if (!state.fromSlug) return apps;
    const originApp = apps.find((a) => a.slug === state.fromSlug);
    if (!originApp) return apps;

    const sameCat = apps.filter((a) => a.slug !== originApp.slug && a.category === originApp.category);
    const otherCat = apps.filter((a) => a.slug !== originApp.slug && a.category !== originApp.category);
    return [...sameCat, ...otherCat, originApp];
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    const t = getUiStrings();
    const isDark = theme === 'dark';
    els.themeToggle.setAttribute('aria-pressed', String(isDark));
    els.themeToggle.setAttribute('aria-label', isDark ? t.themeToLight : t.themeToDark);
    els.themeToggle.setAttribute('title', isDark ? t.themeToLight : t.themeToDark);
  }

  function updateStaticTranslations() {
    const t = getUiStrings();
    document.documentElement.lang = state.locale;
    document.title = t.pageTitle;
    const metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc) metaDesc.setAttribute('content', t.pageDescription);

    els.tagline.textContent = t.tagline;
    els.playProfileLabel.textContent = t.playProfile;
    els.langSelect.value = state.locale;
    els.langSelect.setAttribute('aria-label', t.langLabel);
    els.promoText.textContent = t.promoText;
    els.promoReset.textContent = t.promoReset;
    els.promoBanner.hidden = !state.fromSlug;

    if (els.searchInput) {
      els.searchInput.placeholder = t.searchPlaceholder;
      els.searchInput.setAttribute('aria-label', t.searchPlaceholder);
    }
    if (els.searchWrap && state.data) {
      els.searchWrap.hidden = !(state.data.apps.length > 9 || state.forceSearch);
    }

    els.sheetClose.setAttribute('aria-label', t.close);
    els.lightboxClose.setAttribute('aria-label', t.close);
    els.footerPrivacy.textContent = t.generalPrivacy;
    els.footerSupport.textContent = t.support;
    els.legalSummary.textContent = t.legalDirectoryTitle;

    applyTheme(document.documentElement.getAttribute('data-theme') || 'light');
  }

  function renderFilters() {
    const t = getUiStrings();
    const apps = state.data.apps;
    const counts = { all: apps.length };
    for (const app of apps) {
      counts[app.category] = (counts[app.category] || 0) + 1;
    }

    const extraCats = Object.keys(counts).filter((c) => !CATEGORY_ORDER.includes(c));
    const orderedCats = [...CATEGORY_ORDER, ...extraCats];

    els.filtersBar.replaceChildren();
    for (const cat of orderedCats) {
      if (cat !== 'all' && !counts[cat]) continue;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'filter-pill';
      btn.setAttribute('aria-pressed', String(state.category === cat));
      btn.dataset.category = cat;

      const label = document.createElement('span');
      label.textContent = cat === 'all' ? t.all : (t.categories[cat] || cat);

      const count = document.createElement('span');
      count.className = 'filter-count';
      count.textContent = String(counts[cat]);

      btn.append(label, count);
      btn.addEventListener('click', () => {
        state.category = cat;
        renderFilters();
        renderGrid();
      });
      els.filtersBar.appendChild(btn);
    }
  }

  function createMetaBadges(app, isOrigin) {
    const t = getUiStrings();
    const frag = document.createDocumentFragment();

    const catBadge = document.createElement('span');
    catBadge.className = 'cat-badge';
    catBadge.textContent = t.categories[app.category] || app.category;
    frag.appendChild(catBadge);

    if (typeof app.rating === 'number' && app.rating >= 4.0) {
      const ratingBadge = document.createElement('span');
      ratingBadge.className = 'rating-badge';
      ratingBadge.textContent = `★ ${app.rating.toFixed(1)}`;
      frag.appendChild(ratingBadge);
    }

    if (isOrigin) {
      const originBadge = document.createElement('span');
      originBadge.className = 'origin-badge';
      originBadge.textContent = t.cameFromHere;
      frag.appendChild(originBadge);
    }
    return frag;
  }

  function normalizeSearchText(str) {
    return (str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function renderGrid() {
    const t = getUiStrings();
    const q = normalizeSearchText(state.query.trim());
    const apps = getOrderedApps().filter((app) => {
      if (state.category !== 'all' && app.category !== state.category) return false;
      if (!q) return true;
      const loc = getAppLocaleData(app);
      const haystack = normalizeSearchText(`${loc.title} ${loc.short} ${loc.summary}`);
      return haystack.includes(q);
    });

    els.appsGrid.replaceChildren();

    if (!apps.length) {
      const empty = document.createElement('div');
      empty.className = 'empty-state';
      const p = document.createElement('p');
      p.textContent = t.noResults;
      const resetBtn = document.createElement('button');
      resetBtn.type = 'button';
      resetBtn.className = 'btn btn-secondary';
      resetBtn.textContent = t.clearFilters;
      resetBtn.addEventListener('click', () => {
        state.category = 'all';
        state.query = '';
        if (els.searchInput) els.searchInput.value = '';
        renderFilters();
        renderGrid();
      });
      empty.append(p, resetBtn);
      els.appsGrid.appendChild(empty);
      return;
    }

    for (const app of apps) {
      const loc = getAppLocaleData(app);
      const isOrigin = state.fromSlug === app.slug;

      const card = document.createElement('article');
      card.className = isOrigin ? 'app-card app-card--origin' : 'app-card';

      const mainTrigger = document.createElement('button');
      mainTrigger.type = 'button';
      mainTrigger.className = 'card-main-trigger';
      mainTrigger.setAttribute('aria-label', `${loc.title} — ${t.viewScreenshots}`);
      mainTrigger.addEventListener('click', () => openSheet(app.slug, mainTrigger));

      const top = document.createElement('div');
      top.className = 'card-top';

      const icon = document.createElement('img');
      icon.className = 'app-icon';
      icon.src = loc.icon;
      icon.alt = loc.title;
      icon.width = 64;
      icon.height = 64;
      icon.loading = 'lazy';

      const heading = document.createElement('div');
      heading.className = 'card-heading';

      const title = document.createElement('h2');
      title.className = 'app-title';
      title.textContent = loc.title;

      const meta = document.createElement('div');
      meta.className = 'card-meta';
      meta.appendChild(createMetaBadges(app, isOrigin));

      heading.append(title, meta);
      top.append(icon, heading);

      const shortDesc = document.createElement('p');
      shortDesc.className = 'app-short';
      shortDesc.textContent = loc.short;

      const thumbs = document.createElement('div');
      thumbs.className = 'card-thumbs';
      for (const shot of loc.screenshots.slice(0, 3)) {
        const img = document.createElement('img');
        img.className = 'card-thumb';
        img.src = shot;
        img.alt = '';
        img.loading = 'lazy';
        thumbs.appendChild(img);
      }

      mainTrigger.append(top, shortDesc, thumbs);

      const actions = document.createElement('div');
      actions.className = 'card-actions';

      const previewBtn = document.createElement('button');
      previewBtn.type = 'button';
      previewBtn.className = 'btn btn-secondary';
      previewBtn.textContent = t.viewScreenshots;
      previewBtn.addEventListener('click', () => openSheet(app.slug, previewBtn));

      const playLink = document.createElement('a');
      playLink.className = 'btn btn-primary';
      playLink.href = buildPlayUrl(app.package);
      playLink.target = '_blank';
      playLink.rel = 'noopener noreferrer';
      const playLabel = document.createElement('span');
      playLabel.textContent = t.getOnPlayShort;
      playLink.append(playSvg(), playLabel);

      actions.append(previewBtn, playLink);
      card.append(mainTrigger, actions);
      els.appsGrid.appendChild(card);
    }
  }

  function renderLegalDirectory() {
    const t = getUiStrings();
    els.legalGrid.replaceChildren();
    for (const app of state.data.apps) {
      const loc = getAppLocaleData(app);
      const item = document.createElement('div');
      item.className = 'legal-item';

      const name = document.createElement('span');
      name.className = 'legal-item-name';
      name.textContent = loc.title;

      const links = document.createElement('span');
      links.className = 'legal-item-links';

      if (safeRelPath(app.privacy)) {
        const p = document.createElement('a');
        p.href = safeRelPath(app.privacy);
        p.textContent = t.privacy;
        links.appendChild(p);
      }
      if (safeRelPath(app.terms)) {
        const tm = document.createElement('a');
        tm.href = safeRelPath(app.terms);
        tm.textContent = t.terms;
        links.appendChild(tm);
      }

      item.append(name, links);
      els.legalGrid.appendChild(item);
    }
  }

  function openSheet(slug, triggerEl) {
    const app = state.data.apps.find((a) => a.slug === slug);
    if (!app) return;

    const t = getUiStrings();
    const loc = getAppLocaleData(app);
    state.activeAppSlug = slug;
    state.lastTrigger = triggerEl || document.activeElement;

    els.sheetIcon.src = loc.icon;
    els.sheetIcon.alt = loc.title;
    els.sheetTitle.textContent = loc.title;
    els.sheetMeta.replaceChildren(createMetaBadges(app, state.fromSlug === app.slug));

    els.sheetGallery.replaceChildren();
    loc.screenshots.forEach((shot, index) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'gallery-shot-btn';
      btn.setAttribute('aria-label', `${t.zoomImage} ${index + 1}`);
      const img = document.createElement('img');
      img.className = 'gallery-shot';
      img.src = shot;
      img.alt = `${loc.title} — ${index + 1}`;
      btn.appendChild(img);
      btn.addEventListener('click', () => openLightbox(shot, img.alt));
      els.sheetGallery.appendChild(btn);
    });

    els.sheetSummary.textContent = loc.summary;

    els.sheetHighlights.replaceChildren();
    for (const h of loc.highlights) {
      const li = document.createElement('li');
      const span = document.createElement('span');
      span.textContent = h;
      li.append(checkSvg(), span);
      els.sheetHighlights.appendChild(li);
    }

    els.sheetLegalLinks.replaceChildren();
    if (safeRelPath(app.privacy)) {
      const pLink = document.createElement('a');
      pLink.href = safeRelPath(app.privacy);
      pLink.textContent = t.privacy;
      els.sheetLegalLinks.appendChild(pLink);
    }
    if (safeRelPath(app.terms)) {
      const tLink = document.createElement('a');
      tLink.href = safeRelPath(app.terms);
      tLink.textContent = t.terms;
      els.sheetLegalLinks.appendChild(tLink);
    }

    els.sheetCta.href = buildPlayUrl(app.package);
    els.sheetCta.replaceChildren(playSvg());
    const ctaText = document.createElement('span');
    ctaText.textContent = t.getOnPlay;
    els.sheetCta.appendChild(ctaText);

    els.sheetBackdrop.classList.add('is-open');
    els.sheetBackdrop.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';

    if (window.location.hash !== `#app=${slug}`) {
      history.replaceState(null, '', `${window.location.pathname}${window.location.search}#app=${slug}`);
    }
    els.sheetClose.focus();
  }

  function closeSheet() {
    if (!els.sheetBackdrop.classList.contains('is-open')) return;
    els.sheetBackdrop.classList.remove('is-open');
    els.sheetBackdrop.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    state.activeAppSlug = null;

    if (window.location.hash.startsWith('#app=')) {
      history.replaceState(null, '', `${window.location.pathname}${window.location.search}`);
    }
    if (state.lastTrigger && typeof state.lastTrigger.focus === 'function') {
      state.lastTrigger.focus();
    }
  }

  function openLightbox(src, alt) {
    els.lightboxImg.src = src;
    els.lightboxImg.alt = alt;
    els.lightbox.hidden = false;
    els.lightboxClose.focus();
  }

  function closeLightbox() {
    if (els.lightbox.hidden) return;
    els.lightbox.hidden = true;
    els.lightboxImg.src = '';
    if (els.sheetBackdrop.classList.contains('is-open')) {
      els.sheetClose.focus();
    }
  }

  function bindEvents() {
    els.langSelect.addEventListener('change', (e) => {
      const nextLocale = normalizeLocale(e.target.value) || 'en-US';
      state.locale = nextLocale;
      try {
        localStorage.setItem('jarmsoft_locale', nextLocale);
      } catch (_) {}
      updateStaticTranslations();
      renderFilters();
      renderGrid();
      renderLegalDirectory();
      if (state.activeAppSlug) openSheet(state.activeAppSlug, state.lastTrigger);
    });

    els.themeToggle.addEventListener('click', () => {
      const cur = document.documentElement.getAttribute('data-theme') || 'light';
      const next = cur === 'dark' ? 'light' : 'dark';
      try {
        localStorage.setItem('jarmsoft_theme', next);
      } catch (_) {}
      applyTheme(next);
    });

    els.promoReset.addEventListener('click', () => {
      state.fromSlug = null;
      updateStaticTranslations();
      renderGrid();
    });

    if (els.searchInput) {
      els.searchInput.addEventListener('input', (e) => {
        state.query = e.target.value;
        renderGrid();
      });
    }

    els.sheetClose.addEventListener('click', closeSheet);
    els.sheetBackdrop.addEventListener('click', (e) => {
      if (e.target === els.sheetBackdrop) closeSheet();
    });

    els.lightboxClose.addEventListener('click', closeLightbox);
    els.lightbox.addEventListener('click', (e) => {
      if (e.target === els.lightbox) closeLightbox();
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (!els.lightbox.hidden) {
          closeLightbox();
        } else if (els.sheetBackdrop.classList.contains('is-open')) {
          closeSheet();
        }
      }
    });
  }

  async function init() {
    const params = new URLSearchParams(window.location.search);
    state.locale = detectInitialLocale(params);
    state.forceSearch = params.get('search') === '1';

    try {
      const resp = await fetch('data/apps.json', { cache: 'no-cache' });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.data = await resp.json();
    } catch (err) {
      console.error('Error loading apps catalog:', err);
      return;
    }

    state.fromSlug = resolveFromSlug(params.get('from'), state.data.apps);

    updateStaticTranslations();
    renderFilters();
    renderGrid();
    renderLegalDirectory();
    bindEvents();

    const hashMatch = window.location.hash.match(/^#app=([a-z0-9_-]+)$/i);
    if (hashMatch) {
      openSheet(hashMatch[1], null);
    }
  }

  init();
})();
