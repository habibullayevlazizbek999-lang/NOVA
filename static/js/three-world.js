/* ==========================================================================
   NOVA — interactive solar system
   Real equirectangular planet maps with procedural fallbacks, orbital motion,
   PBR materials, atmospheric glow, Saturn's rings, scientific labels,
   adaptive quality and custom bloom. Existing controls and DOM IDs remain.
   ========================================================================== */
(function () {
  "use strict";

  const canvas = document.getElementById("worldCanvas");
  const fallback = document.getElementById("worldFallback");
  const overlay = document.querySelector(".world-overlay");
  if (!canvas || typeof THREE === "undefined") return;

  const i18n = (window.NOVA && window.NOVA.i18n) || {};
  const t = (key, fallbackText) => i18n[key] || fallbackText;
  const worldScript = document.currentScript
    || document.querySelector('script[src*="three-world.js"]');
  const staticRoot = worldScript
    ? worldScript.src.replace(/\/js\/three-world\.js(?:\?.*)?$/, "/")
    : "/static/";
  const textureUrl = (file) => `${staticRoot}textures/planets/${file}`;
  const lang = document.documentElement.lang || "en";
  const numberFormat = new Intl.NumberFormat(lang);
  const listeners = [];
  let animationFrame = 0;
  let disposed = false;
  let texturesLoaded = 0;
  let texturesExpected = 0;

  // The Sun is a star, so it uses a sentinel index instead of entering the
  // eight-planet bodies/bodyData arrays.
  const SUN_INDEX = -2;

  function on(target, type, handler, options) {
    target.addEventListener(type, handler, options);
    listeners.push([target, type, handler, options]);
  }

  const webglOk = (() => {
    try {
      const test = document.createElement("canvas");
      return !!(window.WebGLRenderingContext && (test.getContext("webgl") || test.getContext("experimental-webgl")));
    } catch (e) {
      return false;
    }
  })();

  function showFallback() {
    canvas.style.display = "none";
    if (overlay) overlay.style.display = "none";
    if (fallback) fallback.style.display = "block";
  }

  if (!webglOk) {
    showFallback();
    return;
  }

  let isTouch = window.matchMedia("(pointer: coarse)").matches;
  let isSmall = window.matchMedia("(max-width: 640px)").matches;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x00030a);
  scene.fog = new THREE.FogExp2(0x00030a, 0.0018);

  const camera = new THREE.PerspectiveCamera(46, 1, 0.05, 600);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: !isSmall,
      alpha: false,
      powerPreference: "high-performance",
      stencil: false
    });
  } catch (e) {
    showFallback();
    return;
  }
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const qualityProfiles = {
    high: {
      cap: isSmall ? 1.25 : 1.75, stars: isSmall ? 2600 : 5200,
      dust: isSmall ? 700 : 1500, asteroids: isSmall ? 360 : 1100,
      bloom: true, shadows: true, shadowSize: 2048
    },
    balanced: {
      cap: isSmall ? 1.1 : 1.4, stars: isSmall ? 1600 : 3200,
      dust: isSmall ? 450 : 900, asteroids: isSmall ? 200 : 620,
      bloom: true, shadows: true, shadowSize: 1024
    },
    eco: {
      cap: 1, stars: isSmall ? 700 : 1400,
      dust: isSmall ? 200 : 400, asteroids: isSmall ? 90 : 240,
      bloom: false, shadows: false, shadowSize: 512
    }
  };

  // Instanced buffers are allocated once. Profile counts are clamped to these
  // limits when the device crosses a breakpoint after the scene has mounted.
  const instanceLimits = {
    stars: qualityProfiles.high.stars,
    dust: qualityProfiles.high.dust,
    asteroids: qualityProfiles.high.asteroids,
  };

  const state = {
    mode: "nexus",
    environment: "space",
    quality: "high",
    autoQuality: true,
    bloomSupported: true,
    bloom: true,
    paused: false,
    rotateSelected: false,
    gravity: false,
    labels: true,
    speed: 1,
    selectedIndex: -1,
    focusIndex: -1,
    hoveredIndex: -1,
    pointerOverCanvas: false
  };

  function hasPlanetSelection() { return state.selectedIndex >= 0; }
  function hasSelection() { return state.selectedIndex !== -1; }
  function isSunSelected() { return state.selectedIndex === SUN_INDEX; }

  const hud = {
    fps: document.getElementById("hudFps"),
    objects: document.getElementById("hudObjects"),
    mode: document.getElementById("hudMode"),
    quality: document.getElementById("hudQuality")
  };
  const info = {
    panel: document.getElementById("worldInfo"),
    tier: document.getElementById("infoTier"),
    title: document.getElementById("infoTitle"),
    desc: document.getElementById("infoDescription"),
    diameter: document.getElementById("infoDiameter"),
    distance: document.getElementById("infoDistance"),
    period: document.getElementById("infoPeriod"),
    moons: document.getElementById("infoMoons"),
    temperature: document.getElementById("infoTemperature"),
    mass: document.getElementById("infoMass"),
    gravity: document.getElementById("infoGravity"),
    day: document.getElementById("infoDay"),
    tilt: document.getElementById("infoTilt"),
    composition: document.getElementById("infoComposition"),
    moonsDetail: document.getElementById("infoMoonsDetail"),
    exploration: document.getElementById("infoExploration"),
    discovery: document.getElementById("infoDiscovery"),
    fact: document.getElementById("infoFact")
  };
  const sunInfo = {
    panel: document.getElementById("sunInfo"),
    tier: document.getElementById("sunTier"),
    title: document.getElementById("sunTitle"),
    desc: document.getElementById("sunDescription"),
    type: document.getElementById("sunType"),
    diameter: document.getElementById("sunDiameter"),
    mass: document.getElementById("sunMass"),
    gravity: document.getElementById("sunGravity"),
    photosphere: document.getElementById("sunPhotosphere"),
    core: document.getElementById("sunCore"),
    age: document.getElementById("sunAge"),
    composition: document.getElementById("sunComposition"),
    lightTime: document.getElementById("sunLightTime"),
    importance: document.getElementById("sunImportance"),
    structure: document.getElementById("sunStructure"),
    energy: document.getElementById("sunEnergy"),
    facts: document.getElementById("sunFacts"),
    missions: document.getElementById("sunMissions"),
    fact: document.getElementById("sunFact")
  };
  const infoDetailKeys = [
    "mass", "gravity", "day", "tilt", "composition",
    "moonsDetail", "exploration", "discovery", "fact"
  ];

  // --- Deterministic helpers -----------------------------------------------
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let x = Math.imul(a ^ (a >>> 15), 1 | a);
      x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
      return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
    };
  }
  const rand = mulberry32(20261117);
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  function hexRgb(hex) {
    const h = typeof hex === "number" ? hex.toString(16).padStart(6, "0") : String(hex).replace("#", "");
    return {
      r: parseInt(h.slice(0, 2), 16),
      g: parseInt(h.slice(2, 4), 16),
      b: parseInt(h.slice(4, 6), 16)
    };
  }

  function makeTexture(width, height, painter, srgb) {
    const el = document.createElement("canvas");
    el.width = width;
    el.height = height;
    const ctx = el.getContext("2d");
    painter(ctx, width, height);
    const texture = new THREE.CanvasTexture(el);
    if (srgb !== false) texture.encoding = THREE.sRGBEncoding;
    texture.wrapS = THREE.RepeatWrapping;
    texture.wrapT = THREE.ClampToEdgeWrapping;
    texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    texture.needsUpdate = true;
    return texture;
  }

  function makeGlowTexture(color) {
    const c = hexRgb(color);
    return makeTexture(128, 128, (ctx, w, h) => {
      const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
      g.addColorStop(0, `rgba(${c.r},${c.g},${c.b},0.95)`);
      g.addColorStop(0.22, `rgba(${c.r},${c.g},${c.b},0.42)`);
      g.addColorStop(0.58, `rgba(${c.r},${c.g},${c.b},0.11)`);
      g.addColorStop(1, `rgba(${c.r},${c.g},${c.b},0)`);
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
    });
  }

  function makeNebulaTexture(seed, colorA, colorB) {
    const r = mulberry32(seed);
    const a = hexRgb(colorA);
    const b = hexRgb(colorB);
    return makeTexture(512, 512, (ctx, w, h) => {
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < 30; i += 1) {
        const x = r() * w;
        const y = r() * h;
        const radius = 45 + r() * 180;
        const mix = r();
        const cr = Math.round(a.r + (b.r - a.r) * mix);
        const cg = Math.round(a.g + (b.g - a.g) * mix);
        const cb = Math.round(a.b + (b.b - a.b) * mix);
        const g = ctx.createRadialGradient(x, y, 0, x, y, radius);
        g.addColorStop(0, `rgba(${cr},${cg},${cb},${0.08 + r() * 0.1})`);
        g.addColorStop(0.5, `rgba(${cr},${cg},${cb},0.035)`);
        g.addColorStop(1, `rgba(${cr},${cg},${cb},0)`);
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, w, h);
      }
      for (let i = 0; i < 360; i += 1) {
        ctx.fillStyle = `rgba(210,228,255,${0.04 + r() * 0.2})`;
        ctx.fillRect(r() * w, r() * h, 1 + r() * 1.4, 1 + r() * 1.4);
      }
    });
  }

  function makePlanetTexture(seed, palette, options) {
    const r = mulberry32(seed);
    const opts = options || {};
    return makeTexture(1024, 512, (ctx, w, h) => {
      const base = ctx.createLinearGradient(0, 0, 0, h);
      palette.forEach((stop, i) => base.addColorStop(i / (palette.length - 1), stop));
      ctx.fillStyle = base;
      ctx.fillRect(0, 0, w, h);

      if (opts.bands) {
        for (let i = 0; i < opts.bands; i += 1) {
          const y = r() * h;
          const thickness = 3 + r() * 18;
          ctx.globalAlpha = 0.09 + r() * 0.17;
          ctx.fillStyle = r() > 0.5 ? "#ffffff" : "#050b1b";
          ctx.beginPath();
          ctx.moveTo(0, y);
          for (let x = 0; x <= w; x += 16) {
            ctx.lineTo(x, y + Math.sin(x * 0.021 + i) * (2 + r() * 4));
          }
          ctx.lineTo(w, y + thickness);
          ctx.lineTo(0, y + thickness);
          ctx.closePath();
          ctx.fill();
        }
        ctx.globalAlpha = 1;
        if (opts.storm) {
          ctx.save();
          ctx.translate(w * 0.64, h * 0.58);
          ctx.scale(1.9, 0.8);
          ctx.fillStyle = "rgba(196,104,82,0.42)";
          ctx.beginPath();
          ctx.arc(0, 0, 24, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "rgba(255,226,205,0.3)";
          ctx.lineWidth = 5;
          ctx.stroke();
          ctx.restore();
        }
      }

      if (opts.continents) {
        for (let i = 0; i < 46; i += 1) {
          const x = r() * w;
          const y = 55 + r() * (h - 110);
          ctx.globalAlpha = 0.2 + r() * 0.35;
          ctx.fillStyle = r() > 0.35 ? "#3d7a4d" : "#9b8a58";
          ctx.beginPath();
          ctx.ellipse(x, y, 12 + r() * 52, 8 + r() * 28, r() * Math.PI, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      }

      if (opts.craters) {
        for (let i = 0; i < opts.craters; i += 1) {
          const x = r() * w;
          const y = 18 + r() * (h - 36);
          const radius = 2 + r() * (opts.largeCraters ? 17 : 8);
          ctx.globalAlpha = 0.12 + r() * 0.22;
          ctx.fillStyle = "#020610";
          ctx.beginPath();
          ctx.ellipse(x, y, radius, radius * (0.6 + r() * 0.3), r() * Math.PI, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "rgba(255,255,255,0.42)";
          ctx.lineWidth = 1;
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }

      if (opts.iceCaps) {
        const cap = ctx.createLinearGradient(0, 0, 0, h * 0.15);
        cap.addColorStop(0, "rgba(240,250,255,0.92)");
        cap.addColorStop(1, "rgba(240,250,255,0)");
        ctx.fillStyle = cap;
        ctx.fillRect(0, 0, w, h * 0.15);
        const south = ctx.createLinearGradient(0, h, 0, h * 0.85);
        south.addColorStop(0, "rgba(240,250,255,0.86)");
        south.addColorStop(1, "rgba(240,250,255,0)");
        ctx.fillStyle = south;
        ctx.fillRect(0, h * 0.85, w, h * 0.15);
      }
    });
  }

  function makeCloudAlphaTexture() {
    const r = mulberry32(404);
    return makeTexture(1024, 512, (ctx, w, h) => {
      ctx.fillStyle = "#000000";
      ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = "#ffffff";
      for (let i = 0; i < 130; i += 1) {
        const x = r() * w;
        const y = 30 + r() * (h - 60);
        ctx.globalAlpha = 0.45 + r() * 0.5;
        ctx.beginPath();
        ctx.ellipse(x, y, 10 + r() * 60, 4 + r() * 18, r() * Math.PI, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }, false);
  }

  function makeRingColorTexture() {
    const r = mulberry32(8821);
    return makeTexture(1024, 16, (ctx, w, h) => {
      const g = ctx.createLinearGradient(0, 0, w, 0);
      [
        [0, "#5b4c3a"], [0.08, "#a68c68"], [0.2, "#d8c39b"], [0.34, "#f1e1bc"],
        [0.44, "#8d7457"], [0.55, "#f6e9ca"], [0.62, "#4d4033"], [0.68, "#e8d6ae"],
        [0.8, "#b9a07a"], [0.9, "#d9c9a3"], [1, "#6b5844"]
      ].forEach((stop) => g.addColorStop(stop[0], stop[1]));
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
      for (let i = 0; i < 220; i += 1) {
        const x = r() * w;
        ctx.globalAlpha = 0.03 + r() * 0.11;
        ctx.fillStyle = r() > 0.48 ? "#ffffff" : "#241d16";
        ctx.fillRect(x, 0, 0.5 + r() * 9, h);
      }
      ctx.globalAlpha = 1;
    });
  }

  function makeBandAlphaTexture(stops) {
    return makeTexture(512, 4, (ctx, w, h) => {
      ctx.clearRect(0, 0, w, h);
      stops.forEach((stop) => {
        ctx.fillStyle = `rgba(255,255,255,${stop[2]})`;
        ctx.fillRect(stop[0] * w, 0, (stop[1] - stop[0]) * w, h);
      });
    }, false);
  }

  const moonPalettes = {
    "Earth's Moon": ["#3f3f3f", "#777777", "#adadad", "#8c8c8c", "#a6a6a6", "#363636"],
    Phobos: ["#4a4038", "#6f6257", "#8d7f70", "#5b5047", "#776a5e", "#3a332d"],
    Deimos: ["#565049", "#847b71", "#a39a8f", "#6b645c", "#8a8177", "#45403a"],
    Io: ["#a87c32", "#e8c86e", "#f3e3a5", "#c89a46", "#f7edc8", "#8e6a2b"],
    Europa: ["#8b8172", "#c9bda8", "#e6ddcd", "#a89c89", "#d8cdb9", "#776f63"],
    Ganymede: ["#5c5c61", "#8d8d91", "#b7b6b3", "#747477", "#a2a09d", "#4a4a4e"],
    Callisto: ["#3c3833", "#665f56", "#8c8377", "#514b44", "#766e63", "#2e2b27"],
    Titan: ["#8d6225", "#c08a35", "#e0b45e", "#a9762c", "#d2a04a", "#754f1f"],
    Enceladus: ["#a9bcc4", "#d9e9ec", "#f4fbfb", "#c1d2d8", "#e7f3f4", "#8fa6ae"],
    Rhea: ["#6f7376", "#a2a7aa", "#c8cccd", "#85898c", "#b4b8b9", "#5d6164"],
    Iapetus: ["#4a443c", "#776d60", "#a29683", "#5c544a", "#8b806f", "#38332d"],
    Miranda: ["#6f7178", "#a3a5ab", "#c8cace", "#878991", "#b1b3b8", "#5b5e65"],
    Ariel: ["#8a8d91", "#bcc0c3", "#dee1e2", "#9ea1a5", "#cbd0d2", "#74777b"],
    Umbriel: ["#4e5055", "#777a80", "#9ea1a6", "#64676c", "#8b8f95", "#404248"],
    Titania: ["#76797e", "#a7abb0", "#c9ccd0", "#8b8f94", "#b7bbc0", "#5e6166"],
    Oberon: ["#4d4f54", "#75787e", "#9b9ea4", "#62656a", "#888c92", "#3f4146"],
    Triton: ["#9d96a2", "#c8c1cd", "#e4dfe8", "#aba4b1", "#d2cbd6", "#817a87"],
    Nereid: ["#606a76", "#8e98a4", "#b3bcc6", "#737d89", "#a0aab5", "#4d565f"]
  };

  function makeMoonTexture(seed, palette, craters) {
    const r = mulberry32(seed);
    return makeTexture(256, 128, (ctx, w, h) => {
      const base = ctx.createLinearGradient(0, 0, 0, h);
      palette.forEach((stop, i) => base.addColorStop(i / (palette.length - 1), stop));
      ctx.fillStyle = base;
      ctx.fillRect(0, 0, w, h);
      for (let i = 0; i < (craters || 46); i += 1) {
        const x = r() * w;
        const y = 8 + r() * (h - 16);
        const radius = 1.5 + r() * 11;
        ctx.globalAlpha = 0.16 + r() * 0.3;
        ctx.fillStyle = r() > 0.35 ? "#141414" : "#f0f0f0";
        ctx.beginPath();
        ctx.ellipse(x, y, radius, radius * (0.55 + r() * 0.35), 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 0.22;
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 0.8;
        ctx.stroke();
      }
      ctx.globalAlpha = 1;
    });
  }

  const textureLoader = new THREE.TextureLoader();
  function loadTexture(url, fallbackTexture, onLoad, isAlpha) {
    texturesExpected += 1;
    textureLoader.load(
      url,
      (texture) => {
        if (!isAlpha) texture.encoding = THREE.sRGBEncoding;
        texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
        texture.needsUpdate = true;
        texturesLoaded += 1;
        if (onLoad) onLoad(texture);
        else if (fallbackTexture) {
          // Most bodies swap the texture directly; the caller handles that case.
          fallbackTexture.needsUpdate = true;
        }
      },
      undefined,
      () => {
        if (fallbackTexture) fallbackTexture.needsUpdate = true;
      }
    );
  }

  // --- Environment map for subtle PBR reflections ---------------------------
  let envTarget = null;
  try {
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color(0x01030a);
    const shell = new THREE.Mesh(
      new THREE.SphereGeometry(40, 24, 16),
      new THREE.MeshBasicMaterial({ color: 0x040914, side: THREE.BackSide })
    );
    envScene.add(shell);
    const sunPanel = new THREE.Mesh(
      new THREE.PlaneGeometry(16, 16),
      new THREE.MeshBasicMaterial({ color: 0xffe6b8, side: THREE.DoubleSide })
    );
    sunPanel.position.set(-30, 8, 4);
    sunPanel.lookAt(0, 0, 0);
    envScene.add(sunPanel);
    const pmrem = new THREE.PMREMGenerator(renderer);
    envTarget = pmrem.fromScene(envScene, 0.05);
    scene.environment = envTarget.texture;
    pmrem.dispose();
    envScene.traverse((obj) => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
  } catch (e) {
    scene.environment = null;
  }

  // --- Lighting -------------------------------------------------------------
  const ambient = new THREE.AmbientLight(0x1c2945, 0.38);
  scene.add(ambient);
  const hemi = new THREE.HemisphereLight(0x9fb8e8, 0x02040a, 0.24);
  scene.add(hemi);

  const sunLight = new THREE.PointLight(0xfff1d8, 2, 0, 1.35);
  sunLight.position.set(0, 0, 0);
  scene.add(sunLight);

  const shadowLight = new THREE.DirectionalLight(0xfff4e2, 0.55);
  shadowLight.position.set(-30, 6, 12);
  shadowLight.castShadow = true;
  shadowLight.shadow.mapSize.set(2048, 2048);
  shadowLight.shadow.camera.near = 1;
  shadowLight.shadow.camera.far = 100;
  shadowLight.shadow.camera.left = -5;
  shadowLight.shadow.camera.right = 5;
  shadowLight.shadow.camera.top = 5;
  shadowLight.shadow.camera.bottom = -5;
  shadowLight.shadow.bias = -0.0006;
  shadowLight.shadow.radius = 2;
  scene.add(shadowLight);
  scene.add(shadowLight.target);

  // --- Background space -----------------------------------------------------
  const nebulaGroup = new THREE.Group();
  scene.add(nebulaGroup);
  const nebulaTextures = [
    makeNebulaTexture(11, 0x2455c8, 0x7c4fd1),
    makeNebulaTexture(23, 0x00a8d8, 0x3546b8),
    makeNebulaTexture(37, 0x6b48c8, 0xc8549a)
  ];
  [
    { pos: [-52, 20, -120], scale: [110, 70, 1], rot: 0.2, mat: 0 },
    { pos: [58, -12, -145], scale: [125, 76, 1], rot: -0.3, mat: 1 },
    { pos: [8, 34, -175], scale: [150, 62, 1], rot: 0.12, mat: 2 }
  ].forEach((p) => {
    const cloud = new THREE.Mesh(
      new THREE.PlaneGeometry(1, 1),
      new THREE.MeshBasicMaterial({
        map: nebulaTextures[p.mat], transparent: true, opacity: 0.34,
        blending: THREE.AdditiveBlending, depthWrite: false,
        side: THREE.DoubleSide, fog: false
      })
    );
    cloud.position.set(p.pos[0], p.pos[1], p.pos[2]);
    cloud.scale.set(p.scale[0], p.scale[1], 1);
    cloud.rotation.z = p.rot;
    nebulaGroup.add(cloud);
  });

  const starGeometry = new THREE.TetrahedronGeometry(0.055, 0);
  const starMaterial = new THREE.MeshBasicMaterial({
    color: 0xffffff, vertexColors: true, transparent: true, opacity: 0.95,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false
  });
  const stars = new THREE.InstancedMesh(starGeometry, starMaterial, qualityProfiles.high.stars);
  stars.frustumCulled = false;
  stars.instanceMatrix.setUsage(THREE.StaticDrawUsage);
  const starDummy = new THREE.Object3D();
  const starColors = [0xffffff, 0xbcd8ff, 0x8fb6ff, 0xffe4c4, 0xd7b6ff, 0xa8fff0];
  for (let i = 0; i < qualityProfiles.high.stars; i += 1) {
    const u = rand() * 2 - 1;
    const theta = rand() * Math.PI * 2;
    const radius = 80 + Math.pow(rand(), 0.55) * 220;
    const s = Math.sqrt(1 - u * u);
    starDummy.position.set(Math.cos(theta) * s * radius, u * radius, Math.sin(theta) * s * radius);
    starDummy.scale.setScalar(0.45 + Math.pow(rand(), 5) * 2.8);
    starDummy.rotation.set(rand() * 3, rand() * 3, rand() * 3);
    starDummy.updateMatrix();
    stars.setMatrixAt(i, starDummy.matrix);
    stars.setColorAt(i, new THREE.Color(starColors[Math.floor(rand() * starColors.length)]));
  }
  stars.instanceMatrix.needsUpdate = true;
  if (stars.instanceColor) stars.instanceColor.needsUpdate = true;
  scene.add(stars);

  const dustCount = qualityProfiles.high.dust;
  const dustPositions = new Float32Array(dustCount * 3);
  for (let i = 0; i < dustCount; i += 1) {
    const a = rand() * Math.PI * 2;
    const r = 8 + Math.pow(rand(), 0.7) * 70;
    dustPositions[i * 3] = Math.cos(a) * r;
    dustPositions[i * 3 + 1] = (rand() - 0.5) * 18;
    dustPositions[i * 3 + 2] = Math.sin(a) * r;
  }
  const dustGeo = new THREE.BufferGeometry();
  dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPositions, 3));
  const dustMat = new THREE.PointsMaterial({
    color: 0x9fbfff, size: 0.06, transparent: true, opacity: 0.46,
    depthWrite: false, sizeAttenuation: true, blending: THREE.AdditiveBlending, fog: false
  });
  const dust = new THREE.Points(dustGeo, dustMat);
  scene.add(dust);

  // Observatory environment is preserved from the original World.
  const observatory = new THREE.Group();
  observatory.visible = false;
  scene.add(observatory);
  const dome = new THREE.Mesh(
    new THREE.SphereGeometry(80, 36, 18, 0, Math.PI * 2, 0, Math.PI / 2),
    new THREE.MeshBasicMaterial({
      color: 0x3f66b5, wireframe: true, transparent: true, opacity: 0.09,
      depthWrite: false, side: THREE.BackSide
    })
  );
  dome.position.y = -1.2;
  observatory.add(dome);
  const obsGrid = new THREE.GridHelper(100, 50, 0x4b78cf, 0x1b2c55);
  obsGrid.position.y = -1.3;
  obsGrid.material.transparent = true;
  obsGrid.material.opacity = 0.24;
  observatory.add(obsGrid);

  // --- Shared visual helpers ------------------------------------------------
  const pickTargets = [];
  function addPick(group, mesh) {
    mesh.userData.owner = group;
    group.userData.pickTargets.push(mesh);
    pickTargets.push(mesh);
  }

  function atmosphere(radius, color, intensity) {
    return new THREE.Mesh(
      new THREE.SphereGeometry(radius, 48, 32),
      new THREE.ShaderMaterial({
        uniforms: {
          glowColor: { value: new THREE.Color(color) },
          intensity: { value: intensity == null ? 0.8 : intensity }
        },
        vertexShader: [
          "varying vec3 vNormal;",
          "varying vec3 vView;",
          "void main() {",
          "  vNormal = normalize(normalMatrix * normal);",
          "  vec4 mv = modelViewMatrix * vec4(position, 1.0);",
          "  vView = normalize(-mv.xyz);",
          "  gl_Position = projectionMatrix * mv;",
          "}"
        ].join("\n"),
        fragmentShader: [
          "uniform vec3 glowColor;",
          "uniform float intensity;",
          "varying vec3 vNormal;",
          "varying vec3 vView;",
          "void main() {",
          "  float rim = pow(1.0 - abs(dot(normalize(vNormal), normalize(vView))), 2.8);",
          "  gl_FragColor = vec4(glowColor, rim * intensity);",
          "}"
        ].join("\n"),
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        side: THREE.FrontSide,
        fog: false
      })
    );
  }

  function glowSprite(color, size, opacity) {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
      map: makeGlowTexture(color), color: 0xffffff, transparent: true,
      opacity: opacity == null ? 0.6 : opacity, blending: THREE.AdditiveBlending,
      depthWrite: false, fog: false
    }));
    sprite.scale.set(size, size, 1);
    return sprite;
  }

  function makeRingGeometry(inner, outer, segments) {
    const geo = new THREE.RingGeometry(inner, outer, segments, 1);
    const pos = geo.attributes.position;
    const uv = geo.attributes.uv;
    for (let i = 0; i < pos.count; i += 1) {
      const r = Math.sqrt(pos.getX(i) * pos.getX(i) + pos.getY(i) * pos.getY(i));
      uv.setXY(i, clamp((r - inner) / (outer - inner), 0, 1), 0.5);
    }
    uv.needsUpdate = true;
    return geo;
  }

  // --- Solar system ---------------------------------------------------------
  const solarSystem = new THREE.Group();
  scene.add(solarSystem);

  // Kept outside bodyData: the Sun is the system's only star, not a ninth
  // planet, but it carries the same kind of profile used by showInfo().
  const sunData = {
    id: "sun",
    nameKey: "planetSun",
    tierKey: "tierStar",
    tier: "STAR",
    descKey: "sunDescription",
    description: "The Sun is the star at the centre of the Solar System. Its gravity holds the planets in orbit and its light powers Earth's climate and life.",
    size: 2.6,
    typeKey: "sunType",
    type: "Star",
    diameterKey: "sunDiameter",
    diameter: "1,392,700 km",
    massKey: "sunMass",
    mass: "1.989 × 10³⁰ kg",
    gravityKey: "sunGravity",
    gravity: "274 m/s²",
    photosphereKey: "sunPhotosphere",
    photosphere: "approximately 5,500°C",
    coreKey: "sunCore",
    core: "approximately 15 million°C",
    ageKey: "sunAge",
    age: "approximately 4.6 billion years",
    compositionKey: "sunComposition",
    composition: "mainly hydrogen and helium",
    lightTimeKey: "sunLightTime",
    lightTime: "approximately 8 minutes 20 seconds",
    importanceKey: "sunImportance",
    importance: "The Sun supplies almost all of Earth's energy. It drives weather, ocean currents, photosynthesis and the temperature range that makes liquid water possible.",
    structureKey: "sunStructure",
    structure: "From the centre outward: core, radiative zone, convective zone, photosphere, chromosphere and corona. The corona extends far into space and is much hotter than the visible surface.",
    energyKey: "sunEnergy",
    energy: "In the core, hydrogen nuclei fuse into helium under extreme pressure and temperature. The mass difference is released as energy, which takes thousands of years to reach the photosphere and about 8 minutes 20 seconds to reach Earth as sunlight.",
    factsKey: "sunFacts",
    facts: "The Sun contains about 99.86% of the Solar System's mass. Its magnetic field produces sunspots, solar flares and coronal mass ejections on a roughly 11-year cycle.",
    missionsKey: "sunMissions",
    missions: "Parker Solar Probe · Solar Orbiter · SOHO · Yohkoh · Ulysses",
    factKey: "sunFact",
    fact: "Light leaving the Sun reaches Earth in about 8 minutes 20 seconds, while energy made in the core can take tens of thousands of years to work outward."
  };

  const sunGroup = new THREE.Group();
  sunGroup.userData = { data: sunData, index: -1, pickTargets: [] };
  solarSystem.add(sunGroup);
  const sunFallback = makePlanetTexture(7,
    ["#7a2204", "#ff8b16", "#ffd36a", "#fff3c4", "#ff9a1f", "#8b2b05"],
    { bands: 46 }
  );
  const sunMaterial = new THREE.MeshBasicMaterial({ map: sunFallback, color: 0xffffff, fog: false });
  const sunMesh = new THREE.Mesh(new THREE.SphereGeometry(2.6, 72, 48), sunMaterial);
  sunGroup.add(sunMesh);
  addPick(sunGroup, sunMesh);
  const sunGlow = atmosphere(2.95, 0xffb04a, 1.5);
  sunGroup.add(sunGlow);
  const sunSprite = glowSprite(0xffa32e, 15, 0.72);
  sunGroup.add(sunSprite);
  const sunCorona = glowSprite(0xffd98a, 8, 0.44);
  sunGroup.add(sunCorona);
  loadTexture(textureUrl("sun.jpg"), sunFallback, (texture) => {
    sunMaterial.map = texture;
    sunMaterial.needsUpdate = true;
  });

  const bodyData = [
    {
      id: "mercury", nameKey: "planetMercury", tierKey: "tierRocky", tier: "ROCKY PLANET",
      descKey: "planetMercuryDescription",
      description: "The smallest planet and the closest to the Sun, with a cratered surface and almost no atmosphere.",
      diameter: 4879, distance: 57.9, distanceUnit: "millionKm", au: 0.39,
      period: 88, periodUnit: "days", moons: 0, temp: 167,
      mass: 0.055, gravity: 3.7, day: 1407.6, tiltDeg: 0.03,
      composition: "Iron-rich core beneath a silicate mantle and cratered crust",
      compositionKey: "factMercuryComposition",
      moonsDetail: "None", moonsDetailKey: "factMercuryMoons",
      exploration: "Mariner 10 · MESSENGER · BepiColombo", explorationKey: "factMercuryExploration",
      discovery: "Known since antiquity", discoveryKey: "factMercuryDiscovery",
      fact: "A day on Mercury (sunrise to sunrise) lasts about 176 Earth days — twice its year.",
      factKey: "factMercuryHighlight",
      orbit: 6.1, size: 0.34, speed: 0.52, tilt: 0.02, color: 0x9d9a94,
      texture: "mercury.jpg", palette: ["#3a3733", "#77736b", "#a9a49b", "#cfc9be", "#6e6a63", "#302e2b"],
      options: { craters: 180, largeCraters: true }, atmosphereColor: null
    },
    {
      id: "venus", nameKey: "planetVenus", tierKey: "tierRocky", tier: "ROCKY PLANET",
      descKey: "planetVenusDescription",
      description: "A rocky world wrapped in dense clouds, where extreme greenhouse warming makes it the hottest planet.",
      diameter: 12104, distance: 108.2, distanceUnit: "millionKm", au: 0.72,
      period: 225, periodUnit: "days", moons: 0, temp: 464,
      mass: 0.815, gravity: 8.87, day: 5832.5, tiltDeg: 177.4,
      composition: "Carbon dioxide atmosphere over basaltic crust, with sulphuric-acid clouds",
      compositionKey: "factVenusComposition",
      moonsDetail: "None", moonsDetailKey: "factVenusMoons",
      exploration: "Venera 7 · Magellan · Akatsuki", explorationKey: "factVenusExploration",
      discovery: "Known since antiquity", discoveryKey: "factVenusDiscovery",
      fact: "Venus spins backwards so slowly that its day is longer than its year.",
      factKey: "factVenusHighlight",
      orbit: 8.4, size: 0.58, speed: 0.34, tilt: 0.06, color: 0xe8c98a,
      texture: "venus.jpg", palette: ["#8b6428", "#d8b46c", "#f5dc9b", "#e7c77f", "#b98f45", "#75531f"],
      options: { bands: 64 }, atmosphereColor: 0xf6d89a, atmosphereIntensity: 1.05
    },
    {
      id: "earth", nameKey: "planetEarth", tierKey: "tierRocky", tier: "ROCKY PLANET",
      descKey: "planetEarthDescription",
      description: "Our ocean world: the only known planet with liquid surface water and life. A thin nitrogen-oxygen atmosphere and a magnetic field help sustain it.",
      diameter: 12742, distance: 149.6, distanceUnit: "millionKm", au: 1,
      period: 365.25, periodUnit: "days", moons: 1, temp: 15,
      mass: 1, gravity: 9.81, day: 23.93, tiltDeg: 23.44,
      composition: "Nitrogen-oxygen atmosphere, silicate mantle and liquid-water oceans",
      compositionKey: "factEarthComposition",
      moonsDetail: "Moon", moonsDetailKey: "factEarthMoons",
      exploration: "Continuous observation from orbit and the surface", explorationKey: "factEarthExploration",
      discovery: "Known since antiquity", discoveryKey: "factEarthDiscovery",
      fact: "Liquid water covers about 71% of Earth's surface and its magnetic field deflects the solar wind.",
      factKey: "factEarthHighlight",
      orbit: 11, size: 0.62, speed: 0.26, tilt: 0.41, color: 0x4f9bd8,
      texture: "earth_daymap.jpg", palette: ["#0a2c66", "#1266a8", "#2f8fc4", "#3f7d4a", "#c8ad6d", "#08346f"],
      options: { continents: true, iceCaps: true }, atmosphereColor: 0x5da9ff, atmosphereIntensity: 1.15, clouds: true, moon: true
    },
    {
      id: "mars", nameKey: "planetMars", tierKey: "tierRocky", tier: "ROCKY PLANET",
      descKey: "planetMarsDescription",
      description: "The red planet, home to ancient riverbeds, polar ice and the tallest volcano in the solar system.",
      diameter: 6779, distance: 227.9, distanceUnit: "millionKm", au: 1.52,
      period: 687, periodUnit: "days", moons: 2, temp: -63,
      mass: 0.107, gravity: 3.71, day: 24.62, tiltDeg: 25.19,
      composition: "Thin carbon dioxide atmosphere over iron-oxide-rich basaltic crust",
      compositionKey: "factMarsComposition",
      moonsDetail: "Phobos, Deimos", moonsDetailKey: "factMarsMoons",
      exploration: "Viking 1 · Curiosity · Perseverance", explorationKey: "factMarsExploration",
      discovery: "Known since antiquity", discoveryKey: "factMarsDiscovery",
      fact: "Olympus Mons rises about 22 km, nearly three times the height of Everest.",
      factKey: "factMarsHighlight",
      moonBodies: [
        { name: "Phobos", radius: 0.045, distance: 1.1, speed: 6.2, phase: 0.4, tilt: 0.08, craters: 34 },
        { name: "Deimos", radius: 0.032, distance: 1.55, speed: 3.4, phase: 2.1, tilt: 0.05, craters: 22 }
      ],
      orbit: 13.8, size: 0.44, speed: 0.19, tilt: 0.44, color: 0xc4643c,
      texture: "mars.jpg", palette: ["#5b2518", "#a14628", "#cf6d3f", "#e08a5a", "#8c3a22", "#4b1d13"],
      options: { craters: 100, largeCraters: true, iceCaps: true }, atmosphereColor: 0xe08a5a, atmosphereIntensity: 0.45
    },
    {
      id: "jupiter", nameKey: "planetJupiter", tierKey: "tierGas", tier: "GAS GIANT",
      descKey: "planetJupiterDescription",
      description: "The largest planet, a gas giant with banded clouds and the Great Red Spot, a storm larger than Earth.",
      diameter: 139820, distance: 778.5, distanceUnit: "millionKm", au: 5.2,
      period: 11.86, periodUnit: "years", moons: 95, temp: -110,
      mass: 317.8, gravity: 24.79, day: 9.93, tiltDeg: 3.13,
      composition: "Hydrogen and helium around a dense core; ammonia cloud bands",
      compositionKey: "factJupiterComposition",
      moonsDetail: "Io, Europa, Ganymede, Callisto (Galilean moons)", moonsDetailKey: "factJupiterMoons",
      exploration: "Voyager 1 · Galileo · Juno · Europa Clipper", explorationKey: "factJupiterExploration",
      discovery: "Known since antiquity · Galilean moons discovered in 1610", discoveryKey: "factJupiterDiscovery",
      fact: "The Great Red Spot is a storm that has been observed for centuries.",
      factKey: "factJupiterHighlight",
      moonBodies: [
        { name: "Io", radius: 0.11, distance: 3.0, speed: 2.8, phase: 0.3, tilt: 0.04, craters: 18 },
        { name: "Europa", radius: 0.095, distance: 3.8, speed: 2.1, phase: 1.7, tilt: 0.03, craters: 12 },
        { name: "Ganymede", radius: 0.13, distance: 4.7, speed: 1.5, phase: 3.0, tilt: 0.05, craters: 46 },
        { name: "Callisto", radius: 0.12, distance: 5.7, speed: 1.1, phase: 4.4, tilt: 0.06, craters: 62 }
      ],
      orbit: 19, size: 1.55, speed: 0.105, tilt: 0.05, color: 0xd9b894,
      texture: "jupiter.jpg", palette: ["#6b4b38", "#b88962", "#e6c7a1", "#f2ddc3", "#c49570", "#75513d"],
      options: { bands: 110, storm: true }, atmosphereColor: 0xf1d4b4, atmosphereIntensity: 0.4
    },
    {
      id: "saturn", nameKey: "planetSaturn", tierKey: "tierGas", tier: "GAS GIANT",
      descKey: "planetSaturnDescription",
      description: "A gas giant renowned for its bright ring system of ice and rock particles.",
      diameter: 116460, distance: 1.43, distanceUnit: "billionKm", au: 9.58,
      period: 29.45, periodUnit: "years", moons: 146, temp: -140,
      mass: 95.2, gravity: 10.44, day: 10.66, tiltDeg: 26.73,
      composition: "Hydrogen and helium with ammonia clouds and water-ice rings",
      compositionKey: "factSaturnComposition",
      moonsDetail: "Titan, Enceladus, Rhea, Iapetus", moonsDetailKey: "factSaturnMoons",
      exploration: "Voyager 2 · Cassini–Huygens", explorationKey: "factSaturnExploration",
      discovery: "Known since antiquity · rings observed by Galileo in 1610", discoveryKey: "factSaturnDiscovery",
      fact: "Saturn's average density is lower than water; its rings span hundreds of thousands of kilometres.",
      factKey: "factSaturnHighlight",
      moonBodies: [
        { name: "Enceladus", radius: 0.055, distance: 3.0, speed: 2.6, phase: 2.4, tilt: 0.02, craters: 10 },
        { name: "Rhea", radius: 0.08, distance: 4.0, speed: 1.9, phase: 3.8, tilt: 0.04, craters: 44 },
        { name: "Titan", radius: 0.14, distance: 5.2, speed: 1.3, phase: 0.8, tilt: 0.03, craters: 16 },
        { name: "Iapetus", radius: 0.07, distance: 6.4, speed: 0.9, phase: 5.1, tilt: 0.08, craters: 50 }
      ],
      orbit: 25.5, size: 1.28, speed: 0.075, tilt: 0.47, color: 0xe4cf9e,
      texture: "saturn.jpg", palette: ["#8e7448", "#c7a873", "#ead6a5", "#f5e6bd", "#d2b781", "#84683e"],
      options: { bands: 86 }, atmosphereColor: 0xf3dfb5, atmosphereIntensity: 0.42, rings: true
    },
    {
      id: "uranus", nameKey: "planetUranus", tierKey: "tierIce", tier: "ICE GIANT",
      descKey: "planetUranusDescription",
      description: "An ice giant that rotates on its side, giving it extreme seasons and a pale cyan atmosphere.",
      diameter: 50724, distance: 2.87, distanceUnit: "billionKm", au: 19.2,
      period: 84, periodUnit: "years", moons: 28, temp: -195,
      mass: 14.5, gravity: 8.69, day: 17.24, tiltDeg: 97.77,
      composition: "Hydrogen, helium and methane around a water-ammonia icy interior",
      compositionKey: "factUranusComposition",
      moonsDetail: "Miranda, Ariel, Umbriel, Titania, Oberon", moonsDetailKey: "factUranusMoons",
      exploration: "Voyager 2 (flyby)", explorationKey: "factUranusExploration",
      discovery: "Discovered by William Herschel in 1781", discoveryKey: "factUranusDiscovery",
      fact: "Its 98° tilt means each pole gets about 42 years of continuous sunlight and darkness.",
      factKey: "factUranusHighlight",
      moonBodies: [
        { name: "Miranda", radius: 0.045, distance: 2.2, speed: 3.1, phase: 0.6, tilt: 0.05, craters: 28 },
        { name: "Ariel", radius: 0.06, distance: 2.8, speed: 2.4, phase: 1.9, tilt: 0.03, craters: 34 },
        { name: "Umbriel", radius: 0.058, distance: 3.4, speed: 1.8, phase: 3.2, tilt: 0.04, craters: 48 },
        { name: "Titania", radius: 0.075, distance: 4.0, speed: 1.3, phase: 4.5, tilt: 0.03, craters: 40 },
        { name: "Oberon", radius: 0.07, distance: 4.6, speed: 1.0, phase: 5.6, tilt: 0.06, craters: 54 }
      ],
      orbit: 31.5, size: 0.94, speed: 0.052, tilt: 1.71, color: 0x9de4e8,
      texture: "uranus.jpg", palette: ["#4a9aa8", "#86cdd6", "#bdecef", "#d8f7f6", "#8fd5dc", "#4c9da9"],
      options: { bands: 28 }, atmosphereColor: 0x9beaf2, atmosphereIntensity: 0.7, rings: true, faintRings: true
    },
    {
      id: "neptune", nameKey: "planetNeptune", tierKey: "tierIce", tier: "ICE GIANT",
      descKey: "planetNeptuneDescription",
      description: "The most distant planet, a deep-blue ice giant with the fastest winds measured in the solar system.",
      diameter: 49244, distance: 4.5, distanceUnit: "billionKm", au: 30.1,
      period: 164.8, periodUnit: "years", moons: 16, temp: -200,
      mass: 17.1, gravity: 11.15, day: 16.11, tiltDeg: 28.32,
      composition: "Hydrogen, helium and methane with a hot, dense icy interior",
      compositionKey: "factNeptuneComposition",
      moonsDetail: "Triton, Nereid", moonsDetailKey: "factNeptuneMoons",
      exploration: "Voyager 2 (flyby)", explorationKey: "factNeptuneExploration",
      discovery: "Predicted mathematically, discovered in 1846", discoveryKey: "factNeptuneDiscovery",
      fact: "Winds on Neptune can exceed 2,000 km/h, the fastest in the solar system.",
      factKey: "factNeptuneHighlight",
      moonBodies: [
        { name: "Triton", radius: 0.095, distance: 3.2, speed: -1.8, phase: 0.9, tilt: 0.12, craters: 26 },
        { name: "Nereid", radius: 0.04, distance: 4.8, speed: 0.7, phase: 2.6, tilt: 0.16, craters: 20 }
      ],
      orbit: 37.5, size: 0.91, speed: 0.041, tilt: 0.49, color: 0x3f63d8,
      texture: "neptune.jpg", palette: ["#10277e", "#2045b8", "#3d6fdf", "#6b9bf2", "#2b55c2", "#0d1f68"],
      options: { bands: 34, storm: true }, atmosphereColor: 0x5f89ff, atmosphereIntensity: 0.8
    }
  ];

  const bodies = [];
  const moonSystem = [];
  let moonSeed = 9100;
  const ringAlphaFallback = makeTexture(512, 8, (ctx, w, h) => {
    for (let x = 0; x < w; x += 1) {
      const u = x / (w - 1);
      let v = 0.3 + Math.sin(u * Math.PI * 18) * 0.13 + (x % 23 < 3 ? 0.28 : 0);
      if (u > 0.55 && u < 0.59) v *= 0.12;
      if (u > 0.85 && u < 0.868) v *= 0.3;
      ctx.fillStyle = `rgba(255,255,255,${clamp(v, 0, 1)})`;
      ctx.fillRect(x, 0, 1, h);
    }
  }, false);

  function addSatellite(holder, cfg) {
    const palette = moonPalettes[cfg.name] || moonPalettes.Rhea;
    const texture = makeMoonTexture(moonSeed += 137, palette, cfg.craters || 40);
    const material = new THREE.MeshStandardMaterial({
      map: texture, bumpMap: texture, bumpScale: 0.012,
      roughness: 0.96, metalness: 0
    });
    const moon = new THREE.Mesh(new THREE.IcosahedronGeometry(cfg.radius, 1), material);
    moon.castShadow = cfg.radius > 0.05;
    moon.receiveShadow = true;
    moon.userData.name = cfg.name;
    moon.userData.orbit = {
      radius: cfg.distance,
      speed: cfg.speed,
      phase: cfg.phase || 0,
      tilt: cfg.tilt || 0
    };
    holder.add(moon);
    moonSystem.push(moon);
    return moon;
  }

  bodyData.forEach((data, index) => {
    const holder = new THREE.Group();
    holder.position.set(data.orbit, 0, 0);
    solarSystem.add(holder);

    const tiltGroup = new THREE.Group();
    tiltGroup.rotation.z = data.tilt;
    holder.add(tiltGroup);

    const fallbackTexture = makePlanetTexture(100 + index * 17, data.palette, data.options || {});
    const material = new THREE.MeshStandardMaterial({
      map: fallbackTexture,
      bumpMap: fallbackTexture,
      bumpScale: data.id === "jupiter" || data.id === "saturn" ? 0.008 : 0.025,
      roughness: data.id === "earth" ? 0.62 : 0.86,
      metalness: 0.02,
      envMapIntensity: 0.45
    });
    const mesh = new THREE.Mesh(new THREE.SphereGeometry(data.size, 72, 48), material);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    tiltGroup.add(mesh);

    const group = holder;
    group.userData = {
      data, index, pickTargets: [], tiltGroup, mesh, clouds: null, moon: null,
      ringMesh: null, label: null, angle: index * 0.83, cloudsMesh: null
    };
    addPick(group, mesh);
    bodies.push(group);

    loadTexture(textureUrl(data.texture), fallbackTexture, (texture) => {
      material.map = texture;
      if (material.bumpMap === fallbackTexture) material.bumpMap = texture;
      material.needsUpdate = true;
    });

    if (data.atmosphereColor) {
      const glow = atmosphere(data.size * 1.055, data.atmosphereColor, data.atmosphereIntensity || 0.7);
      tiltGroup.add(glow);
    }

    if (data.clouds) {
      const cloudFallback = makeCloudAlphaTexture();
      const cloudMaterial = new THREE.MeshStandardMaterial({
        color: 0xffffff, alphaMap: cloudFallback, transparent: true,
        opacity: 0.72, roughness: 1, metalness: 0, depthWrite: false
      });
      const cloudsMesh = new THREE.Mesh(new THREE.SphereGeometry(data.size * 1.018, 64, 40), cloudMaterial);
      cloudsMesh.castShadow = true;
      tiltGroup.add(cloudsMesh);
      group.userData.cloudsMesh = cloudsMesh;
      loadTexture(textureUrl("earth_clouds.jpg"), cloudFallback, (texture) => {
        cloudMaterial.alphaMap = texture;
        cloudMaterial.needsUpdate = true;
      }, true);
    }

    const satellites = [];
    if (data.moon) {
      satellites.push(addSatellite(holder, {
        name: "Earth's Moon", radius: data.size * 0.27,
        distance: data.size * 2.4, speed: 2.4, phase: index,
        tilt: 0.09, craters: 90
      }));
    }
    (data.moonBodies || []).forEach((cfg) => satellites.push(addSatellite(holder, cfg)));
    if (satellites.length) {
      group.userData.moons = satellites;
      group.userData.moon = satellites[0];
    }

    if (data.rings) {
      const ringColor = makeRingColorTexture();
      const bands = data.faintRings
        ? [
            { inner: 1.45, outer: 1.5, opacity: 0.3, segments: 128, alpha: [[0, 1, 0.52]] },
            { inner: 1.56, outer: 1.62, opacity: 0.36, segments: 128, alpha: [[0, 0.7, 0.55]] },
            { inner: 1.68, outer: 1.86, opacity: 0.34, segments: 160, alpha: [[0, 1, 0.42]] }
          ]
        : [
            { inner: 1.2, outer: 1.4, opacity: 0.34, segments: 128, alpha: [[0, 1, 0.32], [0.42, 0.52, 0.1]] },
            { inner: 1.4, outer: 2.45, opacity: 0.95, segments: 224, alpha: null },
            { inner: 2.49, outer: 2.54, opacity: 0.45, segments: 128, alpha: [[0, 0.56, 0.55], [0.62, 1, 0.4]] }
          ];
      const ringMeshes = [];
      bands.forEach((band, bandIndex) => {
        const material = new THREE.MeshStandardMaterial({
          map: ringColor,
          alphaMap: band.alpha ? makeBandAlphaTexture(band.alpha) : ringAlphaFallback,
          transparent: true, side: THREE.DoubleSide, depthWrite: false,
          roughness: 0.92, metalness: 0, opacity: band.opacity
        });
        const mesh = new THREE.Mesh(
          makeRingGeometry(data.size * band.inner, data.size * band.outer, band.segments),
          material
        );
        mesh.rotation.x = -Math.PI / 2;
        mesh.castShadow = !data.faintRings && bandIndex === 1;
        mesh.receiveShadow = !data.faintRings;
        tiltGroup.add(mesh);
        ringMeshes.push(mesh);
      });
      group.userData.ringMeshes = ringMeshes;
      group.userData.ringMesh = data.faintRings ? ringMeshes[0] : ringMeshes[1];
      if (!data.faintRings) {
        loadTexture(textureUrl("saturn_ring_alpha.png"), ringAlphaFallback, (texture) => {
          ringMeshes[1].material.alphaMap = texture;
          ringMeshes[1].material.needsUpdate = true;
        }, true);
      }
    }
  });

  // --- Main asteroid belt (instanced, quality-scaled) -----------------------
  const asteroidBelt = (() => {
    const geometry = new THREE.IcosahedronGeometry(0.055, 0);
    const material = new THREE.MeshStandardMaterial({
      color: 0xffffff, vertexColors: true, roughness: 1, metalness: 0
    });
    const belt = new THREE.InstancedMesh(geometry, material, qualityProfiles.high.asteroids);
    belt.instanceMatrix.setUsage(THREE.StaticDrawUsage);
    belt.frustumCulled = false;
    const beltRand = mulberry32(47117);
    const dummy = new THREE.Object3D();
    const color = new THREE.Color();
    for (let i = 0; i < qualityProfiles.high.asteroids; i += 1) {
      const angle = beltRand() * Math.PI * 2;
      let radius = 14.2 + Math.pow(beltRand(), 0.8) * 3.7;
      if (Math.abs(radius - 15.9) < 0.18) radius += 0.32;
      if (Math.abs(radius - 17.0) < 0.13) radius -= 0.24;
      dummy.position.set(
        Math.cos(angle) * radius,
        (beltRand() - 0.5) * 1.15,
        Math.sin(angle) * radius
      );
      dummy.rotation.set(beltRand() * Math.PI, beltRand() * Math.PI, beltRand() * Math.PI);
      const scale = 0.35 + Math.pow(beltRand(), 3) * 1.7;
      dummy.scale.set(
        scale * (0.7 + beltRand() * 0.6),
        scale * (0.6 + beltRand() * 0.7),
        scale * (0.8 + beltRand() * 0.5)
      );
      dummy.updateMatrix();
      belt.setMatrixAt(i, dummy.matrix);
      const tone = 0.42 + beltRand() * 0.42;
      color.setRGB(tone * 0.96, tone * 0.89, tone * 0.78);
      belt.setColorAt(i, color);
    }
    belt.instanceMatrix.needsUpdate = true;
    if (belt.instanceColor) belt.instanceColor.needsUpdate = true;
    return belt;
  })();
  solarSystem.add(asteroidBelt);

  // --- Orbital paths --------------------------------------------------------
  const orbitPaths = new THREE.Group();
  scene.add(orbitPaths);
  bodyData.forEach((data, index) => {
    const points = [];
    for (let i = 0; i <= 180; i += 1) {
      const a = (i / 180) * Math.PI * 2;
      points.push(new THREE.Vector3(Math.cos(a) * data.orbit, 0, Math.sin(a) * data.orbit));
    }
    const line = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(points),
      new THREE.LineBasicMaterial({
        color: index === 2 ? 0x6db8ff : 0x42618f,
        transparent: true, opacity: index === 2 ? 0.32 : 0.2,
        depthWrite: false, blending: THREE.AdditiveBlending, fog: false
      })
    );
    orbitPaths.add(line);
  });
  orbitPaths.visible = false;

  // --- DOM labels -----------------------------------------------------------
  let labelLayer = document.getElementById("worldLabels");
  if (!labelLayer && overlay) {
    labelLayer = document.createElement("div");
    labelLayer.className = "world-labels";
    labelLayer.id = "worldLabels";
    labelLayer.setAttribute("aria-hidden", "true");
    overlay.appendChild(labelLayer);
  }
  function createLabel(text, color) {
    if (!labelLayer) return null;
    const el = document.createElement("div");
    el.className = "world-label";
    el.textContent = text;
    el.style.setProperty("--label-color", `#${color.toString(16).padStart(6, "0")}`);
    labelLayer.appendChild(el);
    return el;
  }
  const sunLabel = createLabel(t("planetSun", "Sun"), 0xffb347);
  bodies.forEach((body) => {
    body.userData.label = createLabel(t(body.userData.data.nameKey, body.userData.data.id), body.userData.data.color);
  });

  // --- Selection indicator --------------------------------------------------
  const selection = new THREE.Group();
  selection.visible = false;
  scene.add(selection);
  const selectMat = new THREE.MeshBasicMaterial({
    color: 0xbfe9ff, transparent: true, opacity: 0.78,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false
  });
  [1, 1.13].forEach((r, i) => {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.012, 6, 96), selectMat);
    ring.rotation.x = i ? 0.35 : 1.25;
    ring.rotation.y = i ? 0.8 : 0;
    ring.userData.spin = i ? -0.012 : 0.016;
    selection.add(ring);
  });
  for (let i = 0; i < 4; i += 1) {
    const marker = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.012, 0.012), selectMat);
    const a = (i / 4) * Math.PI * 2;
    marker.position.set(Math.cos(a) * 1.28, 0, Math.sin(a) * 1.28);
    marker.rotation.y = -a;
    selection.add(marker);
  }

  // --- Custom bloom composer (vendored r149 has no add-ons) -----------------
  let composer = null;
  try {
    const rtOptions = {
      minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat, type: THREE.UnsignedByteType,
      depthBuffer: true, stencilBuffer: false
    };
    const rtScene = new THREE.WebGLRenderTarget(1, 1, rtOptions);
    rtScene.texture.encoding = THREE.sRGBEncoding;
    const rtBright = new THREE.WebGLRenderTarget(1, 1, Object.assign({}, rtOptions, { depthBuffer: false }));
    const rtBlurA = new THREE.WebGLRenderTarget(1, 1, Object.assign({}, rtOptions, { depthBuffer: false }));
    const rtBlurB = new THREE.WebGLRenderTarget(1, 1, Object.assign({}, rtOptions, { depthBuffer: false }));
    [rtBright, rtBlurA, rtBlurB].forEach((rt) => { rt.texture.encoding = THREE.sRGBEncoding; });

    const quadScene = new THREE.Scene();
    const quadCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial());
    quad.frustumCulled = false;
    quadScene.add(quad);
    const quadVS = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }";
    const brightMat = new THREE.ShaderMaterial({
      uniforms: { tDiffuse: { value: rtScene.texture }, threshold: { value: 0.72 }, softness: { value: 0.28 } },
      vertexShader: quadVS,
      fragmentShader: [
        "uniform sampler2D tDiffuse; uniform float threshold; uniform float softness; varying vec2 vUv;",
        "void main(){",
        "  vec4 c = texture2D(tDiffuse, vUv);",
        "  float l = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));",
        "  float a = smoothstep(threshold, threshold + softness, l);",
        "  gl_FragColor = vec4(c.rgb * a, 1.0);",
        "}"
      ].join("\n"),
      depthTest: false, depthWrite: false
    });
    const blurMat = new THREE.ShaderMaterial({
      uniforms: {
        tDiffuse: { value: rtBright.texture },
        direction: { value: new THREE.Vector2(1, 0) },
        resolution: { value: new THREE.Vector2(1, 1) }
      },
      vertexShader: quadVS,
      fragmentShader: [
        "uniform sampler2D tDiffuse; uniform vec2 direction; uniform vec2 resolution; varying vec2 vUv;",
        "void main(){",
        "  vec2 off = direction / resolution;",
        "  vec3 sum = texture2D(tDiffuse, vUv).rgb * 0.227027;",
        "  sum += texture2D(tDiffuse, vUv + off * 1.384615).rgb * 0.316216;",
        "  sum += texture2D(tDiffuse, vUv - off * 1.384615).rgb * 0.316216;",
        "  sum += texture2D(tDiffuse, vUv + off * 3.230769).rgb * 0.070270;",
        "  sum += texture2D(tDiffuse, vUv - off * 3.230769).rgb * 0.070270;",
        "  gl_FragColor = vec4(sum, 1.0);",
        "}"
      ].join("\n"),
      depthTest: false, depthWrite: false
    });
    const compositeMat = new THREE.ShaderMaterial({
      uniforms: {
        tDiffuse: { value: rtScene.texture }, tBloom: { value: rtBlurB.texture }, strength: { value: 0.62 }
      },
      vertexShader: quadVS,
      fragmentShader: [
        "uniform sampler2D tDiffuse; uniform sampler2D tBloom; uniform float strength; varying vec2 vUv;",
        "void main(){",
        "  vec3 base = texture2D(tDiffuse, vUv).rgb;",
        "  vec3 bloom = texture2D(tBloom, vUv).rgb;",
        "  gl_FragColor = vec4(base + bloom * strength, 1.0);",
        "}"
      ].join("\n"),
      depthTest: false, depthWrite: false
    });
    function pass(material, target) {
      quad.material = material;
      renderer.setRenderTarget(target);
      renderer.clear();
      renderer.render(quadScene, quadCamera);
    }
    composer = {
      setSize: function (w, h) {
        const scale = state.quality === "eco" ? 0.35 : 0.5;
        const bw = Math.max(2, Math.floor(w * scale));
        const bh = Math.max(2, Math.floor(h * scale));
        rtScene.setSize(w, h);
        rtBright.setSize(bw, bh);
        rtBlurA.setSize(bw, bh);
        rtBlurB.setSize(bw, bh);
        blurMat.uniforms.resolution.value.set(bw, bh);
      },
      render: function () {
        renderer.setRenderTarget(rtScene);
        renderer.clear();
        renderer.render(scene, camera);
        pass(brightMat, rtBright);
        blurMat.uniforms.tDiffuse.value = rtBright.texture;
        blurMat.uniforms.direction.value.set(1, 0);
        pass(blurMat, rtBlurA);
        blurMat.uniforms.tDiffuse.value = rtBlurA.texture;
        blurMat.uniforms.direction.value.set(0, 1);
        pass(blurMat, rtBlurB);
        compositeMat.uniforms.tDiffuse.value = rtScene.texture;
        compositeMat.uniforms.tBloom.value = rtBlurB.texture;
        pass(compositeMat, null);
        renderer.setRenderTarget(null);
      },
      dispose: function () {
        [rtScene, rtBright, rtBlurA, rtBlurB].forEach((rt) => rt.dispose());
        [brightMat, blurMat, compositeMat, quad.material].forEach((m) => m.dispose());
        quad.geometry.dispose();
      }
    };
  } catch (e) {
    composer = null;
    state.bloomSupported = false;
    state.bloom = false;
  }

  // --- Camera & interaction -------------------------------------------------
  const defaultRadius = isSmall ? 58 : 50;
  const orbit = { theta: 0.65, phi: 1.12, radius: defaultRadius };
  const desiredOrbit = { theta: 0.65, phi: 1.12, radius: defaultRadius };
  const currentTarget = new THREE.Vector3(0, 0, 0);
  const desiredTarget = new THREE.Vector3(0, 0, 0);
  const pointer = { x: 2, y: 2 };
  const raycaster = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  const scratchVec3 = new THREE.Vector3();
  const scratchVec2 = new THREE.Vector2();
  const activePointers = new Map();
  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  let moved = false;
  let pinchDistance = 0;
  let hovered = null;
  let running = true;
  let simTime = 0;

  function formatWithUnit(value, unitKey, fallbackUnit) {
    return `${numberFormat.format(value)} ${t(unitKey, fallbackUnit)}`;
  }

  function showPanel(which) {
    if (info.panel) info.panel.hidden = which !== "planet";
    if (sunInfo.panel) sunInfo.panel.hidden = which !== "sun";
  }

  function showInfo(data) {
    if (!info.title) return;
    showPanel("planet");
    const setText = (node, text) => { if (node) node.textContent = text; };
    if (data) {
      setText(info.tier, t(data.tierKey, data.tier));
      setText(info.title, t(data.nameKey, data.id));
      setText(info.desc, t(data.descKey, data.description));
      setText(info.diameter, `${formatWithUnit(data.diameter, "kilometresShort", "km")}`);
      setText(info.distance, `${formatWithUnit(data.distance, data.distanceUnit, "million km")} · ${numberFormat.format(data.au)} ${t("au", "AU")}`);
      setText(info.period, formatWithUnit(data.period, data.periodUnit, data.periodUnit));
      setText(info.moons, numberFormat.format(data.moons));
      setText(info.temperature, `${numberFormat.format(data.temp)} ${t("degreesC", "°C")}`);
      setText(info.mass, `${numberFormat.format(data.mass)} ${t("earthMassUnit", "M⊕")}`);
      setText(info.gravity, `${numberFormat.format(data.gravity)} ${t("metresPerSecondSquared", "m/s²")}`);
      setText(info.day, `${numberFormat.format(data.day)} ${t("hoursShort", "h")}`);
      setText(info.tilt, `${numberFormat.format(data.tiltDeg)}°`);
      setText(info.composition, t(data.compositionKey, data.composition));
      setText(info.moonsDetail, t(data.moonsDetailKey, data.moonsDetail));
      setText(info.exploration, t(data.explorationKey, data.exploration));
      setText(info.discovery, t(data.discoveryKey, data.discovery));
      setText(info.fact, t(data.factKey, data.fact));
    } else {
      setText(info.tier, t("worldPlanetTier", "CELESTIAL BODY"));
      setText(info.title, t("planetSun", "Sun"));
      setText(info.desc, t("planetInspectHint", "Click a planet to reveal its scientific profile. Drag to orbit the camera."));
      ["diameter", "distance", "period", "moons", "temperature"].forEach((key) => setText(info[key], "—"));
      infoDetailKeys.forEach((key) => setText(info[key], "—"));
    }
  }

  function showSunInfo() {
    if (!sunInfo.title) return;
    showPanel("sun");
    const setText = (node, text) => { if (node) node.textContent = text; };
    setText(sunInfo.tier, t(sunData.tierKey, sunData.tier));
    setText(sunInfo.title, t(sunData.nameKey, sunData.id));
    setText(sunInfo.desc, t(sunData.descKey, sunData.description));
    setText(sunInfo.type, t(sunData.typeKey, sunData.type));
    setText(sunInfo.diameter, t(sunData.diameterKey, sunData.diameter));
    setText(sunInfo.mass, t(sunData.massKey, sunData.mass));
    setText(sunInfo.gravity, t(sunData.gravityKey, sunData.gravity));
    setText(sunInfo.photosphere, t(sunData.photosphereKey, sunData.photosphere));
    setText(sunInfo.core, t(sunData.coreKey, sunData.core));
    setText(sunInfo.age, t(sunData.ageKey, sunData.age));
    setText(sunInfo.composition, t(sunData.compositionKey, sunData.composition));
    setText(sunInfo.lightTime, t(sunData.lightTimeKey, sunData.lightTime));
    setText(sunInfo.importance, t(sunData.importanceKey, sunData.importance));
    setText(sunInfo.structure, t(sunData.structureKey, sunData.structure));
    setText(sunInfo.energy, t(sunData.energyKey, sunData.energy));
    setText(sunInfo.facts, t(sunData.factsKey, sunData.facts));
    setText(sunInfo.missions, t(sunData.missionsKey, sunData.missions));
    setText(sunInfo.fact, t(sunData.factKey, sunData.fact));
  }

  function syncDataAttributes() {
    canvas.dataset.novaMode = state.mode;
    canvas.dataset.novaEnvironment = state.environment;
    canvas.dataset.novaQuality = state.quality;
    canvas.dataset.novaSelected = isSunSelected()
      ? "sun"
      : hasPlanetSelection() ? bodies[state.selectedIndex].userData.data.id : "";
    canvas.dataset.novaPaused = String(state.paused);
    canvas.dataset.novaRotate = String(state.rotateSelected);
    canvas.dataset.novaGravity = String(state.gravity);
    canvas.dataset.novaBloom = String(state.bloom && state.bloomSupported);
    canvas.dataset.novaLabels = String(state.labels);
    canvas.dataset.novaSpeed = String(state.speed);
  }

  function updateObjectHud() {
    if (!hud.objects) return;
    const profile = qualityProfiles[state.quality];
    hud.objects.textContent = state.mode === "field"
      ? (profile.stars + profile.dust).toLocaleString()
      : String(bodyData.length + 1);
  }

  function applyQuality(level, manual) {
    state.quality = level;
    if (manual) state.autoQuality = false;
    const profile = qualityProfiles[level];
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, profile.cap));
    stars.count = profile.stars;
    dustGeo.setDrawRange(0, profile.dust);
    asteroidBelt.count = profile.asteroids;
    renderer.shadowMap.enabled = profile.shadows;
    renderer.shadowMap.needsUpdate = true;
    try {
      shadowLight.shadow.mapSize.set(profile.shadowSize, profile.shadowSize);
      if (shadowLight.shadow.map) {
        shadowLight.shadow.map.dispose();
        shadowLight.shadow.map = null;
      }
    } catch (e) {
      /* shadow map may not exist yet */
    }
    if (state.bloomSupported) state.bloom = profile.bloom;
    syncBloomButton();
    if (composer) composer.setSize(canvas.clientWidth || window.innerWidth, canvas.clientHeight || window.innerHeight);

    const qualityBtn = document.getElementById("worldQuality");
    if (qualityBtn) {
      const eco = level === "eco";
      qualityBtn.textContent = eco ? t("ecoOn", "Eco mode: on") : t("ecoOff", "Eco mode: off");
      qualityBtn.classList.toggle("is-active", eco);
      qualityBtn.setAttribute("aria-pressed", String(eco));
    }
    if (hud.quality) {
      hud.quality.textContent = level === "eco"
        ? t("qualityEco", "Eco")
        : level === "balanced" ? t("qualityBalanced", "Balanced") : t("qualityHigh", "High");
    }
    updateObjectHud();
    syncDataAttributes();
    resize();
  }

  function refreshViewportProfile() {
    const nextSmall = window.matchMedia("(max-width: 640px)").matches;
    const nextTouch = window.matchMedia("(pointer: coarse)").matches;
    if (nextSmall === isSmall && nextTouch === isTouch) return;

    isSmall = nextSmall;
    isTouch = nextTouch;

    qualityProfiles.high = {
      ...qualityProfiles.high,
      cap: isSmall ? 1.25 : 1.75,
      stars: Math.min(instanceLimits.stars, isSmall ? 2600 : 5200),
      dust: Math.min(instanceLimits.dust, isSmall ? 700 : 1500),
      asteroids: Math.min(instanceLimits.asteroids, isSmall ? 360 : 1100),
    };
    qualityProfiles.balanced = {
      ...qualityProfiles.balanced,
      cap: isSmall ? 1.1 : 1.4,
      stars: Math.min(instanceLimits.stars, isSmall ? 1600 : 3200),
      dust: Math.min(instanceLimits.dust, isSmall ? 450 : 900),
      asteroids: Math.min(instanceLimits.asteroids, isSmall ? 200 : 620),
    };
    qualityProfiles.eco = {
      ...qualityProfiles.eco,
      stars: Math.min(instanceLimits.stars, isSmall ? 700 : 1400),
      dust: Math.min(instanceLimits.dust, isSmall ? 200 : 400),
      asteroids: Math.min(instanceLimits.asteroids, isSmall ? 90 : 240),
    };

    if (state.autoQuality) applyQuality(state.quality, false);
  }

  function selectBody(index, focus) {
    const group = bodies[index];
    if (!group) return;
    state.selectedIndex = index;
    state.focusIndex = index;
    hovered = group.userData.pickTargets[0] || null;
    if (focus !== false) {
      group.getWorldPosition(desiredTarget);
      const sunward = desiredTarget.clone();
      if (sunward.lengthSq() > 0.001) {
        sunward.normalize();
        desiredOrbit.theta = Math.atan2(-sunward.x, -sunward.z);
      }
      desiredOrbit.radius = clamp(group.userData.data.size * 9 + 3, 5, 18);
    }
    showInfo(group.userData.data);
    selection.visible = true;
    const select = document.getElementById("worldPlanet");
    if (select) select.value = group.userData.data.id;
    syncDataAttributes();
  }

  function selectSun(focus) {
    state.selectedIndex = SUN_INDEX;
    state.focusIndex = SUN_INDEX;
    hovered = sunMesh;
    if (focus !== false) {
      sunGroup.getWorldPosition(desiredTarget);
      desiredOrbit.theta = 0.65;
      desiredOrbit.phi = 1.05;
      desiredOrbit.radius = 12;
    }
    showSunInfo();
    selection.visible = true;
    const select = document.getElementById("worldPlanet");
    if (select) select.value = "sun";
    syncDataAttributes();
  }

  // Preserved QA/test hook from the original abstract World.
  function focusArtifact(index) {
    if (index === SUN_INDEX) {
      selectSun(true);
      return;
    }
    if (index < 0 || index >= bodies.length) return;
    selectBody(index, true);
  }

  function selectPlanet(id) {
    if (id === sunData.id) {
      selectSun(true);
      return SUN_INDEX;
    }
    const index = bodies.findIndex((body) => body.userData.data.id === id);
    if (index >= 0) selectBody(index, true);
    return index;
  }

  function clearSelection() {
    state.selectedIndex = -1;
    state.focusIndex = -1;
    hovered = null;
    desiredTarget.set(0, 0, 0);
    desiredOrbit.radius = state.mode === "field" ? 30 : defaultRadius;
    showInfo(null);
    selection.visible = false;
    const select = document.getElementById("worldPlanet");
    if (select) select.value = "";
    syncDataAttributes();
  }

  function updatePointer(event) {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
  }

  function distanceBetweenPointers() {
    const points = [...activePointers.values()];
    if (points.length < 2) return 0;
    return Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y);
  }

  on(canvas, "pointerenter", () => { state.pointerOverCanvas = true; });
  on(canvas, "pointerleave", () => {
    state.pointerOverCanvas = false;
    if (!dragging && hovered) {
      hovered = null;
      state.hoveredIndex = -1;
      canvas.style.cursor = "grab";
      if (state.selectedIndex === -1) showInfo(null);
    }
  });

  on(canvas, "pointerdown", (event) => {
    canvas.focus({ preventScroll: true });
    activePointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (canvas.setPointerCapture) {
      try { canvas.setPointerCapture(event.pointerId); } catch (e) { /* synthetic pointers */ }
    }
    updatePointer(event);
    if (activePointers.size === 1) {
      dragging = true;
      moved = false;
      lastX = event.clientX;
      lastY = event.clientY;
    } else {
      dragging = false;
      pinchDistance = distanceBetweenPointers();
    }
  });

  on(canvas, "pointermove", (event) => {
    if (activePointers.has(event.pointerId)) {
      activePointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    }
    updatePointer(event);
    if (activePointers.size >= 2) {
      const distance = distanceBetweenPointers();
      if (pinchDistance > 0 && distance > 0) {
        desiredOrbit.radius = clamp(desiredOrbit.radius * (pinchDistance / distance), 3, 140);
      }
      pinchDistance = distance;
      moved = true;
      return;
    }
    if (dragging) {
      const dx = event.clientX - lastX;
      const dy = event.clientY - lastY;
      if (Math.abs(dx) + Math.abs(dy) > 2) moved = true;
      desiredOrbit.theta -= dx * 0.005;
      desiredOrbit.phi = clamp(desiredOrbit.phi - dy * 0.004, 0.12, 2.9);
      lastX = event.clientX;
      lastY = event.clientY;
    }
  });

  function endPointer(event) {
    activePointers.delete(event.pointerId);
    if (canvas.hasPointerCapture && canvas.hasPointerCapture(event.pointerId)) {
      canvas.releasePointerCapture(event.pointerId);
    }
    if (activePointers.size >= 2) {
      pinchDistance = distanceBetweenPointers();
      dragging = false;
    } else {
      pinchDistance = 0;
      if (activePointers.size === 1) {
        const remaining = [...activePointers.values()][0];
        lastX = remaining.x;
        lastY = remaining.y;
        dragging = true;
      } else {
        dragging = false;
      }
    }
  }
  on(canvas, "pointerup", endPointer);
  on(canvas, "pointercancel", endPointer);

  on(canvas, "wheel", (event) => {
    event.preventDefault();
    const delta = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaY;
    desiredOrbit.radius = clamp(desiredOrbit.radius + delta * 0.018, 3, 140);
  }, { passive: false });

  function togglePause() {
    state.paused = !state.paused;
    const btn = document.getElementById("worldPlay");
    if (btn) {
      btn.textContent = state.paused ? t("resume", "Resume") : t("pause", "Pause");
      btn.setAttribute("aria-pressed", String(state.paused));
      btn.classList.toggle("is-active", state.paused);
    }
    syncDataAttributes();
  }

  function toggleRotate() {
    if (state.selectedIndex === -1) selectBody(2, true);
    state.rotateSelected = !state.rotateSelected;
    const btn = document.getElementById("worldRotate");
    if (btn) {
      btn.textContent = state.rotateSelected ? t("stopRotation", "Stop rotation") : t("rotateObject", "Rotate object");
      btn.setAttribute("aria-pressed", String(state.rotateSelected));
      btn.classList.toggle("is-active", state.rotateSelected);
    }
    syncDataAttributes();
  }

  function toggleGravity() {
    state.gravity = !state.gravity;
    orbitPaths.visible = state.gravity || state.mode === "orbit";
    const btn = document.getElementById("worldGravity");
    if (btn) {
      btn.textContent = state.gravity ? t("orbitPathsOn", "Orbit paths: on") : t("orbitPathsOff", "Orbit paths: off");
      btn.setAttribute("aria-pressed", String(state.gravity));
      btn.classList.toggle("is-active", state.gravity);
    }
    syncDataAttributes();
  }

  function syncBloomButton() {
    const btn = document.getElementById("worldBloom");
    if (!btn) return;
    if (!state.bloomSupported) {
      btn.disabled = true;
      btn.textContent = t("bloomUnavailable", "Bloom: unavailable");
      btn.title = t("bloomUnavailableHint", "Post-processing is unavailable on this device");
      btn.style.opacity = "0.45";
      btn.style.cursor = "not-allowed";
      btn.setAttribute("aria-pressed", "false");
      btn.classList.remove("is-active");
      return;
    }
    btn.disabled = false;
    btn.title = "";
    btn.style.opacity = "";
    btn.style.cursor = "";
    btn.textContent = state.bloom ? t("bloomOn", "Bloom: on") : t("bloomOff", "Bloom: off");
    btn.setAttribute("aria-pressed", String(state.bloom));
    btn.classList.toggle("is-active", state.bloom);
  }

  function toggleBloom() {
    if (!state.bloomSupported || !composer) return;
    state.bloom = !state.bloom;
    syncBloomButton();
    syncDataAttributes();
  }

  function toggleLabels() {
    state.labels = !state.labels;
    const btn = document.getElementById("worldLabelsToggle");
    if (btn) {
      btn.textContent = state.labels ? t("labelsOn", "Labels: on") : t("labelsOff", "Labels: off");
      btn.setAttribute("aria-pressed", String(state.labels));
      btn.classList.toggle("is-active", state.labels);
    }
    if (labelLayer) labelLayer.style.display = state.labels ? "" : "none";
    syncDataAttributes();
  }

  on(canvas, "keydown", (event) => {
    const step = event.shiftKey ? 0.24 : 0.12;
    let handled = true;
    switch (event.key) {
      case "ArrowLeft": desiredOrbit.theta -= step; break;
      case "ArrowRight": desiredOrbit.theta += step; break;
      case "ArrowUp": desiredOrbit.phi = clamp(desiredOrbit.phi + step, 0.12, 2.9); break;
      case "ArrowDown": desiredOrbit.phi = clamp(desiredOrbit.phi - step, 0.12, 2.9); break;
      case "+":
      case "=": desiredOrbit.radius = clamp(desiredOrbit.radius - 2.5, 3, 140); break;
      case "-":
      case "_": desiredOrbit.radius = clamp(desiredOrbit.radius + 2.5, 3, 140); break;
      case "Enter": focusArtifact(isSunSelected() ? 0 : (state.selectedIndex + 1) % bodies.length); break;
      case "f":
      case "F":
        if (isSunSelected()) selectSun(true);
        else if (hasPlanetSelection()) selectBody(state.selectedIndex, true);
        else selectBody(2, true);
        break;
      case "r":
      case "R": toggleRotate(); break;
      case "l":
      case "L": toggleLabels(); break;
      case " ": togglePause(); break;
      case "Escape": clearSelection(); break;
      default: handled = false;
    }
    if (handled) event.preventDefault();
  });

  function pickAtPointer() {
    raycaster.setFromCamera(scratchVec2.set(pointer.x, pointer.y), camera);
    const hits = raycaster.intersectObjects(pickTargets, false);
    return hits.length ? hits[0].object : null;
  }

  on(canvas, "click", (event) => {
    if (moved) return;
    updatePointer(event);
    const hit = pickAtPointer();
    if (!hit || !hit.userData.owner) return;
    const index = hit.userData.owner.userData.index;
    if (index >= 0) {
      selectBody(index, true);
    } else {
      selectSun(true);
    }
  });

  // --- Modes, environment and toolbar ---------------------------------------
  function setMode(next) {
    state.mode = next;
    document.querySelectorAll("[data-scene]").forEach((btn) => {
      const active = btn.dataset.scene === next;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", String(active));
    });
    const field = next === "field";
    solarSystem.visible = !field;
    orbitPaths.visible = !field && (next === "orbit" || state.gravity);
    nebulaGroup.visible = !field || state.environment === "nebula";
    observatory.visible = !field && state.environment === "observatory";
    dustMat.opacity = field ? 0.9 : 0.46;
    dustMat.size = field ? 0.085 : 0.06;
    starMaterial.opacity = field ? 1 : 0.95;
    if (field) {
      clearSelection();
      desiredOrbit.radius = 30;
    } else if (next === "orbit") {
      desiredOrbit.phi = 0.55;
      desiredOrbit.radius = isSmall ? 68 : 58;
      desiredTarget.set(0, 0, 0);
    } else {
      desiredOrbit.radius = defaultRadius;
      desiredOrbit.phi = 1.12;
      desiredTarget.set(0, 0, 0);
    }
    selection.visible = !field && hasSelection();
    if (info.panel) info.panel.classList.toggle("is-dimmed", field);
    if (sunInfo.panel) sunInfo.panel.classList.toggle("is-dimmed", field);
    if (labelLayer) labelLayer.style.opacity = field ? "0" : "1";
    if (hud.mode) {
      hud.mode.textContent = next === "orbit"
        ? t("orbitView", "Orbit View")
        : field ? t("starField", "Star Field")
          : (isTouch ? t("touch", "Touch") : t("desktop", "Desktop"));
    }
    updateObjectHud();
    syncDataAttributes();
  }
  document.querySelectorAll("[data-scene]").forEach((btn) => {
    on(btn, "click", () => setMode(btn.dataset.scene));
  });

  const resetBtn = document.getElementById("worldReset");
  if (resetBtn) on(resetBtn, "click", () => {
    desiredOrbit.theta = 0.65;
    desiredOrbit.phi = 1.12;
    desiredOrbit.radius = defaultRadius;
    clearSelection();
    setMode("nexus");
  });

  const qualityBtn = document.getElementById("worldQuality");
  if (qualityBtn) on(qualityBtn, "click", () => {
    applyQuality(state.quality === "eco" ? "high" : "eco", true);
  });

  const envSelect = document.getElementById("worldEnvironment");
  if (envSelect) on(envSelect, "change", () => setEnvironment(envSelect.value));

  const playBtn = document.getElementById("worldPlay");
  if (playBtn) on(playBtn, "click", togglePause);
  const rotateBtn = document.getElementById("worldRotate");
  if (rotateBtn) on(rotateBtn, "click", toggleRotate);
  const gravityBtn = document.getElementById("worldGravity");
  if (gravityBtn) {
    gravityBtn.textContent = t("orbitPathsOff", "Orbit paths: off");
    on(gravityBtn, "click", toggleGravity);
  }
  const bloomBtn = document.getElementById("worldBloom");
  if (bloomBtn) {
    syncBloomButton();
    if (state.bloomSupported) on(bloomBtn, "click", toggleBloom);
  }
  const labelsBtn = document.getElementById("worldLabelsToggle");
  if (labelsBtn) on(labelsBtn, "click", toggleLabels);
  const focusBtn = document.getElementById("worldFocus");
  if (focusBtn) on(focusBtn, "click", () => {
    if (state.selectedIndex === -1) selectBody(2, true);
    else if (isSunSelected()) selectSun(true);
    else selectBody(state.selectedIndex, true);
  });
  const planetSelect = document.getElementById("worldPlanet");
  if (planetSelect) on(planetSelect, "change", () => {
    if (planetSelect.value === sunData.id) {
      selectSun(true);
      return;
    }
    const index = bodies.findIndex((body) => body.userData.data.id === planetSelect.value);
    if (index >= 0) selectBody(index, true);
  });
  const speedInput = document.getElementById("worldSpeed");
  const speedValue = document.getElementById("worldSpeedValue");
  if (speedInput) on(speedInput, "input", () => {
    state.speed = clamp(parseFloat(speedInput.value) || 1, 0.1, 5);
    speedInput.setAttribute("aria-valuenow", String(state.speed));
    if (speedValue) speedValue.textContent = `${new Intl.NumberFormat(lang, { maximumFractionDigits: 1 }).format(state.speed)}×`;
    syncDataAttributes();
  });

  function setEnvironment(env) {
    state.environment = env;
    const configs = {
      space: { bg: 0x00030a, fog: 0x00030a, density: 0.0018, exposure: 0.95, ambient: 0.38, hemi: 0.24, nebula: 0.34, stars: 0.95, obs: false },
      nebula: { bg: 0x050218, fog: 0x0b0524, density: 0.003, exposure: 0.98, ambient: 0.44, hemi: 0.28, nebula: 0.72, stars: 0.82, obs: false },
      observatory: { bg: 0x020814, fog: 0x020814, density: 0.0012, exposure: 0.92, ambient: 0.5, hemi: 0.34, nebula: 0.08, stars: 0.45, obs: true }
    };
    const cfg = configs[env] || configs.space;
    scene.background.set(cfg.bg);
    scene.fog.color.set(cfg.fog);
    scene.fog.density = cfg.density;
    renderer.toneMappingExposure = cfg.exposure;
    ambient.intensity = cfg.ambient;
    hemi.intensity = cfg.hemi;
    nebulaGroup.visible = state.mode === "field" ? env === "nebula" : env !== "observatory";
    nebulaGroup.children.forEach((cloud) => { cloud.material.opacity = cfg.nebula; });
    starMaterial.opacity = state.mode === "field" ? Math.min(1, cfg.stars + 0.15) : cfg.stars;
    observatory.visible = cfg.obs && state.mode !== "field";
    syncDataAttributes();
  }

  // --- Resize & loop --------------------------------------------------------
  function resize() {
    const parent = canvas.parentElement;
    const width = parent ? parent.clientWidth : window.innerWidth;
    const height = parent ? parent.clientHeight : window.innerHeight;
    if (!width || !height) return;
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    if (composer) composer.setSize(width, height);
  }
  let resizeObserver = null;
  let profileTimer = 0;
  on(window, "resize", resize);
  on(window, "resize", () => {
    window.clearTimeout(profileTimer);
    profileTimer = window.setTimeout(refreshViewportProfile, 200);
  });
  if ("ResizeObserver" in window) {
    resizeObserver = new ResizeObserver(resize);
    resizeObserver.observe(canvas.parentElement || document.body);
  }
  applyQuality("high", false);
  setEnvironment("space");
  setMode("nexus");
  resize();
  if (speedInput) {
    speedInput.value = String(state.speed);
    speedInput.setAttribute("aria-valuenow", String(state.speed));
    if (speedValue) {
      speedValue.textContent = `${new Intl.NumberFormat(lang, { maximumFractionDigits: 1 }).format(state.speed)}×`;
    }
  }

  const clock = new THREE.Clock();

  on(document, "visibilitychange", () => {
    running = !document.hidden;
    if (running) clock.getDelta();
  });
  on(canvas, "webglcontextlost", (event) => {
    event.preventDefault();
    running = false;
    showFallback();
  });

  let frames = 0;
  let fpsWindowStart = performance.now();
  let lowFpsWindows = 0;
  let startedAt = performance.now();

  function updateHoverFromPointer() {
    if (dragging || activePointers.size > 0 || !state.pointerOverCanvas || !solarSystem.visible) return;
    const next = pickAtPointer();
    if (next !== hovered) {
      hovered = next;
      const owner = next ? next.userData.owner : null;
      state.hoveredIndex = owner && owner.userData.index >= 0 ? owner.userData.index : -1;
      canvas.style.cursor = hovered ? "pointer" : "grab";
      if (hovered && state.selectedIndex === -1) {
        if (owner.userData.index >= 0) showInfo(owner.userData.data);
        else showSunInfo();
      }
    }
  }

  function updateLabels() {
    if (!state.labels || !labelLayer || state.mode === "field") return;
    const width = canvas.clientWidth || window.innerWidth;
    const height = canvas.clientHeight || window.innerHeight;
    function place(el, position, distance) {
      if (!el) return;
      scratchVec3.copy(position).project(camera);
      const visible = scratchVec3.z > -1 && scratchVec3.z < 1 && distance < 220;
      if (!visible) {
        el.style.opacity = "0";
        return;
      }
      const x = (scratchVec3.x * 0.5 + 0.5) * width;
      const y = (-scratchVec3.y * 0.5 + 0.5) * height;
      el.style.transform = `translate(-50%, -50%) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      el.style.opacity = String(clamp(1.15 - distance / 190, 0.25, 1));
    }
    const sunPos = sunGroup.getWorldPosition(new THREE.Vector3());
    place(sunLabel, sunPos, camera.position.distanceTo(sunPos));
    if (sunLabel) sunLabel.classList.toggle("is-selected", isSunSelected());
    bodies.forEach((body) => {
      const pos = body.getWorldPosition(new THREE.Vector3());
      place(body.userData.label, pos, camera.position.distanceTo(pos));
      if (body.userData.label) {
        body.userData.label.classList.toggle("is-selected", body.userData.index === state.selectedIndex);
      }
    });
  }

  function updateSunShadow(dt) {
    let targetPos;
    if (hasPlanetSelection() && bodies[state.selectedIndex]) {
      targetPos = bodies[state.selectedIndex].getWorldPosition(new THREE.Vector3());
    } else {
      targetPos = new THREE.Vector3(0, 0, 0);
    }
    const dir = targetPos.clone();
    if (dir.lengthSq() < 0.001) dir.set(-1, 0, 0.25);
    dir.normalize();
    shadowLight.position.copy(targetPos).addScaledVector(dir, -42).add(new THREE.Vector3(0, 4, 0));
    shadowLight.target.position.copy(targetPos);
    shadowLight.target.updateMatrixWorld();
    if (state.selectedIndex === -1 && dt > 0) {
      shadowLight.position.set(-42 + Math.sin(simTime * 0.05) * 6, 8, 18 + Math.cos(simTime * 0.05) * 6);
    }
  }

  function renderFrame() {
    if (state.bloom && composer) composer.render();
    else {
      renderer.setRenderTarget(null);
      renderer.clear();
      renderer.render(scene, camera);
    }
  }

  function animate() {
    if (disposed) return;
    animationFrame = requestAnimationFrame(animate);
    if (!running) return;

    const rawDelta = clock.getDelta();
    const dt = Math.min(rawDelta, 0.05);
    if (!state.paused && !reduced) simTime += dt * state.speed;
    const time = simTime;

    if (!state.paused && !reduced) {
      bodies.forEach((body, index) => {
        const data = body.userData.data;
        const angle = body.userData.angle + time * data.speed;
        body.position.set(
          Math.cos(angle) * data.orbit,
          Math.sin(angle * 1.7 + index) * 0.28,
          Math.sin(angle) * data.orbit
        );
        const spin = (body.userData.index === state.selectedIndex && state.rotateSelected ? 0.028 : 0.004) * dt * 60;
        body.userData.mesh.rotation.y += spin;
        if (body.userData.cloudsMesh) body.userData.cloudsMesh.rotation.y += spin * 1.35;
        if (body.userData.ringMeshes) {
          body.userData.ringMeshes.forEach((ring) => { ring.rotation.z += dt * 0.006; });
        } else if (body.userData.ringMesh) {
          body.userData.ringMesh.rotation.z += dt * 0.006;
        }
      });
      moonSystem.forEach((moon) => {
        const orbitCfg = moon.userData.orbit;
        const a = time * orbitCfg.speed + orbitCfg.phase;
        moon.position.set(
          Math.cos(a) * orbitCfg.radius,
          Math.sin(a + orbitCfg.phase) * orbitCfg.radius * Math.sin(orbitCfg.tilt),
          Math.sin(a) * orbitCfg.radius
        );
        moon.rotation.y += 0.012 * (orbitCfg.speed < 0 ? -1 : 1) * dt * 60;
      });
      asteroidBelt.rotation.y += dt * 0.012;
      sunMesh.rotation.y += dt * (isSunSelected() && state.rotateSelected ? 0.16 : 0.035);
      stars.rotation.y += dt * 0.002;
      dust.rotation.y += (state.mode === "field" ? 0.055 : 0.014) * dt;
    }

    if (state.focusIndex === SUN_INDEX && state.mode !== "field") {
      sunGroup.getWorldPosition(desiredTarget);
    } else if (state.focusIndex >= 0 && bodies[state.focusIndex] && state.mode !== "field") {
      bodies[state.focusIndex].getWorldPosition(desiredTarget);
    }

    desiredOrbit.theta += dt * 0.008;
    orbit.theta += (desiredOrbit.theta - orbit.theta) * 0.14;
    orbit.phi += (desiredOrbit.phi - orbit.phi) * 0.14;
    orbit.radius += (desiredOrbit.radius - orbit.radius) * 0.11;
    currentTarget.lerp(desiredTarget, 0.075);
    camera.position.set(
      currentTarget.x + orbit.radius * Math.sin(orbit.phi) * Math.sin(orbit.theta),
      currentTarget.y + orbit.radius * Math.cos(orbit.phi),
      currentTarget.z + orbit.radius * Math.sin(orbit.phi) * Math.cos(orbit.theta)
    );
    camera.lookAt(currentTarget);

    const selectedTarget = isSunSelected()
      ? sunGroup
      : hasPlanetSelection() ? bodies[state.selectedIndex] : null;
    if (selectedTarget) {
      selectedTarget.getWorldPosition(scratchVec3);
      selection.position.copy(scratchVec3);
      const wanted = isSunSelected() ? 2.1 : selectedTarget.userData.data.size * 1.75;
      selection.scale.setScalar(wanted);
      selection.visible = state.mode !== "field";
      if (!state.paused && !reduced) {
        selection.children.forEach((ring) => {
          if (ring.userData.spin) ring.rotation.z += ring.userData.spin * dt * 60;
        });
      }
    } else {
      selection.visible = false;
    }

    updateSunShadow(dt);
    updateHoverFromPointer();
    updateLabels();
    renderFrame();

    frames += 1;
    const now = performance.now();
    if (now - fpsWindowStart > 900) {
      const fps = Math.round((frames * 1000) / (now - fpsWindowStart));
      if (hud.fps) hud.fps.textContent = String(fps);
      if (state.autoQuality && now - startedAt > 4200 && fps < 45) {
        lowFpsWindows += 1;
        if (lowFpsWindows >= 2) {
          lowFpsWindows = 0;
          if (state.quality === "high") applyQuality("balanced", false);
          else if (state.quality === "balanced") applyQuality("eco", false);
        }
      } else {
        lowFpsWindows = 0;
      }
      frames = 0;
      fpsWindowStart = now;
    }
  }

  syncDataAttributes();
  window.NOVA_WORLD_DEBUG = {
    scene, camera, renderer, state, artifacts: solarSystem, solarSystem,
    bodies, bodyData, SUN_INDEX, sunGroup, sunMesh, sunData, selectSun,
    stars, dust, selection, gravityGroup: orbitPaths,
    orbitPaths, pickTargets, orbit, desiredOrbit, desiredTarget, currentTarget,
    moonSystem, asteroidBelt, observatory, nebulaGroup, keyLight: shadowLight, sunLight,
    infoSnapshot() {
      const snapshot = Object.keys(info).reduce((result, key) => {
        result[key] = info[key] ? info[key].textContent : null;
        return result;
      }, {});
      Object.keys(sunInfo).forEach((key) => {
        snapshot[`sun_${key}`] = sunInfo[key] ? sunInfo[key].textContent : null;
      });
      snapshot.activePanel = sunInfo.panel && !sunInfo.panel.hidden ? "sun" : "planet";
      return snapshot;
    },
    get texturesLoaded() { return texturesLoaded; },
    get texturesExpected() { return texturesExpected; },
    get selectedPlanet() {
      if (isSunSelected()) return sunData.id;
      return hasPlanetSelection() ? bodies[state.selectedIndex].userData.data.id : "";
    },
    focusArtifact, selectBody, selectPlanet, setMode, setEnvironment,
    updateHoverFromPointer
  };
  window.NOVA_WORLD_READY = true;
  animate();

  // --- Resource cleanup -----------------------------------------------------
  function dispose() {
    if (disposed) return;
    disposed = true;
    cancelAnimationFrame(animationFrame);
    if (resizeObserver) resizeObserver.disconnect();
    listeners.forEach(([target, type, handler, options]) => target.removeEventListener(type, handler, options));
    if (composer) composer.dispose();
    if (envTarget) envTarget.dispose();
    const geometries = new Set();
    const materials = new Set();
    const textures = new Set();
    scene.traverse((obj) => {
      if (obj.geometry) geometries.add(obj.geometry);
      if (obj.material) {
        (Array.isArray(obj.material) ? obj.material : [obj.material]).forEach((m) => {
          materials.add(m);
          ["map", "bumpMap", "roughnessMap", "normalMap", "alphaMap"].forEach((k) => {
            if (m[k]) textures.add(m[k]);
          });
        });
      }
    });
    if (labelLayer && labelLayer.parentNode) labelLayer.parentNode.removeChild(labelLayer);
    geometries.forEach((g) => g.dispose());
    materials.forEach((m) => m.dispose());
    textures.forEach((tex) => tex.dispose());
    renderer.dispose();
  }
  on(window, "beforeunload", dispose);
  window.NOVA_WORLD_DISPOSE = dispose;
})();
