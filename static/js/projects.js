/* ==========================================================================
   NOVA — project catalog interactions (appreciation likes)
   ========================================================================== */
(function () {
  "use strict";

  const i18n = (window.NOVA && window.NOVA.i18n) || {};
  const errorMessage = i18n.appreciationError || "Could not update appreciation. Please try again.";
  const likedText = i18n.liked || "Liked";
  const appreciateText = i18n.appreciate || "Appreciate";
  const confirmDeleteProject = i18n.confirmDeleteProject || "Delete this project permanently?";

  document.querySelectorAll(".delete-project-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm || confirmDeleteProject)) {
        event.preventDefault();
      }
    });
  });

  document.querySelectorAll("[data-like-url]").forEach((button) => {
    button.addEventListener("click", async () => {
      const url = button.dataset.likeUrl;
      if (!url || button.disabled) return;
      button.disabled = true;
      try {
        const response = await fetch(url, {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "X-CSRFToken": window.NOVA ? window.NOVA.csrf() : "",
            "X-Requested-With": "XMLHttpRequest"
          }
        });
        if (!response.ok) throw new Error("Request failed");
        const type = response.headers.get("content-type") || "";
        if (type.indexOf("application/json") === -1) throw new Error("Invalid response");
        const data = await response.json();

        const countEl = button.querySelector(".like-count") || button.querySelector("span") || button;
        countEl.textContent = data.count;
        button.classList.toggle("is-liked", data.liked);
        button.dataset.liked = String(data.liked);
        button.setAttribute("aria-pressed", String(data.liked));
        const label = button.querySelector("span");
        if (label && button.classList.contains("btn")) {
          label.textContent = data.liked ? `♥ ${likedText}` : `♡ ${appreciateText}`;
        }
      } catch (e) {
        if (window.NOVA) window.NOVA.toast(errorMessage, "error");
      } finally {
        button.disabled = false;
      }
    });
  });
})();
