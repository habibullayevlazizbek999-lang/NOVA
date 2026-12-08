/* ==========================================================================
   NOVA — World science deck
   Five interactive modules built on the existing World data and Three.js
   runtime. The original solar-system scene and QA globals are untouched.
   ========================================================================== */
(function () {
  "use strict";

  const root = document.getElementById("spaceHub");
  const contentNode = document.getElementById("nova-space-content");
  if (!root || !contentNode) return;

  let i18n = (window.NOVA && window.NOVA.i18n) || {};
  let lang = document.documentElement.lang || "en";
  const t = (key, fallback) => i18n[key] || fallback || key;
  const isAuthenticated = root.dataset.authenticated === "true";
  const moduleScript = document.querySelector('script[src*="world-modules.js"]');
  const staticRoot = moduleScript
    ? moduleScript.src.replace(/\/js\/world-modules\.js(?:\?.*)?$/, "/")
    : "/static/";

  let content = null;
  let currentModule = "compare";
  let started = false;

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function toast(message, kind) {
    if (window.NOVA && typeof window.NOVA.toast === "function") {
      window.NOVA.toast(message, kind || "info");
    }
  }

  function csrfToken() {
    return window.NOVA && typeof window.NOVA.csrf === "function"
      ? window.NOVA.csrf()
      : "";
  }

  function number(value, options) {
    return new Intl.NumberFormat(lang, options || {}).format(value);
  }

  function shuffle(items) {
    const result = items.slice();
    for (let i = result.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
  }

  function focusWorld(id) {
    const debug = window.NOVA_WORLD_DEBUG;
    if (!debug) return false;
    if (id === "sun") debug.selectSun(true);
    else if (id) debug.selectPlanet(id);
    const canvas = document.getElementById("worldCanvas");
    if (canvas && typeof canvas.scrollIntoView === "function") {
      canvas.scrollIntoView({ behavior: "smooth", block: "center" });
    }
    return true;
  }

  function showGlobalError() {
    const status = document.getElementById("hubStatus");
    const error = document.getElementById("hubError");
    if (status) status.hidden = true;
    if (error) error.hidden = false;
  }

  /* ---------------------------------------------------------------------- */
  /* 1. Planet comparison                                                    */
  /* ---------------------------------------------------------------------- */
  const comparison = (() => {
    const metrics = [
      { field: "diameterKm", labelKey: "compareDiameter", unitKey: "compareValueUnitKm" },
      { field: "massKg", labelKey: "compareMass", unitKey: "compareValueUnitKg" },
      { field: "gravity", labelKey: "compareGravity", unitKey: "compareValueUnitMs2" },
      { field: "temperatureC", labelKey: "compareTemperature", unitKey: "compareValueUnitC" },
      { field: "rotationHours", labelKey: "compareRotation", unitKey: "compareValueUnitHours" },
      { field: "orbitalDays", labelKey: "compareOrbit", unitKey: "compareValueUnitDays" },
    ];
    const state = {
      selected: ["earth", "mars", "jupiter"],
      metric: "diameterKm",
      els: {},
    };

    function bodyById(id) {
      return content.comparison.find((item) => item.id === id);
    }

    function formatValue(body, field) {
      const value = body[field];
      if (value === null || value === undefined) return "—";
      if (field === "massKg") {
        return `${number(value, { notation: "scientific", maximumFractionDigits: 2 })} ${t("compareValueUnitKg")}`;
      }
      if (field === "diameterKm") {
        return `${number(value, { maximumFractionDigits: 0 })} ${t("compareValueUnitKm")}`;
      }
      if (field === "rotationHours") {
        const suffix = value < 0 ? ` · ${t("compareRetrograde")}` : "";
        return `${number(Math.abs(value), { maximumFractionDigits: 1 })} ${t("compareValueUnitHours")}${suffix}`;
      }
      if (field === "orbitalDays") {
        return `${number(value, { maximumFractionDigits: 1 })} ${t("compareValueUnitDays")}`;
      }
      const unit = field === "gravity"
        ? t("compareValueUnitMs2")
        : field === "temperatureC" ? t("compareValueUnitC") : "";
      return `${number(value, { maximumFractionDigits: 1 })} ${unit}`.trim();
    }

    function renderChoices() {
      const holder = state.els.choices;
      if (!holder) return;
      holder.replaceChildren();
      content.comparison.forEach((body) => {
        const button = el("button", "object-chip", t(body.nameKey, body.id));
        button.type = "button";
        button.dataset.object = body.id;
        button.style.setProperty("--chip-color", body.color);
        button.addEventListener("click", () => toggleBody(body.id));
        holder.appendChild(button);
      });
      updateChoices();
    }

    function updateChoices() {
      state.els.choices.querySelectorAll(".object-chip").forEach((button) => {
        const active = state.selected.includes(button.dataset.object);
        button.classList.toggle("is-selected", active);
        button.setAttribute("aria-pressed", String(active));
      });
      if (state.els.count) {
        state.els.count.textContent = `${state.selected.length} / 3 ${t("compareSelectedCount")}`;
      }
    }

    function toggleBody(id) {
      if (state.selected.includes(id)) {
        if (state.selected.length <= 2) {
          toast(t("compareNeedTwo"), "warning");
          return;
        }
        state.selected = state.selected.filter((item) => item !== id);
      } else if (state.selected.length >= 3) {
        toast(t("compareMaxSelected"), "warning");
        return;
      } else {
        state.selected.push(id);
      }
      updateChoices();
      render();
    }

    function renderMetrics() {
      const holder = state.els.metrics;
      if (!holder) return;
      holder.replaceChildren();
      metrics.forEach((metric) => {
        const button = el("button", "", t(metric.labelKey));
        button.type = "button";
        button.dataset.metric = metric.field;
        button.setAttribute("aria-pressed", String(state.metric === metric.field));
        if (state.metric === metric.field) button.classList.add("is-active");
        button.addEventListener("click", () => {
          state.metric = metric.field;
          renderMetrics();
          render();
        });
        holder.appendChild(button);
      });
    }

    function renderChart(bodies, metric) {
      const holder = state.els.chart;
      if (!holder) return;
      holder.replaceChildren();
      const logs = bodies.map((body) => {
        const value = body[metric.field];
        return Math.log10(Math.abs(value === null || value === undefined ? 0 : value) + 1);
      });
      const min = Math.min.apply(null, logs);
      const max = Math.max.apply(null, logs);
      bodies.forEach((body, index) => {
        const row = el("div", "compare-bar-row");
        row.appendChild(el("span", "compare-bar-label", t(body.nameKey, body.id)));
        const track = el("div", "compare-bar-track");
        const fill = el("div", "compare-bar-fill");
        const ratio = max === min ? 1 : (logs[index] - min) / (max - min);
        fill.style.width = `${Math.round(10 + ratio * 88)}%`;
        fill.style.setProperty("--bar-color", body.color);
        track.appendChild(fill);
        row.appendChild(track);
        row.appendChild(el("span", "compare-bar-value", formatValue(body, metric.field)));
        holder.appendChild(row);
      });
    }

    function renderVisual(bodies) {
      const holder = state.els.visual;
      const table = state.els.table;
      if (!holder || !table) return;
      holder.replaceChildren();
      table.replaceChildren();
      const maxDiameter = Math.max.apply(null, bodies.map((body) => body.diameterKm));
      bodies.forEach((body) => {
        const size = Math.round(50 + Math.sqrt(body.diameterKm / maxDiameter) * 82);
        const orb = el("div", "compare-orb");
        orb.style.width = `${size}px`;
        orb.style.height = `${size}px`;
        orb.style.setProperty("--orb-color", body.color);
        orb.appendChild(el("span", "", t(body.nameKey, body.id)));
        holder.appendChild(orb);
      });

      table.style.setProperty("--cols", String(bodies.length));
      metrics.forEach((metric) => {
        const row = el("div", "compare-table-row");
        row.appendChild(el("span", "", t(metric.labelKey)));
        bodies.forEach((body) => {
          row.appendChild(el("strong", "", formatValue(body, metric.field)));
        });
        table.appendChild(row);
      });
    }

    function render() {
      const bodies = state.selected.map(bodyById).filter(Boolean);
      const metric = metrics.find((item) => item.field === state.metric) || metrics[0];
      if (state.els.metricName) state.els.metricName.textContent = t(metric.labelKey);
      if (state.els.sunNote) {
        state.els.sunNote.hidden = !(
          metric.field === "orbitalDays" && bodies.some((body) => body.id === "sun")
        );
      }
      if (bodies.length < 2) {
        if (state.els.content) state.els.content.hidden = true;
        if (state.els.empty) state.els.empty.hidden = false;
        return;
      }
      if (state.els.content) state.els.content.hidden = false;
      if (state.els.empty) state.els.empty.hidden = true;
      renderChart(bodies, metric);
      renderVisual(bodies);
    }

    function init() {
      state.els = {
        choices: document.getElementById("compareChoices"),
        count: document.getElementById("compareCount"),
        metrics: document.getElementById("compareMetrics"),
        chart: document.getElementById("compareChart"),
        visual: document.getElementById("compareVisual"),
        table: document.getElementById("compareTable"),
        metricName: document.getElementById("compareMetricName"),
        sunNote: document.getElementById("compareSunNote"),
        empty: document.getElementById("compareEmpty"),
        content: document.getElementById("compareContent"),
      };
      renderChoices();
      renderMetrics();
      render();
    }

    return { init, render };
  })();

  /* ---------------------------------------------------------------------- */
  /* 2. Space missions                                                       */
  /* ---------------------------------------------------------------------- */
  const missions = (() => {
    const state = { filter: "all", query: "", els: {} };

    function matches(mission) {
      if (state.filter !== "all" && mission.filter !== state.filter) return false;
      const query = state.query.trim().toLowerCase();
      if (!query) return true;
      const haystack = [
        mission.name, mission.agency, mission.target,
        t(mission.goalKey), t(mission.discoveryKey), t(mission.statusKey), t(mission.historyKey),
      ].join(" ").toLowerCase();
      return haystack.includes(query);
    }

    function statusClass(statusKey) {
      if (statusKey === "missionStatusActive") return "pill pill--mint";
      if (statusKey === "missionStatusCompleted") return "pill pill--blue";
      return "pill pill--amber";
    }

    function missionArt(visual) {
      const shapes = {
        probe: '<circle cx="60" cy="48" r="13"/><path d="M60 35V12M60 61v24M47 48H22M73 48h25M28 18l16 16M76 62l16 16"/>',
        telescope: '<path d="M18 40l46-18 12 30-46 18z"/><path d="M76 27l14-6 6 15-14 6z"/><path d="M44 68v14M32 82h24"/>',
        rover: '<rect x="28" y="43" width="46" height="22" rx="4"/><circle cx="39" cy="70" r="8"/><circle cx="65" cy="70" r="8"/><path d="M51 43V24M42 24h18"/>',
        lander: '<path d="M35 31h38l9 32H26z"/><path d="M26 63L10 86M82 63l16 23M42 63l-8 23M66 63l8 23"/><circle cx="54" cy="45" r="5"/>',
        orbiter: '<rect x="44" y="38" width="24" height="24"/><path d="M44 38L20 15M68 38l24-23M44 62L20 85M68 62l24 23"/><circle cx="56" cy="50" r="5"/>',
        flyby: '<circle cx="30" cy="62" r="20"/><path d="M48 46L96 12M58 52l24-6M52 70l16 14"/>',
      };
      const art = el("div", "mission-art");
      art.innerHTML = `<svg viewBox="0 0 120 96" role="img" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">${shapes[visual] || shapes.probe}</g></svg>`;
      return art;
    }

    function card(mission) {
      const article = el("article", "glass mission-card");
      const head = el("div", "mission-card-head");
      const title = el("div");
      title.appendChild(el("h4", "", mission.name));
      title.appendChild(el("span", "module-note", mission.agency));
      head.appendChild(title);
      head.appendChild(el("span", statusClass(mission.statusKey), t(mission.statusKey)));
      article.appendChild(head);
      article.appendChild(missionArt(mission.visual));

      const meta = el("div", "mission-meta");
      meta.appendChild(el("span", "", `${t("missionsLaunch")}: ${mission.launchDate}`));
      meta.appendChild(el("span", "", `${t("missionsTarget")}: ${mission.target}`));
      article.appendChild(meta);

      const history = el("div", "mission-field");
      history.appendChild(el("span", "", t("missionsHistory")));
      history.appendChild(el("p", "", t(mission.historyKey)));
      article.appendChild(history);

      const goal = el("div", "mission-field");
      goal.appendChild(el("span", "", t("missionsGoal")));
      goal.appendChild(el("p", "", t(mission.goalKey)));
      article.appendChild(goal);

      const discovery = el("div", "mission-field");
      discovery.appendChild(el("span", "", t("missionsDiscovery")));
      discovery.appendChild(el("p", "", t(mission.discoveryKey)));
      article.appendChild(discovery);

      const foot = el("div", "mission-foot");
      const source = el("a", "mission-source", t("missionsSource"));
      source.href = mission.source;
      source.target = "_blank";
      source.rel = "noopener noreferrer";
      foot.appendChild(source);
      if (mission.focus) {
        const focus = el("button", "mission-focus", t("focusInWorld"));
        focus.type = "button";
        focus.addEventListener("click", () => {
          if (!focusWorld(mission.focus)) toast(t("hubError"), "error");
        });
        foot.appendChild(focus);
      }
      article.appendChild(foot);
      return article;
    }

    function renderFilters() {
      const holder = state.els.filters;
      if (!holder) return;
      holder.replaceChildren();
      content.missionFilters.forEach((filter) => {
        const button = el("button", "filter-chip", t(filter.labelKey, filter.id));
        button.type = "button";
        button.dataset.filter = filter.id;
        const active = state.filter === filter.id;
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", String(active));
        button.addEventListener("click", () => {
          state.filter = filter.id;
          renderFilters();
          render();
        });
        holder.appendChild(button);
      });
    }

    function render() {
      const list = content.missions.filter(matches);
      if (state.els.grid) {
        state.els.grid.replaceChildren();
        list.forEach((mission) => state.els.grid.appendChild(card(mission)));
      }
      if (state.els.count) {
        state.els.count.textContent = `${list.length} ${t("missionsCount")}`;
      }
      if (state.els.empty) state.els.empty.hidden = list.length > 0;
      if (state.els.loading) state.els.loading.hidden = true;
    }

    function init() {
      state.els = {
        filters: document.getElementById("missionFilters"),
        search: document.getElementById("missionSearch"),
        grid: document.getElementById("missionGrid"),
        empty: document.getElementById("missionEmpty"),
        count: document.getElementById("missionCount"),
        loading: document.getElementById("missionLoading"),
      };
      renderFilters();
      if (state.els.search) {
        state.els.search.addEventListener("input", (event) => {
          state.query = event.target.value || "";
          render();
        });
      }
      render();
    }

    return { init };
  })();

  /* ---------------------------------------------------------------------- */
  /* 3. 3D planet explorer                                                   */
  /* ---------------------------------------------------------------------- */
  const explorer = (() => {
    const RIGHT_HALF_NORMAL = [1, 0, 0];
    const LEFT_HALF_NORMAL = [-1, 0, 0];
    const BACK_HALF_NORMAL = [0, 0, -1];
    const CUT_FACE_PHI = 0;
    // Perpendicular radial face closes the second cut plane so a rotated
    // cross-section never exposes an empty wedge or a bare shell rim.
    const SIDE_FACE_PHI = Math.PI / 2;
    const NO_INTERIOR_FILL_PLANETS = new Set(["uranus", "neptune"]);
    const SPHERE_WIDTH_SEGMENTS = 96;
    const SPHERE_HEIGHT_SEGMENTS = 64;
    const SURFACE_RADIUS = 1.55;
    const CUT_SURFACE_RADIUS = 1.565;
    const EARTH_SURFACE_LAYER_ID = "earthSurface";
    const LAYER_STYLES = {
      solidCore: 0, liquidCore: 1, mantle: 2, crust: 3,
      ionicMantle: 4, gas: 5, clouds: 6,
    };
    const LAYER_MATERIALS = {
      solidCore: { roughness: 0.46, metalness: 0.34, emissive: 0.12 },
      liquidCore: { roughness: 0.29, metalness: 0.42, emissive: 0.24 },
      mantle: { roughness: 0.84, metalness: 0.06, emissive: 0.09 },
      crust: { roughness: 0.95, metalness: 0.02, emissive: 0.04 },
      ionicMantle: { roughness: 0.38, metalness: 0.20, emissive: 0.20 },
      gas: { roughness: 0.74, metalness: 0.00, emissive: 0.08 },
      clouds: { roughness: 1.00, metalness: 0.00, emissive: 0.05 },
    };

    const state = {
      ready: false, active: false, failed: false, controlsBound: false,
      renderer: null, scene: null, camera: null, group: null,
      surface: null, surfaceMaterial: null, cutawaySurfaceMaterial: null,
      surfaceBack: null, cutawaySurfaceBackMaterial: null,
      atmosphere: null, clouds: null, rings: null, interiorFill: null,
      ringAlpha: null, ringCutPlane: null,
      rightHalfPlane: null, leftHalfPlane: null, backHalfPlane: null, cutQuaternion: null,
      interiorGroup: null, interiorMeshes: [],
      fullSurfaceGeometry: null, cutSurfaceGeometry: null,
      fullCloudGeometry: null, cutCloudGeometry: null,
      planet: null, layer: EARTH_SURFACE_LAYER_ID, texture: null, cloudTexture: null,
      loadToken: 0, texturePending: false, errorKind: "",
      atmosphereIntensity: 1,
      autoRotate: false, zoom: 6, glow: 0.16, targetGlow: 0.16,
      frame: 0, resizeObserver: null,
      pointers: new Map(), lastX: 0, lastY: 0, pinch: 0,
    };

    function els() {
      return {
        canvas: document.getElementById("explorerCanvas"),
        loading: document.getElementById("explorerLoading"),
        error: document.getElementById("explorerError"),
        select: document.getElementById("explorerPlanet"),
        layers: document.getElementById("explorerLayers"),
        rotate: document.getElementById("explorerRotate"),
        reset: document.getElementById("explorerReset"),
        retry: document.getElementById("explorerRetry"),
        zoom: document.getElementById("explorerZoom"),
        info: document.getElementById("explorerLayerInfo"),
        mode: document.getElementById("explorerMode"),
        readoutName: document.getElementById("explorerReadoutName"),
        readoutType: document.getElementById("explorerReadoutType"),
        planetName: document.getElementById("explorerPlanetName"),
        planetType: document.getElementById("explorerPlanetType"),
        stats: document.getElementById("explorerStats"),
      };
    }

    function textureUrl(file) {
      return `${staticRoot}textures/planets/${file}`;
    }

    function prepareTexture(texture, isColor) {
      if (isColor && THREE.sRGBEncoding) texture.encoding = THREE.sRGBEncoding;
      if (isColor && THREE.RepeatWrapping) texture.wrapS = THREE.RepeatWrapping;
      if (state.renderer && state.renderer.capabilities) {
        texture.anisotropy = Math.min(8, state.renderer.capabilities.getMaxAnisotropy());
      }
      texture.needsUpdate = true;
      return texture;
    }

    function setMaterialClipping(material, planes) {
      if (!material) return;
      const next = planes || [];
      const current = material.clippingPlanes || [];
      const unchanged = current.length === next.length
        && next.every((plane, index) => current[index] === plane);
      if (unchanged) return;
      material.clippingPlanes = next;
      material.needsUpdate = true;
    }

    function updateCutPlanes() {
      if (!state.group || !state.cutQuaternion) return;
      const quaternion = state.group.getWorldQuaternion(state.cutQuaternion);
      if (state.rightHalfPlane) {
        state.rightHalfPlane.normal.set(...RIGHT_HALF_NORMAL).applyQuaternion(quaternion);
      }
      if (state.leftHalfPlane) {
        state.leftHalfPlane.normal.set(...LEFT_HALF_NORMAL).applyQuaternion(quaternion);
      }
      if (state.backHalfPlane) {
        state.backHalfPlane.normal.set(...BACK_HALF_NORMAL).applyQuaternion(quaternion);
      }
    }

    function resetSurfaceMaterials(planet, visual) {
      [state.surfaceMaterial, state.cutawaySurfaceMaterial, state.cutawaySurfaceBackMaterial].forEach((material) => {
        if (!material) return;
        material.map = null;
        material.bumpMap = null;
        material.color.set(planet.color);
        material.roughness = visual.roughness || 0.86;
        material.metalness = 0.02;
        material.needsUpdate = true;
      });
      state.cutawaySurfaceMaterial.emissive.set(0x000000);
      state.cutawaySurfaceMaterial.emissiveIntensity = 0;
      if (state.cutawaySurfaceBackMaterial) {
        state.cutawaySurfaceBackMaterial.emissive.set(0x000000);
        state.cutawaySurfaceBackMaterial.emissiveIntensity = 0;
      }
    }

    function applyPlanetSurfaceTexture(texture, visual) {
      [state.surfaceMaterial, state.cutawaySurfaceMaterial, state.cutawaySurfaceBackMaterial].forEach((material) => {
        if (!material) return;
        material.map = texture;
        material.bumpMap = texture;
        material.bumpScale = visual.bumpScale || 0.025;
        material.color.set(0xffffff);
        material.roughness = visual.roughness || 0.86;
        material.metalness = 0.02;
        material.needsUpdate = true;
      });
      state.cutawaySurfaceMaterial.emissive.set(0x000000);
      state.cutawaySurfaceMaterial.emissiveIntensity = 0;
      if (state.cutawaySurfaceBackMaterial) {
        state.cutawaySurfaceBackMaterial.emissive.set(0x000000);
        state.cutawaySurfaceBackMaterial.emissiveIntensity = 0;
      }
    }

    function createRingColorTexture() {
      const canvas = document.createElement("canvas");
      canvas.width = 1024;
      canvas.height = 16;
      const context = canvas.getContext("2d");
      const gradient = context.createLinearGradient(0, 0, canvas.width, 0);
      [
        [0, "#5b4c3a"], [0.08, "#a68c68"], [0.2, "#d8c39b"], [0.34, "#f1e1bc"],
        [0.44, "#8d7457"], [0.55, "#f6e9ca"], [0.62, "#4d4033"], [0.68, "#e8d6ae"],
        [0.8, "#b9a07a"], [0.9, "#d9c9a3"], [1, "#6b5844"],
      ].forEach(([stop, color]) => gradient.addColorStop(stop, color));
      context.fillStyle = gradient;
      context.fillRect(0, 0, canvas.width, canvas.height);
      for (let step = 0; step < 220; step += 1) {
        const x = ((step * 37) % canvas.width);
        const width = 1 + ((step * 7) % 9);
        context.globalAlpha = 0.03 + ((step * 13) % 11) / 100;
        context.fillStyle = step % 2 ? "#ffffff" : "#241d16";
        context.fillRect(x, 0, width, canvas.height);
      }
      context.globalAlpha = 1;
      return prepareTexture(new THREE.CanvasTexture(canvas), true);
    }

    function asLinearColor(value) {
      const hex = String(value || "").trim().replace("#", "");
      const expanded = hex.length === 3
        ? hex.split("").map((digit) => digit + digit).join("")
        : hex;
      const rgb = [0, 2, 4].map((offset) => {
        const byte = parseInt(expanded.slice(offset, offset + 2), 16);
        const channel = Number.isFinite(byte) ? byte / 255 : 0;
        return channel <= 0.04045
          ? channel / 12.92
          : Math.pow((channel + 0.055) / 1.055, 2.4);
      });
      return new THREE.Color().setRGB(rgb[0], rgb[1], rgb[2]);
    }

    function createInteriorMaterial(layer, isFace, isEarth) {
      const style = LAYER_STYLES[layer.style] || 3;
      const spec = LAYER_MATERIALS[layer.style] || LAYER_MATERIALS.crust;
      const color = asLinearColor(layer.color);
      const material = new THREE.MeshStandardMaterial({
        color,
        emissive: color.clone().multiplyScalar(0.32),
        emissiveIntensity: spec.emissive,
        roughness: spec.roughness,
        metalness: spec.metalness,
        side: THREE.DoubleSide,
        transparent: false,
        opacity: 1,
        depthWrite: true,
        polygonOffset: isFace,
        polygonOffsetFactor: isFace ? -1 : 0,
        polygonOffsetUnits: isFace ? -1 : 0,
      });
      material.userData.layerId = layer.id;
      material.userData.layerColor = layer.color;
      material.userData.isFace = isFace;
      material.userData.baseEmissiveIntensity = spec.emissive;
      material.userData.shader = null;
      material.userData.selected = false;
      material.onBeforeCompile = (shader) => {
        material.userData.shader = shader;
        shader.uniforms.uNovaSelected = { value: material.userData.selected ? 1 : 0 };
        shader.uniforms.uNovaMode = { value: style };
        shader.uniforms.uNovaInner = { value: layer.innerRadius };
        shader.uniforms.uNovaOuter = { value: layer.outerRadius };
        shader.uniforms.uNovaFace = { value: isFace ? 1 : 0 };
        shader.uniforms.uNovaEarth = { value: isEarth ? 1 : 0 };
        shader.uniforms.uNovaTime = { value: 0 };
        shader.vertexShader = shader.vertexShader
          .replace("#include <common>", `#include <common>
varying vec3 vNovaLocal;
varying vec3 vNovaNormal;
varying vec3 vNovaViewPosition;
`)
          .replace("#include <project_vertex>", `#include <project_vertex>
vNovaLocal = position;
vNovaNormal = normalize(normalMatrix * normal);
vNovaViewPosition = -mvPosition.xyz;
`);
        shader.fragmentShader = shader.fragmentShader
          .replace("#include <common>", `#include <common>
varying vec3 vNovaLocal;
varying vec3 vNovaNormal;
varying vec3 vNovaViewPosition;
uniform float uNovaSelected;
uniform float uNovaMode;
uniform float uNovaInner;
uniform float uNovaOuter;
uniform float uNovaFace;
uniform float uNovaEarth;
uniform float uNovaTime;
float novaHash(vec3 p) {
  p = fract(p * 0.3183099 + 0.1);
  p *= 17.0;
  return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}
float novaNoise(vec3 p) {
  vec3 i = floor(p);
  vec3 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(mix(novaHash(i), novaHash(i + vec3(1.0, 0.0, 0.0)), f.x),
        mix(novaHash(i + vec3(0.0, 1.0, 0.0)), novaHash(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
    mix(mix(novaHash(i + vec3(0.0, 0.0, 1.0)), novaHash(i + vec3(1.0, 0.0, 1.0)), f.x),
        mix(novaHash(i + vec3(0.0, 1.0, 1.0)), novaHash(i + vec3(1.0, 1.0, 1.0)), f.x), f.y),
    f.z
  );
}
float novaFbm(vec3 p) {
  float value = novaNoise(p) * 0.5;
  p = p * 2.03 + vec3(0.37, 0.71, 0.19);
  value += novaNoise(p) * 0.25;
  p = p * 2.01 + vec3(0.13, 0.43, 0.61);
  value += novaNoise(p) * 0.125;
  return value / 0.875;
}
`)
          .replace("#include <color_fragment>", `#include <color_fragment>
float nRadius = length(vNovaLocal);
float nThickness = max(uNovaOuter - uNovaInner, 0.001);
float nHeight = clamp(vNovaLocal.y / max(uNovaOuter, 0.001) * 0.5 + 0.5, 0.0, 1.0);
float nAngle = atan(vNovaLocal.z, vNovaLocal.x);
float nCoarse = novaNoise(vNovaLocal * (2.6 + uNovaMode * 0.55) + uNovaMode * 1.7) - 0.5;
float nFine = novaNoise(vNovaLocal * (13.0 + uNovaMode * 1.8) - uNovaMode * 0.9) - 0.5;
float nDetail = 0.0;
if (uNovaMode < 0.5) {
  nDetail = (smoothstep(-0.18, 0.22, nCoarse) - 0.5) * 0.15 + nFine * 0.06;
  diffuseColor.rgb *= vec3(1.02, 0.99, 0.94);
} else if (uNovaMode < 1.5) {
  float nFlow = sin(nAngle * 3.0 + nRadius * 9.0 + nCoarse * 3.0) * 0.5 + 0.5;
  float nFilament = sin(nAngle * 6.0 - nRadius * 15.0 + nFine * 3.0) * 0.5 + 0.5;
  nDetail = (nFlow - 0.5) * 0.13 + (nFilament - 0.5) * 0.05;
} else if (uNovaMode < 2.5) {
  float nStrata = sin(vNovaLocal.y * 15.0 + nCoarse * 4.0 + nFine * 1.6) * 0.5 + 0.5;
  nDetail = nCoarse * 0.12 + nFine * 0.05 + (nStrata - 0.5) * 0.06;
} else if (uNovaMode < 3.5) {
  float nPit = smoothstep(0.10, 0.34, nFine + 0.5);
  nDetail = nCoarse * 0.08 - nPit * 0.07;
} else if (uNovaMode < 4.5) {
  float nIonic = sin(vNovaLocal.y * 10.0 + nAngle * 2.0 + nCoarse * 3.4) * 0.5 + 0.5;
  float nCrack = smoothstep(0.16, 0.34, abs(nFine));
  nDetail = (nIonic - 0.5) * 0.12 - nCrack * 0.05;
} else if (uNovaMode < 5.5) {
  float nBelt = sin(vNovaLocal.y * 19.0 + nCoarse * 2.6) * 0.5 + 0.5;
  float nSwirl = sin(nAngle * 4.0 - vNovaLocal.y * 8.0 + nFine * 2.2) * 0.5 + 0.5;
  nDetail = (nBelt - 0.5) * 0.12 + (nSwirl - 0.5) * 0.06;
} else {
  float nWisp = smoothstep(0.08, 0.30, nFine + 0.5 + nCoarse * 0.4);
  nDetail = nWisp * 0.08 - 0.03;
}
diffuseColor.rgb *= 1.0 + nDetail;
// Earth-only interior enrichment. The shared branches above stay intact so
// every other planet and the Earth crust shell keep their current look.
float eCoreGlow = 0.0;
float eFlowGlow = 0.0;
float eMantleGlow = 0.0;
if (uNovaEarth > 0.5) {
  vec3 eP = vNovaLocal / max(uNovaOuter, 0.001);
  if (uNovaMode < 0.5) {
    // Solid inner core: crystalline metal grain with restrained glints.
    float eCrystal = novaFbm(eP * 5.4 + vec3(2.3, 1.1, 3.7));
    float eGrain = novaNoise(eP * 31.0 + vec3(0.7, 2.1, 1.3));
    float eFacet = smoothstep(0.44, 0.64, novaNoise(eP * 8.6 - vec3(1.2)));
    float eVein = 1.0 - smoothstep(0.0, 0.045, abs(eCrystal - 0.52));
    float eDetail = (eCrystal - 0.5) * 0.22 + (eGrain - 0.5) * 0.07
      + (eFacet - 0.5) * 0.10 - eVein * 0.03;
    diffuseColor.rgb *= 1.0 + eDetail;
    float eGlint = smoothstep(0.64, 0.94, eCrystal + eGrain * 0.18);
    diffuseColor.rgb = mix(
      diffuseColor.rgb,
      min(vec3(1.0), diffuseColor.rgb * 1.24 + 0.012),
      eGlint * 0.16
    );
    eCoreGlow = eGlint * 0.5 + max(eCrystal - 0.5, 0.0) * 0.6;
  } else if (uNovaMode < 1.5) {
    // Liquid outer core: slow domain-warped molten flow.
    float eT1 = uNovaTime * 0.14;
    float eWarp = novaFbm(eP * 3.1 + vec3(eT1, -eT1 * 0.72, eT1 * 0.48));
    float eFlow = novaFbm(
      eP * 4.4 + vec3(eWarp * 1.7) + vec3(0.0, uNovaTime * 0.085, 0.0)
    );
    float eBand = 0.5 + 0.5 * sin(
      nAngle * 3.0 + nRadius * 7.0 - uNovaTime * 0.5 + eWarp * 5.2
    );
    float eCell = smoothstep(0.40, 0.72, eFlow);
    float eFilament = 1.0 - smoothstep(0.0, 0.05, abs(eFlow - 0.56));
    float eDetail = (eFlow - 0.5) * 0.17 + (eBand - 0.5) * 0.05
      + (eCell - 0.5) * 0.06 + eFilament * 0.045;
    diffuseColor.rgb *= 1.0 + eDetail;
    diffuseColor.rgb = mix(
      diffuseColor.rgb,
      min(vec3(1.0), diffuseColor.rgb * 1.32 + vec3(0.028, 0.008, 0.0)),
      eCell * 0.15
    );
    eFlowGlow = eCell * 0.6 + eFilament * 0.35 + (eBand - 0.5) * 0.12;
  } else if (uNovaMode < 2.5) {
    // Mantle: mottled mineral grain, faint strata and convection drift.
    float eRock = novaFbm(eP * 3.3 + vec3(1.7, 0.4, 2.9));
    float eGrain = novaFbm(eP * 9.2 - vec3(3.1, 1.8, 0.6));
    float eStrata = 0.5 + 0.5 * sin(
      vNovaLocal.y * 9.0 + eRock * 5.4 + uNovaTime * 0.04
    );
    float eConvect = novaFbm(eP * 2.1 + vec3(0.0, uNovaTime * 0.012, 0.0));
    float eCrack = smoothstep(0.22, 0.34, abs(eGrain - 0.5));
    float eDetail = (eRock - 0.5) * 0.15 + (eGrain - 0.5) * 0.05
      + (eStrata - 0.5) * 0.045 + (eConvect - 0.5) * 0.035 - eCrack * 0.018;
    diffuseColor.rgb *= 1.0 + eDetail;
    float eRaised = smoothstep(0.56, 0.9, eRock + eGrain * 0.2);
    diffuseColor.rgb = mix(
      diffuseColor.rgb,
      min(vec3(1.0), diffuseColor.rgb * 1.15 + 0.006),
      eRaised * 0.12
    );
    eMantleGlow = eRaised * 0.5;
  }
}
float nBottom = 1.0 - smoothstep(0.04, 0.42, nHeight);
diffuseColor.rgb *= 1.0 - nBottom * 0.12;
float nFacing = abs(dot(normalize(vNovaNormal), normalize(vNovaViewPosition)));
float nFresnel = pow(1.0 - nFacing, 2.2);
diffuseColor.rgb *= 1.0 - nFresnel * 0.16;
float nEdge = 0.0;
float nSeam = 0.0;
float nContact = 1.0;
if (uNovaFace > 0.5) {
  float nEdgeWidth = min(0.05, nThickness * 0.2);
  float nDistance = min(abs(nRadius - uNovaInner), abs(nRadius - uNovaOuter));
  nEdge = 1.0 - smoothstep(0.0, nEdgeWidth, nDistance);
  nSeam = 1.0 - smoothstep(0.0, nEdgeWidth * 0.35, nDistance);
  nContact = smoothstep(uNovaInner, uNovaInner + nEdgeWidth * 2.0, nRadius)
    * (1.0 - smoothstep(uNovaOuter - nEdgeWidth * 2.0, uNovaOuter, nRadius));
  diffuseColor.rgb *= 0.94 + 0.06 * nContact;
  diffuseColor.rgb *= 1.0 - nSeam * 0.05;
  diffuseColor.rgb = mix(
    diffuseColor.rgb,
    min(vec3(1.0), diffuseColor.rgb * 1.28 + 0.02),
    nEdge * 0.40
  );
  if (uNovaEarth > 0.5) {
    // Earth cut faces: soft radial depth plus a crisp boundary rim and a
    // narrow inner groove so adjacent layers stay clearly separated.
    float eRadial = clamp((nRadius - uNovaInner) / max(nThickness, 0.001), 0.0, 1.0);
    float eDepth = smoothstep(0.0, 0.42, eRadial)
      * (1.0 - smoothstep(0.70, 1.0, eRadial));
    float eRim = 1.0 - smoothstep(0.0, max(nEdgeWidth * 0.55, 0.001), nDistance);
    float eGroove = smoothstep(nEdgeWidth * 0.55, nEdgeWidth * 1.15, nDistance)
      * (1.0 - smoothstep(nEdgeWidth * 1.15, nEdgeWidth * 2.4, nDistance));
    diffuseColor.rgb *= 0.972 + eDepth * 0.055;
    diffuseColor.rgb *= 1.0 - eGroove * 0.09;
    diffuseColor.rgb = mix(
      diffuseColor.rgb,
      min(vec3(1.0), diffuseColor.rgb * 1.38 + 0.02),
      eRim * 0.50
    );
  }
}
float nContour = 0.5 + 0.5 * sin(nHeight * 22.0 + nAngle * 3.0 + uNovaMode * 1.7);
float nAccent = max(nFresnel, nContour * 0.38);
float nBand = smoothstep(0.58, 0.96, nContour);
diffuseColor.rgb = mix(
  diffuseColor.rgb,
  min(vec3(1.0), diffuseColor.rgb * 1.9 + 0.12),
  uNovaSelected * (0.38 + nAccent * 0.42)
);
`)
          .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
if (uNovaEarth > 0.5 && uNovaMode < 2.5) {
  vec3 eRoughP = vNovaLocal / max(uNovaOuter, 0.001);
  float eRoughScale = uNovaMode < 0.5 ? 24.0 : (uNovaMode < 1.5 ? 8.0 : 13.0);
  float eRoughNoise = novaNoise(eRoughP * eRoughScale + vec3(1.4, 2.2, 0.6));
  float eRoughAmt = uNovaMode < 0.5 ? 0.16 : (uNovaMode < 1.5 ? 0.22 : 0.14);
  roughnessFactor = clamp(
    roughnessFactor * (1.0 + (eRoughNoise - 0.5) * eRoughAmt * 2.0), 0.045, 1.0
  );
}
`)
          .replace("#include <metalnessmap_fragment>", `#include <metalnessmap_fragment>
if (uNovaEarth > 0.5 && uNovaMode < 1.5) {
  vec3 eMetalP = vNovaLocal / max(uNovaOuter, 0.001);
  float eMetalNoise = novaNoise(eMetalP * 10.0 + vec3(0.3, 1.9, 2.7));
  float eMetalAmt = uNovaMode < 0.5 ? 0.18 : 0.24;
  metalnessFactor = clamp(
    metalnessFactor * (1.0 + (eMetalNoise - 0.5) * eMetalAmt * 2.0), 0.0, 1.0
  );
}
`)
          .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
if (uNovaEarth > 0.5) {
  vec3 eGlowTint = diffuseColor.rgb;
  if (uNovaMode < 0.5) {
    totalEmissiveRadiance += eGlowTint * eCoreGlow * 0.10;
  } else if (uNovaMode < 1.5) {
    totalEmissiveRadiance += eGlowTint * max(eFlowGlow, 0.0) * 0.15;
  } else if (uNovaMode < 2.5) {
    totalEmissiveRadiance += eGlowTint * eMantleGlow * 0.07;
  }
}
if (uNovaSelected > 0.5) {
  vec3 novaTint = mix(diffuseColor.rgb, vec3(0.78, 0.92, 1.0), 0.16);
  float novaRim = pow(1.0 - nFacing, 1.7);
  float novaEdge = max(nEdge, novaRim);
  float novaStrength = 0.80 + novaEdge * 0.95 + nBand * 0.18;
  totalEmissiveRadiance += novaTint * novaStrength;
}
`);
      };
      material.customProgramCacheKey = () => `nova-${layer.style}-${isFace ? "face" : "shell"}`;
      return material;
    }

    function clearError() {
      state.errorKind = "";
      const dom = els();
      if (dom.error) dom.error.hidden = true;
    }

    function setError(kind) {
      state.errorKind = kind;
      const dom = els();
      if (!dom.error) return;
      const title = dom.error.querySelector("h3");
      const detail = dom.error.querySelector("p");
      if (kind === "texture") {
        if (title) title.textContent = t("explorerTextureErrorTitle", "Planet surface unavailable");
        if (detail) {
          detail.textContent = t(
            "explorerTextureError",
            "The planet surface could not be loaded. Check your connection and try again."
          );
          detail.hidden = false;
        }
      } else {
        if (title) title.textContent = t("explorerError", "3D rendering is unavailable on this device.");
        if (detail) detail.hidden = true;
      }
      dom.error.hidden = false;
    }

    function surfaceLayerId(planet) {
      if (!planet) return EARTH_SURFACE_LAYER_ID;
      return planet.id === "earth"
        ? EARTH_SURFACE_LAYER_ID
        : `${planet.id}Surface`;
    }

    function planetLayerList(planet) {
      if (!planet) return [];
      const layers = content.planetLayers && content.planetLayers[planet.id];
      if (Array.isArray(layers) && layers.length) return layers;
      if (planet.id === "earth" && Array.isArray(content.earthLayers)) return content.earthLayers;
      return [];
    }

    function surfaceLayerFor(planet) {
      const visual = planet.visual || {};
      return {
        id: surfaceLayerId(planet),
        labelKey: "explorerSurfaceView",
        descKey: "explorerSurfaceDesc",
        color: visual.atmosphereColor || planet.color || "#5da9ff",
      };
    }

    function currentLayers() {
      if (!state.planet) return [];
      return [surfaceLayerFor(state.planet), ...planetLayerList(state.planet).map((layer) => ({ ...layer }))];
    }

    function selectedLayer() {
      const layers = currentLayers();
      return layers.find((layer) => layer.id === state.layer) || layers[0];
    }

    function isCutaway() {
      if (!state.planet) return false;
      return state.layer !== surfaceLayerId(state.planet);
    }

    const EARTH_LAYER_DETAIL_LABELS = {
      composition: { en: "Composition", uz: "Tarkibi", ru: "Состав" },
      depth: { en: "Depth / radius range", uz: "Chuqurlik / radius oralig'i", ru: "Глубина / диапазон радиуса" },
      temperature: { en: "Temperature", uz: "Harorat", ru: "Температура" },
      role: { en: "Role in Earth", uz: "Yerdagi vazifasi", ru: "Роль в Земле" },
    };

    const EARTH_LAYER_DETAILS = {
      earthInnerCore: {
        composition: { en: "Solid iron-nickel alloy.", uz: "Qattiq temir-nikel qotishmasi.", ru: "Твёрдый железо-никелевый сплав." },
        depth: { en: "~5,150–6,371 km depth (radius ~1,220 km).", uz: "~5 150–6 371 km chuqurlik (radius ~1 220 km).", ru: "~5 150–6 371 км глубина (радиус ~1 220 км)." },
        temperature: { en: "~5,000–6,000 °C (approx.).", uz: "~5 000–6 000 °C (taxminiy).", ru: "~5 000–6 000 °C (примерно)." },
        role: { en: "Dense center that helps stabilize Earth's structure and stores immense heat.", uz: "Zich markaz; Yer tuzilishini barqarorlashtiradi va ulkan issiqlikni saqlaydi.", ru: "Плотный центр, стабилизирует структуру Земли и сохраняет огромное тепло." },
      },
      earthOuterCore: {
        composition: { en: "Liquid iron and nickel with some lighter elements.", uz: "Suyuq temir va nikel, ozroq yengil elementlar aralash.", ru: "Жидкие железо и никель с примесью более лёгких элементов." },
        depth: { en: "~2,890–5,150 km depth.", uz: "~2 890–5 150 km chuqurlik.", ru: "~2 890–5 150 км глубина." },
        temperature: { en: "~4,000–5,700 °C (approx.).", uz: "~4 000–5 700 °C (taxminiy).", ru: "~4 000–5 700 °C (примерно)." },
        role: { en: "Flowing liquid metal generates Earth's magnetic field.", uz: "Oqayotgan suyuq metall Yer magnit maydonini hosil qiladi.", ru: "Движение жидкого металла создаёт магнитное поле Земли." },
      },
      earthMantle: {
        composition: { en: "Hot, dense silicate rock rich in magnesium and iron.", uz: "Issiq, zich silikat jinslar (magniy va temirga boy).", ru: "Горячие плотные силикатные породы, богатые магнием и железом." },
        depth: { en: "~30–2,890 km depth (the thickest layer).", uz: "~30–2 890 km chuqurlik (eng qalin qatlam).", ru: "~30–2 890 км глубина (самый толстый слой)." },
        temperature: { en: "~500–4,000 °C (approx., rises with depth).", uz: "~500–4 000 °C (taxminiy, chuqurlashgani sari oshadi).", ru: "~500–4 000 °C (примерно, растёт с глубиной)." },
        role: { en: "Slow convection moves tectonic plates and drives volcanism and mountain building.", uz: "Sekin konveksiya tektonik plitalarni harakatga keltiradi, vulkanizm va tog' hosil bo'lishiga sabab bo'ladi.", ru: "Медленная конвекция двигает тектонические плиты, вызывает вулканизм и горообразование." },
      },
      earthCrust: {
        composition: { en: "Solid rock: basaltic oceanic crust and granitic continental crust.", uz: "Qattiq tog' jinslari: okean bazalt qobig'i va materik granit qobig'i.", ru: "Твёрдые горные породы: базальтовая океаническая и гранитная континентальная кора." },
        depth: { en: "~5–70 km thick (very thin compared to other layers).", uz: "~5–70 km qalinlik (boshqa qatlamlarga nisbatan juda yupqa).", ru: "~5–70 км толщина (очень тонкий слой по сравнению с другими)." },
        temperature: { en: "~0–700 °C (approx., varies by location and depth).", uz: "~0–700 °C (taxminiy, joy va chuqurlikka bog'liq).", ru: "~0–700 °C (примерно, зависит от места и глубины)." },
        role: { en: "Supports life and holds oceans, continents, and tectonic plates.", uz: "Hayotni qo'llab-quvvatlaydi, okeanlar, materiklar va tektonik plitalarni tutib turadi.", ru: "Поддерживает жизнь, несёт океаны, континенты и тектонические плиты." },
      },
    };

    function localizeDetail(map) {
      if (!map) return "";
      return map[lang] || map.en || "";
    }

    function closeLabel() {
      const map = { en: "Close", uz: "Yopish", ru: "Закрыть" };
      return map[lang] || map.en;
    }

    function updateInfo(layer) {
      const info = els().info;
      if (!info || !layer) return;
      const layerColor = layer.color || "#6de4ff";
      info.style.setProperty("--layer-color", layerColor);
      info.style.borderLeftColor = layerColor;
      info.replaceChildren();

      const head = el("div", "explorer-info-head");
      head.appendChild(el("span", "module-label", t("explorerLayerInfo", "LAYER INFORMATION")));
      const closeBtn = el("button", "explorer-info-close", closeLabel());
      closeBtn.type = "button";
      closeBtn.setAttribute("aria-label", closeLabel());
      closeBtn.addEventListener("click", () => {
        state.infoClosed = true;
        info.classList.remove("is-open");
        info.classList.add("is-collapsed");
        info.hidden = true;
      });
      head.appendChild(closeBtn);
      info.appendChild(head);

      info.appendChild(el("h4", "", t(layer.labelKey, layer.id)));
      const description = t(layer.descKey, layer.id)
        + (layer.approximate ? ` ${t("explorerApproximateModel", "Approximate model.")}` : "");
      info.appendChild(el("p", "", description));

      const details = EARTH_LAYER_DETAILS[layer.id];
      if (details) {
        const list = el("dl", "explorer-stats explorer-layer-details");
        ["composition", "depth", "temperature", "role"].forEach((key) => {
          const row = el("div");
          row.appendChild(el("dt", "", localizeDetail(EARTH_LAYER_DETAIL_LABELS[key])));
          row.appendChild(el("dd", "", localizeDetail(details[key])));
          list.appendChild(row);
        });
        info.appendChild(list);
      }

      const showOpen = isCutaway() && !state.infoClosed;
      info.hidden = Boolean(state.infoClosed);
      info.classList.toggle("is-open", showOpen);
      info.classList.toggle("is-collapsed", Boolean(state.infoClosed));
    }

    function updateMode() {
      const dom = els();
      if (!dom.mode) return;
      dom.mode.textContent = isCutaway()
        ? t("explorerCutaway", "CROSS-SECTION")
        : t("explorerSurfaceView", "SURFACE VIEW");
    }

    function updateReadout(planet) {
      if (!planet) return;
      const dom = els();
      const name = t(planet.nameKey, planet.id);
      const type = t(planet.typeKey, planet.id);
      if (dom.readoutName) dom.readoutName.textContent = name;
      if (dom.readoutType) dom.readoutType.textContent = type;
      if (dom.planetName) dom.planetName.textContent = name;
      if (dom.planetType) dom.planetType.textContent = type;
    }

    function updateProfile(planet) {
      const holder = els().stats;
      if (!holder || !planet) return;
      const retrograde = planet.rotationHours < 0
        ? ` · ${t("compareRetrograde", "retrograde")}` : "";
      const rows = [
        [
          t("compareDiameter", "Diameter"),
          `${number(planet.diameterKm, { maximumFractionDigits: 0 })} ${t("compareValueUnitKm", "km")}`,
        ],
        [
          t("explorerDistanceSun", "Distance from Sun"),
          `${number(planet.distanceKm, { maximumFractionDigits: 2 })} ${t(planet.distanceUnitKey, "million km")} · ${number(planet.au, { maximumFractionDigits: 2 })} ${t("au", "AU")}`,
        ],
        [
          t("compareRotation", "Rotation"),
          `${number(Math.abs(planet.rotationHours), { maximumFractionDigits: 1 })} ${t("compareValueUnitHours", "hours")}${retrograde}`,
        ],
        [
          t("compareTemperature", "Temperature"),
          `${number(planet.temperatureC, { maximumFractionDigits: 0 })} ${t("compareValueUnitC", "°C")}`,
        ],
      ];
      holder.replaceChildren();
      rows.forEach(([label, value]) => {
        const row = el("div");
        row.appendChild(el("dt", "", label));
        row.appendChild(el("dd", "", value));
        holder.appendChild(row);
      });
    }

    function renderLayers() {
      const holder = els().layers;
      if (!holder) return;
      const layers = currentLayers();
      if (!layers.length) return;
      if (!layers.some((layer) => layer.id === state.layer)) {
        state.layer = layers[0].id;
      }
      holder.replaceChildren();
      layers.forEach((layer) => {
        const button = el("button", "layer-item", t(layer.labelKey, layer.id));
        button.type = "button";
        button.dataset.layer = layer.id;
        button.style.setProperty("--layer-color", layer.color || "#6de4ff");
        const active = state.layer === layer.id;
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", String(active));
        button.addEventListener("click", () => {
          state.infoClosed = false;
          state.layer = layer.id;
          renderLayers();
          applyLayer();
        });
        holder.appendChild(button);
      });
      updateInfo(selectedLayer());
      updateMode();
    }

    function createRadialFaceGeometry(innerRadius, outerRadius, phi) {
      const thetaSegments = SPHERE_HEIGHT_SEGMENTS;
      const radialSegments = 8;
      const positions = [];
      const normals = [];
      const uvs = [];
      const indices = [];
      const normalX = Math.sin(phi);
      const normalZ = Math.cos(phi);
      for (let radial = 0; radial <= radialSegments; radial += 1) {
        const radius = innerRadius + (outerRadius - innerRadius) * (radial / radialSegments);
        for (let step = 0; step <= thetaSegments; step += 1) {
          const theta = Math.PI * (step / thetaSegments);
          const sinTheta = Math.sin(theta);
          positions.push(
            -radius * Math.cos(phi) * sinTheta,
            radius * Math.cos(theta),
            radius * Math.sin(phi) * sinTheta
          );
          normals.push(normalX, 0, normalZ);
          uvs.push(step / thetaSegments, radial / radialSegments);
        }
      }
      const stride = thetaSegments + 1;
      for (let radial = 0; radial < radialSegments; radial += 1) {
        for (let step = 0; step < thetaSegments; step += 1) {
          const a = radial * stride + step;
          const b = a + stride;
          indices.push(a, b, a + 1, b, b + 1, a + 1);
        }
      }
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
      geometry.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));
      geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
      geometry.setIndex(indices);
      return geometry;
    }

    function createInteriorLayer(layer, index, isEarth) {
      const shell = new THREE.Mesh(
        new THREE.SphereGeometry(
          layer.outerRadius, SPHERE_WIDTH_SEGMENTS, SPHERE_HEIGHT_SEGMENTS
        ),
        createInteriorMaterial(layer, false, isEarth)
      );
      shell.renderOrder = 10 + index * 2;
      shell.userData.layerId = layer.id;
      state.interiorGroup.add(shell);

      const face = new THREE.Mesh(
        createRadialFaceGeometry(layer.innerRadius, layer.outerRadius, CUT_FACE_PHI),
        createInteriorMaterial(layer, true, isEarth)
      );
      face.renderOrder = shell.renderOrder + 1;
      face.userData.cutSide = "primary";
      face.userData.layerId = layer.id;
      state.interiorGroup.add(face);

      // Second cut plane: without it the rotated cross-section shows only the
      // outermost shell and a flat rim instead of the inner layers.
      const sideFace = new THREE.Mesh(
        createRadialFaceGeometry(layer.innerRadius, layer.outerRadius, SIDE_FACE_PHI),
        createInteriorMaterial(layer, true, isEarth)
      );
      sideFace.renderOrder = shell.renderOrder + 2;
      sideFace.userData.cutSide = "secondary";
      sideFace.userData.layerId = layer.id;
      state.interiorGroup.add(sideFace);

      return {
        layer, shell, faces: [face, sideFace], glow: 1, targetGlow: 1,
        materials: [shell.material, face.material, sideFace.material],
      };
    }

    function disposeInterior() {
      if (state.interiorGroup) {
        if (state.interiorGroup.parent) state.interiorGroup.parent.remove(state.interiorGroup);
        const geometries = new Set();
        const materials = new Set();
        state.interiorGroup.traverse((object) => {
          if (object.geometry) geometries.add(object.geometry);
          if (object.material) {
            const list = Array.isArray(object.material) ? object.material : [object.material];
            list.forEach((material) => materials.add(material));
          }
        });
        geometries.forEach((geometry) => geometry.dispose());
        materials.forEach((material) => material.dispose());
      }
      state.interiorGroup = null;
      state.interiorMeshes = [];
    }

    function buildInterior(planet) {
      disposeInterior();
      state.interiorGroup = new THREE.Group();
      state.interiorGroup.userData.role = "interior";
      state.group.add(state.interiorGroup);
      const layers = planetLayerList(planet);
      const isEarth = planet.id === "earth";
      state.interiorMeshes = layers.map(
        (layer, index) => createInteriorLayer(layer, index, isEarth)
      );
    }

    function setLayerTargets(selectedId) {
      state.interiorMeshes.forEach((entry) => {
        const selected = entry.layer.id === selectedId;
        entry.targetGlow = selected ? 2.25 : 1;
        entry.materials.forEach((material) => {
          material.userData.selected = selected;
          const shader = material.userData.shader;
          if (shader && shader.uniforms.uNovaSelected) {
            shader.uniforms.uNovaSelected.value = selected ? 1 : 0;
          }
        });
      });
    }

    function applyLayer() {
      if (!state.ready || !state.planet) return;
      const dom = els();
      const cutaway = isCutaway();
      const layer = selectedLayer();
      const visual = state.planet.visual || {};
      const rightClip = cutaway ? [state.rightHalfPlane] : [];
      const shellClip = cutaway ? [state.leftHalfPlane, state.backHalfPlane] : [];
      const faceClip = cutaway ? [state.leftHalfPlane] : [];
      if (!layer) return;

      if (state.surface) {
        state.surface.geometry = cutaway ? state.cutSurfaceGeometry : state.fullSurfaceGeometry;
        const material = cutaway ? state.cutawaySurfaceMaterial : state.surfaceMaterial;
        if (state.surface.material !== material) state.surface.material = material;
        state.surface.visible = true;
        setMaterialClipping(material, rightClip);
      }
      if (state.surfaceBack) {
        // Keep the textured exterior intact on the back half so rotating the
        // cutaway never opens onto an empty or gray-blue wedge.
        state.surfaceBack.geometry = cutaway ? state.cutSurfaceGeometry : state.fullSurfaceGeometry;
        const backMaterial = cutaway
          ? state.cutawaySurfaceBackMaterial
          : state.surfaceMaterial;
        if (state.surfaceBack.material !== backMaterial) state.surfaceBack.material = backMaterial;
        state.surfaceBack.visible = cutaway;
        setMaterialClipping(
          backMaterial,
          cutaway ? [state.backHalfPlane] : []
        );
      }
      if (state.clouds) {
        state.clouds.geometry = cutaway ? state.cutCloudGeometry : state.fullCloudGeometry;
        state.clouds.visible = Boolean(state.clouds.material.alphaMap);
        state.clouds.material.opacity = 0.72;
        state.clouds.material.needsUpdate = true;
        setMaterialClipping(state.clouds.material, rightClip);
      }
      if (state.atmosphere) {
        // The additive atmosphere shell reads as a gray-blue disk over the
        // cut opening, so it is only shown in the full exterior view.
        state.atmosphere.visible = Boolean(visual.atmosphereColor) && !cutaway;
        setMaterialClipping(state.atmosphere.material, rightClip);
      }
      if (state.rings) {
        const hasRings = Boolean(visual.rings);
        state.rings.visible = hasRings;
        const ringMaterial = state.rings.material;
        ringMaterial.clippingPlanes = cutaway && hasRings && state.ringCutPlane
          ? [state.ringCutPlane]
          : [];
        ringMaterial.needsUpdate = true;
      }
      if (state.interiorFill) {
        state.interiorFill.visible = cutaway && !NO_INTERIOR_FILL_PLANETS.has(state.planet.id);
      }

      state.targetGlow = state.planet.id === "earth" ? 0.18 : 0.09;

      state.interiorMeshes.forEach((entry) => {
        entry.shell.visible = cutaway;
        setMaterialClipping(entry.shell.material, shellClip);
        entry.faces.forEach((face) => {
          face.visible = cutaway;
          setMaterialClipping(
            face.material,
            face.userData.cutSide === "secondary" ? [] : faceClip
          );
        });
      });
      setLayerTargets(cutaway ? state.layer : "");
      updateCutPlanes();

      updateInfo(layer);
      updateMode();
      if (dom.loading && !state.texturePending) dom.loading.hidden = true;
    }

    function resize() {
      if (!state.renderer || !state.camera) return;
      const canvas = els().canvas;
      if (!canvas) return;
      const width = canvas.clientWidth || 600;
      const height = canvas.clientHeight || 560;
      state.renderer.setSize(width, height, false);
      state.camera.aspect = width / height;
      state.camera.updateProjectionMatrix();
    }

    function frame() {
      if (!state.active || !state.renderer) return;
      const easing = 0.12;
      state.glow += (state.targetGlow - state.glow) * easing;
      if (state.atmosphere) state.atmosphere.material.opacity = state.glow * state.atmosphereIntensity;

      state.interiorMeshes.forEach((entry) => {
        entry.glow += (entry.targetGlow - entry.glow) * easing;
        entry.materials.forEach((material) => {
          material.emissiveIntensity = material.userData.baseEmissiveIntensity * entry.glow;
          const shader = material.userData.shader;
          if (shader && shader.uniforms.uNovaTime) {
            shader.uniforms.uNovaTime.value = performance.now() * 0.001;
          }
        });
      });

      if (state.autoRotate && state.group) state.group.rotation.y += 0.0032;
      updateCutPlanes();
      if (state.rings && state.rings.visible && state.ringCutPlane
          && state.rings.material.clippingPlanes.length) {
        state.ringCutPlane.normal
          .set(0, -1, 0)
          .applyQuaternion(state.rings.getWorldQuaternion(new THREE.Quaternion()));
        state.ringCutPlane.constant = 0;
      }
      state.renderer.render(state.scene, state.camera);
      state.frame = window.requestAnimationFrame(frame);
    }

    function start() {
      if (!state.active || state.frame) return;
      resize();
      frame();
    }

    function stop() {
      if (state.frame) window.cancelAnimationFrame(state.frame);
      state.frame = 0;
    }

    function loadPlanet(id) {
      const planet = content.explorerPlanets.find((item) => item.id === id);
      if (!planet || !state.ready) return;
      const token = ++state.loadToken;
      state.planet = planet;
      const layers = currentLayers();
      state.layer = layers[0].id;
      state.texturePending = true;
      clearError();
      state.group.rotation.set(0, 0, 0);

      const visual = planet.visual || {};
      if (state.texture) {
        state.texture.dispose();
        state.texture = null;
      }
      if (state.cloudTexture) {
        state.cloudTexture.dispose();
        state.cloudTexture = null;
      }
      resetSurfaceMaterials(planet, visual);
      state.clouds.material.alphaMap = null;
      state.clouds.material.needsUpdate = true;
      state.atmosphere.material.color.set(visual.atmosphereColor || planet.color);
      state.atmosphereIntensity = visual.atmosphereIntensity || 0;
      buildInterior(planet);

      const loading = els().loading;
      if (loading) loading.hidden = false;
      updateReadout(planet);
      updateProfile(planet);
      renderLayers();
      applyLayer();

      const loader = new THREE.TextureLoader();
      loader.load(
        textureUrl(planet.texture),
        (texture) => {
          if (token !== state.loadToken || !state.planet || state.planet.id !== planet.id) return;
          prepareTexture(texture, true);
          applyPlanetSurfaceTexture(texture, visual);
          state.texture = texture;
          state.texturePending = false;
          if (loading) loading.hidden = true;
          applyLayer();
        },
        undefined,
        () => {
          if (token !== state.loadToken || !state.planet || state.planet.id !== planet.id) return;
          state.texturePending = false;
          if (loading) loading.hidden = true;
          setError("texture");
        }
      );

      if (visual.clouds) {
        loader.load(
          textureUrl(visual.cloudTexture || "earth_clouds.jpg"),
          (texture) => {
            if (token !== state.loadToken || !state.planet || state.planet.id !== planet.id) return;
            prepareTexture(texture, false);
            state.cloudTexture = texture;
            state.clouds.material.alphaMap = texture;
            state.clouds.material.needsUpdate = true;
            applyLayer();
          },
          undefined,
          () => {}
        );
      }
    }

    function bindControls() {
      if (state.controlsBound) return;
      state.controlsBound = true;
      const dom = els();
      if (dom.select) {
        dom.select.replaceChildren();
        content.explorerPlanets.forEach((planet) => {
          const option = el("option", "", t(planet.nameKey, planet.id));
          option.value = planet.id;
          dom.select.appendChild(option);
        });
        dom.select.value = "earth";
        dom.select.addEventListener("change", (event) => loadPlanet(event.target.value));
      }
      if (dom.rotate) {
        dom.rotate.addEventListener("click", () => {
          state.autoRotate = !state.autoRotate;
          dom.rotate.classList.toggle("is-active", state.autoRotate);
          dom.rotate.setAttribute("aria-pressed", String(state.autoRotate));
          dom.rotate.textContent = state.autoRotate
            ? t("stopRotation", "Stop rotation")
            : t("explorerAutoRotate", "Auto-rotate");
        });
      }
      if (dom.reset) {
        dom.reset.addEventListener("click", () => {
          if (state.group) state.group.rotation.set(0, 0, 0);
          state.zoom = 6;
          if (state.camera) state.camera.position.set(0, 0.35, state.zoom);
          if (dom.zoom) dom.zoom.value = String(state.zoom);
        });
      }
      if (dom.zoom) {
        dom.zoom.addEventListener("input", (event) => {
          state.zoom = Number(event.target.value) || 6;
          if (state.camera) state.camera.position.z = state.zoom;
        });
      }
      if (dom.retry) {
        dom.retry.addEventListener("click", () => {
          if (state.failed || !state.ready) {
            state.failed = false;
            clearError();
            try {
              buildScene();
            } catch (error) {
              state.failed = true;
              setError("render");
            }
            return;
          }
          loadPlanet(state.planet ? state.planet.id : "earth");
        });
      }

      const canvas = dom.canvas;
      if (!canvas) return;
      const pointerDistance = () => {
        const points = Array.from(state.pointers.values());
        if (points.length < 2) return 0;
        return Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y);
      };
      const setZoom = (value) => {
        state.zoom = Math.min(8, Math.max(3, value));
        if (state.camera) state.camera.position.z = state.zoom;
        if (dom.zoom) dom.zoom.value = String(state.zoom);
      };
      const isHitClipped = (hit) => {
        const obj = hit.object;
        const planes = [];
        if (obj.geometry && obj.geometry.type === "SphereGeometry") {
          // Shell: clipped by left + back half planes in cross-section.
          if (state.leftHalfPlane) planes.push(state.leftHalfPlane);
          if (state.backHalfPlane) planes.push(state.backHalfPlane);
        } else if (obj.userData && obj.userData.cutSide === "primary") {
          if (state.leftHalfPlane) planes.push(state.leftHalfPlane);
        }
        // secondary face: no clipping planes
        for (const plane of planes) {
          if (plane.distanceToPoint(hit.point) < -0.001) return true;
        }
        return false;
      };

      const pickLayerAtPointer = (event) => {
        if (!state.ready || !state.planet || !state.camera || !state.group) return;
        if (!isCutaway() || !state.interiorGroup) return;
        const rect = canvas.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
        const y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
        const raycaster = new THREE.Raycaster();
        raycaster.setFromCamera({ x, y }, state.camera);
        const hits = raycaster.intersectObjects(state.interiorGroup.children, false);
        const hit = hits.find((item) => {
          if (!item.object || !item.object.visible) return false;
          const layerId = item.object.userData && item.object.userData.layerId;
          if (!layerId) return false;
          if (isHitClipped(item)) return false;
          return true;
        });
        if (!hit) return;
        const layerId = hit.object.userData.layerId;
        if (!layerId || layerId === state.layer) return;
        const exists = planetLayerList(state.planet).some((layer) => layer.id === layerId);
        if (!exists) return;
        state.infoClosed = false;
        state.layer = layerId;
        renderLayers();
        applyLayer();
      };

      canvas.addEventListener("pointerdown", (event) => {
        state.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
        state.lastX = event.clientX;
        state.lastY = event.clientY;
        state.pinch = pointerDistance();
        state.pointerDown = {
          id: event.pointerId,
          x: event.clientX,
          y: event.clientY,
          moved: false,
          multi: false,
        };
        if (canvas.setPointerCapture) canvas.setPointerCapture(event.pointerId);
      });
      canvas.addEventListener("pointermove", (event) => {
        if (!state.pointers.has(event.pointerId) || !state.group) return;
        state.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
        const distance = pointerDistance();
        if (state.pointers.size >= 2 && state.pinch) {
          if (distance) setZoom(state.zoom - (distance - state.pinch) * 0.012);
          state.pinch = distance;
          if (state.pointerDown) state.pointerDown.multi = true;
          return;
        }
        if (state.pointerDown && event.pointerId === state.pointerDown.id) {
          const dx = event.clientX - state.pointerDown.x;
          const dy = event.clientY - state.pointerDown.y;
          if (Math.hypot(dx, dy) > 6) state.pointerDown.moved = true;
        }
        state.group.rotation.y += (event.clientX - state.lastX) * 0.006;
        state.group.rotation.x += (event.clientY - state.lastY) * 0.004;
        state.group.rotation.x = Math.max(-1.1, Math.min(1.1, state.group.rotation.x));
        state.lastX = event.clientX;
        state.lastY = event.clientY;
      });
      const release = (event) => {
        const down = state.pointerDown;
        const wasClick = down
          && event.pointerId === down.id
          && !down.moved
          && !down.multi
          && state.pointers.size <= 1;
        state.pointers.delete(event.pointerId);
        state.pinch = pointerDistance();
        const remaining = Array.from(state.pointers.values());
        if (remaining.length) {
          state.lastX = remaining[0].x;
          state.lastY = remaining[0].y;
        } else if (down && event.pointerId === down.id) {
          state.pointerDown = null;
        }
        if (wasClick) pickLayerAtPointer(event);
      };
      canvas.addEventListener("pointerup", release);
      canvas.addEventListener("pointercancel", release);
      canvas.addEventListener("lostpointercapture", release);
      canvas.addEventListener("wheel", (event) => {
        if (!state.camera) return;
        event.preventDefault();
        setZoom(state.zoom + event.deltaY * 0.003);
      }, { passive: false });
      canvas.addEventListener("keydown", (event) => {
        if (!state.group) return;
        const keys = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "+", "-", "="];
        if (keys.indexOf(event.key) === -1) return;
        event.preventDefault();
        if (event.key === "ArrowLeft") state.group.rotation.y -= 0.12;
        else if (event.key === "ArrowRight") state.group.rotation.y += 0.12;
        else if (event.key === "ArrowUp") state.group.rotation.x = Math.max(-1.1, state.group.rotation.x - 0.1);
        else if (event.key === "ArrowDown") state.group.rotation.x = Math.min(1.1, state.group.rotation.x + 0.1);
        else setZoom(state.zoom + (event.key === "-" ? -0.3 : 0.3));
      });
    }

    function buildScene() {
      const dom = els();
      const canvas = dom.canvas;
      if (!canvas || typeof THREE === "undefined") throw new Error("Three.js unavailable");
      state.renderer = new THREE.WebGLRenderer({
        canvas, antialias: true, alpha: true, powerPreference: "high-performance",
      });
      state.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      state.renderer.localClippingEnabled = true;
      state.renderer.setClearColor(0x000000, 0);
      if (THREE.sRGBEncoding) state.renderer.outputEncoding = THREE.sRGBEncoding;
      if (THREE.ACESFilmicToneMapping) state.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      state.renderer.toneMappingExposure = 0.82;

      state.scene = new THREE.Scene();
      state.camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
      state.camera.position.set(0, 0.35, state.zoom);
      state.scene.add(new THREE.AmbientLight(0x9ab7ff, 0.55));
      const key = new THREE.DirectionalLight(0xffffff, 1.55);
      key.position.set(-4, 3, 5);
      state.scene.add(key);
      const rim = new THREE.DirectionalLight(0x6de4ff, 0.55);
      rim.position.set(4, -2, -3);
      state.scene.add(rim);
      const violet = new THREE.PointLight(0x7b3fe4, 0.35, 24);
      violet.position.set(-3, -3, 2);
      state.scene.add(violet);
      state.interiorFill = new THREE.DirectionalLight(0xbfe6ff, 0.32);
      state.interiorFill.position.set(2.5, 1.5, 4);
      state.interiorFill.visible = false;
      state.scene.add(state.interiorFill);

      state.group = new THREE.Group();
      state.group.userData.role = "planet";
      state.scene.add(state.group);

      state.cutQuaternion = new THREE.Quaternion();
      state.rightHalfPlane = new THREE.Plane(
        new THREE.Vector3(...RIGHT_HALF_NORMAL), 0
      );
      state.leftHalfPlane = new THREE.Plane(
        new THREE.Vector3(...LEFT_HALF_NORMAL), 0
      );
      state.backHalfPlane = new THREE.Plane(
        new THREE.Vector3(...BACK_HALF_NORMAL), 0
      );

      state.fullSurfaceGeometry = new THREE.SphereGeometry(
        SURFACE_RADIUS, SPHERE_WIDTH_SEGMENTS, SPHERE_HEIGHT_SEGMENTS
      );
      state.cutSurfaceGeometry = new THREE.SphereGeometry(
        CUT_SURFACE_RADIUS, SPHERE_WIDTH_SEGMENTS, SPHERE_HEIGHT_SEGMENTS
      );
      state.fullCloudGeometry = new THREE.SphereGeometry(SURFACE_RADIUS + 0.025, 72, 48);
      state.cutCloudGeometry = new THREE.SphereGeometry(CUT_SURFACE_RADIUS + 0.01, 72, 48);

      state.surfaceMaterial = new THREE.MeshStandardMaterial({
        color: 0x4f9bd8, roughness: 0.86, metalness: 0.02, envMapIntensity: 0.45,
        side: THREE.FrontSide, transparent: false, opacity: 1,
        depthTest: true, depthWrite: true,
      });
      state.cutawaySurfaceMaterial = new THREE.MeshStandardMaterial({
        color: 0xffffff, emissive: 0x000000, emissiveIntensity: 0,
        roughness: 0.86, metalness: 0.02,
        side: THREE.FrontSide, transparent: false, opacity: 1,
        depthTest: true, depthWrite: true,
      });
      state.cutawaySurfaceBackMaterial = state.cutawaySurfaceMaterial.clone();
      state.surface = new THREE.Mesh(state.fullSurfaceGeometry, state.surfaceMaterial);
      state.group.add(state.surface);

      state.surfaceBack = new THREE.Mesh(state.fullSurfaceGeometry, state.surfaceMaterial);
      state.surfaceBack.visible = false;
      state.group.add(state.surfaceBack);

      state.atmosphere = new THREE.Mesh(
        new THREE.SphereGeometry(1.72, 72, 48),
        new THREE.MeshBasicMaterial({
          color: 0x5da9ff, transparent: true, opacity: state.glow,
          side: THREE.BackSide, depthWrite: false, blending: THREE.AdditiveBlending,
        })
      );
      state.group.add(state.atmosphere);

      state.clouds = new THREE.Mesh(
        state.fullCloudGeometry,
        new THREE.MeshStandardMaterial({
          color: 0xffffff, transparent: true, opacity: 0.72,
          roughness: 1, metalness: 0, depthWrite: false,
        })
      );
      state.clouds.visible = false;
      state.group.add(state.clouds);

      const ringMaterial = new THREE.MeshStandardMaterial({
        color: 0xffffff, map: createRingColorTexture(), side: THREE.DoubleSide,
        transparent: true, opacity: 0.9, depthWrite: false,
        roughness: 0.92, metalness: 0, envMapIntensity: 0.45,
      });
      state.rings = new THREE.Mesh(new THREE.RingGeometry(1.95, 2.75, 128), ringMaterial);
      state.rings.rotation.x = Math.PI / 2.25;
      state.rings.visible = false;
      state.group.add(state.rings);
      state.ringCutPlane = new THREE.Plane(
        new THREE.Vector3(0, -Math.cos(Math.PI / 2.25), -Math.sin(Math.PI / 2.25)), 0
      );
      new THREE.TextureLoader().load(
        textureUrl("saturn_ring_alpha.png"),
        (texture) => {
          state.ringAlpha = prepareTexture(texture, false);
          ringMaterial.alphaMap = state.ringAlpha;
          ringMaterial.needsUpdate = true;
        },
        undefined,
        () => {}
      );

      state.interiorGroup = new THREE.Group();
      state.interiorGroup.userData.role = "interior";
      state.group.add(state.interiorGroup);

      if (typeof ResizeObserver !== "undefined") {
        state.resizeObserver = new ResizeObserver(resize);
        state.resizeObserver.observe(canvas);
      } else {
        window.addEventListener("resize", resize);
      }
      state.ready = true;
      bindControls();
      loadPlanet("earth");
    }

    function init() {
      try {
        buildScene();
      } catch (error) {
        state.failed = true;
        const dom = els();
        if (dom.loading) dom.loading.hidden = true;
        bindControls();
        setError("render");
      }
    }

    function activate() {
      if (!state.ready && !state.failed) init();
      if (!state.ready) return;
      state.active = true;
      resize();
      start();
    }

    function deactivate() {
      state.active = false;
      stop();
    }

    function refreshTranslations() {
      const dom = els();
      if (dom.select) {
        Array.from(dom.select.options).forEach((option) => {
          const planet = content.explorerPlanets.find((item) => item.id === option.value);
          if (planet) option.textContent = t(planet.nameKey, planet.id);
        });
      }
      if (dom.rotate) {
        dom.rotate.textContent = state.autoRotate
          ? t("stopRotation", "Stop rotation")
          : t("explorerAutoRotate", "Auto-rotate");
      }
      updateReadout(state.planet);
      updateProfile(state.planet);
      renderLayers();
      if (state.errorKind) setError(state.errorKind);
    }

    function dispose() {
      stop();
      if (state.resizeObserver) state.resizeObserver.disconnect();
      if (!state.renderer) return;
      state.scene.traverse((obj) => {
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
          const materials = Array.isArray(obj.material) ? obj.material : [obj.material];
          materials.forEach((material) => {
            if (material.map) material.map.dispose();
            if (material.alphaMap) material.alphaMap.dispose();
            material.dispose();
          });
        }
      });
      state.renderer.dispose();
    }

    window.addEventListener("beforeunload", dispose);
    return { activate, deactivate, refreshTranslations };
  })();

  /* ---------------------------------------------------------------------- */
  /* 4. Solar system quiz                                                    */
  /* ---------------------------------------------------------------------- */
  const quiz = (() => {
    const state = {
      difficulty: "beginner", questions: [], index: 0, answers: [],
      startedAt: 0, elapsed: 0, clientId: "", timer: 0,
      submitting: false, pending: null, historyLoaded: false, savingNode: null,
    };

    function dom() {
      return {
        difficulties: document.getElementById("quizDifficulties"),
        start: document.getElementById("quizStart"),
        setup: document.getElementById("quizSetup"),
        play: document.getElementById("quizPlay"),
        result: document.getElementById("quizResult"),
        error: document.getElementById("quizError"),
        retry: document.getElementById("quizRetry"),
        progress: document.getElementById("quizProgress"),
        progressFill: document.getElementById("quizProgressFill"),
        timer: document.getElementById("quizTimer"),
        question: document.getElementById("quizQuestion"),
        options: document.getElementById("quizOptions"),
        feedback: document.getElementById("quizFeedback"),
        next: document.getElementById("quizNext"),
        history: document.getElementById("quizHistory"),
      };
    }

    function formatTime(seconds) {
      const mins = Math.floor(seconds / 60);
      const secs = seconds % 60;
      return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
    }

    function renderDifficulties() {
      const holder = dom().difficulties;
      if (!holder) return;
      holder.replaceChildren();
      content.quizDifficultyOrder.forEach((key) => {
        const button = el("button", "", t(`quiz${key.charAt(0).toUpperCase()}${key.slice(1)}`, key));
        button.type = "button";
        button.dataset.difficulty = key;
        button.setAttribute("aria-pressed", String(state.difficulty === key));
        if (state.difficulty === key) button.classList.add("is-active");
        button.addEventListener("click", () => {
          state.difficulty = key;
          renderDifficulties();
        });
        holder.appendChild(button);
      });
    }

    function startTimer() {
      const display = dom().timer;
      state.startedAt = Date.now();
      if (state.timer) window.clearInterval(state.timer);
      state.timer = window.setInterval(() => {
        state.elapsed = Math.floor((Date.now() - state.startedAt) / 1000);
        if (display) display.textContent = formatTime(state.elapsed);
      }, 1000);
    }

    function stopTimer() {
      if (state.timer) window.clearInterval(state.timer);
      state.timer = 0;
      state.elapsed = Math.floor((Date.now() - state.startedAt) / 1000);
    }

    function start() {
      const pool = content.quizQuestions[state.difficulty] || [];
      if (!pool.length) {
        toast(t("hubError"), "error");
        return;
      }
      state.questions = shuffle(pool).slice(0, 5).map((question) => ({
        id: question.id,
        questionKey: question.questionKey,
        explanationKey: question.explanationKey,
        correct: question.correct,
        options: shuffle(question.options),
      }));
      state.index = 0;
      state.answers = [];
      state.clientId = `nova-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
      state.pending = null;
      const ui = dom();
      if (ui.setup) ui.setup.hidden = true;
      if (ui.play) ui.play.hidden = false;
      if (ui.result) ui.result.hidden = true;
      if (ui.error) ui.error.hidden = true;
      state.elapsed = 0;
      startTimer();
      renderQuestion();
    }

    function renderQuestion() {
      const question = state.questions[state.index];
      const ui = dom();
      if (!question) return;
      if (ui.progress) {
        ui.progress.textContent = `${t("quizProgress")} ${state.index + 1} / ${state.questions.length}`;
      }
      if (ui.progressFill) {
        ui.progressFill.style.width = `${Math.round((state.index / state.questions.length) * 100)}%`;
      }
      if (ui.question) ui.question.textContent = t(question.questionKey);
      if (ui.feedback) {
        ui.feedback.hidden = true;
        ui.feedback.replaceChildren();
      }
      if (ui.next) ui.next.hidden = true;
      if (ui.options) {
        ui.options.replaceChildren();
        question.options.forEach((option, index) => {
          const button = el("button", "quiz-option");
          button.type = "button";
          button.dataset.answer = option.id;
          button.setAttribute("aria-label", `${t("quizAnswerLabel")} ${index + 1}`);
          button.appendChild(el("span", "quiz-option-mark", String.fromCharCode(65 + index)));
          button.appendChild(el("span", "", t(option.textKey, option.id)));
          button.addEventListener("click", () => answer(option.id));
          ui.options.appendChild(button);
        });
      }
    }

    function answer(answerId) {
      const question = state.questions[state.index];
      const ui = dom();
      if (!question || !ui.options) return;
      const already = state.answers.some((item) => item.question_id === question.id);
      if (already) return;
      const correct = answerId === question.correct;
      state.answers.push({ question_id: question.id, answer_id: answerId });
      ui.options.querySelectorAll(".quiz-option").forEach((button) => {
        button.disabled = true;
        if (button.dataset.answer === question.correct) button.classList.add("is-correct");
        if (button.dataset.answer === answerId && !correct) button.classList.add("is-wrong");
      });
      if (ui.feedback) {
        const correctText = question.options.find((option) => option.id === question.correct);
        ui.feedback.replaceChildren();
        ui.feedback.appendChild(el("strong", "", correct ? t("quizCorrect") : t("quizIncorrect")));
        if (!correct) {
          ui.feedback.appendChild(el("span", "", `${t("quizCorrectAnswer")}: ${t(correctText.textKey, correctText.id)}. `));
        }
        ui.feedback.appendChild(el("span", "", t(question.explanationKey)));
        ui.feedback.hidden = false;
      }
      if (ui.next) {
        ui.next.hidden = false;
        ui.next.textContent = state.index === state.questions.length - 1
          ? t("quizShowResult") : t("quizNext");
      }
    }

    function localResult() {
      const correct = state.answers.filter((answer) => {
        const question = state.questions.find((item) => item.id === answer.question_id);
        return question && question.correct === answer.answer_id;
      }).length;
      return {
        score: Math.round((correct / state.questions.length) * 100),
        correct_answers: correct,
        total_questions: state.questions.length,
        duration_seconds: state.elapsed,
      };
    }

    function advance() {
      if (state.answers.length <= state.index) return;
      if (state.index < state.questions.length - 1) {
        state.index += 1;
        renderQuestion();
        return;
      }
      finish();
    }

    function finish() {
      if (state.answers.length < state.questions.length) return;
      stopTimer();
      const result = localResult();
      if (!isAuthenticated) {
        showResult(result, { saved: false });
        return;
      }
      const payload = {
        difficulty: state.difficulty,
        client_id: state.clientId,
        duration_seconds: result.duration_seconds,
        answers: state.answers,
      };
      state.pending = payload;
      save(result, payload);
    }

    function setSavingIndicator(show) {
      const ui = dom();
      if (!ui.play) return;
      if (show) {
        if (!state.savingNode) {
          state.savingNode = el("p", "module-loading quiz-saving", t("quizSaving", "Saving result…"));
          ui.play.appendChild(state.savingNode);
        }
      } else if (state.savingNode) {
        state.savingNode.remove();
        state.savingNode = null;
      }
    }

    function save(result, payload) {
      const ui = dom();
      state.submitting = true;
      if (ui.result) ui.result.hidden = true;
      if (ui.error) ui.error.hidden = true;
      setSavingIndicator(true);
      fetch("/api/v1/quiz/attempts/", {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken(),
        },
        body: JSON.stringify(payload),
      })
        .then((response) => {
          if (!response.ok) throw new Error("save failed");
          return response.json();
        })
        .then((saved) => {
          state.submitting = false;
          state.historyLoaded = false;
          setSavingIndicator(false);
          showResult(result, {
            saved: true,
            attemptId: saved.id,
            xp: saved.xp_awarded,
            badges: saved.awarded_badges || [],
          });
          loadHistory(true);
        })
        .catch(() => {
          state.submitting = false;
          setSavingIndicator(false);
          if (ui.play) ui.play.hidden = true;
          if (ui.error) ui.error.hidden = false;
        });
    }

    function showResult(result, status) {
      const ui = dom();
      if (ui.play) ui.play.hidden = true;
      if (ui.error) ui.error.hidden = true;
      if (!ui.result) return;
      ui.result.replaceChildren();
      ui.result.hidden = false;

      const hero = el("div", "quiz-score-hero");
      hero.appendChild(el("span", "module-label", t("quizScore")));
      hero.appendChild(el("strong", "", `${result.score}%`));
      const message = result.score === 100
        ? t("quizResultPerfect")
        : result.score >= 60 ? t("quizResultStrong") : t("quizResultLearning");
      hero.appendChild(el("p", "", message));
      ui.result.appendChild(hero);

      const grid = el("div", "quiz-result-grid");
      const cells = [
        [t("quizCorrectAnswers"), `${result.correct_answers} / ${result.total_questions}`],
        [t("quizTime"), formatTime(result.duration_seconds)],
        [t("quizXpEarned"), status.saved ? `+${status.xp || 0}` : "0"],
      ];
      cells.forEach(([label, value]) => {
        const cell = el("div");
        cell.appendChild(el("span", "", label));
        cell.appendChild(el("strong", "", value));
        grid.appendChild(cell);
      });
      ui.result.appendChild(grid);

      const saveNote = el("div", status.saved ? "quiz-save-status--saved" : "quiz-save-status--unsaved");
      saveNote.classList.add("quiz-save-status");
      if (status.saved) {
        const badgeText = status.badges.length
          ? ` · ${status.badges.map((badge) => badge.name).join(" · ")}`
          : "";
        saveNote.textContent = `${t("quizSaved")} · ${t("quizAttempt")} #${status.attemptId}${badgeText}`;
      } else {
        saveNote.textContent = t("quizUnsaved");
      }
      ui.result.appendChild(saveNote);

      const actions = el("div", "quiz-result-actions");
      const replay = el("button", "btn btn--primary", t("quizReplay"));
      replay.type = "button";
      replay.addEventListener("click", start);
      const change = el("button", "world-btn", t("quizChangeDifficulty"));
      change.type = "button";
      change.addEventListener("click", reset);
      actions.appendChild(replay);
      actions.appendChild(change);
      ui.result.appendChild(actions);
    }

    function reset() {
      stopTimer();
      const ui = dom();
      if (ui.setup) ui.setup.hidden = false;
      setSavingIndicator(false);
      if (ui.play) ui.play.hidden = true;
      if (ui.result) {
        ui.result.replaceChildren();
        ui.result.hidden = true;
      }
      if (ui.error) ui.error.hidden = true;
      renderDifficulties();
    }

    function renderHistory(attempts) {
      const holder = dom().history;
      if (!holder) return;
      holder.replaceChildren();
      if (!attempts.length) {
        holder.appendChild(el("p", "module-note", t("quizHistoryEmpty")));
        return;
      }
      const dateFormat = new Intl.DateTimeFormat(lang, { dateStyle: "medium", timeStyle: "short" });
      attempts.forEach((attempt) => {
        const item = el("div", "quiz-history-item");
        item.appendChild(el("strong", "", `${attempt.score}%`));
        const label = t(`quiz${attempt.difficulty.charAt(0).toUpperCase()}${attempt.difficulty.slice(1)}`, attempt.difficulty);
        item.appendChild(el("span", "", `${label} · ${attempt.correct_answers}/${attempt.total_questions} · +${attempt.xp_awarded} XP`));
        item.appendChild(el("span", "", dateFormat.format(new Date(attempt.completed_at))));
        holder.appendChild(item);
      });
    }

    function loadHistory(force) {
      const holder = dom().history;
      if (!holder) return;
      if (!isAuthenticated) {
        holder.replaceChildren();
        holder.appendChild(el("p", "module-note", t("quizUnsaved")));
        const link = el("a", "mission-source", t("quizSignInToSave"));
        link.href = `${window.NOVA.languagePrefix || ""}/accounts/login/`;
        holder.appendChild(link);
        return;
      }
      if (state.historyLoaded && !force) return;
      state.historyLoaded = true;
      holder.replaceChildren();
      holder.appendChild(el("p", "module-note", t("quizLoadingHistory")));
      fetch("/api/v1/quiz/attempts/", { credentials: "same-origin" })
        .then((response) => {
          if (!response.ok) throw new Error("history failed");
          return response.json();
        })
        .then(renderHistory)
        .catch(() => {
          state.historyLoaded = false;
          holder.replaceChildren();
          holder.appendChild(el("p", "module-note", t("quizHistoryError")));
        });
    }

    function init() {
      renderDifficulties();
      const ui = dom();
      if (ui.start) ui.start.addEventListener("click", start);
      if (ui.next) ui.next.addEventListener("click", advance);
      if (ui.retry) {
        ui.retry.addEventListener("click", () => {
          if (state.pending) save(localResult(), state.pending);
        });
      }
      loadHistory();
    }

    return { init, loadHistory };
  })();

  /* ---------------------------------------------------------------------- */
  /* 5. Guided space tours                                                   */
  /* ---------------------------------------------------------------------- */
  const tours = (() => {
    const state = { index: 0, paused: false, remaining: 12, timer: 0, active: false, completed: false };
    const duration = 12;

    function dom() {
      return {
        stops: document.getElementById("tourStops"),
        loading: document.getElementById("tourLoading"),
        empty: document.getElementById("tourEmpty"),
        content: document.getElementById("tourContent"),
        complete: document.getElementById("tourComplete"),
        step: document.getElementById("tourStep"),
        auto: document.getElementById("tourAuto"),
        fill: document.getElementById("tourProgressFill"),
        title: document.getElementById("tourTitle"),
        description: document.getElementById("tourDescription"),
        fact: document.getElementById("tourFact"),
        previous: document.getElementById("tourPrevious"),
        pause: document.getElementById("tourPause"),
        next: document.getElementById("tourNext"),
        replay: document.getElementById("tourReplay"),
      };
    }

    function renderStops() {
      const holder = dom().stops;
      const stops = content.tourStops || [];
      if (!holder) return;
      holder.replaceChildren();
      stops.forEach((stop, index) => {
        const button = el("button", "tour-stop", t(stop.nameKey, stop.id));
        button.type = "button";
        button.dataset.index = String(index);
        button.dataset.stop = stop.id;
        button.setAttribute("data-index", String(index + 1));
        button.classList.toggle("is-active", index === state.index);
        button.classList.toggle("is-visited", index < state.index);
        button.setAttribute("aria-current", index === state.index ? "step" : "false");
        button.addEventListener("click", () => show(index));
        holder.appendChild(button);
      });
    }

    function updateControls() {
      const ui = dom();
      if (ui.previous) ui.previous.disabled = state.index === 0;
      if (ui.pause) {
        ui.pause.textContent = state.paused ? t("tourContinue") : t("tourPause");
        ui.pause.setAttribute("aria-pressed", String(state.paused));
      }
      if (ui.auto) {
        ui.auto.textContent = state.paused
          ? t("tourPaused")
          : `${t("tourAutoAdvance")} ${state.remaining}s`;
      }
    }

    function show(index, focus) {
      const stops = content.tourStops || [];
      if (index < 0 || index >= stops.length) return;
      state.index = index;
      state.remaining = duration;
      state.completed = false;
      const stop = stops[index];
      const ui = dom();
      if (ui.content) ui.content.hidden = false;
      if (ui.complete) ui.complete.hidden = true;
      if (ui.step) {
        ui.step.textContent = `${t("tourCurrentStop")} ${index + 1} / ${stops.length}`;
      }
      if (ui.fill) {
        ui.fill.style.width = `${Math.round(((index + 1) / stops.length) * 100)}%`;
      }
      if (ui.title) ui.title.textContent = t(stop.nameKey, stop.id);
      if (ui.description) ui.description.textContent = t(stop.descKey, stop.id);
      if (ui.fact) ui.fact.textContent = t(stop.factKey, stop.id);
      renderStops();
      updateControls();
      if (focus !== false) focusWorld(stop.focus);
    }

    function complete() {
      state.completed = true;
      stopTimer();
      const ui = dom();
      if (ui.content) ui.content.hidden = true;
      if (ui.complete) ui.complete.hidden = false;
      renderStops();
      if (content.tourStops.length) {
        const last = content.tourStops[content.tourStops.length - 1];
        focusWorld(last.focus);
      }
    }

    function next() {
      if (state.index >= content.tourStops.length - 1) complete();
      else show(state.index + 1);
    }

    function previous() {
      if (state.index > 0) show(state.index - 1);
    }

    function tick() {
      if (!state.active || state.completed || state.paused) return;
      state.remaining -= 1;
      if (state.remaining <= 0) {
        next();
        return;
      }
      updateControls();
    }

    function startTimer() {
      stopTimer();
      state.timer = window.setInterval(tick, 1000);
    }

    function stopTimer() {
      if (state.timer) window.clearInterval(state.timer);
      state.timer = 0;
    }

    function init() {
      const ui = dom();
      if (ui.loading) ui.loading.hidden = true;
      if (!content.tourStops || !content.tourStops.length) {
        if (ui.empty) ui.empty.hidden = false;
        return;
      }
      renderStops();
      show(0, false);
      if (ui.previous) ui.previous.addEventListener("click", previous);
      if (ui.next) ui.next.addEventListener("click", next);
      if (ui.pause) {
        ui.pause.addEventListener("click", () => {
          state.paused = !state.paused;
          state.remaining = duration;
          updateControls();
        });
      }
      if (ui.replay) {
        ui.replay.addEventListener("click", () => {
          state.paused = false;
          show(0);
          startTimer();
        });
      }
    }

    function activate() {
      state.active = true;
      if (!state.timer && !state.completed) startTimer();
    }

    function deactivate() {
      state.active = false;
      stopTimer();
    }

    return { init, activate, deactivate };
  })();

  /* ---------------------------------------------------------------------- */
  /* Module navigation                                                       */
  /* ---------------------------------------------------------------------- */
  function activateModule(name) {
    const tabs = root.querySelectorAll(".space-tab");
    const panels = root.querySelectorAll(".space-panel");
    if (!tabs.length || !panels.length) return;
    tabs.forEach((tab) => {
      const active = tab.dataset.module === name;
      tab.classList.toggle("is-active", active);
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
    });
    panels.forEach((panel) => {
      const active = panel.dataset.modulePanel === name;
      panel.classList.toggle("is-active", active);
      panel.hidden = !active;
    });
    currentModule = name;
    if (name === "explorer") explorer.activate();
    else explorer.deactivate();
    if (name === "tours") tours.activate();
    else tours.deactivate();
    if (name === "quiz") quiz.loadHistory();
  }

  function setupTabs() {
    const tabs = Array.from(root.querySelectorAll(".space-tab"));
    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => activateModule(tab.dataset.module));
      tab.addEventListener("keydown", (event) => {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
        event.preventDefault();
        const offset = event.key === "ArrowRight" ? 1 : -1;
        const next = tabs[(index + offset + tabs.length) % tabs.length];
        next.focus();
        activateModule(next.dataset.module);
      });
    });
    activateModule(currentModule);
  }

  function refreshStaticTranslations() {
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      if (node.id === "explorerRotate") return;
      const key = node.dataset.i18n;
      if (!key) return;
      node.textContent = t(key, node.textContent);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
      const key = node.dataset.i18nAria;
      if (!key) return;
      node.setAttribute("aria-label", t(key, node.getAttribute("aria-label") || ""));
    });
    document.querySelectorAll(".language-switcher").forEach((form) => {
      form.querySelectorAll(".lang-btn").forEach((button) => {
        const code = button.value || button.getAttribute("lang");
        const active = code === lang;
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", String(active));
      });
    });
  }

  async function handleLanguageSubmit(event) {
    const form = event.target;
    if (!form || !form.classList || !form.classList.contains("language-switcher")) return;
    const button = event.submitter || form.querySelector(".lang-btn:focus");
    if (!button || !button.classList.contains("lang-btn")) return;
    const language = button.value || button.getAttribute("lang");
    if (!language) return;
    event.preventDefault();
    const data = new FormData(form);
    data.set("language", language);
    try {
      const response = await fetch(form.action || window.location.href, {
        method: "POST",
        body: data,
        credentials: "same-origin",
      });
      if (!response.ok) throw new Error("language request failed");
      const html = await response.text();
      const parsed = new DOMParser().parseFromString(html, "text/html");
      const catalogNode = parsed.getElementById("nova-i18n");
      if (!catalogNode) throw new Error("language catalog missing");
      const catalog = JSON.parse(catalogNode.textContent);
      i18n = catalog;
      if (window.NOVA) window.NOVA.i18n = catalog;
      lang = language;
      document.documentElement.lang = language;
      if (response.url) window.history.replaceState(null, "", response.url);
      const title = parsed.querySelector("title");
      if (title) document.title = title.textContent;
      refreshStaticTranslations();
      explorer.refreshTranslations();
    } catch (error) {
      form.submit();
    }
  }

  document.addEventListener("submit", handleLanguageSubmit, true);

  function init() {
    try {
      content = JSON.parse(contentNode.textContent);
      if (!content || !Array.isArray(content.comparison) || !Array.isArray(content.missions)) {
        throw new Error("invalid content");
      }
      comparison.init();
      missions.init();
      tours.init();
      quiz.init();
      setupTabs();
      started = true;
      const status = document.getElementById("hubStatus");
      if (status) status.hidden = true;
    } catch (error) {
      showGlobalError();
    }
  }

  const retry = document.getElementById("hubRetry");
  if (retry) {
    retry.addEventListener("click", () => {
      if (started) activateModule(currentModule);
      else init();
    });
  }
  init();
})();
