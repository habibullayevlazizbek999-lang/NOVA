/* ==========================================================================
   NOVA — shared interactions
   Navigation, preloader, reveals, counters and toast lifecycle
   ========================================================================== */
(function () {
  "use strict";

  const ready = (fn) => (document.readyState === "loading"
    ? document.addEventListener("DOMContentLoaded", fn)
    : fn());

  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let applyTheme = () => {};

  function initPreloader() {
    const loader = document.getElementById("preloader");
    if (!loader) return;
    const hide = () => window.setTimeout(() => loader.classList.add("is-hidden"), 420);
    if (document.readyState === "complete") hide();
    else window.addEventListener("load", hide, { once: true });
    // Safety net: never trap the interface behind a stuck animation.
    window.setTimeout(() => loader.classList.add("is-hidden"), 2600);
  }

  function initHeader() {
    const header = document.getElementById("siteHeader");
    const progress = document.getElementById("scrollProgress");
    const toggle = document.getElementById("navToggle");
    const links = document.getElementById("navLinks");

    const onScroll = () => {
      const y = window.scrollY || window.pageYOffset;
      if (header) header.classList.toggle("is-scrolled", y > 24);
      if (progress) {
        const height = document.documentElement.scrollHeight - window.innerHeight;
        progress.style.width = `${height > 0 ? (y / height) * 100 : 0}%`;
      }
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    if (toggle && links) {
      const setMenu = (open) => {
        links.classList.toggle("is-open", open);
        toggle.setAttribute("aria-expanded", String(open));
        document.body.classList.toggle("nav-open", open);
        if (open) {
          const first = links.querySelector("a");
          if (first) first.focus();
        }
      };

      toggle.addEventListener("click", () => setMenu(!links.classList.contains("is-open")));
      links.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => setMenu(false)));

      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && links.classList.contains("is-open")) {
          setMenu(false);
          toggle.focus();
        }
      });

      document.addEventListener("click", (event) => {
        if (!links.classList.contains("is-open")) return;
        if (links.contains(event.target) || toggle.contains(event.target)) return;
        setMenu(false);
      });

      window.addEventListener("resize", () => {
        if (window.innerWidth > 900 && links.classList.contains("is-open")) setMenu(false);
      });
    }
  }

  function initInfoSheets() {
    const sheets = Array.from(document.querySelectorAll("[data-sheet-toggle]"));
    if (!sheets.length) return;

    // The world page has two mutually exclusive profile panels; both must
    // follow the same sheet state so switching bodies never hides the sheet.
    const panels = Array.from(document.querySelectorAll(".world-info"));
    const setOpen = (open) => {
      panels.forEach((panel) => panel.classList.toggle("is-open", open));
      sheets.forEach((button) => {
        button.setAttribute("aria-expanded", String(open));
        button.classList.toggle("is-active", open);
      });
    };
    const closeAll = () => setOpen(false);

    sheets.forEach((button) => {
      if (!document.getElementById(button.dataset.sheetToggle)) return;
      button.addEventListener("click", () => {
        const first = panels[0];
        setOpen(first ? !first.classList.contains("is-open") : false);
      });
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 900) closeAll();
    });

    // Escape and outside clicks close the sheet, matching the mobile menu.
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && panels.some((p) => p.classList.contains("is-open"))) {
        closeAll();
        if (sheets[0]) sheets[0].focus();
      }
    });
    document.addEventListener("pointerdown", (event) => {
      if (!panels.some((p) => p.classList.contains("is-open"))) return;
      const target = event.target;
      if (target.closest(".world-info") || target.closest("[data-sheet-toggle]")) return;
      if (target.closest(".world-toolbar") || target.closest(".world-top")) return;
      closeAll();
    });
  }

  function initWorldToolbarMetrics() {
    const shell = document.querySelector(".world-shell");
    const toolbar = document.querySelector(".world-toolbar");
    if (!shell || !toolbar) return;

    // The toolbar wraps differently per language and orientation. Measure it
    // instead of relying on a fixed height so the profile sheet never overlaps.
    const update = () => {
      const height = Math.ceil(toolbar.getBoundingClientRect().height);
      if (height > 0) shell.style.setProperty("--world-toolbar-h", `${height}px`);
    };
    update();
    window.addEventListener("resize", update, { passive: true });
    window.addEventListener("orientationchange", update, { passive: true });
    if (window.ResizeObserver) new ResizeObserver(update).observe(toolbar);
  }

  function initTheme() {
    const root = document.documentElement;
    const button = document.getElementById("themeToggle");
    const meta = document.querySelector('meta[name="theme-color"]');
    const labels = {
      light: button ? button.dataset.labelLight : "Switch to light theme",
      dark: button ? button.dataset.labelDark : "Switch to dark theme"
    };

    applyTheme = (theme, persist) => {
      const next = theme === "light" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      if (button) {
        const target = next === "dark" ? "light" : "dark";
        const label = labels[target];
        button.setAttribute("aria-label", label);
        button.setAttribute("title", label);
      }
      if (meta) meta.setAttribute("content", next === "light" ? "#f4f7fd" : "#050914");
      if (persist) {
        try { localStorage.setItem("nova-theme", next); } catch (error) { /* storage unavailable */ }
      }
      document.dispatchEvent(new CustomEvent("nova:themechange", { detail: { theme: next } }));
    };

    applyTheme(root.getAttribute("data-theme") || "dark", false);
    if (button) {
      button.addEventListener("click", () => {
        applyTheme(root.getAttribute("data-theme") === "light" ? "dark" : "light", true);
      });
    }
  }

  function initLanguageChangeEvents() {
    document.querySelectorAll(".language-switcher").forEach((form) => {
      form.addEventListener("submit", (event) => {
        const button = event.submitter || (event.target && event.target.querySelector(".lang-btn:focus"));
        if (!button || !button.classList.contains("lang-btn")) return;
        const language = button.value || button.getAttribute("lang");
        if (!language) return;
        // The form still submits through NOVA's normal set_language endpoint;
        // this event lets canvas content redraw before the navigation.
        document.dispatchEvent(new CustomEvent("nova:languagechange", {
          detail: { language }
        }));
      });
    });
  }

  function initToasts() {
    document.querySelectorAll(".toast").forEach((toast) => {
      window.setTimeout(() => {
        toast.classList.add("is-leaving");
        window.setTimeout(() => toast.remove(), 400);
      }, 5200);
    });
  }

  function initReveals() {
    const elements = document.querySelectorAll("[data-reveal]");
    if (!elements.length) return;
    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      elements.forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    elements.forEach((el) => observer.observe(el));
  }

  function countUp(el, target) {
    if (prefersReducedMotion) { el.textContent = target.toLocaleString(); return; }
    const duration = 1500;
    const start = performance.now();
    const tick = (now) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = Math.round(target * eased).toLocaleString();
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  function initCounters() {
    const counters = document.querySelectorAll("[data-count]");
    if (!counters.length) return;
    counters.forEach((el) => {
      const target = Number(el.dataset.count) || 0;
      if (!("IntersectionObserver" in window)) { el.textContent = target.toLocaleString(); return; }
      const observer = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting) {
          countUp(el, target);
          observer.disconnect();
        }
      }, { threshold: 0.5 });
      observer.observe(el);
    });
  }

  function initHeroMotion() {
    if (prefersReducedMotion || !window.gsap) return;
    const targets = document.querySelectorAll(".hero-badge, .hero-title span, .hero-subtitle, .hero-actions, .hero-meta");
    if (targets.length) {
      window.gsap.from(targets, {
        y: 30, opacity: 0, duration: 0.95, stagger: 0.09,
        ease: "power3.out", delay: 0.55, clearProps: "all"
      });
    }
    if (window.ScrollTrigger) {
      window.gsap.registerPlugin(window.ScrollTrigger);
      document.querySelectorAll(".section-head").forEach((head) => {
        window.gsap.from(head.children, {
          y: 22, opacity: 0, duration: 0.8, stagger: 0.08, ease: "power2.out",
          scrollTrigger: { trigger: head, start: "top 86%", once: true }
        });
      });
    }
  }

  function initSmoothAnchors() {
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
      anchor.addEventListener("click", (event) => {
        const id = anchor.getAttribute("href").slice(1);
        const target = document.getElementById(id);
        if (!target) return;
        event.preventDefault();
        target.scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth" });
      });
    });
  }

  function initPasswordToggles() {
    document.querySelectorAll('.form-field input[type="password"]').forEach((input) => {
      const field = input.closest('.form-field');
      if (!field || field.querySelector('.password-toggle')) return;
      input.classList.add('has-password-toggle');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'password-toggle';
      btn.setAttribute('aria-label', 'Show password');
      btn.setAttribute('aria-pressed', 'false');
      btn.innerHTML = '<svg class="password-toggle-icon password-toggle-icon--show" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6Z"/><circle cx="12" cy="12" r="2.8"/></svg><svg class="password-toggle-icon password-toggle-icon--hide" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 3l18 18"/><path d="M10.58 6.15A11.5 11.5 0 0 1 12 6c6.5 0 10 6 10 6a15.66 15.66 0 0 1-3.87 4.13M9.13 9.13A2.8 2.8 0 0 0 12 14.8c.73 0 1.4-.28 1.9-.74M6.61 6.61C3.62 8.19 2 12 2 12s3.5 6 10 6a11.4 11.4 0 0 0 5.39-1.39"/></svg>';
      btn.addEventListener('click', () => {
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        btn.setAttribute('aria-pressed', show ? 'true' : 'false');
        btn.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
        field.classList.toggle('is-password-visible', show);
      });
      field.appendChild(btn);
    });
  }

  // Public helper used by other page scripts.
  window.NOVA = {
    toast(message, kind = "info") {
      const stack = document.getElementById("toastStack");
      if (!stack) return;
      const toast = document.createElement("div");
      toast.className = `toast toast--${kind}`;
      const mark = document.createElement("span");
      mark.className = "toast-mark";
      mark.textContent = kind.slice(0, 1).toUpperCase();
      const text = document.createElement("span");
      text.textContent = message;
      toast.append(mark, text);
      stack.append(toast);
      window.setTimeout(() => {
        toast.classList.add("is-leaving");
        window.setTimeout(() => toast.remove(), 400);
      }, 5200);
    },
    csrf() {
      const input = document.querySelector("[name=csrfmiddlewaretoken]");
      return input ? input.value : "";
    },
    setTheme(theme) {
      if (theme === "light" || theme === "dark") applyTheme(theme, true);
    }
  };

  ready(() => {
    initTheme();
    initLanguageChangeEvents();
    initPreloader();
    initHeader();
    initInfoSheets();
    initWorldToolbarMetrics();
    initToasts();
    initReveals();
    initCounters();
    initHeroMotion();
    initSmoothAnchors();
    initPasswordToggles();
  });
})();
