/* ==========================================================================
   NOVA — UNIVERSE
   A cinematic deep-space hero: procedural volumetric nebulae and dense stars,
   a realistic Earth with natural continents, white clouds, night-side city
   lights and a layered atmosphere, plus 3D orbital rings and five holographic
   module panels. The supplied design is visual guidance only, never an asset.
   ========================================================================== */
(function () {
  "use strict";

  const canvas = document.getElementById("heroCanvas");
  if (!canvas || typeof THREE === "undefined") return;

  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reducedMotion = motionQuery.matches;

  function viewportMode() {
    const w = window.innerWidth || 1280;
    if (w <= 768) return "mobile";
    if (w <= 1024) return "tablet";
    return "desktop";
  }
  let mode = viewportMode();

  function useFallback() {
    canvas.style.display = "none";
    document.documentElement.classList.add("hero-no-webgl");
  }

  const supportsWebGL = (() => {
    try {
      const probe = document.createElement("canvas");
      return !!(window.WebGLRenderingContext &&
        (probe.getContext("webgl") || probe.getContext("webgl2") || probe.getContext("experimental-webgl")));
    } catch (error) {
      return false;
    }
  })();
  if (!supportsWebGL) {
    useFallback();
    return;
  }

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas: canvas,
      antialias: mode !== "mobile",
      alpha: true,
      powerPreference: "high-performance"
    });
  } catch (error) {
    useFallback();
    return;
  }
  renderer.setClearColor(0x000000, 0);
  if (THREE.sRGBEncoding !== undefined) renderer.outputEncoding = THREE.sRGBEncoding;
  // Filmic tone mapping keeps bright cloud/ice detail from clipping while the
  // natural texture colours retain their green/brown land and deep-blue sea.
  if (THREE.ACESFilmicToneMapping !== undefined) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.0;
  }

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
  camera.position.set(0, 0, 16);

  const universe = new THREE.Group();
  scene.add(universe);

  const disposables = [];
  function keep(resource) {
    disposables.push(resource);
    return resource;
  }

  const PALETTE = {
    dark: {
      cyan: 0x62d9ff,
      blue: 0x3f6fe6,
      violet: 0x9a5cff,
      accent: "#62d9ff"
    },
    light: {
      cyan: 0x1596bd,
      blue: 0x2f52c4,
      violet: 0x8f3fc9,
      accent: "#1596bd"
    }
  };

  // The Earth stays the focal point, but is deliberately restrained so the
  // orbit and every module card keep their own breathing room in the column.
  const SCENE_W = 7.2;
  const SCENE_H = 5.2;
  const PLANET_R = 1.90;
  // Composition is tuned per breakpoint rather than sharing one stacked scale.
  const DESKTOP_COMPOSITION_SCALE = 1.10;
  const TABLET_COMPOSITION_SCALE = 1.06;
  const MOBILE_COMPOSITION_SCALE = 1.02;
  // The outer orbit extends slightly past the scene box vertically, so stacked
  // layouts must reserve its real height rather than the scene half.
  const OUTER_RING_VERTICAL_UNITS = 2.94 * Math.sqrt(
    Math.sin(0.62) * Math.sin(0.62) +
    Math.pow(Math.cos(0.44) * Math.cos(0.62), 2)
  );
  const STAR_MAX = 3200;
  const BRIGHT_STAR_MAX = 180;
  const DUST_MAX = 140;

  // Local, high-resolution Earth maps. The script-relative root keeps the
  // assets correct when Django serves the site from a prefixed static URL.
  const heroScript = document.currentScript
    || document.querySelector('script[src*="three-hero.js"]');
  const staticRoot = heroScript
    ? heroScript.src.replace(/\/js\/three-hero\.js(?:\?.*)?$/, "/")
    : "/static/";
  const textureUrl = (file) => staticRoot + "textures/planets/" + file;
  const textureLoader = new THREE.TextureLoader();
  const maxAnisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const SUN_DIR = new THREE.Vector3(0.62, 0.5, 0.6).normalize();

  function prepareTexture(texture, srgb) {
    texture.anisotropy = maxAnisotropy;
    texture.wrapS = THREE.RepeatWrapping;
    texture.wrapT = THREE.ClampToEdgeWrapping;
    if (srgb && THREE.sRGBEncoding !== undefined) texture.encoding = THREE.sRGBEncoding;
    texture.needsUpdate = true;
    return texture;
  }

  function solidTexture(r, g, b) {
    const texture = new THREE.DataTexture(
      new Uint8Array([r, g, b, 255]), 1, 1, THREE.RGBAFormat
    );
    texture.needsUpdate = true;
    return keep(texture);
  }

  // Oceans stay glossy, land is matte and ice sits between them. Deriving the
  // mask from the real day image keeps reflections aligned to actual coasts.
  function roughnessFromDaymap(dayTexture) {
    const image = dayTexture.image;
    if (!image || !image.width || !image.height) return null;
    const width = Math.min(1024, image.width);
    const height = Math.round(width / 2);
    const surface = document.createElement("canvas");
    surface.width = width;
    surface.height = height;
    const ctx = surface.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(image, 0, 0, width, height);
    const imageData = ctx.getImageData(0, 0, width, height);
    const data = imageData.data;
    for (let i = 0; i < data.length; i += 4) {
      const r = data[i];
      const g = data[i + 1];
      const b = data[i + 2];
      const ice = r > 168 && g > 168 && b > 168;
      const ocean = b > r * 1.08 && b > g * 1.02 && r < 135;
      const luminance = (r + g + b) / 765;
      let roughness = ocean ? 0.26 : ice ? 0.48 : 0.86;
      roughness += (luminance - 0.45) * 0.09;
      const value = Math.round(Math.max(0.18, Math.min(1, roughness)) * 255);
      data[i] = value;
      data[i + 1] = value;
      data[i + 2] = value;
      data[i + 3] = 255;
    }
    ctx.putImageData(imageData, 0, 0);
    const texture = new THREE.CanvasTexture(surface);
    texture.wrapS = THREE.RepeatWrapping;
    texture.wrapT = THREE.ClampToEdgeWrapping;
    texture.anisotropy = maxAnisotropy;
    texture.needsUpdate = true;
    return keep(texture);
  }

  // Deterministic randomness keeps the starfield and dust stable on reload.
  let seed = 20261120;
  function rand() {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  }

  // --- Canvas helpers --------------------------------------------------------
  function canvasTexture(width, height, draw, track = true) {
    const surface = document.createElement("canvas");
    surface.width = width;
    surface.height = height;
    const ctx = surface.getContext("2d");
    draw(ctx, width, height);
    const texture = new THREE.CanvasTexture(surface);
    if (THREE.sRGBEncoding !== undefined) texture.encoding = THREE.sRGBEncoding;
    texture.anisotropy = 2;
    texture.wrapS = THREE.RepeatWrapping;
    if (track) keep(texture);
    return texture;
  }

  function canvasRoundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  function iconDrawing(ctx, kind, accent) {
    ctx.save();
    ctx.strokeStyle = accent;
    ctx.fillStyle = accent;
    ctx.lineWidth = 3;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    if (kind === "ai") {
      // Recognisable microchip: pinned body, processor core and circuit traces.
      canvasRoundRect(ctx, 20, 20, 40, 40, 8);
      ctx.stroke();
      canvasRoundRect(ctx, 31, 31, 18, 18, 4);
      ctx.stroke();
      [28, 36, 44, 52].forEach(function (v) {
        ctx.beginPath();
        ctx.moveTo(v, 12); ctx.lineTo(v, 20);
        ctx.moveTo(v, 60); ctx.lineTo(v, 68);
        ctx.moveTo(12, v); ctx.lineTo(20, v);
        ctx.moveTo(60, v); ctx.lineTo(68, v);
        ctx.stroke();
      });
      ctx.fillRect(37, 37, 6, 6);
    } else if (kind === "book") {
      ctx.beginPath();
      ctx.moveTo(12, 22); ctx.quadraticCurveTo(34, 12, 40, 24);
      ctx.quadraticCurveTo(52, 12, 68, 22);
      ctx.lineTo(68, 58); ctx.quadraticCurveTo(52, 48, 40, 58);
      ctx.quadraticCurveTo(34, 48, 12, 58); ctx.closePath();
      ctx.stroke();
      ctx.beginPath(); ctx.moveTo(40, 24); ctx.lineTo(40, 58); ctx.stroke();
    } else if (kind === "cube") {
      ctx.beginPath();
      ctx.moveTo(40, 12); ctx.lineTo(66, 26); ctx.lineTo(66, 54);
      ctx.lineTo(40, 68); ctx.lineTo(14, 54); ctx.lineTo(14, 26); ctx.closePath();
      ctx.moveTo(14, 26); ctx.lineTo(40, 40); ctx.lineTo(66, 26);
      ctx.moveTo(40, 40); ctx.lineTo(40, 68);
      ctx.stroke();
    } else if (kind === "orbit") {
      ctx.beginPath(); ctx.arc(40, 40, 13, 0, Math.PI * 2); ctx.stroke();
      ctx.save();
      ctx.translate(40, 40); ctx.rotate(-0.4);
      ctx.beginPath(); ctx.ellipse(0, 0, 31, 12, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
      ctx.beginPath(); ctx.arc(69, 31, 4, 0, Math.PI * 2); ctx.fill();
    } else {
      // Code symbol for the projects module.
      ctx.beginPath();
      ctx.moveTo(29, 26); ctx.lineTo(14, 40); ctx.lineTo(29, 54);
      ctx.moveTo(51, 26); ctx.lineTo(66, 40); ctx.lineTo(51, 54);
      ctx.moveTo(45, 21); ctx.lineTo(35, 59);
      ctx.stroke();
    }
    ctx.restore();
  }

  function panelTexture(label, accent, icon, index, track = true) {
    return canvasTexture(640, 160, function (ctx, w, h) {
      ctx.clearRect(0, 0, w, h);
      canvasRoundRect(ctx, 6, 6, w - 12, h - 12, 22);
      const fill = ctx.createLinearGradient(0, 0, w, h);
      fill.addColorStop(0, "rgba(3,14,38,0.78)");
      fill.addColorStop(0.52, "rgba(9,34,72,0.58)");
      fill.addColorStop(1, "rgba(8,18,48,0.72)");
      ctx.fillStyle = fill;
      ctx.fill();

      ctx.save();
      ctx.clip();
      const sheen = ctx.createLinearGradient(0, 0, w * 0.8, h);
      sheen.addColorStop(0, "rgba(255,255,255,0.14)");
      sheen.addColorStop(0.30, "rgba(190,230,255,0.025)");
      sheen.addColorStop(1, "rgba(255,255,255,0)");
      ctx.fillStyle = sheen;
      ctx.fillRect(0, 0, w, h);

      // Fine horizontal scanlines read as holographic depth at small sizes.
      ctx.globalAlpha = 0.055;
      ctx.strokeStyle = "#bfeaff";
      ctx.lineWidth = 1;
      for (let y = 20; y < h - 10; y += 9) {
        ctx.beginPath();
        ctx.moveTo(16, y);
        ctx.lineTo(w - 16, y);
        ctx.stroke();
      }
      ctx.restore();

      canvasRoundRect(ctx, 6, 6, w - 12, h - 12, 22);
      ctx.shadowColor = accent;
      ctx.shadowBlur = 20;
      ctx.globalAlpha = 0.98;
      ctx.strokeStyle = accent;
      ctx.lineWidth = 3;
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.globalAlpha = 1;

      canvasRoundRect(ctx, 13, 13, w - 26, h - 26, 16);
      ctx.strokeStyle = "rgba(190,230,255,0.22)";
      ctx.lineWidth = 1;
      ctx.stroke();

      // Corner brackets and a glowing baseline make the cards read as precise
      // holographic instrumentation rather than flat rounded rectangles.
      ctx.globalAlpha = 0.72;
      ctx.strokeStyle = accent;
      ctx.lineWidth = 3;
      const corner = 22;
      ctx.beginPath();
      ctx.moveTo(18, 18 + corner); ctx.lineTo(18, 18); ctx.lineTo(18 + corner, 18);
      ctx.moveTo(w - 18 - corner, 18); ctx.lineTo(w - 18, 18); ctx.lineTo(w - 18, 18 + corner);
      ctx.moveTo(18, h - 18 - corner); ctx.lineTo(18, h - 18); ctx.lineTo(18 + corner, h - 18);
      ctx.moveTo(w - 18 - corner, h - 18); ctx.lineTo(w - 18, h - 18); ctx.lineTo(w - 18, h - 18 - corner);
      ctx.stroke();
      ctx.globalAlpha = 0.88;
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(30, 19); ctx.lineTo(132, 19); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(w - 132, h - 19); ctx.lineTo(w - 30, h - 19); ctx.stroke();
      ctx.globalAlpha = 1;

      ctx.save();
      ctx.translate(8, 5);
      ctx.scale(1.22, 1.22);
      iconDrawing(ctx, icon, accent);
      ctx.restore();

      // Long labels such as ENGLISH ACADEMY are fitted to the available space
      // instead of running beneath the module number and clipping at the edge.
      const labelX = 132;
      const labelMaxRight = w - 74;
      let labelSize = 54;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      while (labelSize > 26) {
        ctx.font = "600 " + labelSize + "px 'Space Grotesk', Arial, sans-serif";
        if (ctx.measureText(label).width <= labelMaxRight - labelX) break;
        labelSize -= 2;
      }
      ctx.font = "600 " + labelSize + "px 'Space Grotesk', Arial, sans-serif";
      ctx.fillStyle = "#ffffff";
      ctx.fillText(label, labelX, 62);

      ctx.fillStyle = "rgba(222,242,255,0.62)";
      ctx.font = "500 17px 'JetBrains Mono', monospace";
      ctx.fillText("NOVA / MODULE", labelX + 2, 118);

      ctx.fillStyle = accent;
      ctx.font = "500 24px 'JetBrains Mono', monospace";
      ctx.textAlign = "right";
      ctx.fillText("0" + index, w - 30, 40);
    }, track);
  }

  function starTexture() {
    return canvasTexture(64, 64, function (ctx, w, h) {
      const dot = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
      dot.addColorStop(0, "rgba(255,255,255,1)");
      dot.addColorStop(0.25, "rgba(220,245,255,0.75)");
      dot.addColorStop(1, "rgba(125,232,255,0)");
      ctx.fillStyle = dot;
      ctx.fillRect(0, 0, w, h);
    });
  }

  function glowTexture(inner, middle, outer) {
    return canvasTexture(256, 256, function (ctx, w, h) {
      const glow = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
      glow.addColorStop(0, inner);
      glow.addColorStop(0.38, middle);
      glow.addColorStop(0.72, outer);
      glow.addColorStop(1, "rgba(125,232,255,0)");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, w, h);
    });
  }

  // Real city positions mapped to an equirectangular night-light map. Small
  // deterministic satellite clusters give each metro area a natural footprint
  // instead of random glowing patches across the oceans.
  function cityLightsTexture() {
    const cities = [
      [-74.0, 40.7, 1.00], [-118.2, 34.1, 0.90], [-87.6, 41.9, 0.72], [-79.4, 43.7, 0.70],
      [-99.1, 19.4, 0.86], [-74.1, 4.7, 0.56], [-77.0, -12.0, 0.58], [-46.6, -23.5, 0.95],
      [-43.2, -22.9, 0.72], [-58.4, -34.6, 0.80], [-70.7, -33.4, 0.48], [-0.1, 51.5, 1.00],
      [2.35, 48.9, 0.88], [-3.7, 40.4, 0.62], [13.4, 52.5, 0.74], [12.5, 41.9, 0.60],
      [37.6, 55.8, 0.86], [29.0, 41.0, 0.74], [31.2, 30.0, 0.82], [3.4, 6.5, 0.60],
      [28.0, -26.2, 0.66], [36.8, -1.3, 0.38], [55.3, 25.2, 0.76], [46.7, 24.7, 0.52],
      [51.4, 35.7, 0.62], [67.0, 24.9, 0.70], [72.9, 19.1, 0.90], [77.2, 28.6, 0.96],
      [88.4, 22.6, 0.72], [90.4, 23.8, 0.62], [100.5, 13.8, 0.70], [103.8, 1.35, 0.64],
      [106.8, -6.2, 0.84], [121.0, 14.6, 0.62], [114.2, 22.3, 0.78], [121.5, 31.2, 1.00],
      [116.4, 39.9, 0.98], [127.0, 37.5, 0.86], [139.7, 35.7, 1.00], [135.5, 34.7, 0.76],
      [121.5, 25.0, 0.66], [151.2, -33.9, 0.60], [145.0, -37.8, 0.54], [115.9, -31.9, 0.38]
    ];
    let citySeed = 9137;
    function cityRand() {
      citySeed = (citySeed * 16807) % 2147483647;
      return (citySeed - 1) / 2147483646;
    }
    return canvasTexture(2048, 1024, function (ctx, w, h) {
      ctx.fillStyle = "#000000";
      ctx.fillRect(0, 0, w, h);
      cities.forEach(function (city) {
        const x = ((city[0] + 180) / 360) * w;
        const y = ((90 - city[1]) / 180) * h;
        const count = Math.round(22 * city[2]);
        for (let i = 0; i < count; i += 1) {
          const dx = (cityRand() - 0.5) * 26 * city[2];
          const dy = (cityRand() - 0.5) * 12 * city[2];
          const radius = 0.7 + cityRand() * 1.7 * city[2];
          const alpha = 0.30 + cityRand() * 0.55;
          ctx.fillStyle = cityRand() > 0.72
            ? "rgba(255,238,200," + alpha.toFixed(3) + ")"
            : "rgba(255,188,100," + alpha.toFixed(3) + ")";
          ctx.beginPath();
          ctx.arc(x + dx, y + dy, radius, 0, Math.PI * 2);
          ctx.fill();
        }
      });
    });
  }

  // --- Deep space -------------------------------------------------------------
  // A single procedural shader builds the cosmic backdrop. Domain-warped fractal
  // noise produces layered blue and violet nebula clouds, bright dust knots and
  // a subtle star haze, so the background reads as real deep space instead of a
  // flat gradient or a stack of soft CSS-like circles.
  const nebulaMaterial = keep(new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uOpacity: { value: 1 },
      uAspect: { value: 1.7 }
    },
    vertexShader: [
      "varying vec2 vUv;",
      "void main() {",
      "  vUv = uv;",
      "  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);",
      "}"
    ].join("\n"),
    fragmentShader: [
      "uniform float uTime;",
      "uniform float uOpacity;",
      "uniform float uAspect;",
      "varying vec2 vUv;",
      "float hash(vec2 p) {",
      "  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);",
      "}",
      "float noise(vec2 p) {",
      "  vec2 i = floor(p);",
      "  vec2 f = fract(p);",
      "  vec2 u = f * f * (3.0 - 2.0 * f);",
      "  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),",
      "             mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);",
      "}",
      "float fbm(vec2 p) {",
      "  float value = 0.0;",
      "  float amp = 0.5;",
      "  for (int i = 0; i < 6; i++) {",
      "    value += amp * noise(p);",
      "    p = p * 2.03 + vec2(11.7, 5.3);",
      "    amp *= 0.5;",
      "  }",
      "  return value;",
      "}",
      "void main() {",
      "  vec2 p = (vUv - 0.5) * vec2(uAspect, 1.0);",
      "  float drift = uTime * 0.0035;",
      "  vec2 warp = vec2(",
      "    fbm(p * 1.45 + vec2(drift, 2.7)),",
      "    fbm(p * 1.45 + vec2(5.2, -drift))",
      "  ) - 0.5;",
      "  vec2 q = p + warp * 1.15;",
      "  float broad = fbm(q * 1.45 + vec2(-drift, 0.4));",
      "  float cloudA = fbm(q * 2.65 + vec2(drift * 0.6, 1.2));",
      "  float cloudB = fbm(q * 3.35 + vec2(7.7, -drift * 0.5));",
      "  float cloudC = fbm(q * 4.60 + vec2(-3.4, drift * 0.35));",
      "  float rightGlow = smoothstep(0.40, 0.98, vUv.x);",
      "  float lowerGlow = 1.0 - smoothstep(0.10, 0.72, vUv.y);",
      "  float edgeGlow = smoothstep(0.38, 0.82, length(p * vec2(0.65, 1.0)));",
      "  float planetAura = exp(-length((vUv - vec2(0.63, 0.48)) * vec2(1.8, 2.3)) * 3.4);",
      "  float lowerAura = exp(-length((vUv - vec2(0.80, 0.14)) * vec2(1.3, 2.1)) * 2.6);",
      "  float veil = smoothstep(0.46, 0.82, broad) * (0.35 + 0.45 * rightGlow + 0.20 * edgeGlow);",
      "  float blueCloud = smoothstep(0.40, 0.78, cloudA + 0.08 * rightGlow + 0.05 * planetAura);",
      "  float violetCloud = smoothstep(0.42, 0.78, cloudB + 0.06 * lowerGlow + 0.06 * edgeGlow);",
      "  float cyanCloud = smoothstep(0.50, 0.82, cloudC + 0.07 * rightGlow);",
      "  float highlight = smoothstep(0.50, 0.70, cloudA * 0.65 + cloudC * 0.35 + 0.05 * planetAura);",
      "  float bottomHighlight = smoothstep(0.46, 0.68, cloudB * 0.60 + cloudC * 0.40 + 0.08 * lowerGlow) * lowerGlow * rightGlow;",
      "  float dust = smoothstep(0.72, 0.94, fbm(q * 10.0 + vec2(2.0, drift))) * 0.16;",
      "  vec3 col = vec3(0.001, 0.003, 0.016);",
      "  col += vec3(0.002, 0.006, 0.020) * veil;",
      "  col += vec3(0.006, 0.022, 0.100) * blueCloud * (0.65 + 0.35 * rightGlow);",
      "  col += vec3(0.055, 0.014, 0.115) * violetCloud * (0.55 + 0.40 * lowerGlow);",
      "  col += vec3(0.005, 0.040, 0.065) * cyanCloud * (0.30 + 0.70 * rightGlow);",
      "  col += vec3(0.110, 0.260, 0.620) * highlight * (0.20 + 0.55 * rightGlow + 0.15 * planetAura + 0.24 * lowerGlow * rightGlow);",
      "  col += vec3(0.045, 0.110, 0.360) * bottomHighlight;",
      "  col += vec3(0.012, 0.040, 0.100) * planetAura * 0.45;",
      "  col += vec3(0.010, 0.014, 0.055) * lowerAura * 0.35;",
      "  col += vec3(0.004, 0.008, 0.030) * lowerGlow * rightGlow * smoothstep(0.25, 0.75, broad);",
      "  col += vec3(0.030, 0.012, 0.075) * violetCloud * edgeGlow * 0.55;",
      "  col += vec3(0.004, 0.020, 0.060) * blueCloud * edgeGlow * 0.55;",
      "  col += vec3(0.035, 0.070, 0.140) * dust;",
      "  float vignette = 1.0 - smoothstep(0.52, 1.35, length(p * vec2(0.58, 1.0)));",
      "  col *= 0.50 + 0.50 * vignette;",
      "  gl_FragColor = vec4(col * uOpacity, 1.0);",
      "}"
    ].join("\n"),
    depthWrite: false,
    depthTest: false,
    toneMapped: false,
    fog: false
  }));
  const nebulaBackdrop = new THREE.Mesh(
    keep(new THREE.PlaneGeometry(34, 20)),
    nebulaMaterial
  );
  nebulaBackdrop.position.set(0, 0, -7.5);
  nebulaBackdrop.renderOrder = -5;
  nebulaBackdrop.frustumCulled = false;
  universe.add(nebulaBackdrop);

  const starMap = starTexture();
  const starPositions = new Float32Array(STAR_MAX * 3);
  const starColors = new Float32Array(STAR_MAX * 3);
  const starColor = new THREE.Color();
  for (let i = 0; i < STAR_MAX; i += 1) {
    starPositions[i * 3] = (rand() - 0.5) * 12;
    starPositions[i * 3 + 1] = (rand() - 0.5) * 10.5;
    starPositions[i * 3 + 2] = -5.2 + rand() * 4.0;
    const tint = rand();
    if (tint > 0.93) starColor.setHex(0xb26bff);
    else if (tint > 0.7) starColor.setHex(0x7de8ff);
    else starColor.setHex(0xdfeaff);
    const brightness = 0.38 + rand() * 0.50;
    starColors[i * 3] = starColor.r * brightness;
    starColors[i * 3 + 1] = starColor.g * brightness;
    starColors[i * 3 + 2] = starColor.b * brightness;
  }
  const starGeometry = keep(new THREE.BufferGeometry());
  starGeometry.setAttribute("position", new THREE.BufferAttribute(starPositions, 3));
  starGeometry.setAttribute("color", new THREE.BufferAttribute(starColors, 3));
  const starMaterial = keep(new THREE.PointsMaterial({
    size: 0.030,
    map: starMap,
    vertexColors: true,
    transparent: true,
    opacity: 0.70,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    sizeAttenuation: true,
    fog: false
  }));
  const starField = new THREE.Points(starGeometry, starMaterial);
  starField.renderOrder = -2;
  universe.add(starField);

  // A sparse second layer of larger stars gives the sky real depth instead of a
  // uniform dot grid. Both layers share the same deterministic random stream.
  const brightPositions = new Float32Array(BRIGHT_STAR_MAX * 3);
  const brightColors = new Float32Array(BRIGHT_STAR_MAX * 3);
  for (let i = 0; i < BRIGHT_STAR_MAX; i += 1) {
    brightPositions[i * 3] = (rand() - 0.5) * 12;
    brightPositions[i * 3 + 1] = (rand() - 0.5) * 10.5;
    brightPositions[i * 3 + 2] = -4.8 + rand() * 3.4;
    const tint = rand();
    if (tint > 0.90) starColor.setHex(0xb98cff);
    else if (tint > 0.62) starColor.setHex(0x8feaff);
    else starColor.setHex(0xffffff);
    const brightness = 0.55 + rand() * 0.35;
    brightColors[i * 3] = starColor.r * brightness;
    brightColors[i * 3 + 1] = starColor.g * brightness;
    brightColors[i * 3 + 2] = starColor.b * brightness;
  }
  const brightGeometry = keep(new THREE.BufferGeometry());
  brightGeometry.setAttribute("position", new THREE.BufferAttribute(brightPositions, 3));
  brightGeometry.setAttribute("color", new THREE.BufferAttribute(brightColors, 3));
  const brightMaterial = keep(new THREE.PointsMaterial({
    size: 0.052,
    map: starMap,
    vertexColors: true,
    transparent: true,
    opacity: 0.74,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    sizeAttenuation: true,
    fog: false
  }));
  const brightStars = new THREE.Points(brightGeometry, brightMaterial);
  brightStars.renderOrder = -2;
  universe.add(brightStars);

  // --- Planet -----------------------------------------------------------------
  const planet = new THREE.Group();
  universe.add(planet);

  const surfaceFallback = solidTexture(16, 46, 96);
  const roughnessFallback = solidTexture(210, 210, 210);
  const surfaceMaterial = keep(new THREE.MeshStandardMaterial({
    map: surfaceFallback,
    bumpMap: surfaceFallback,
    bumpScale: 0.014,
    roughnessMap: roughnessFallback,
    roughness: 1,
    metalness: 0
  }));
  // Cinematic Earth grade: a steep blue luminance ramp gives the oceans real
  // photographic depth, while land keeps its natural green/brown chroma and
  // cloud/ice highlights stay close to white. The ramp is applied after tone
  // mapping so the sunlit limb can reach blue-white without flattening shadows.
  function gradeEarthMaterial(material) {
    material.onBeforeCompile = function (shader) {
      shader.fragmentShader = shader.fragmentShader.replace(
        "#include <dithering_fragment>",
        [
          "  vec3 novaColor = gl_FragColor.rgb;",
          "  float novaLuma = dot(novaColor, vec3(0.2126, 0.7152, 0.0722));",
          "  float novaOcean = smoothstep(0.005, 0.10,",
          "                      novaColor.b - max(novaColor.r, novaColor.g * 0.86));",
          "  vec3 novaOceanTone = mix(vec3(0.0, 0.075, 0.30), vec3(0.010, 0.30, 0.78),",
          "                          smoothstep(0.04, 0.25, novaLuma));",
          "  novaOceanTone = mix(novaOceanTone, vec3(0.20, 0.56, 1.08),",
          "                      smoothstep(0.18, 0.46, novaLuma));",
          "  vec3 novaLand = novaColor * vec3(0.86, 0.96, 1.10);",
          "  novaLand = mix(novaLand, novaOceanTone,",
          "                 0.20 * (1.0 - novaOcean) * (1.0 - smoothstep(0.24, 0.62, novaLuma)));",
          "  vec3 novaDetail = (novaColor - vec3(novaLuma)) * mix(0.34, 0.10, novaOcean);",
          "  vec3 graded = mix(novaLand, novaOceanTone, novaOcean * 0.96) + novaDetail;",
          "  float curveLuma = dot(graded, vec3(0.2126, 0.7152, 0.0722));",
          "  float curveRG = smoothstep(0.30, 0.60, curveLuma);",
          "  float curveB = smoothstep(0.18, 0.52, curveLuma);",
          "  graded.r *= mix(0.02, 1.28, curveRG);",
          "  graded.g *= mix(0.34, 1.42, curveRG);",
          "  graded.b *= mix(0.72, 1.78, curveB);",
          "  graded.b += 0.02 * (1.0 - curveB);",
          "  gl_FragColor.rgb = clamp(graded, 0.0, 1.0);",
          "#include <dithering_fragment>"
        ].join("\n")
      );
    };
    material.customProgramCacheKey = function () {
      return "nova-earth-cinematic-v16";
    };
    return material;
  }
  gradeEarthMaterial(surfaceMaterial);

  const surfaceGeometry = keep(new THREE.SphereGeometry(PLANET_R, mode === "mobile" ? 64 : 96, mode === "mobile" ? 40 : 64));
  const surface = new THREE.Mesh(surfaceGeometry, surfaceMaterial);
  planet.add(surface);

  // Night-side city lights are bound to the surface so they rotate with the
  // continents. The shader gates them by the day/night terminator.
  const cityLightsMaterial = keep(new THREE.ShaderMaterial({
    uniforms: {
      lightsMap: { value: cityLightsTexture() },
      sunDir: { value: SUN_DIR.clone() },
      intensity: { value: 1.22 }
    },
    vertexShader: [
      "varying vec2 vUv;",
      "varying vec3 vNormalW;",
      "void main() {",
      "  vUv = uv;",
      "  vec4 worldPosition = modelMatrix * vec4(position, 1.0);",
      "  vNormalW = normalize(mat3(modelMatrix) * normal);",
      "  gl_Position = projectionMatrix * viewMatrix * worldPosition;",
      "}"
    ].join("\n"),
    fragmentShader: [
      "uniform sampler2D lightsMap;",
      "uniform vec3 sunDir;",
      "uniform float intensity;",
      "varying vec2 vUv;",
      "varying vec3 vNormalW;",
      "void main() {",
      "  vec3 lights = texture2D(lightsMap, vUv).rgb;",
      "  float night = 1.0 - smoothstep(-0.38, 0.16, dot(normalize(vNormalW), normalize(sunDir)));",
      "  gl_FragColor = vec4(lights * night * intensity, 1.0);",
      "}"
    ].join("\n"),
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    fog: false
  }));
  const cityLights = new THREE.Mesh(
    keep(new THREE.SphereGeometry(PLANET_R * 1.004, mode === "mobile" ? 64 : 96, mode === "mobile" ? 40 : 64)),
    cityLightsMaterial
  );
  cityLights.renderOrder = 1;
  surface.add(cityLights);

  // Clouds stay ungraded water ice: detailed white structure with soft blue
  // shading from the lights, never cyan energy patches across the surface.
  const cloudMaterial = keep(new THREE.MeshStandardMaterial({
    color: 0xffffff,
    emissive: 0x5f93d8,
    emissiveIntensity: 0.48,
    alphaMap: solidTexture(0, 0, 0),
    transparent: true,
    opacity: 0.86,
    depthWrite: false,
    metalness: 0,
    roughness: 1,
    side: THREE.FrontSide
  }));
  // Lift the dense part of the photographed cloud map without inventing new
  // shapes: thin haze fades away while the bright storm bands become opaque.
  cloudMaterial.onBeforeCompile = function (shader) {
    shader.fragmentShader = shader.fragmentShader.replace(
      "#include <alphamap_fragment>",
      [
        "#ifdef USE_ALPHAMAP",
        "  float novaCloudAlpha = texture2D(alphaMap, vUv).g;",
        "  diffuseColor.a *= smoothstep(0.18, 0.68, novaCloudAlpha);",
        "#endif"
      ].join("\n")
    );
  };
  cloudMaterial.customProgramCacheKey = function () {
    return "nova-cloud-alpha-v1";
  };
  const cloudGeometry = keep(new THREE.SphereGeometry(PLANET_R * 1.014, mode === "mobile" ? 56 : 80, mode === "mobile" ? 36 : 52));
  const clouds = new THREE.Mesh(cloudGeometry, cloudMaterial);
  clouds.renderOrder = 1;
  planet.add(clouds);

  // Reduced motion renders a single static frame. Textures arrive
  // asynchronously, so refresh that frame once each map is ready.
  function refreshStaticFrame() {
    if (reducedMotion) renderer.render(scene, camera);
  }

  function loadEarthTextures() {
    textureLoader.load(
      textureUrl("earth_daymap.jpg"),
      function (texture) {
        keep(texture);
        prepareTexture(texture, true);
        surfaceMaterial.map = texture;
        surfaceMaterial.bumpMap = texture;
        surfaceMaterial.needsUpdate = true;
        const roughnessMap = roughnessFromDaymap(texture);
        if (roughnessMap) {
          surfaceMaterial.roughnessMap = roughnessMap;
          surfaceMaterial.needsUpdate = true;
        }
        canvas.dataset.planetTexture = "loaded";
        refreshStaticFrame();
      },
      undefined,
      function () { canvas.dataset.planetTexture = "fallback"; }
    );
    textureLoader.load(
      textureUrl("earth_clouds.jpg"),
      function (texture) {
        keep(texture);
        prepareTexture(texture, false);
        cloudMaterial.alphaMap = texture;
        cloudMaterial.needsUpdate = true;
        canvas.dataset.cloudTexture = "loaded";
        refreshStaticFrame();
      },
      undefined,
      function () { canvas.dataset.cloudTexture = "fallback"; }
    );
  }
  loadEarthTextures();

  const atmosphereMaterial = keep(new THREE.ShaderMaterial({
    uniforms: {
      rimColor: { value: new THREE.Color(0x62d9ff) },
      nightColor: { value: new THREE.Color(0x6a44c0) },
      sunDir: { value: SUN_DIR.clone() },
      glowStrength: { value: 0.78 }
    },
    vertexShader: [
      "varying vec3 vNormalW;",
      "varying vec3 vViewW;",
      "void main() {",
      "  vec4 worldPosition = modelMatrix * vec4(position, 1.0);",
      "  vNormalW = normalize(mat3(modelMatrix) * normal);",
      "  vViewW = normalize(cameraPosition - worldPosition.xyz);",
      "  gl_Position = projectionMatrix * viewMatrix * worldPosition;",
      "}"
    ].join("\n"),
    fragmentShader: [
      "uniform vec3 rimColor;",
      "uniform vec3 nightColor;",
      "uniform vec3 sunDir;",
      "uniform float glowStrength;",
      "varying vec3 vNormalW;",
      "varying vec3 vViewW;",
      "void main() {",
      "  vec3 n = normalize(vNormalW);",
      "  vec3 v = normalize(vViewW);",
      "  float facing = abs(dot(n, v));",
      "  float rim = pow(1.0 - clamp(facing, 0.0, 1.0), 2.6);",
      "  float lit = smoothstep(-0.45, 0.78, dot(n, normalize(sunDir)));",
      "  vec3 color = mix(nightColor, rimColor, lit);",
      "  float glow = rim * glowStrength * (0.22 + 0.78 * lit);",
      "  gl_FragColor = vec4(color * glow, glow);",
      "}"
    ].join("\n"),
    side: THREE.BackSide,
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    fog: false
  }));
  const atmosphere = new THREE.Mesh(
    keep(new THREE.SphereGeometry(PLANET_R * 1.115, mode === "mobile" ? 48 : 72, mode === "mobile" ? 32 : 48)),
    atmosphereMaterial
  );
  atmosphere.renderOrder = 2;
  planet.add(atmosphere);

  // A very soft Rayleigh-style shell sits between clouds and the crisp rim.
  // It adds atmospheric depth without drawing a hard outline around the disc.
  const scatterMaterial = keep(new THREE.ShaderMaterial({
    uniforms: {
      scatterColor: { value: new THREE.Color(0x4fb4f0) },
      sunDir: { value: SUN_DIR.clone() },
      strength: { value: 0.22 }
    },
    vertexShader: [
      "varying vec3 vNormalW;",
      "varying vec3 vViewW;",
      "void main() {",
      "  vec4 worldPosition = modelMatrix * vec4(position, 1.0);",
      "  vNormalW = normalize(mat3(modelMatrix) * normal);",
      "  vViewW = normalize(cameraPosition - worldPosition.xyz);",
      "  gl_Position = projectionMatrix * viewMatrix * worldPosition;",
      "}"
    ].join("\n"),
    fragmentShader: [
      "uniform vec3 scatterColor;",
      "uniform vec3 sunDir;",
      "uniform float strength;",
      "varying vec3 vNormalW;",
      "varying vec3 vViewW;",
      "void main() {",
      "  vec3 n = normalize(vNormalW);",
      "  float facing = clamp(dot(n, normalize(vViewW)), 0.0, 1.0);",
      "  float rim = pow(1.0 - facing, 2.2);",
      "  float lit = smoothstep(-0.30, 0.85, dot(n, normalize(sunDir)));",
      "  float alpha = rim * strength * (0.30 + 0.70 * lit);",
      "  gl_FragColor = vec4(scatterColor * alpha, alpha);",
      "}"
    ].join("\n"),
    side: THREE.FrontSide,
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    fog: false
  }));
  const scatterShell = new THREE.Mesh(
    keep(new THREE.SphereGeometry(PLANET_R * 1.052, mode === "mobile" ? 48 : 72, mode === "mobile" ? 32 : 48)),
    scatterMaterial
  );
  scatterShell.renderOrder = 2;
  planet.add(scatterShell);

  // A tight front-facing fresnel adds a restrained cyan edge on the sunlit limb.
  const innerRimMaterial = keep(new THREE.ShaderMaterial({
    uniforms: {
      rimColor: { value: new THREE.Color(0x8de8ff) },
      sunDir: { value: SUN_DIR.clone() },
      strength: { value: 0.24 }
    },
    vertexShader: [
      "varying vec3 vNormalW;",
      "varying vec3 vViewW;",
      "void main() {",
      "  vec4 worldPosition = modelMatrix * vec4(position, 1.0);",
      "  vNormalW = normalize(mat3(modelMatrix) * normal);",
      "  vViewW = normalize(cameraPosition - worldPosition.xyz);",
      "  gl_Position = projectionMatrix * viewMatrix * worldPosition;",
      "}"
    ].join("\n"),
    fragmentShader: [
      "uniform vec3 rimColor;",
      "uniform vec3 sunDir;",
      "uniform float strength;",
      "varying vec3 vNormalW;",
      "varying vec3 vViewW;",
      "void main() {",
      "  vec3 n = normalize(vNormalW);",
      "  float facing = clamp(dot(n, normalize(vViewW)), 0.0, 1.0);",
      "  float rim = pow(1.0 - facing, 3.6);",
      "  float lit = smoothstep(-0.15, 0.82, dot(n, normalize(sunDir)));",
      "  float alpha = rim * strength * (0.22 + 0.78 * lit);",
      "  gl_FragColor = vec4(rimColor * alpha, alpha);",
      "}"
    ].join("\n"),
    side: THREE.FrontSide,
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    fog: false
  }));
  const innerRim = new THREE.Mesh(
    keep(new THREE.SphereGeometry(PLANET_R * 1.028, mode === "mobile" ? 48 : 72, mode === "mobile" ? 32 : 48)),
    innerRimMaterial
  );
  innerRim.renderOrder = 2;
  planet.add(innerRim);

  const planetHaloMaterial = keep(new THREE.MeshBasicMaterial({
    map: glowTexture("rgba(54,130,235,0.20)", "rgba(40,78,180,0.08)", "rgba(125,64,210,0.024)"),
    color: PALETTE.dark.blue,
    transparent: true,
    opacity: 0.10,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
    fog: false
  }));
  const planetHalo = new THREE.Mesh(keep(new THREE.PlaneGeometry(7.2, 7.2)), planetHaloMaterial);
  planetHalo.position.z = -0.7;
  planetHalo.renderOrder = -1;
  planet.add(planetHalo);

  // --- Orbital rings ----------------------------------------------------------
  // Three restrained orbits replace the previous dense set: enough structure
  // to suggest depth, but the Earth remains the clear focal point.
  const RINGS = [
    { r: 2.24, tube: 0.0065, color: PALETTE.dark.cyan, opacity: 0.34, rx: 1.06, rz: -0.24, speed: 0.036 },
    { r: 2.58, tube: 0.0055, color: PALETTE.dark.blue, opacity: 0.22, rx: 0.62, rz: 0.34, speed: -0.029 },
    { r: 2.94, tube: 0.0050, color: PALETTE.dark.violet, opacity: 0.26, rx: 1.28, rz: -0.10, speed: 0.022 }
  ];
  const nodeGeometry = keep(new THREE.SphereGeometry(0.024, 10, 8));
  const ringGroups = [];
  RINGS.forEach(function (config, index) {
    const group = new THREE.Group();
    group.rotation.x = config.rx;
    group.rotation.z = config.rz;
    const material = keep(new THREE.MeshBasicMaterial({
      color: config.color,
      transparent: true,
      opacity: config.opacity,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      fog: false
    }));
    const ring = new THREE.Mesh(
      keep(new THREE.TorusGeometry(config.r, config.tube, 6, mode === "mobile" ? 120 : 192)),
      material
    );
    group.add(ring);

    // Independent luminous sections give the orbit depth and direction.
    const trailMaterial = keep(new THREE.MeshBasicMaterial({
      color: config.color,
      transparent: true,
      opacity: Math.min(1, config.opacity * 1.00),
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      fog: false
    }));
    const trails = [];
    [0.28, Math.PI * 0.92, Math.PI * 1.62].forEach(function (offset, trailIndex) {
      const arc = new THREE.Mesh(
        keep(new THREE.TorusGeometry(config.r, config.tube * 1.7, 5, 30, Math.PI * (0.09 + trailIndex * 0.02))),
        trailMaterial
      );
      arc.rotation.z = offset;
      group.add(arc);
      trails.push({ mesh: arc, offset: offset + trailIndex * 0.06 });
    });

    // Tiny high-lights travel the same 3D path, making front/back depth legible.
    const nodeMaterial = keep(new THREE.MeshBasicMaterial({
      color: config.color,
      transparent: true,
      opacity: 0.60,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      fog: false
    }));
    const nodes = [];
    [0.2, Math.PI * 1.08].forEach(function (angle) {
      const node = new THREE.Mesh(nodeGeometry, nodeMaterial);
      group.add(node);
      nodes.push({ mesh: node, angle: angle });
    });

    // A wide, very faint additive sheath approximates bloom without adding a
    // post-processing dependency. The two primary orbits get a stronger halo.
    const glowMaterial = keep(new THREE.MeshBasicMaterial({
      color: config.color,
      transparent: true,
      opacity: config.opacity * (index === 0 || index === 2 ? 0.09 : 0.05),
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      fog: false
    }));
    const sheath = new THREE.Mesh(
      keep(new THREE.TorusGeometry(config.r, config.tube * 4.0, 6, 160)),
      glowMaterial
    );
    group.add(sheath);
    universe.add(group);
    ringGroups.push({
      group: group,
      material: material,
      trailMaterial: trailMaterial,
      nodeMaterial: nodeMaterial,
      glowMaterial: glowMaterial,
      config: config,
      index: index,
      trails: trails,
      nodes: nodes
    });
  });

  // --- Holographic module panels ---------------------------------------------
  // Each breakpoint keeps the same five spatial roles, but the offsets are
  // tuned independently so cards never crowd the smaller Earth.
  const MODULE_LAYOUTS = {
    desktop: [
      { x: -2.18, y: 2.12 }, { x: 2.18, y: 2.16 },
      { x: -2.92, y: -1.18 }, { x: 2.70, y: -1.22 }, { x: 0.06, y: -2.58 }
    ],
    tablet: [
      { x: -2.20, y: 2.02 }, { x: 2.16, y: 2.06 },
      { x: -2.90, y: -1.20 }, { x: 2.70, y: -1.24 }, { x: 0.06, y: -2.50 }
    ],
    mobile: [
      { x: -2.15, y: 1.92 }, { x: 2.10, y: 1.96 },
      { x: -2.70, y: -1.20 }, { x: 2.68, y: -1.24 }, { x: 0.04, y: -2.42 }
    ]
  };
  // Canvas-rendered labels are supplied by the same gettext catalogs as the
  // rest of the page. The all-language map lets the panels redraw immediately
  // when the language switcher announces a change.
  const HERO_LABEL_KEYS = ["aiStudio", "englishAcademy", "world3d", "spaceHub", "projects"];
  const HERO_LABEL_FALLBACK = [
    "AI STUDIO", "ENGLISH ACADEMY", "3D WORLD", "SPACE HUB", "PROJECTS"
  ];
  const heroI18n = (window.NOVA && window.NOVA.i18n) || {};

  function heroLanguage() {
    const fromHtml = document.documentElement.getAttribute("lang");
    const fromPrefix = (window.NOVA && window.NOVA.languagePrefix) || "";
    const raw = fromHtml || fromPrefix.replace(/^\//, "") || "en";
    return raw.split("-")[0].toLowerCase();
  }

  function heroLabel(key, language) {
    const lang = (language || heroLanguage()).split("-")[0].toLowerCase();
    const catalogs = heroI18n.heroModulesAll || {};
    const catalog = catalogs[lang] || catalogs[heroLanguage()] || heroI18n.heroModules || {};
    const index = HERO_LABEL_KEYS.indexOf(key);
    return catalog[key] || HERO_LABEL_FALLBACK[index] || key;
  }

  let heroLanguageCurrent = heroLanguage();
  const MODULES = [
    { key: "aiStudio", icon: "ai", x: -2.18, y: 2.12, z: 0.9, accent: PALETTE.dark.cyan },
    { key: "englishAcademy", icon: "book", x: 2.18, y: 2.16, z: 0.7, accent: PALETTE.dark.cyan },
    { key: "world3d", icon: "cube", x: -2.92, y: -1.18, z: 0.85, accent: PALETTE.dark.blue },
    { key: "spaceHub", icon: "orbit", x: 2.70, y: -1.22, z: 0.6, accent: PALETTE.dark.violet },
    { key: "projects", icon: "layers", x: 0.06, y: -2.58, z: 1.0, accent: PALETTE.dark.cyan }
  ];
  const panelRoot = new THREE.Group();
  universe.add(panelRoot);
  const panelMaterials = [];
  const panelTextures = [];
  const panelPlanes = [];
  MODULES.forEach(function (config, index) {
    const texture = panelTexture(
      heroLabel(config.key, heroLanguageCurrent),
      "#" + config.accent.toString(16).padStart(6, "0"),
      config.icon,
      index + 1,
      false
    );
    const material = keep(new THREE.MeshBasicMaterial({
      map: texture,
      transparent: true,
      opacity: 0.94,
      depthWrite: false,
      side: THREE.DoubleSide,
      fog: false
    }));
    const plane = new THREE.Mesh(keep(new THREE.PlaneGeometry(1.78, 0.445)), material);
    plane.position.set(config.x, config.y, config.z);
    plane.rotation.y = -0.06;
    plane.renderOrder = 4;
    panelRoot.add(plane);
    panelMaterials.push(material);
    panelTextures.push(texture);
    panelPlanes.push(plane);
  });

  function publishHeroLabels(language) {
    window.NOVA = window.NOVA || {};
    window.NOVA.heroPanelLabels = MODULES.map(function (config) {
      return heroLabel(config.key, language);
    });
  }

  function redrawHeroLabels(language) {
    panelMaterials.forEach(function (material, index) {
      const config = MODULES[index];
      const previous = panelTextures[index];
      const next = panelTexture(
        heroLabel(config.key, language),
        "#" + config.accent.toString(16).padStart(6, "0"),
        config.icon,
        index + 1,
        false
      );
      material.map = next;
      material.needsUpdate = true;
      panelTextures[index] = next;
      if (previous && typeof previous.dispose === "function") previous.dispose();
    });
    publishHeroLabels(language);
    renderer.render(scene, camera);
  }

  let heroLangObserver = null;
  function onHeroLanguageChange(event) {
    const requested = event && event.detail && event.detail.language;
    let language = requested || heroLanguage();
    language = String(language).split("-")[0].toLowerCase();
    if (!language || language === heroLanguageCurrent) return;
    heroLanguageCurrent = language;
    redrawHeroLabels(language);
  }
  document.addEventListener("nova:languagechange", onHeroLanguageChange);
  if (typeof MutationObserver === "function") {
    heroLangObserver = new MutationObserver(function () {
      onHeroLanguageChange(null);
    });
    heroLangObserver.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["lang"]
    });
  }
  publishHeroLabels(heroLanguageCurrent);

  // --- Floating dust ----------------------------------------------------------
  const dustPositions = new Float32Array(DUST_MAX * 3);
  const dustBase = new Float32Array(DUST_MAX * 3);
  const dustSpeeds = new Float32Array(DUST_MAX);
  for (let i = 0; i < DUST_MAX; i += 1) {
    dustBase[i * 3] = (rand() - 0.5) * 6.4;
    dustBase[i * 3 + 1] = (rand() - 0.5) * 5.8;
    dustBase[i * 3 + 2] = -0.8 + rand() * 1.8;
    dustPositions[i * 3] = dustBase[i * 3];
    dustPositions[i * 3 + 1] = dustBase[i * 3 + 1];
    dustPositions[i * 3 + 2] = dustBase[i * 3 + 2];
    dustSpeeds[i] = 0.035 + rand() * 0.075;
  }
  const dustGeometry = keep(new THREE.BufferGeometry());
  dustGeometry.setAttribute("position", new THREE.BufferAttribute(dustPositions, 3));
  const dustMaterial = keep(new THREE.PointsMaterial({
    size: 0.055,
    map: starMap,
    color: PALETTE.dark.cyan,
    transparent: true,
    opacity: 0.26,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    sizeAttenuation: true,
    fog: false
  }));
  const dust = new THREE.Points(dustGeometry, dustMaterial);
  dust.renderOrder = 3;
  universe.add(dust);

  // --- Lighting ---------------------------------------------------------------
  // One warm-white key, soft blue sky fill and a very gentle violet bounce.
  // The low ambient level keeps a natural night side without crushing detail.
  const hemiLight = new THREE.HemisphereLight(0x6f9fd8, 0x0d1630, 0.16);
  scene.add(hemiLight);
  const ambient = new THREE.AmbientLight(0x1d3d70, 0.06);
  scene.add(ambient);
  const keyLight = new THREE.DirectionalLight(0xc6e8ff, 1.10);
  keyLight.position.copy(SUN_DIR).multiplyScalar(10);
  scene.add(keyLight);
  const fillLight = new THREE.DirectionalLight(0x3f6fd6, 0.26);
  fillLight.position.set(5, 1.5, 4);
  scene.add(fillLight);
  const rimLight = new THREE.PointLight(0x8f68ff, 0.24, 20);
  rimLight.position.set(4.5, -3.2, -2.5);
  scene.add(rimLight);

  // --- Theme ------------------------------------------------------------------
  function applyTheme() {
    const light = document.documentElement.getAttribute("data-theme") === "light";
    const palette = light ? PALETTE.light : PALETTE.dark;
    surfaceMaterial.color.setHex(light ? 0xdfeaff : 0xffffff);
    cloudMaterial.opacity = light ? 0.36 : 0.86;
    atmosphereMaterial.uniforms.rimColor.value.setHex(light ? palette.cyan : 0x62d9ff);
    atmosphereMaterial.uniforms.nightColor.value.setHex(light ? 0x8f6fd0 : 0x6a44c0);
    atmosphereMaterial.uniforms.glowStrength.value = light ? 0.16 : 0.78;
    scatterMaterial.uniforms.scatterColor.value.setHex(light ? 0x2f8fbd : 0x4fb4f0);
    scatterMaterial.uniforms.strength.value = light ? 0.05 : 0.22;
    innerRimMaterial.uniforms.rimColor.value.setHex(light ? 0x2f9fc4 : 0x8de8ff);
    innerRimMaterial.uniforms.strength.value = light ? 0.07 : 0.24;
    planetHaloMaterial.color.setHex(palette.blue);
    planetHaloMaterial.opacity = light ? 0.04 : 0.10;
    starMaterial.opacity = light ? 0.52 : 0.70;
    brightMaterial.opacity = light ? 0.28 : 0.74;
    dustMaterial.color.setHex(palette.cyan);
    dustMaterial.opacity = light ? 0.18 : 0.26;
    nebulaMaterial.uniforms.uOpacity.value = light ? 0.20 : 1.0;
    cityLightsMaterial.uniforms.intensity.value = light ? 0.0 : 1.18;
    ringGroups.forEach(function (ring) {
      const lightColor = ring.index === 2 ? palette.violet : (ring.index === 1 ? palette.blue : palette.cyan);
      ring.material.color.setHex(light ? lightColor : ring.config.color);
      ring.trailMaterial.color.copy(ring.material.color);
      ring.nodeMaterial.color.copy(ring.material.color);
      if (ring.glowMaterial) ring.glowMaterial.color.copy(ring.material.color);
    });
    panelMaterials.forEach(function (material) {
      material.color.setHex(light ? 0xd3e2f5 : 0xffffff);
      material.opacity = light ? 0.86 : 0.94;
    });
    hemiLight.intensity = light ? 0.40 : 0.16;
    ambient.intensity = light ? 0.18 : 0.06;
    keyLight.intensity = light ? 1.05 : 1.10;
    fillLight.intensity = light ? 0.10 : 0.26;
    rimLight.intensity = light ? 0.08 : 0.24;
  }
  document.addEventListener("nova:themechange", applyTheme);
  applyTheme();

  // --- Pointer parallax -------------------------------------------------------
  const pointer = { x: 0, y: 0 };
  const eased = { x: 0, y: 0 };
  const BASE_ROT_Y = -0.03;
  const BASE_ROT_X = 0.015;
  // Start over the Pacific so the first frame reads as ocean, cloud bands and
  // city-lit continental edges rather than one land-heavy hemisphere.
  const PLANET_START_ROTATION = 1.20;
  // The cloud deck is rotated independently so its densest white band sits in
  // the central-right limb, as in the supplied reference.
  const CLOUD_START_ROTATION = PLANET_START_ROTATION + 1.89;

  function onPointerMove(event) {
    if (mode === "mobile") return;
    pointer.x = (event.clientX / window.innerWidth) * 2 - 1;
    pointer.y = (event.clientY / window.innerHeight) * 2 - 1;
  }
  window.addEventListener("pointermove", onPointerMove, { passive: true });

  // --- Responsive layout ------------------------------------------------------
  function applyLayout() {
    const parent = canvas.parentElement;
    const width = parent ? parent.clientWidth : window.innerWidth;
    const height = parent ? parent.clientHeight : window.innerHeight;
    if (!width || !height) return;

    mode = viewportMode();
    const slim = mode === "mobile";
    const stacked = width <= 1100;
    const compositionScale = slim ? MOBILE_COMPOSITION_SCALE
      : mode === "tablet" ? TABLET_COMPOSITION_SCALE
      : DESKTOP_COMPOSITION_SCALE;
    const dpr = window.devicePixelRatio || 1;
    const dprCap = slim ? Math.min(dpr, 1.75) : mode === "tablet" ? Math.min(dpr, 1.75) : Math.min(dpr, 2);
    renderer.setPixelRatio(dprCap);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);

    starGeometry.setDrawRange(0, slim ? 600 : mode === "tablet" ? 1150 : STAR_MAX);
    brightGeometry.setDrawRange(0, slim ? 45 : mode === "tablet" ? 85 : BRIGHT_STAR_MAX);
    dustGeometry.setDrawRange(0, slim ? 18 : mode === "tablet" ? 34 : DUST_MAX);
    nebulaMaterial.uniforms.uAspect.value = camera.aspect;
    panelRoot.scale.setScalar(1);
    const moduleLayout = MODULE_LAYOUTS[mode];
    MODULES.forEach(function (config, index) {
      config.x = moduleLayout[index].x;
      config.y = moduleLayout[index].y;
      panelPlanes[index].position.x = config.x;
      panelPlanes[index].position.y = config.y;
    });

    const fovRad = (camera.fov * Math.PI) / 180;
    const visibleHeight = 2 * Math.tan(fovRad / 2) * camera.position.z;
    const visibleWidth = visibleHeight * camera.aspect;
    const pxPerWorldUnit = height / visibleHeight;
    const ratio = SCENE_W / SCENE_H;

    let targetW;
    let targetH;
    let centerX;
    let centerY;

    // The DOM visual column is the source of truth. The canvas stays full
    // bleed for stars and nebulae, but the planet system is fitted to the
    // real two-column grid instead of being inferred from the copy edge.
    const heroRect = parent ? parent.getBoundingClientRect() : { left: 0, top: 0 };
    const copyEl = document.querySelector(".hero-copy");
    const copyRect = copyEl ? copyEl.getBoundingClientRect() : null;
    const copyBottom = copyRect ? copyRect.bottom - heroRect.top : height * 0.62;
    const heroBottom = heroRect ? heroRect.height : height;
    const visualEl = document.querySelector(".hero-visual");
    const visualRect = visualEl ? visualEl.getBoundingClientRect() : null;
    const hasVisualBox = !!visualRect && visualRect.width > 0 && visualRect.height > 0;

    if (!hasVisualBox) {
      const space = heroBottom - copyBottom - 16;
      targetH = Math.max(170, Math.min(380, space));
      targetW = Math.min(targetH * ratio, width - 18) * compositionScale;
      targetH = targetW / ratio;
      centerX = width / 2;
      // Keep the faint outer orbit clear of the copy and the hero bottom when
      // the visual column is hidden on narrow screens.
      const ringHalfH = targetH / SCENE_H * OUTER_RING_VERTICAL_UNITS;
      centerY = copyBottom + 56 + targetH / 2;
      centerY = Math.max(centerY, copyBottom + ringHalfH + 12);
      centerY = Math.min(centerY, heroBottom - ringHalfH - 12);
    } else {
      const visualLeft = visualRect.left - heroRect.left;
      const visualTop = visualRect.top - heroRect.top;
      const inset = stacked ? 20 : 8;
      const availableW = Math.max(240, visualRect.width - inset * 2) * compositionScale;
      const availableH = (stacked
        ? Math.max(260, visualRect.height - 20)
        : Math.max(300, Math.min(height * 0.68, visualRect.height + 150))) * compositionScale;
      targetW = Math.min(availableW, availableH * ratio);
      targetH = targetW / ratio;
      centerX = visualLeft + visualRect.width / 2;
      centerY = visualTop + visualRect.height / 2;
      if (stacked) {
        const ringHalfH = targetH / SCENE_H * OUTER_RING_VERTICAL_UNITS;
        centerY = Math.max(centerY, copyBottom + ringHalfH + 12);
        centerY = Math.min(centerY, heroBottom - ringHalfH - 12);
      }
    }

    universe.position.set(
      (centerX / width - 0.5) * visibleWidth,
      (0.5 - centerY / height) * visibleHeight,
      0
    );
    universe.scale.set(
      targetW / (SCENE_W * pxPerWorldUnit),
      targetH / (SCENE_H * pxPerWorldUnit),
      1
    );
    // Keep the static frame correct for reduced-motion and hidden-tab cases.
    renderer.render(scene, camera);
  }

  const resizeObserver = "ResizeObserver" in window
    ? new ResizeObserver(applyLayout)
    : null;
  if (resizeObserver) resizeObserver.observe(canvas.parentElement || document.body);
  window.addEventListener("resize", applyLayout);
  applyLayout();

  // --- Render loop ------------------------------------------------------------
  const clock = new THREE.Clock();
  let frame = 0;
  let running = false;

  function renderFrame() {
    const t = clock.getElapsedTime();

    if (!reducedMotion) {
      camera.position.x = Math.sin(t * 0.045) * 0.05 + eased.x * 0.14;
      camera.position.y = Math.sin(t * 0.037) * 0.035 - eased.y * 0.09;
      camera.lookAt(0, 0, 0);

      universe.rotation.y = BASE_ROT_Y + Math.sin(t * 0.06) * 0.012 + eased.x * 0.4;
      universe.rotation.x = BASE_ROT_X + Math.sin(t * 0.05) * 0.008 - eased.y * 0.22;

      surface.rotation.y = PLANET_START_ROTATION + t * 0.018;
      clouds.rotation.y = CLOUD_START_ROTATION + t * 0.026;
      nebulaMaterial.uniforms.uTime.value = t;
      starField.rotation.z = t * 0.0025;
      brightStars.rotation.z = -t * 0.0015;
      planetHalo.rotation.z = Math.sin(t * 0.08) * 0.08;

      ringGroups.forEach(function (ring) {
        ring.group.rotation.z = ring.config.rz + t * ring.config.speed;
        ring.group.rotation.y = t * ring.config.speed * 0.42;
        ring.trails.forEach(function (trail) {
          trail.mesh.rotation.z = trail.offset + t * ring.config.speed * 3.4;
        });
        ring.nodes.forEach(function (node) {
          const angle = node.angle + t * ring.config.speed * 2.4;
          node.mesh.position.set(
            Math.cos(angle) * ring.config.r,
            Math.sin(angle) * ring.config.r,
            0
          );
        });
      });

      MODULES.forEach(function (config, index) {
        const plane = panelPlanes[index];
        plane.position.y = config.y + Math.sin(t * 0.32 + index * 0.83) * 0.055;
        plane.rotation.y = -0.06 + Math.sin(t * 0.19 + index) * 0.02;
        panelMaterials[index].opacity = 0.90 + Math.sin(t * 0.24 + index * 1.1) * 0.04;
      });

      for (let i = 0; i < DUST_MAX; i += 1) {
        const span = 5.8;
        const drift = (dustBase[i * 3 + 1] + t * dustSpeeds[i] + span / 2) % span - span / 2;
        dustPositions[i * 3] = dustBase[i * 3] + Math.sin(t * 0.11 + i) * 0.03;
        dustPositions[i * 3 + 1] = drift;
        dustPositions[i * 3 + 2] = dustBase[i * 3 + 2];
      }
      dustGeometry.attributes.position.needsUpdate = true;

      eased.x += (pointer.x * 0.055 - eased.x) * 0.025;
      eased.y += (pointer.y * 0.035 - eased.y) * 0.025;
    }

    renderer.render(scene, camera);
  }

  function loop() {
    if (!running) return;
    frame = window.requestAnimationFrame(loop);
    renderFrame();
  }

  function start() {
    if (running || reducedMotion) return;
    running = true;
    loop();
  }

  function stop() {
    running = false;
    if (frame) window.cancelAnimationFrame(frame);
  }

  function onVisibilityChange() {
    if (document.hidden) stop();
    else start();
  }
  document.addEventListener("visibilitychange", onVisibilityChange);

  function resetMotion() {
    eased.x = 0;
    eased.y = 0;
    camera.position.set(0, 0, 16);
    camera.lookAt(0, 0, 0);
    universe.rotation.set(BASE_ROT_X, BASE_ROT_Y, 0);
    surface.rotation.y = PLANET_START_ROTATION;
    clouds.rotation.y = CLOUD_START_ROTATION;
    nebulaMaterial.uniforms.uTime.value = 0;
    starField.rotation.z = 0;
    brightStars.rotation.z = 0;
    ringGroups.forEach(function (ring) {
      ring.group.rotation.z = ring.config.rz;
      ring.group.rotation.y = 0;
      ring.nodes.forEach(function (node) {
        node.mesh.position.set(
          Math.cos(node.angle) * ring.config.r,
          Math.sin(node.angle) * ring.config.r,
          0
        );
      });
    });
    MODULES.forEach(function (config, index) {
      panelPlanes[index].position.y = config.y;
      panelPlanes[index].rotation.y = -0.06;
      panelMaterials[index].opacity = 0.92;
    });
  }

  function onMotionChange(event) {
    reducedMotion = event.matches;
    if (reducedMotion) {
      stop();
      resetMotion();
      renderer.render(scene, camera);
    } else {
      start();
    }
  }
  if (motionQuery.addEventListener) motionQuery.addEventListener("change", onMotionChange);
  else if (motionQuery.addListener) motionQuery.addListener(onMotionChange);

  camera.lookAt(0, 0, 0);
  universe.rotation.set(BASE_ROT_X, BASE_ROT_Y, 0);
  surface.rotation.y = PLANET_START_ROTATION;
  clouds.rotation.y = CLOUD_START_ROTATION;
  ringGroups.forEach(function (ring) {
    ring.nodes.forEach(function (node) {
      node.mesh.position.set(
        Math.cos(node.angle) * ring.config.r,
        Math.sin(node.angle) * ring.config.r,
        0
      );
    });
  });
  renderer.render(scene, camera);
  if (!reducedMotion) start();

  // --- Cleanup ---------------------------------------------------------------
  function dispose() {
    stop();
    document.removeEventListener("visibilitychange", onVisibilityChange);
    document.removeEventListener("nova:themechange", applyTheme);
    document.removeEventListener("nova:languagechange", onHeroLanguageChange);
    if (heroLangObserver) heroLangObserver.disconnect();
    panelTextures.forEach(function (texture) {
      if (texture && typeof texture.dispose === "function") texture.dispose();
    });
    window.removeEventListener("pointermove", onPointerMove);
    window.removeEventListener("resize", applyLayout);
    if (resizeObserver) resizeObserver.disconnect();
    if (motionQuery.removeEventListener) motionQuery.removeEventListener("change", onMotionChange);
    else if (motionQuery.removeListener) motionQuery.removeListener(onMotionChange);
    disposables.forEach(function (resource) {
      if (resource && typeof resource.dispose === "function") resource.dispose();
    });
    renderer.dispose();
  }
  window.addEventListener("pagehide", dispose, { once: true });
})();
