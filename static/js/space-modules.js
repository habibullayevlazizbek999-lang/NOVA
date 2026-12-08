/* NOVA Space Hub — modules 6 to 12.
 * Every visible statistic comes from authenticated, server-stored records.
 */
(function () {
  "use strict";

  const root = document.getElementById("spaceApp");
  if (!root) return;

  const i18n = window.NOVA && window.NOVA.i18n ? window.NOVA.i18n : {};
  const prefix = (window.NOVA && window.NOVA.languagePrefix) || "";
  const authenticated = root.dataset.authenticated === "true";
  const contentNode = document.getElementById("nova-space-content");
  if (!contentNode) return;
  const content = JSON.parse(contentNode.textContent);

  const t = (key, values) => {
    let text = i18n[key] || key;
    if (values) {
      Object.keys(values).forEach((name) => {
        text = text.split(`%(${name})s`).join(String(values[name]));
      });
    }
    return text;
  };

  const icon = (name, className) =>
    `<svg class="space-visual ${className || ""}" aria-hidden="true"><use href="#ico-${name || "star"}"></use></svg>`;

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  };

  const html = (markup) => {
    const template = document.createElement("template");
    template.innerHTML = markup.trim();
    return template.content.firstElementChild;
  };

  const htmlFragment = (markup) => {
    const template = document.createElement("template");
    template.innerHTML = markup.trim();
    return template.content;
  };

  const api = async (path, options = {}) => {
    const settings = {
      method: options.method || "GET",
      credentials: "same-origin",
      headers: { Accept: "application/json" },
    };
    if (options.body !== undefined) {
      settings.headers["Content-Type"] = "application/json";
      settings.body = JSON.stringify(options.body);
    }
    if (settings.method !== "GET") {
      settings.headers["X-CSRFToken"] = window.NOVA.csrf();
    }
    const language = prefix.replace("/", "") || "en";
    const separator = path.includes("?") ? "&" : "?";
    const localizedPath = `${path}${separator}lang=${encodeURIComponent(language)}`;
    const response = await fetch(`/api/v1/space/${localizedPath}`, settings);
    let payload = null;
    try {
      payload = await response.json();
    } catch (_error) {
      payload = null;
    }
    if (!response.ok) {
      const message = payload && (payload.error || payload.detail)
        ? payload.error || payload.detail
        : t("spaceError");
      const error = new Error(message);
      error.status = response.status;
      throw error;
    }
    return payload;
  };

  const toast = (message, kind) => {
    if (window.NOVA && typeof window.NOVA.toast === "function") {
      window.NOVA.toast(message, kind || "info");
    }
  };

  const statusNode = document.getElementById("spaceStatus");
  const statusText = document.getElementById("spaceStatusText");
  const errorPanel = document.getElementById("spaceError");
  const retryButton = document.getElementById("spaceRetry");

  const setStatus = (message, busy) => {
    if (statusText) statusText.textContent = message;
    if (statusNode) statusNode.hidden = !busy;
  };

  const moduleHead = (eyebrow, title, subtitle) => `
    <div class="space-module">
      <header class="module-head">
        <div>
          <span class="eyebrow">${eyebrow}</span>
          <h2>${title}</h2>
          <p>${subtitle}</p>
        </div>
      </header>
      <div class="space-module__content"></div>
    </div>`;

  const signInGate = (messageKey) => html(`
    <div class="glass signin-gate">
      ${icon("planet", "signin-gate__icon")}
      <h3>${t("spaceSignInTitle")}</h3>
      <p>${t(messageKey || "spaceSignInText")}</p>
      <a class="btn btn--primary" href="${prefix}/accounts/login/">${t("spaceSignInAction")} <span aria-hidden="true">↗</span></a>
    </div>`);

  const emptyState = (title, text) => html(`
    <div class="empty-state space-empty">
      <h3>${title}</h3>
      <p>${text}</p>
    </div>`);

  const progressBar = (value, target, label) => {
    const percent = target ? Math.min(100, Math.round((value / target) * 100)) : 0;
    return `<div class="space-progress">
      <div class="space-progress__meta"><span>${label}</span><strong>${value} / ${target}</strong></div>
      <div class="space-progress__track" role="progressbar" aria-valuenow="${value}" aria-valuemin="0" aria-valuemax="${target}">
        <span style="width:${percent}%"></span>
      </div>
    </div>`;
  };

  const bodyName = (key) => {
    const body = content.comparison.find((item) => item.id === key);
    return body ? t(body.nameKey) : key;
  };

  const articleTitle = (key) => {
    const article = content.encyclopediaArticles.find((item) => item.id === key);
    return article ? t(article.titleKey) : key;
  };

  const galaxyName = (key) => {
    const object = content.galaxyObjects.find((item) => item.id === key);
    return object ? object.name : key;
  };

  const missionName = (key) => {
    const mission = content.missions.find((item) => item.id === key);
    return mission ? mission.name : key;
  };

  const labelForTopic = (eventType, key) => {
    if (eventType === "body") return bodyName(key);
    if (eventType === "article") return articleTitle(key);
    if (eventType === "galaxy") return galaxyName(key);
    if (eventType === "mission") return missionName(key);
    if (eventType === "fact") {
      const fact = content.dailyFacts.find((item) => item.id === key);
      return fact ? t(fact.textKey) : key;
    }
    const stop = content.tourStops.find((item) => item.id === key);
    return stop ? t(stop.nameKey) : key;
  };

  const visualForArticle = (article) => icon(article.visual || "star", "space-card__visual");

  const state = {
    active: "profile",
    loaded: {},
    profile: null,
    badges: null,
    library: null,
    challenges: null,
    analytics: null,
    scienceFeed: null,
  };
  let disposeGalaxy = null;

  function renderInto(name, node) {
    const target = document.getElementById(`${name}Body`);
    if (!target) return;
    target.className = "";
    target.replaceChildren(node);
  }

  function renderFailure(name, error) {
    const box = html(`
      <div class="empty-state space-empty">
        <h3>${t("spaceError")}</h3>
        <p></p>
        <button class="btn btn--primary" type="button" data-reload="${name}">${t("spaceRetry")}</button>
      </div>`);
    box.querySelector("p").textContent = error && error.message ? error.message : t("actionFailed");
    box.querySelector("[data-reload]").addEventListener("click", () => loadModule(name, true));
    renderInto(name, box);
  }

  /* 6 — My Space Profile */
  async function renderProfile(force) {
    if (force || !state.profile) state.profile = await api("profile/");
    const data = state.profile;
    const wrap = html(`${moduleHead("01 / " + t("tabProfile"), t("profileTitle"), t("profileSubtitle"))}`);
    const content = wrap.querySelector(".space-module__content");
    const p = data.profile;
    const dashboard = el("div", "profile-dashboard");
    const main = el("div", "profile-dashboard__main");
    const aside = el("div", "profile-dashboard__aside");

    const hero = html(`
      <div class="glass profile-hero">
        <div class="profile-hero__avatar"></div>
        <div class="profile-hero__info">
          <span class="pill pill--blue">${t("profileLevel")} ${p.level || 1}</span>
          <h3></h3>
          <p></p>
        </div>
        <div class="profile-hero__stats">
          <div><span>${t("profileXp")}</span><strong></strong></div>
          <div><span>${t("profileRank")}</span><strong></strong></div>
          <div><span>${t("profileStreak")}</span><strong></strong></div>
          <div><span>${t("profileChallengeStreak")}</span><strong></strong></div>
        </div>
      </div>`);
    hero.querySelector(".profile-hero__avatar").textContent = p.initials || "NV";
    hero.querySelector(".profile-hero__info h3").textContent = p.display_name || p.username;
    hero.querySelector(".profile-hero__info p").textContent = p.headline || "";
    const statValues = hero.querySelectorAll(".profile-hero__stats strong");
    statValues[0].textContent = String(p.xp || 0);
    statValues[1].textContent = `#${data.rank || "—"}`;
    statValues[2].textContent = String(p.streak || 0);
    statValues[3].textContent = String(data.challenge_streak || 0);
    main.appendChild(hero);

    const progress = html(`
      <div class="glass profile-progress">
        <div class="module-head module-head--compact">
          <div><h3>${t("profileOverallProgress")}</h3><p>${t("profileProgressFormula")}</p></div>
          <strong class="profile-progress__value">${data.overall_progress || 0}%</strong>
        </div>
        <div class="space-progress__track space-progress__track--lg"><span style="width:${data.overall_progress || 0}%"></span></div>
        <div class="profile-progress__grid">
          ${progressBar(data.counts.planets || 0, data.targets.planets, t("encyclopediaSolarSystem"))}
          ${progressBar(data.counts.missions || 0, data.targets.missions, t("tabBadges") + " · " + t("missionsTitle"))}
          ${progressBar(data.counts.tours || 0, data.targets.tours, t("tabProfile") + " · " + t("toursTitle"))}
          ${progressBar(data.counts.galaxy || 0, data.targets.galaxy, t("galaxyTitle"))}
        </div>
      </div>`);
    const overview = el("div", "profile-overview-grid");
    overview.appendChild(progress);

    const levelCard = html(`
      <div class="glass profile-level">
        <div class="module-head module-head--compact">
          <div>
            <h3>${t("profileNextLevel")} ${data.next_level || (p.level || 1) + 1}</h3>
            <p>${t("profileNextLevelNote", { xp: data.xp_to_next_level || 0, level: data.next_level || (p.level || 1) + 1 })}</p>
          </div>
          <strong class="profile-progress__value">${p.level_progress || 0}%</strong>
        </div>
        <div class="space-progress__track space-progress__track--lg"><span style="width:${p.level_progress || 0}%"></span></div>
      </div>`);
    overview.appendChild(levelCard);
    main.appendChild(overview);

    const cards = html('<div class="space-card-grid"></div>');
    const card = (title, value, note) => {
      cards.appendChild(html(`
        <article class="glass space-stat-card">
          <span class="module-label">${title}</span>
          <strong>${value}</strong>
          <p>${note}</p>
        </article>`));
    };
    card(t("profileStudiedBodies"), data.studied_bodies.length, t("profileLearningEvents") + ": " + data.learning_events);
    card(t("profileCompletedTours"), data.completed_tours.length, t("profileBadgesEarned") + ": " + data.badges.length);
    card(t("profileQuizResults"), data.quiz_attempts.length, t("analyticsBestQuiz") + ": " + (data.quiz_attempts[0] ? data.quiz_attempts[0].score + "%" : "—"));
    card(t("libraryTitle"), data.saved_items, t("librarySaved"));
    main.appendChild(cards);

    const records = html('<div class="space-detail-grid profile-records-grid"></div>');
    const listCard = (parent, title, items, emptyText, renderItem) => {
      const section = html(`<article class="glass space-list-card"><span class="module-label">${title}</span><div class="space-list"></div></article>`);
      const holder = section.querySelector(".space-list");
      if (!items.length) holder.appendChild(el("p", "module-note", emptyText));
      else items.forEach((item) => holder.appendChild(renderItem(item)));
      parent.appendChild(section);
    };
    listCard(records, t("profileStudiedBodies"), data.studied_bodies, t("profileEmpty"), (key) =>
      el("span", "space-chip", bodyName(key))
    );
    listCard(records, t("profileCompletedTours"), data.completed_tours, t("profileNoTours"), (item) =>
      el("span", "space-chip", labelForTopic("tour", item.tour_id))
    );
    listCard(records, t("profileQuizResults"), data.quiz_attempts, t("profileNoQuizzes"), (attempt) => {
      const row = el("div", "space-list-row");
      row.appendChild(el("span", "", t(attempt.difficulty_label || attempt.difficulty)));
      row.appendChild(el("strong", "", `${attempt.score}%`));
      return row;
    });
    main.appendChild(records);

    listCard(aside, t("profileBadgesEarned"), data.badges, t("profileNoBadges"), (badge) =>
      el("span", "space-chip space-chip--gold", badge.achievement.name)
    );
    listCard(aside, t("profileRecentActivity"), data.recent_activity, t("profileNoActivity"), (activity) => {
      const row = el("div", "space-list-row");
      row.appendChild(el("span", "", activity.title));
      row.appendChild(el("time", "", new Date(activity.created_at).toLocaleDateString()));
      return row;
    });

    if (!data.studied_bodies.length && !data.quiz_attempts.length && !data.completed_tours.length) {
      main.appendChild(emptyState(t("profileEmpty"), t("profileEmpty")));
    }
    dashboard.appendChild(main);
    dashboard.appendChild(aside);
    content.appendChild(dashboard);
    return wrap;
  }

  /* 7 — Achievements & Badges */
  async function renderBadges(force) {
    if (force || !state.badges) state.badges = await api("badges/");
    const wrap = html(`${moduleHead("02 / " + t("tabBadges"), t("badgesTitle"), t("badgesSubtitle"))}`);
    if (state.badges.length) {
      const candidates = state.badges
        .filter((badge) => !badge.earned && badge.current < badge.target)
        .sort((a, b) => (b.current / b.target) - (a.current / a.target));
      const banner = el("div", "glass badge-next");
      banner.appendChild(el("span", "module-label", t("badgesNextTitle")));
      banner.appendChild(
        el(
          "p",
          "",
          candidates.length
            ? t("badgesNextNote", {
                remaining: Math.max(1, candidates[0].target - candidates[0].current),
                name: candidates[0].name,
              })
            : t("badgesNextEmpty")
        )
      );
      wrap.appendChild(banner);
    }
    const grid = html('<div class="badge-grid"></div>');
    if (!state.badges.length) grid.appendChild(emptyState(t("badgesEmpty"), t("badgesEmpty")));
    state.badges.forEach((badge) => {
      const percent = Math.min(100, Math.round((badge.current / badge.target) * 100));
      const card = html(`
        <article class="glass badge-card ${badge.earned ? "is-earned" : "is-locked"}">
          <div class="badge-card__top">
            <span class="badge-card__icon">${icon("star")}</span>
            <span class="pill ${badge.earned ? "pill--amber" : "pill--muted"}">${badge.earned ? t("badgesEarned") : t("badgesLocked")}</span>
          </div>
          <h3></h3>
          <p></p>
          <div class="space-progress">
            <div class="space-progress__meta"><span>${t("badgesProgress")}</span><strong>${badge.current} / ${badge.target}</strong></div>
            <div class="space-progress__track"><span style="width:${percent}%"></span></div>
          </div>
          <span class="module-note"></span>
        </article>`);
      card.querySelector("h3").textContent = badge.name;
      card.querySelector("p").textContent = badge.description;
      card.querySelector(".module-note").textContent =
        `${t("badgesRequirement")}: ${String(badge.criteria_type).replace("space_", "")}`;
      grid.appendChild(card);
    });
    wrap.appendChild(grid);
    return wrap;
  }

  /* 8 — Space Library */
  async function renderLibrary(force) {
    if (force || !state.library) state.library = await api("library/");
    const wrap = html(`${moduleHead("03 / " + t("tabLibrary"), t("libraryTitle"), t("librarySubtitle"))}`);
    const toolbar = html(`
      <div class="glass library-toolbar">
        <label class="field"><span>${t("librarySearch")}</span><input id="librarySearch" type="search" placeholder="${t("librarySearch")}"></label>
        <label class="field"><span>${t("libraryAll")}</span>
          <select id="libraryFilter">
            <option value="">${t("libraryAll")}</option>
            <option value="planet">${t("libraryPlanetFavorites")}</option>
            <option value="mission">${t("libraryMissionFavorites")}</option>
            <option value="article">${t("librarySavedArticles")}</option>
            <option value="discovery">${t("librarySavedDiscoveries")}</option>
            <option value="note">${t("libraryPersonalNotes")}</option>
          </select>
        </label>
        <button class="btn btn--primary" id="noteToggle" type="button">${t("libraryAddNote")}</button>
      </div>`);
    wrap.appendChild(toolbar);

    const form = html(`
      <form class="glass note-form" id="noteForm" hidden>
        <label class="field"><span>${t("libraryNoteTitle")}</span><input id="noteTitle" required maxlength="160"></label>
        <label class="field"><span>${t("libraryNoteBody")}</span><textarea id="noteText" required maxlength="4000" rows="3"></textarea></label>
        <button class="btn btn--primary" type="submit">${t("librarySaveNote")}</button>
      </form>`);
    wrap.appendChild(form);
    form.querySelector("#noteToggle");
    toolbar.querySelector("#noteToggle").addEventListener("click", () => {
      form.hidden = !form.hidden;
    });
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const title = form.querySelector("#noteTitle").value.trim();
      const note = form.querySelector("#noteText").value.trim();
      const key = `note-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
      try {
        await api("library/", { method: "POST", body: { item_type: "note", item_key: key, title, note } });
        form.reset();
        form.hidden = true;
        toast(t("recordSaved"), "success");
        await loadModule("library", true);
      } catch (error) {
        toast(error.message || t("actionFailed"), "error");
      }
    });

    const list = html('<div class="library-list" id="libraryList"></div>');
    wrap.appendChild(list);

    const draw = () => {
      const search = (toolbar.querySelector("#librarySearch").value || "").toLowerCase();
      const filter = toolbar.querySelector("#libraryFilter").value;
      const items = state.library.filter((item) => {
        const matchesType = !filter || item.item_type === filter;
        const haystack = `${item.title} ${item.note} ${item.item_key}`.toLowerCase();
        return matchesType && (!search || haystack.includes(search));
      });
      list.replaceChildren();
      if (!items.length) {
        list.appendChild(emptyState(t("libraryEmpty"), t("libraryEmpty")));
        return;
      }
      items.forEach((item) => {
        const label = item.item_type === "note"
          ? item.title
          : item.item_type === "article"
            ? articleTitle(item.item_key)
            : item.item_type === "discovery"
              ? galaxyName(item.item_key)
              : item.item_type === "mission"
                ? missionName(item.item_key)
                : bodyName(item.item_key);
        const card = html(`
          <article class="glass library-card">
            <div>
              <span class="pill pill--blue">${t(item.item_type === "note" ? "libraryPersonalNotes" : item.item_type === "article" ? "librarySavedArticles" : item.item_type === "mission" ? "libraryMissionFavorites" : item.item_type === "discovery" ? "librarySavedDiscoveries" : "libraryPlanetFavorites")}</span>
              <h3></h3>
              ${item.note ? "<p></p>" : ""}
            </div>
            <button class="btn btn--ghost btn--sm" type="button" data-delete="">${t("libraryDelete")}</button>
          </article>`);
        card.querySelector("h3").textContent = label;
        if (item.note) card.querySelector("p").textContent = item.note;
        card.querySelector("[data-delete]").dataset.delete = String(item.id);
        card.querySelector("[data-delete]").addEventListener("click", async () => {
          try {
            await api(`library/${item.id}/`, { method: "DELETE" });
            state.library = state.library.filter((entry) => entry.id !== item.id);
            toast(t("recordRemoved"), "success");
            draw();
          } catch (error) {
            toast(error.message || t("actionFailed"), "error");
          }
        });
        list.appendChild(card);
      });
    };
    toolbar.querySelector("#librarySearch").addEventListener("input", draw);
    toolbar.querySelector("#libraryFilter").addEventListener("change", draw);
    draw();
    return wrap;
  }

  /* 9 — Daily Challenges */
  async function renderChallenges(force) {
    if (force || !state.challenges) state.challenges = await api("daily-challenges/");
    const data = state.challenges;
    const wrap = html(`${moduleHead("04 / " + t("tabChallenges"), t("challengesTitle"), t("challengesSubtitle"))}`);
    const dateLine = html(`<div class="challenge-date"><span>${t("challengesDate")}</span><strong>${data.date}</strong><span>${t("challengesStreak")}</span><strong>${data.streak || 0}</strong></div>`);
    wrap.appendChild(dateLine);
    const list = html(`<div class="challenge-grid" id="spaceChallengeList"></div>`);

    data.challenges.forEach((challenge) => {
      const target = challenge.target_label_key
        ? t(challenge.target_label_key)
        : challenge.target_label;
      const factText = challenge.fact_key ? t(challenge.fact_key) : "";
      const card = html(`
        <article class="glass challenge-card ${challenge.completed ? "is-complete" : ""}">
          <div class="challenge-card__head">
            ${icon(challenge.visual, "challenge-card__icon")}
            <span class="pill ${challenge.completed ? "pill--amber" : challenge.requirement_met ? "pill--blue" : "pill--muted"}">
              ${challenge.completed ? t("challengesCompleted") : challenge.requirement_met ? t("challengesAvailable") : t("challengesLocked")}
            </span>
          </div>
          <h3>${t(challenge.titleKey)}</h3>
          <p>${t(challenge.descriptionKey)}</p>
          <div class="challenge-target"><span>${t("galaxyDetails")}</span><strong>${target}</strong></div>
          ${factText ? `<blockquote class="space-fact">${factText}</blockquote>` : ""}
          <div class="challenge-card__foot">
            <span>${t("challengesXp", { count: 15 })}</span>
            <button class="btn ${challenge.completed ? "btn--ghost" : "btn--primary"} btn--sm" type="button" data-challenge="${challenge.id}" ${challenge.completed ? "disabled" : ""}>
              ${challenge.completed ? t("challengesCompleted") : challenge.requirement_met ? t("challengesComplete") : t(challenge.actionKey)}
            </button>
          </div>
        </article>`);
      card.querySelector("[data-challenge]").addEventListener("click", async (event) => {
        const button = event.currentTarget;
        button.disabled = true;
        try {
          if (challenge.id === "daily-quiz") {
            window.location.href = `${prefix}/world/#module-quiz`;
            return;
          }
          if (challenge.id === "discover-planet") {
            await api("learning-events/", {
              method: "POST",
              body: { event_type: "body", entry_key: challenge.target_key },
            });
          } else if (challenge.id === "explore-mission") {
            await api("learning-events/", {
              method: "POST",
              body: { event_type: "mission", entry_key: challenge.target_key },
            });
          } else if (challenge.id === "complete-space-tour") {
            await api("tour-completions/", {
              method: "POST",
              body: { tour_id: challenge.target_key },
            });
          }
          const result = await api("daily-challenges/", {
            method: "POST",
            body: { challenge_key: challenge.id },
          });
          toast(result.already_completed ? t("alreadyDone") : t("recordSaved"), "success");
          await loadModule("challenges", true);
          state.profile = null;
          state.badges = null;
          state.analytics = null;
        } catch (error) {
          button.disabled = false;
          toast(error.message || t("actionFailed"), "error");
        }
      });
      list.appendChild(card);
    });
    if (!data.challenges.length) list.appendChild(emptyState(t("challengesEmpty"), t("challengesEmpty")));
    wrap.appendChild(list);
    return wrap;
  }

  /* 10 — Space Encyclopedia */
  function relatedLabel(id) {
    if (content.encyclopediaArticles.some((item) => item.id === id)) return articleTitle(id);
    if (content.comparison.some((item) => item.id === id)) return bodyName(id);
    if (content.missions.some((item) => item.id === id)) return missionName(id);
    if (content.galaxyObjects.some((item) => item.id === id)) return galaxyName(id);
    return id;
  }

  const trustedFeedUrl = (value) => {
    if (!value) return null;
    try {
      const parsed = new URL(String(value), window.location.href);
      const host = parsed.hostname.toLowerCase();
      if (parsed.protocol !== "https:" || parsed.username || parsed.password) return null;
      if (host !== "nasa.gov" && !host.endsWith(".nasa.gov")) return null;
      return parsed.href;
    } catch (_error) {
      return null;
    }
  };

  const formatFeedDate = (value) => {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "—";
    const language = document.documentElement.lang || (prefix ? prefix.replace("/", "") : "en");
    try {
      return new Intl.DateTimeFormat(language, {
        dateStyle: "medium",
        timeStyle: "short",
      }).format(date);
    } catch (_error) {
      return date.toISOString();
    }
  };

  const FEED_STATUS_KEYS = {
    live: "scienceFeedLive",
    cached: "scienceFeedCached",
    fallback: "scienceFeedFallback",
  };

  function scienceFeedCard(feed) {
    const data = feed && typeof feed === "object" ? feed : { status: "fallback", items: [] };
    const source = data.source || {};
    const card = el("section", "glass science-feed");
    card.setAttribute("aria-labelledby", "scienceFeedTitle");

    const head = el("div", "science-feed__head");
    const intro = el("div", "science-feed__intro");
    const heading = el("h3", "", t("scienceFeedTitle"));
    heading.id = "scienceFeedTitle";
    intro.appendChild(heading);
    intro.appendChild(el("p", "", t("scienceFeedSubtitle")));
    const statusBox = el("div", "science-feed__status-box");
    statusBox.appendChild(el("span", "module-label", t("scienceFeedStatus")));
    statusBox.appendChild(
      el(
        "span",
        `science-feed__status science-feed__status--${data.status || "fallback"}`,
        t(FEED_STATUS_KEYS[data.status] || "scienceFeedFallback")
      )
    );
    head.append(intro, statusBox);
    card.appendChild(head);

    if (source.name) {
      card.appendChild(el("p", "science-feed__source", t("scienceFeedSource", { source: source.name })));
    }

    const meta = el("dl", "science-feed__meta");
    const addMeta = (label, value) => {
      const cell = el("div", "science-feed__meta-item");
      cell.appendChild(el("dt", "", label));
      cell.appendChild(el("dd", "", formatFeedDate(value)));
      meta.appendChild(cell);
    };
    addMeta(t("scienceFeedPublished"), data.published_at);
    addMeta(t("scienceFeedSourceUpdated"), data.source_updated_at);
    addMeta(t("scienceFeedRetrieved"), data.fetched_at);
    card.appendChild(meta);

    const list = el("div", "science-feed__list");
    const items = Array.isArray(data.items) ? data.items : [];
    if (!items.length) {
      list.appendChild(
        el("p", "science-feed__empty", data.error ? t("scienceFeedError") : t("scienceFeedEmpty"))
      );
    } else {
      items.slice(0, 4).forEach((item) => {
        const entry = el("article", "science-feed__item");
        entry.appendChild(el("h4", "science-feed__item-title", item.title));
        if (item.published_at) {
          const date = el("time", "science-feed__date", formatFeedDate(item.published_at));
          date.setAttribute("datetime", item.published_at);
          entry.appendChild(date);
        }
        if (item.summary) entry.appendChild(el("p", "science-feed__summary", item.summary));
        const safeUrl = trustedFeedUrl(item.url);
        if (safeUrl) {
          const link = el("a", "science-feed__read", `${t("scienceFeedRead")} ↗`);
          link.href = safeUrl;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          entry.appendChild(link);
        }
        list.appendChild(entry);
      });
    }
    card.appendChild(list);
    return card;
  }

  async function mountScienceFeed(slot) {
    try {
      if (!state.scienceFeed) state.scienceFeed = await api("science-feed/");
      slot.replaceChildren(scienceFeedCard(state.scienceFeed));
    } catch (_error) {
      slot.replaceChildren(scienceFeedCard({ status: "fallback", items: [], error: true }));
    }
  }

  async function savedArticleKeys() {
    if (!authenticated) return new Set();
    if (!state.library) state.library = await api("library/");
    return new Set(
      state.library.filter((item) => item.item_type === "article").map((item) => item.item_key)
    );
  }

  async function renderEncyclopedia() {
    const saved = await savedArticleKeys();
    const wrap = html(`${moduleHead("05 / " + t("tabEncyclopedia"), t("encyclopediaTitle"), t("encyclopediaSubtitle"))}`);
    const toolbar = html(`
      <div class="glass encyclopedia-toolbar">
        <label class="field field--grow"><span>${t("encyclopediaSearch")}</span><input id="encyclopediaSearch" type="search"></label>
        <label class="field"><span>${t("encyclopediaAllCategories")}</span>
          <select id="encyclopediaCategory"><option value="">${t("encyclopediaAllCategories")}</option>
            ${content.encyclopediaCategories.map((category) => `<option value="${category.id}">${t(category.labelKey)}</option>`).join("")}
          </select>
        </label>
      </div>`);
    wrap.appendChild(toolbar);
    const grid = html('<div class="encyclopedia-grid" id="encyclopediaGrid"></div>');
    wrap.appendChild(grid);
    const feedSlot = el("div", "science-feed-slot");
    feedSlot.appendChild(el("div", "glass science-feed is-loading", t("scienceFeedLoading")));
    wrap.insertBefore(feedSlot, grid);
    void mountScienceFeed(feedSlot);

    const draw = () => {
      const search = (toolbar.querySelector("#encyclopediaSearch").value || "").toLowerCase();
      const category = toolbar.querySelector("#encyclopediaCategory").value;
      const articles = content.encyclopediaArticles.filter((article) => {
        const text = `${t(article.titleKey)} ${t(article.summaryKey)} ${t(article.factKey)}`.toLowerCase();
        return (!category || article.category === category) && (!search || text.includes(search));
      });
      grid.replaceChildren();
      if (!articles.length) {
        grid.appendChild(emptyState(t("encyclopediaEmpty"), t("encyclopediaEmpty")));
        return;
      }
      articles.forEach((article) => {
        const card = html(`
          <article class="glass encyclopedia-card">
            <div class="encyclopedia-card__visual">${visualForArticle(article)}</div>
            <div class="encyclopedia-card__body">
              <span class="pill pill--blue">${t((content.encyclopediaCategories.find((c) => c.id === article.category) || {}).labelKey || article.category)}</span>
              <h3>${t(article.titleKey)}</h3>
              <p>${t(article.summaryKey)}</p>
              <div class="encyclopedia-fact"><span>${t("encyclopediaFacts")}</span><p>${t(article.factKey)}</p></div>
              <div class="encyclopedia-related"><span>${t("encyclopediaRelated")}</span><div>${article.related.map((id) => `<span class="space-chip">${relatedLabel(id)}</span>`).join("")}</div></div>
              <div class="encyclopedia-actions">
                <a class="btn btn--ghost btn--sm" href="${article.source}" target="_blank" rel="noopener noreferrer">${t("encyclopediaSources")} ↗</a>
                <button class="btn btn--ghost btn--sm" type="button" data-study="${article.id}">${t("encyclopediaStudied")}</button>
                <button class="btn ${saved.has(article.id) ? "btn--primary" : "btn--ghost"} btn--sm" type="button" data-bookmark="${article.id}">${t("encyclopediaSave")}</button>
              </div>
            </div>
          </article>`);
        card.querySelector("[data-study]").addEventListener("click", async (event) => {
          if (!authenticated) return toast(t("encyclopediaSignInRequired"), "error");
          event.currentTarget.disabled = true;
          try {
            await api("learning-events/", {
              method: "POST",
              body: { event_type: "article", entry_key: article.id },
            });
            toast(t("savedStudy"), "success");
            state.profile = null;
            state.analytics = null;
            state.badges = null;
          } catch (error) {
            event.currentTarget.disabled = false;
            toast(error.message || t("actionFailed"), "error");
          }
        });
        card.querySelector("[data-bookmark]").addEventListener("click", async (event) => {
          if (!authenticated) return toast(t("encyclopediaSignInRequired"), "error");
          const button = event.currentTarget;
          button.disabled = true;
          try {
            await api("library/", {
              method: "POST",
              body: { item_type: "article", item_key: article.id },
            });
            saved.add(article.id);
            button.className = "btn btn--primary btn--sm";
            toast(t("savedBookmark"), "success");
            state.library = null;
          } catch (error) {
            toast(error.message || t("actionFailed"), "error");
          } finally {
            button.disabled = false;
          }
        });
        grid.appendChild(card);
      });
    };
    toolbar.querySelector("#encyclopediaSearch").addEventListener("input", draw);
    toolbar.querySelector("#encyclopediaCategory").addEventListener("change", draw);
    draw();
    return wrap;
  }

  /* 11 — Learning Analytics */
  async function renderAnalytics(force) {
    if (force || !state.analytics) state.analytics = await api("analytics/");
    const data = state.analytics;
    const wrap = html(`${moduleHead("06 / " + t("tabAnalytics"), t("analyticsTitle"), t("analyticsSubtitle"))}`);
    const totals = html(`
      <div class="space-card-grid">
        <article class="glass space-stat-card"><span class="module-label">${t("analyticsEvents")}</span><strong>${data.totals.events}</strong></article>
        <article class="glass space-stat-card"><span class="module-label">${t("analyticsQuizzes")}</span><strong>${data.totals.quizzes}</strong></article>
        <article class="glass space-stat-card"><span class="module-label">${t("analyticsTours")}</span><strong>${data.totals.tours}</strong></article>
        <article class="glass space-stat-card"><span class="module-label">${t("analyticsChallenges")}</span><strong>${data.totals.challenges}</strong></article>
        <article class="glass space-stat-card"><span class="module-label">${t("analyticsBestQuiz")}</span><strong>${data.best_quiz === null ? "—" : data.best_quiz + "%"}</strong></article>
      </div>`);
    wrap.appendChild(totals);

    const chart = html(`<div class="glass analytics-chart"><div class="module-head module-head--compact"><div><h3>${t("analyticsWeeklyActivity")}</h3><p>${t("analyticsSubtitle")}</p></div></div><div class="chart-bars"></div></div>`);
    const bars = chart.querySelector(".chart-bars");
    const maximum = Math.max(1, ...data.days.map((day) => day.events + day.quizzes + day.tours + day.challenges));
    data.days.forEach((day) => {
      const total = day.events + day.quizzes + day.tours + day.challenges;
      bars.appendChild(html(`
        <div class="chart-bar" title="${day.date}: ${total}">
          <div class="chart-bar__stack" style="height:${Math.max(3, (total / maximum) * 100)}%">
            <span class="chart-bar__events" style="flex:${day.events || 0.01}"></span>
            <span class="chart-bar__quizzes" style="flex:${day.quizzes || 0.01}"></span>
            <span class="chart-bar__tours" style="flex:${day.tours || 0.01}"></span>
            <span class="chart-bar__challenges" style="flex:${day.challenges || 0.01}"></span>
          </div>
          <span class="chart-bar__label">${day.date.slice(5)}</span>
        </div>`));
    });
    wrap.appendChild(chart);

    const topics = html(`<div class="glass analytics-topics"><span class="module-label">${t("analyticsTopics")}</span><div class="topic-list"></div></div>`);
    const topicList = topics.querySelector(".topic-list");
    if (!data.topics.length) topicList.appendChild(el("p", "module-note", t("analyticsNoData")));
    data.topics.forEach((topic) => {
      const row = el("div", "space-list-row");
      row.appendChild(el("span", "", labelForTopic(topic.event_type, topic.entry_key)));
      row.appendChild(el("strong", "", topic.count));
      topicList.appendChild(row);
    });
    wrap.appendChild(topics);
    if (data.weekly_total === 0) wrap.appendChild(emptyState(t("analyticsNoData"), t("analyticsNoData")));
    return wrap;
  }

  /* 12 — Galaxy Explorer */
  function formatDistance(value) {
    if (!value) return t("galaxyCenterNote");
    if (value < 1000) return `${value.toLocaleString()} ${t("galaxyDistanceUnit")}`;
    if (value >= 1000000) return `${Math.round(value).toLocaleString()} ${t("galaxyDistanceUnit")}`;
    return `${Math.round(value).toLocaleString()} ${t("galaxyDistanceUnit")}`;
  }

  const GALAXY_COLORS = {
    galaxy: 0x8fb6ff,
    star: 0xffd08a,
    nebula: 0xc99bff,
    exoplanet: 0x6de4ff,
    "black-hole": 0xff7d90,
    "deep-space": 0x9fe8c8,
  };

  /* A lightweight, disposable Three.js scene for the deep-space map. Distances
   * use a logarithmic radius and object sizes are symbolic, never to scale. */
  function createGalaxyScene(map, objects, nodes, onSelect, qualityName) {
    const THREE = window.THREE;
    if (!THREE) return null;
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        antialias: qualityName !== "eco",
        alpha: true,
        powerPreference: "low-power",
      });
    } catch (error) {
      return null;
    }
    const canvas = renderer.domElement;
    canvas.className = "galaxy-canvas";
    canvas.tabIndex = 0;
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", t("galaxy3dNote"));
    map.prepend(canvas);
    map.classList.add("is-3d");

    const disposables = [];
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 240);
    const starCount = qualityName === "eco" ? 420 : qualityName === "balanced" ? 950 : (window.innerWidth < 700 ? 520 : 1500);
    const armCount = qualityName === "eco" ? 280 : 700;
    const clamp = (value, min, max) => Math.max(min, Math.min(max, value));

    const starPositions = new Float32Array(starCount * 3);
    for (let index = 0; index < starCount; index += 1) {
      const radius = 18 + Math.random() * 70;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      starPositions[index * 3] = radius * Math.sin(phi) * Math.cos(theta);
      starPositions[index * 3 + 1] = radius * Math.cos(phi) * 0.55;
      starPositions[index * 3 + 2] = radius * Math.sin(phi) * Math.sin(theta);
    }
    const starGeometry = new THREE.BufferGeometry();
    starGeometry.setAttribute("position", new THREE.BufferAttribute(starPositions, 3));
    const starMaterial = new THREE.PointsMaterial({
      color: 0xa9c5ff, size: 0.16, transparent: true, opacity: 0.78,
      depthWrite: false, blending: THREE.AdditiveBlending,
    });
    scene.add(new THREE.Points(starGeometry, starMaterial));
    disposables.push(starGeometry, starMaterial);

    const armPositions = new Float32Array(armCount * 3);
    const armColors = new Float32Array(armCount * 3);
    const cold = new THREE.Color(0x6de4ff);
    const warm = new THREE.Color(0xa071ff);
    const mixed = new THREE.Color();
    for (let index = 0; index < armCount; index += 1) {
      const arm = index % 2;
      const radius = 3 + Math.random() * 27;
      const theta = arm * Math.PI + radius * 0.3 + (Math.random() - 0.5) * 0.45;
      armPositions[index * 3] = Math.cos(theta) * radius;
      armPositions[index * 3 + 1] = (Math.random() - 0.5) * 1.3;
      armPositions[index * 3 + 2] = Math.sin(theta) * radius;
      mixed.copy(cold).lerp(warm, radius / 30);
      armColors[index * 3] = mixed.r;
      armColors[index * 3 + 1] = mixed.g;
      armColors[index * 3 + 2] = mixed.b;
    }
    const armGeometry = new THREE.BufferGeometry();
    armGeometry.setAttribute("position", new THREE.BufferAttribute(armPositions, 3));
    armGeometry.setAttribute("color", new THREE.BufferAttribute(armColors, 3));
    const armMaterial = new THREE.PointsMaterial({
      size: 0.22, vertexColors: true, transparent: true, opacity: 0.52,
      depthWrite: false, blending: THREE.AdditiveBlending,
    });
    scene.add(new THREE.Points(armGeometry, armMaterial));
    disposables.push(armGeometry, armMaterial);

    const meshes = {};
    const rings = [];
    const maxLog = Math.log10(31000001);
    const liftByCategory = {
      galaxy: 2.2, star: 0, nebula: -1.4, exoplanet: 0.6,
      "black-hole": -2.2, "deep-space": 3.2,
    };
    objects.forEach((object) => {
      const color = GALAXY_COLORS[object.category] || 0x9fc0ff;
      const size = object.category === "galaxy" ? 1.6 : object.category === "deep-space" ? 1.35 : 1;
      const geometry = new THREE.SphereGeometry(size, qualityName === "eco" ? 10 : 18, qualityName === "eco" ? 8 : 14);
      const material = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.9 });
      const mesh = new THREE.Mesh(geometry, material);
      const radius = object.distanceLy ? 5 + (Math.log10(object.distanceLy + 1) / maxLog) * 33 : 2.5;
      const angle = (object.angle * Math.PI) / 180;
      const lift = liftByCategory[object.category] || 0;
      mesh.position.set(
        Math.cos(angle) * radius,
        lift + ((object.angle % 9) - 4) * 0.16,
        Math.sin(angle) * radius
      );
      mesh.userData.objectId = object.id;
      scene.add(mesh);
      meshes[object.id] = mesh;
      disposables.push(geometry, material);

      if (object.category === "galaxy" || object.category === "black-hole") {
        const ringGeometry = new THREE.RingGeometry(size * 1.5, size * 1.62, 32);
        const ringMaterial = new THREE.MeshBasicMaterial({
          color, side: THREE.DoubleSide, transparent: true, opacity: 0.42, depthWrite: false,
        });
        const ring = new THREE.Mesh(ringGeometry, ringMaterial);
        ring.position.copy(mesh.position);
        ring.rotation.x = -Math.PI / 2 + (object.angle % 20) * 0.02;
        scene.add(ring);
        rings.push(ring);
        disposables.push(ringGeometry, ringMaterial);
      }
    });

    const view = {
      yaw: 0.65, pitch: 0.32, distance: 58,
      targetYaw: 0.65, targetPitch: 0.32, targetDistance: 58,
    };
    const projected = new THREE.Vector3();
    const mouse = new THREE.Vector2();
    const raycaster = new THREE.Raycaster();
    let selectedId = null;
    let frame = 0;
    let running = true;
    let disposed = false;
    let pointerDown = false;
    let lastX = 0;
    let lastY = 0;
    let moved = 0;
    let pinchDistance = 0;

    const resize = () => {
      const width = map.clientWidth || 600;
      const height = map.clientHeight || 420;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, qualityName === "eco" ? 1 : 1.5));
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    };
    resize();
    const observer = typeof ResizeObserver !== "undefined" ? new ResizeObserver(resize) : null;
    if (observer) observer.observe(map);
    else window.addEventListener("resize", resize);

    const render = () => {
      if (disposed) return;
      const width = map.clientWidth;
      const height = map.clientHeight;
      if (width && height) {
        view.yaw += (view.targetYaw - view.yaw) * 0.12;
        view.pitch += (view.targetPitch - view.pitch) * 0.12;
        view.distance += (view.targetDistance - view.distance) * 0.12;
        const horizontal = Math.cos(view.pitch) * view.distance;
        camera.position.set(
          Math.sin(view.yaw) * horizontal,
          Math.sin(view.pitch) * view.distance,
          Math.cos(view.yaw) * horizontal
        );
        camera.lookAt(0, 0, 0);

        Object.keys(meshes).forEach((id) => {
          const mesh = meshes[id];
          const target = id === selectedId ? 1.45 : 1;
          mesh.scale.x += (target - mesh.scale.x) * 0.14;
          mesh.scale.y = mesh.scale.x;
          mesh.scale.z = mesh.scale.x;
          mesh.material.opacity = mesh.visible ? (id === selectedId ? 1 : 0.88) : 0.12;
        });
        rings.forEach((ring) => { ring.rotation.z += 0.0015; });
        renderer.render(scene, camera);

        Object.keys(nodes).forEach((id) => {
          const node = nodes[id];
          if (!node) return;
          projected.copy(meshes[id].position).project(camera);
          const visible = projected.z < 1;
          node.style.left = `${(projected.x * 0.5 + 0.5) * width}px`;
          node.style.top = `${(-projected.y * 0.5 + 0.5) * height}px`;
          node.style.opacity = visible ? "1" : "0";
          node.style.pointerEvents = visible && !node.hidden ? "auto" : "none";
        });
      }
      frame = window.requestAnimationFrame(render);
    };
    frame = window.requestAnimationFrame(render);

    const onPointerDown = (event) => {
      pointerDown = true;
      moved = 0;
      lastX = event.clientX;
      lastY = event.clientY;
      try { canvas.setPointerCapture(event.pointerId); } catch (error) { /* ignored */ }
    };
    const onPointerMove = (event) => {
      if (!pointerDown) return;
      const dx = event.clientX - lastX;
      const dy = event.clientY - lastY;
      moved += Math.abs(dx) + Math.abs(dy);
      view.targetYaw -= dx * 0.006;
      view.targetPitch = clamp(view.targetPitch + dy * 0.006, -1.15, 1.15);
      lastX = event.clientX;
      lastY = event.clientY;
    };
    const onPointerUp = (event) => {
      pointerDown = false;
      try { canvas.releasePointerCapture(event.pointerId); } catch (error) { /* ignored */ }
    };
    const onWheel = (event) => {
      event.preventDefault();
      view.targetDistance = clamp(view.targetDistance * (1 + event.deltaY * 0.0012), 18, 110);
    };
    const onKeyDown = (event) => {
      const step = event.shiftKey ? 0.22 : 0.1;
      if (event.key === "ArrowLeft") view.targetYaw -= step;
      else if (event.key === "ArrowRight") view.targetYaw += step;
      else if (event.key === "ArrowUp") view.targetPitch = clamp(view.targetPitch - step, -1.15, 1.15);
      else if (event.key === "ArrowDown") view.targetPitch = clamp(view.targetPitch + step, -1.15, 1.15);
      else if (event.key === "+" || event.key === "=") view.targetDistance = clamp(view.targetDistance * 0.88, 18, 110);
      else if (event.key === "-" || event.key === "_") view.targetDistance = clamp(view.targetDistance * 1.12, 18, 110);
      else if (event.key === "Home") {
        view.targetYaw = 0.65;
        view.targetPitch = 0.32;
        view.targetDistance = 58;
      } else return;
      event.preventDefault();
    };
    const onCanvasClick = (event) => {
      if (moved > 8) return;
      const rect = canvas.getBoundingClientRect();
      mouse.set(
        ((event.clientX - rect.left) / rect.width) * 2 - 1,
        -((event.clientY - rect.top) / rect.height) * 2 + 1
      );
      raycaster.setFromCamera(mouse, camera);
      const hits = raycaster.intersectObjects(Object.keys(meshes).map((id) => meshes[id]));
      if (!hits.length) return;
      const id = hits[0].object.userData.objectId;
      if (nodes[id] && !nodes[id].hidden) onSelect(id);
    };
    const onTouchStart = (event) => {
      if (event.touches.length === 2) {
        pinchDistance = Math.hypot(
          event.touches[0].clientX - event.touches[1].clientX,
          event.touches[0].clientY - event.touches[1].clientY
        );
      }
    };
    const onTouchMove = (event) => {
      if (event.touches.length !== 2 || !pinchDistance) return;
      event.preventDefault();
      const distance = Math.hypot(
        event.touches[0].clientX - event.touches[1].clientX,
        event.touches[0].clientY - event.touches[1].clientY
      );
      if (distance > 0) {
        view.targetDistance = clamp(view.targetDistance * (pinchDistance / distance), 18, 110);
        pinchDistance = distance;
      }
    };
    const onVisibility = () => {
      if (document.hidden && running) {
        window.cancelAnimationFrame(frame);
        running = false;
      } else if (!document.hidden && !running && !disposed) {
        running = true;
        frame = window.requestAnimationFrame(render);
      }
    };

    canvas.addEventListener("pointerdown", onPointerDown);
    canvas.addEventListener("pointermove", onPointerMove);
    canvas.addEventListener("pointerup", onPointerUp);
    canvas.addEventListener("pointercancel", onPointerUp);
    canvas.addEventListener("wheel", onWheel, { passive: false });
    canvas.addEventListener("keydown", onKeyDown);
    canvas.addEventListener("click", onCanvasClick);
    canvas.addEventListener("touchstart", onTouchStart, { passive: true });
    canvas.addEventListener("touchmove", onTouchMove, { passive: false });
    document.addEventListener("visibilitychange", onVisibility);

    return {
      setSelected(id) { selectedId = id; },
      setVisible(ids) {
        const set = new Set(ids);
        objects.forEach((object) => { meshes[object.id].visible = set.has(object.id); });
      },
      reset() {
        view.targetYaw = 0.65;
        view.targetPitch = 0.32;
        view.targetDistance = 58;
      },
      dispose() {
        if (disposed) return;
        disposed = true;
        window.cancelAnimationFrame(frame);
        if (observer) observer.disconnect();
        else window.removeEventListener("resize", resize);
        document.removeEventListener("visibilitychange", onVisibility);
        canvas.removeEventListener("pointerdown", onPointerDown);
        canvas.removeEventListener("pointermove", onPointerMove);
        canvas.removeEventListener("pointerup", onPointerUp);
        canvas.removeEventListener("pointercancel", onPointerUp);
        canvas.removeEventListener("wheel", onWheel);
        canvas.removeEventListener("keydown", onKeyDown);
        canvas.removeEventListener("click", onCanvasClick);
        canvas.removeEventListener("touchstart", onTouchStart);
        canvas.removeEventListener("touchmove", onTouchMove);
        disposables.forEach((resource) => resource.dispose());
        renderer.dispose();
        canvas.remove();
        map.classList.remove("is-3d");
      },
    };
  }

  function positionFor(object) {
    if (!object.distanceLy) return { left: "50%", top: "50%" };
    const maxLog = Math.log10(31000001);
    const radius = 10 + (Math.log10(object.distanceLy + 1) / maxLog) * 38;
    const angle = (object.angle * Math.PI) / 180;
    return {
      left: `${50 + Math.cos(angle) * radius}%`,
      top: `${50 + Math.sin(angle) * radius}%`,
    };
  }

  async function renderGalaxy() {
    const wrap = html(`${moduleHead("07 / " + t("tabGalaxy"), t("galaxyTitle"), t("galaxySubtitle"))}`);
    const toolbar = html(`
      <div class="glass galaxy-toolbar">
        <label class="field"><span>${t("galaxyFilterAll")}</span>
          <select id="galaxyFilter"><option value="">${t("galaxyFilterAll")}</option>
            ${content.galaxyCategories.map((category) => `<option value="${category.id}">${t(category.labelKey)}</option>`).join("")}
          </select>
        </label>
        <label class="field"><span>${t("galaxyQuality")}</span>
          <select id="galaxyQuality">
            <option value="auto">${t("galaxyQualityAuto")}</option>
            <option value="balanced">${t("galaxyQualityBalanced")}</option>
            <option value="eco">${t("galaxyQualityEco")}</option>
          </select>
        </label>
        <button class="btn btn--ghost btn--sm" id="galaxyReset" type="button">${t("galaxyResetView")}</button>
        <span class="module-note galaxy-note" id="galaxyNote">${t("galaxy3dNote")}</span>
      </div>`);
    wrap.appendChild(toolbar);

    const layout = html('<div class="galaxy-layout"><div class="glass galaxy-map" id="galaxyMap" role="group" aria-label="' + t("galaxyMapLabel") + '"></div><aside class="glass galaxy-info" id="galaxyInfo"></aside></div>');
    wrap.appendChild(layout);
    const map = layout.querySelector("#galaxyMap");
    const info = layout.querySelector("#galaxyInfo");
    const note = toolbar.querySelector("#galaxyNote");

    const rings = [10, 100, 1000, 10000, 1000000, 31000000];
    rings.forEach((distance) => {
      const maxLog = Math.log10(31000001);
      const diameter = 2 * (10 + (Math.log10(distance + 1) / maxLog) * 38);
      const ring = html(`<div class="galaxy-ring" style="width:${diameter}%;height:${diameter}%" aria-hidden="true"><span>${distance.toLocaleString()} ly</span></div>`);
      map.appendChild(ring);
    });
    map.appendChild(html(`<div class="galaxy-earth" title="${t("galaxyEarth")}"><span></span><em>${t("galaxyEarth")}</em></div>`));

    const nodes = {};
    content.galaxyObjects.forEach((object) => {
      const position = positionFor(object);
      const node = html(`
        <button class="galaxy-node" type="button" data-object="${object.id}" style="left:${position.left};top:${position.top}" title="${object.name}">
          <span class="galaxy-node__dot"></span><span class="galaxy-node__label">${object.name}</span>
        </button>`);
      node.addEventListener("click", () => selectObject(object));
      map.appendChild(node);
      nodes[object.id] = node;
    });

    let selectedId = null;
    let quality = "auto";
    let controller = null;

    const filtered = () => {
      const filter = toolbar.querySelector("#galaxyFilter").value;
      return content.galaxyObjects.filter((item) => !filter || item.category === filter);
    };

    const mountScene = () => {
      if (controller) {
        controller.dispose();
        controller = null;
      }
      const effective = quality === "auto"
        ? (window.innerWidth < 700 || (navigator.hardwareConcurrency || 8) <= 4 ? "eco" : "balanced")
        : quality;
      controller = createGalaxyScene(
        map,
        content.galaxyObjects,
        nodes,
        (id) => {
          const object = content.galaxyObjects.find((item) => item.id === id);
          if (object && !nodes[id].hidden) selectObject(object);
        },
        effective
      );
      if (!controller) {
        note.textContent = t("galaxyWebGLFallback");
        map.classList.add("is-fallback");
      } else {
        note.textContent = t("galaxy3dNote");
        map.classList.remove("is-fallback");
        controller.setVisible(filtered().map((item) => item.id));
        if (selectedId) controller.setSelected(selectedId);
      }
    };

    // Auto quality was previously decided only when the scene mounted. Re-evaluate
    // it when a device crosses the phone/tablet breakpoint (e.g. on rotation).
    let autoQualityTimer = 0;
    let wasSmallViewport = window.innerWidth < 700;
    window.addEventListener("resize", () => {
      if (quality !== "auto") return;
      const isSmallViewport = window.innerWidth < 700;
      if (isSmallViewport === wasSmallViewport) return;
      wasSmallViewport = isSmallViewport;
      window.clearTimeout(autoQualityTimer);
      autoQualityTimer = window.setTimeout(mountScene, 250);
    });

    const selectObject = async (object) => {
      selectedId = object.id;
      if (controller) controller.setSelected(object.id);
      map.querySelectorAll(".galaxy-node").forEach((node) => node.classList.toggle("is-active", node.dataset.object === object.id));
      const category = content.galaxyCategories.find((item) => item.id === object.category);
      info.replaceChildren(htmlFragment(`
        <div class="galaxy-info__visual">${icon(object.visual, "space-card__visual")}</div>
        <span class="module-label">${t("galaxyDetails")}</span>
        <h3>${object.name}</h3>
        <p>${t(object.summaryKey)}</p>
        <dl class="world-info-grid">
          <div><dt>${t("galaxyType")}</dt><dd>${category ? t(category.labelKey) : object.category}</dd></div>
          <div><dt>${t("galaxyDistance")}</dt><dd>${formatDistance(object.distanceLy)}</dd></div>
        </dl>
        <div class="galaxy-info__actions">
          <a class="btn btn--ghost btn--sm" href="${object.source}" target="_blank" rel="noopener noreferrer">${t("galaxySource")} ↗</a>
          <button class="btn btn--primary btn--sm" type="button" id="galaxyStudy">${t("galaxyStudied")}</button>
        </div>`));
      const study = info.querySelector("#galaxyStudy");
      study.addEventListener("click", async () => {
        if (!authenticated) return toast(t("galaxySignInRequired"), "error");
        study.disabled = true;
        try {
          const result = await api("learning-events/", {
            method: "POST",
            body: { event_type: "galaxy", entry_key: object.id },
          });
          toast(result.already_recorded ? t("alreadyDone") : t("savedStudy"), "success");
          state.profile = null;
          state.analytics = null;
          state.badges = null;
        } catch (error) {
          toast(error.message || t("actionFailed"), "error");
        } finally {
          study.disabled = false;
        }
      });
    };

    const draw = () => {
      const objects = filtered();
      content.galaxyObjects.forEach((object) => {
        nodes[object.id].hidden = !objects.some((item) => item.id === object.id);
      });
      if (controller) controller.setVisible(objects.map((item) => item.id));
      if (!objects.length) {
        info.replaceChildren(emptyState(t("galaxyEmpty"), t("galaxyEmpty")));
        return;
      }
      const chosen = objects.find((item) => item.id === selectedId) || objects[0];
      selectObject(chosen);
    };

    toolbar.querySelector("#galaxyFilter").addEventListener("change", draw);
    toolbar.querySelector("#galaxyQuality").addEventListener("change", (event) => {
      quality = event.target.value;
      mountScene();
      draw();
    });
    toolbar.querySelector("#galaxyReset").addEventListener("click", () => {
      if (controller) controller.reset();
    });
    mountScene();
    draw();
    disposeGalaxy = () => {
      if (controller) {
        controller.dispose();
        controller = null;
      }
    };
    return wrap;
  }

  const renderers = {
    profile: renderProfile,
    badges: renderBadges,
    library: renderLibrary,
    challenges: renderChallenges,
    encyclopedia: renderEncyclopedia,
    analytics: renderAnalytics,
    galaxy: renderGalaxy,
  };

  async function loadModule(name, force) {
    const body = document.getElementById(`${name}Body`);
    if (!body) return;
    if (!authenticated && ["profile", "badges", "library", "challenges", "analytics"].includes(name)) {
      renderInto(name, signInGate());
      state.loaded[name] = true;
      return;
    }
    setStatus(t("spaceLoading"), true);
    body.className = "panel-loading";
    body.textContent = t("spaceLoading");
    try {
      if (name === "galaxy" && typeof disposeGalaxy === "function") {
        disposeGalaxy();
        disposeGalaxy = null;
      }
      const node = await renderers[name](force);
      renderInto(name, node);
      state.loaded[name] = true;
      setStatus("", false);
      if (errorPanel) errorPanel.hidden = true;
    } catch (error) {
      setStatus("", false);
      renderFailure(name, error);
      if (errorPanel) errorPanel.hidden = false;
    }
  }

  document.querySelectorAll("[data-space-module]").forEach((tab) => {
    tab.addEventListener("click", () => {
      const previous = state.active;
      const name = tab.dataset.spaceModule;
      state.active = name;
      if (previous === "galaxy" && name !== "galaxy" && typeof disposeGalaxy === "function") {
        disposeGalaxy();
        disposeGalaxy = null;
        state.loaded.galaxy = false;
      }
      document.querySelectorAll("[data-space-module]").forEach((item) => {
        const selected = item === tab;
        item.classList.toggle("is-active", selected);
        item.setAttribute("aria-selected", selected ? "true" : "false");
      });
      document.querySelectorAll("[data-space-panel]").forEach((panel) => {
        const selected = panel.dataset.spacePanel === name;
        panel.classList.toggle("is-active", selected);
        panel.hidden = !selected;
      });
      loadModule(name, !state.loaded[name]);
    });
    tab.addEventListener("keydown", (event) => {
      if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
      event.preventDefault();
      const tabs = Array.from(document.querySelectorAll("[data-space-module]"));
      const index = tabs.indexOf(tab);
      const next = tabs[(index + (event.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      next.focus();
      next.click();
    });
  });

  if (retryButton) retryButton.addEventListener("click", () => loadModule(state.active, true));
  loadModule("profile", true);
})();
