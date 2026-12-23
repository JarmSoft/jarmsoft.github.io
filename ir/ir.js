(function () {
  "use strict";

  var KNOWN_SLUGS = {
    presi: "com.jarmsoft.president",
    president: "com.jarmsoft.president",
    addmysteps: "com.jarmsoft.addmysteps",
    mindicoat: "com.jarmsoft.mindicoat",
    mendikot: "com.jarmsoft.mindicoat",
    walkingpad: "com.jarmsoft.walkingpadstepcounter",
    loancalculator: "com.jarmsoft.loancalculator",
    boxyield: "com.jarmsoft.boxyield",
    vinku: "com.jarmsoft.vinku",
    mineanalyzer: "com.jarmsoft.mineanalyzer",
    bigtwo: "com.jarmsoft.bigtwo",
    crazyeights: "com.jarmsoft.crazyeights",
    wipeshot: "com.jarmsoft.wipeshot",
    digiroll: "com.jarmsoft.digiroll",
    terrakit: "com.jarmsoft.terrakit",
    rewindsleeptimer: "com.jarmsoft.rewindsleeptimer"
  };

  function isSpanish() {
    var lang = (navigator.language || "es").toLowerCase();
    return lang.indexOf("es") === 0;
  }

  function cleanToken(value, fallback) {
    var cleaned = String(value || "")
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9._-]+/g, "_")
      .replace(/^_+|_+$/g, "");
    return cleaned || fallback;
  }

  function buildPlayReferrerUrl(pkg, source, medium, campaign) {
    var src = cleanToken(source, "social");
    var med = cleanToken(medium, "social");
    var camp = cleanToken(campaign, "jarmsoft_bio");
    var ref = "utm_source=" + src + "&utm_medium=" + med + "&utm_campaign=" + camp;
    return (
      "https://play.google.com/store/apps/details?id=" +
      encodeURIComponent(pkg) +
      "&referrer=" +
      encodeURIComponent(ref)
    );
  }

  function resolveLocaleEntry(app, es) {
    var locales = (app && app.locales) || {};
    var nav = (navigator.language || "").trim();
    var candidates = [nav];
    if (es) {
      candidates.push("es-ES", "es-419", "es", "en-US", "en-GB");
    } else {
      candidates.push("en-US", "en-GB", "es-ES");
    }
    for (var i = 0; i < candidates.length; i++) {
      var key = candidates[i];
      if (key && locales[key]) return locales[key];
    }
    var keys = Object.keys(locales);
    return keys.length ? locales[keys[0]] : {};
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderAppCard(app, opts) {
    var es = opts.es;
    var loc = resolveLocaleEntry(app, es);
    var title = loc.title || app.slug || app.package;
    var shortDesc = loc.short || loc.summary || "";
    var iconRel = loc.icon || app.icon || "";
    var iconUrl = iconRel ? "../" + iconRel.replace(/^\.?\//, "") : "";
    var badge = opts.badge || "";
    var href = buildPlayReferrerUrl(
      app.package,
      opts.source || "bio",
      opts.medium || "social_bio",
      opts.campaign || "bio_" + cleanToken(app.slug || app.package, "app")
    );
    var cta = es ? "Instalar" : "Get app";
    return (
      '<a class="app-card' +
      (opts.featured ? " is-featured" : "") +
      '" href="' +
      escapeHtml(href) +
      '" rel="noopener noreferrer">' +
      (iconUrl
        ? '<img class="app-icon" src="' + escapeHtml(iconUrl) + '" alt="" loading="lazy" referrerpolicy="no-referrer">'
        : '<div class="app-icon"></div>') +
      '<div class="app-body">' +
      '<div class="app-top"><span class="app-name">' +
      escapeHtml(title) +
      "</span>" +
      (badge ? '<span class="app-badge">' + escapeHtml(badge) + "</span>" : "") +
      "</div>" +
      (shortDesc ? '<div class="app-desc">' + escapeHtml(shortDesc) + "</div>" : "") +
      "</div>" +
      '<span class="app-cta">' +
      escapeHtml(cta) +
      "</span>" +
      "</a>"
    );
  }

  function triggerDirectRedirect(pkg, source, medium, campaign, es) {
    var playUrl = buildPlayReferrerUrl(pkg, source, medium, campaign);
    var panel = document.getElementById("redirect-panel");
    var title = document.getElementById("redirect-title");
    var desc = document.getElementById("redirect-desc");
    var btn = document.getElementById("redirect-btn");
    if (panel) panel.classList.remove("hidden");
    if (title) title.textContent = es ? "Abriendo Google Play…" : "Opening Google Play…";
    if (desc) {
      desc.textContent = es
        ? "Si Google Play no se abre solo en un segundo, pulsa el botón de abajo."
        : "If Google Play does not open automatically, tap the button below.";
    }
    if (btn) {
      btn.href = playUrl;
      btn.textContent = es ? "Abrir en Google Play" : "Open in Google Play";
    }
    try {
      window.location.replace(playUrl);
    } catch (e) {
      window.location.href = playUrl;
    }
  }

  function loadJson(url) {
    return fetch(url, { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) return null;
        return r.json();
      })
      .catch(function () {
        return null;
      });
  }

  function init() {
    var es = isSpanish();
    var params = new URLSearchParams(window.location.search || "");
    var rawApp = (params.get("app") || (window.location.hash || "").replace(/^#\/?/, "")).trim();
    var source = params.get("s") || params.get("source") || params.get("utm_source") || "bio";
    var medium = params.get("m") || params.get("medium") || (rawApp ? "social" : "social_bio");
    var campaign = params.get("c") || params.get("campaign") || params.get("utm_campaign") || "";

    if (!es) {
      document.documentElement.lang = "en";
      var h1 = document.getElementById("hub-title");
      var sub = document.getElementById("hub-subtitle");
      var fh = document.getElementById("featured-heading");
      var ah = document.getElementById("all-heading");
      var srch = document.getElementById("hub-search");
      var cat = document.getElementById("catalog-link");
      if (h1) h1.textContent = "JarmSoft apps on Google Play";
      if (sub) sub.textContent = "Pick the app you just saw in our videos.";
      if (fh) fh.textContent = "Featured in our videos";
      if (ah) ah.textContent = "All JarmSoft apps";
      if (srch) {
        srch.placeholder = "Search apps (President, AddMySteps…)";
        srch.setAttribute("aria-label", "Search JarmSoft apps");
      }
      if (cat) cat.textContent = "Browse full JarmSoft web catalog";
    }

    // Redirección instantánea si el slug o paquete ya es conocido
    if (rawApp) {
      var low = rawApp.toLowerCase();
      if (KNOWN_SLUGS[low]) {
        triggerDirectRedirect(KNOWN_SLUGS[low], source, medium, campaign || low + "_direct", es);
        return;
      }
      if (/^com\.[a-z0-9_]+\.[a-z0-9_]+$/i.test(rawApp)) {
        triggerDirectRedirect(rawApp, source, medium, campaign || "direct", es);
        return;
      }
    }

    Promise.all([loadJson("../data/social_links.json"), loadJson("../data/apps.json")]).then(function (res) {
      var socialCfg = res[0] || {};
      var appsData = res[1] || {};
      var apps = Array.isArray(appsData.apps) ? appsData.apps : [];
      var campaigns = socialCfg.campaigns || {};

      // Modo redirección por campaña (?c=presi_bares_qr) o por slug en apps.json
      if (campaign && campaigns[campaign] && campaigns[campaign].package) {
        triggerDirectRedirect(
          campaigns[campaign].package,
          source,
          medium || "social",
          campaigns[campaign].utm_campaign || campaign,
          es
        );
        return;
      }
      if (rawApp) {
        var lowApp = rawApp.toLowerCase();
        for (var i = 0; i < apps.length; i++) {
          var a = apps[i];
          var aliases = Array.isArray(a.aliases) ? a.aliases : [];
          if (
            String(a.slug || "").toLowerCase() === lowApp ||
            String(a.package || "").toLowerCase() === lowApp ||
            aliases.some(function (al) {
              return String(al || "").toLowerCase() === lowApp;
            })
          ) {
            triggerDirectRedirect(a.package, source, medium || "social", campaign || lowApp + "_direct", es);
            return;
          }
        }
      }

      // Modo Escaparate Link-in-Bio de la cuenta única JarmSoft
      var hubPanel = document.getElementById("hub-panel");
      if (hubPanel) hubPanel.classList.remove("hidden");

      var byPkg = {};
      apps.forEach(function (a) {
        if (a && a.package) byPkg[a.package] = a;
      });

      var featuredCfg = Array.isArray(socialCfg.featured) ? socialCfg.featured : [];
      var featuredPkgs = {};
      var featuredHtml = [];
      featuredCfg.forEach(function (item) {
        var app = byPkg[item.package];
        if (!app) return;
        featuredPkgs[app.package] = true;
        featuredHtml.push(
          renderAppCard(app, {
            es: es,
            featured: true,
            source: source,
            medium: "social_bio",
            campaign: item.campaign || "bio_" + (item.slug || app.slug),
            badge: es ? item.badge_es || "Destacada" : item.badge_en || "Featured"
          })
        );
      });

      var featuredWrap = document.getElementById("featured-wrap");
      var featuredList = document.getElementById("featured-list");
      if (featuredHtml.length && featuredWrap && featuredList) {
        featuredWrap.classList.remove("hidden");
        featuredList.innerHTML = featuredHtml.join("");
      }

      var allList = document.getElementById("all-list");
      var searchInput = document.getElementById("hub-search");

      function drawAll(query) {
        var q = String(query || "").trim().toLowerCase();
        var filtered = apps.filter(function (a) {
          if (!q) return true;
          var loc = resolveLocaleEntry(a, es);
          var hay = [a.slug, a.package, loc.title, loc.short].concat(a.aliases || []).join(" ").toLowerCase();
          return hay.indexOf(q) !== -1;
        });
        if (allList) {
          allList.innerHTML = filtered
            .map(function (a) {
              return renderAppCard(a, {
                es: es,
                featured: false,
                source: source,
                medium: "social_bio",
                campaign: "bio_" + cleanToken(a.slug || a.package, "app")
              });
            })
            .join("");
        }
      }

      drawAll("");
      if (searchInput) {
        searchInput.addEventListener("input", function (ev) {
          drawAll(ev.target.value);
        });
      }
    });
  }

  init();
})();
