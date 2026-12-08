/* ==========================================================================
   NOVA — AI Studio client

   Real provider calls are disabled in this build. The real endpoint is still
   wired and returns an explicit 503; Demo mode produces clearly labelled,
   locally scripted interactions and never persists a fabricated AI reply.
   ========================================================================== */
(function () {
  "use strict";

  const i18n = (window.NOVA && window.NOVA.i18n) || {};
  const t = (key, fallback) => i18n[key] || fallback;
  const app = document.querySelector(".studio-page");
  if (!app) return;

  const urls = {
    newConversation: app.dataset.newUrl || "/studio/conversations/new/",
    message: app.dataset.messageUrl || "/studio/message/",
    studio: app.dataset.studioUrl || "/studio/"
  };
  const providerEnabled = app.dataset.providerEnabled === "true";

  const form = document.getElementById("chatForm");
  const input = document.getElementById("chatInput");
  const sendBtn = document.getElementById("chatSend");
  const messages = document.getElementById("chatMessages");
  const newBtn = document.getElementById("newConversation");
  const demoToggle = document.getElementById("demoToggle");
  const statusPill = document.getElementById("statusPill");
  const statusText = document.getElementById("statusText");
  const composerHint = document.getElementById("composerHint");
  const chatTitle = document.getElementById("chatTitle");
  const conversationList = document.getElementById("conversationList");
  let thread = document.getElementById("chatThread");
  let conversationId = messages ? messages.dataset.conversationId : "";
  let demoActive = false;
  let busy = false;

  const suggestions = {
    explain: {
      prompt: t("suggestExplain", "Explain a concept simply"),
      reply: t(
        "demoExplain",
        "Demo reply — I would define the idea in one sentence, give a concrete example, then connect it to something you already know. This is a scripted example, not an AI-generated answer."
      )
    },
    plan: {
      prompt: t("suggestPlan", "Help me plan a project"),
      reply: t(
        "demoPlan",
        "Demo reply — Start with the outcome, list three milestones, then choose the smallest first step you can finish today. This is a scripted example, not an AI-generated answer."
      )
    },
    critique: {
      prompt: t("suggestCritique", "Critique my approach"),
      reply: t(
        "demoCritique",
        "Demo reply — Check the goal, the evidence and the weakest assumption. Then change one thing and measure the result. This is a scripted example, not an AI-generated answer."
      )
    }
  };

  function csrf() {
    const token = document.querySelector("[name=csrfmiddlewaretoken]");
    return token ? token.value : "";
  }

  function post(url, body) {
    return fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf(),
        "X-Requested-With": "XMLHttpRequest"
      },
      body: JSON.stringify(body || {})
    });
  }

  async function readData(response) {
    const type = response.headers.get("content-type") || "";
    let data = null;
    if (type.indexOf("application/json") !== -1) {
      try {
        data = await response.json();
      } catch (e) {
        data = null;
      }
    }
    if (response.status === 401 || response.redirected) {
      throw new Error("session");
    }
    if (!response.ok) {
      const message = data && (data.message || data.error);
      const error = new Error(message || `HTTP ${response.status}`);
      error.data = data;
      error.status = response.status;
      throw error;
    }
    if (!data || typeof data !== "object") {
      throw new Error("invalid");
    }
    return data;
  }

  function toast(text, kind) {
    if (window.NOVA && window.NOVA.toast) window.NOVA.toast(text, kind);
  }

  function scrollToBottom() {
    if (messages) messages.scrollTop = messages.scrollHeight;
  }

  function setBusy(value) {
    busy = value;
    if (sendBtn) sendBtn.disabled = value || (!providerEnabled && !demoActive);
    if (input) input.disabled = value || (!providerEnabled && !demoActive);
  }

  function appendNotice(text, kind) {
    if (!messages) return;
    messages.querySelectorAll(".ai-notice--demo").forEach((node) => node.remove());
    const notice = document.createElement("div");
    notice.className = `ai-notice ai-notice--${kind || "demo"}`;
    notice.textContent = text;
    messages.prepend(notice);
  }

  function setDemoMode(active, announce) {
    demoActive = Boolean(active) && !providerEnabled;
    app.classList.toggle("is-demo", demoActive);
    if (demoToggle) {
      demoToggle.textContent = demoActive
        ? t("exitDemo", "Exit demo")
        : t("tryDemo", "Try demo");
      demoToggle.setAttribute("aria-pressed", String(demoActive));
    }
    if (statusText) {
      statusText.textContent = demoActive
        ? t("demoMode", "Demo mode")
        : providerEnabled
          ? t("connected", "Connected")
          : t("standby", "Standby");
    }
    if (statusPill) {
      statusPill.className = `pill ${demoActive || !providerEnabled ? "pill--amber" : "pill--mint"}`;
      const pulse = statusPill.querySelector(".status-pulse");
      if (pulse) pulse.hidden = !(providerEnabled && !demoActive);
    }
    if (composerHint) {
      composerHint.textContent = demoActive
        ? t(
            "demoActiveHint",
            "Demo mode is on. Replies are scripted locally and are never saved as AI responses."
          )
        : providerEnabled
          ? t(
              "realComposerHint",
              "Enter to send · Shift + Enter for a new line · Messages are sent to your configured provider"
            )
          : t(
              "demoComposerHint",
              "Enter to send · Shift + Enter for a new line · Demo replies are scripted locally and are never saved as AI responses"
            );
    }
    setBusy(false);
    if (announce && demoActive) {
      appendNotice(
        t(
          "demoActiveHint",
          "Demo mode is on. Replies are scripted locally and are never saved as AI responses."
        ),
        "demo"
      );
    }
  }

  function buildMessage(role, content, time, options) {
    const opts = options || {};
    const article = document.createElement("article");
    article.className = `msg msg--${role}${opts.demo ? " msg--demo" : ""}${opts.failed ? " msg--failed" : ""}`;
    const avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    avatar.textContent = role === "assistant"
      ? "N"
      : (document.querySelector(".nav-avatar")?.textContent || "ME").trim();
    const body = document.createElement("div");
    body.className = "msg-body";
    const text = document.createElement("span");
    text.className = "msg-text";
    text.textContent = content;
    body.append(text);
    if (opts.badge) {
      const badge = document.createElement("span");
      badge.className = "msg-badge";
      badge.textContent = opts.badge;
      body.append(badge);
    }
    if (opts.note) {
      const note = document.createElement("span");
      note.className = "msg-note";
      note.textContent = opts.note;
      body.append(note);
    }
    const stamp = document.createElement("span");
    stamp.className = "msg-time";
    stamp.textContent = time || new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    body.append(stamp);
    article.append(avatar, body);
    return article;
  }

  function ensureThread() {
    if (thread) return thread;
    document.getElementById("chatEmpty")?.remove();
    if (!messages) return null;
    thread = document.createElement("div");
    thread.className = "chat-thread";
    thread.id = "chatThread";
    messages.append(thread);
    return thread;
  }

  function showEmptyState() {
    if (!messages) return;
    thread = null;
    messages.querySelectorAll("#chatThread, #chatEmpty").forEach((node) => node.remove());
    const empty = document.createElement("div");
    empty.className = "chat-empty";
    empty.id = "chatEmpty";
    const inner = document.createElement("div");
    inner.className = "chat-empty-inner";
    const title = document.createElement("h2");
    title.textContent = t("beginThought", "Begin a thought.");
    const copy = document.createElement("p");
    copy.textContent = t(
      "beginThoughtText",
      "Ask a question, explore an idea or bring a problem. Your conversation is saved to your account."
    );
    const row = document.createElement("div");
    row.className = "chat-suggestions";
    Object.keys(suggestions).forEach((key) => {
      row.append(createSuggestion(key, suggestions[key].prompt));
    });
    inner.append(title, copy, row);
    empty.append(inner);
    messages.append(empty);
    scrollToBottom();
  }

  function createSuggestion(key, label) {
    const button = document.createElement("button");
    button.className = "chat-suggestion";
    button.type = "button";
    button.dataset.prompt = key;
    button.textContent = label;
    return button;
  }

  function useSuggestion(key, field) {
    const item = suggestions[key];
    if (!item) return;
    if (!providerEnabled && !demoActive) setDemoMode(true, true);
    if (!field) return;
    field.value = item.prompt;
    field.focus();
    field.dispatchEvent(new Event("input"));
  }

  function bindSuggestions(scope) {
    scope.querySelectorAll("[data-prompt]").forEach((button) => {
      button.addEventListener("click", () => useSuggestion(button.dataset.prompt, input));
    });
  }

  function showTyping() {
    const target = ensureThread();
    if (!target) return null;
    const article = document.createElement("article");
    article.className = "msg msg--assistant";
    article.id = "typingIndicator";
    const avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    avatar.textContent = "N";
    const body = document.createElement("div");
    body.className = "msg-body";
    const dots = document.createElement("span");
    dots.className = "typing";
    dots.innerHTML = "<i></i><i></i><i></i>";
    body.append(dots);
    article.append(avatar, body);
    target.append(article);
    scrollToBottom();
    return article;
  }

  function removeTyping() {
    document.getElementById("typingIndicator")?.remove();
  }

  function conversationUrl(kind, id) {
    return urls.newConversation.replace(/\/new\/?$/, `/${id}/${kind}/`);
  }

  function updateSidebar(conversation) {
    if (!conversationList) return;
    conversationList.querySelector(".dim")?.remove();
    const item = document.createElement("div");
    item.className = "conversation-item is-active";
    item.dataset.id = conversation.id;
    const link = document.createElement("a");
    link.href = `${urls.studio}?c=${conversation.id}`;
    const title = document.createElement("strong");
    title.textContent = conversation.title || t("newConversation", "New conversation");
    const meta = document.createElement("span");
    meta.textContent = new Date().toLocaleDateString();
    link.append(title, meta);
    const actions = document.createElement("div");
    actions.className = "conversation-actions";
    const rename = document.createElement("button");
    rename.type = "button";
    rename.className = "conversation-rename";
    rename.dataset.rename = String(conversation.id);
    rename.dataset.renameUrl = conversationUrl("rename", conversation.id);
    rename.title = t("renameConversation", "Rename conversation");
    rename.setAttribute("aria-label", rename.title);
    rename.textContent = "✎";
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "conversation-delete";
    remove.dataset.delete = String(conversation.id);
    remove.dataset.deleteUrl = conversationUrl("delete", conversation.id);
    remove.title = t("deleteConversation", "Delete conversation");
    remove.setAttribute("aria-label", remove.title);
    remove.textContent = "×";
    actions.append(rename, remove);
    item.append(link, actions);
    conversationList.querySelectorAll(".conversation-item").forEach((node) => {
      node.classList.remove("is-active");
    });
    conversationList.prepend(item);
  }

  async function startRename(button) {
    const item = button.closest(".conversation-item");
    const title = item?.querySelector("strong");
    if (!item || !title || item.dataset.renaming === "true") return;
    item.dataset.renaming = "true";
    const original = title.textContent;
    const field = document.createElement("input");
    field.type = "text";
    field.className = "conversation-title-input";
    field.maxLength = 140;
    field.value = original;
    field.setAttribute("aria-label", t("renameConversation", "Rename conversation"));
    title.textContent = "";
    title.append(field);
    field.focus();
    field.select();
    let done = false;

    const finish = async (save) => {
      if (done) return;
      done = true;
      const value = field.value.trim();
      title.textContent = original;
      delete item.dataset.renaming;
      if (!save || !value || value === original) return;
      try {
        const response = await post(button.dataset.renameUrl, { title: value });
        const data = await readData(response);
        title.textContent = data.title;
        if (chatTitle && item.classList.contains("is-active")) chatTitle.textContent = data.title;
      } catch (error) {
        toast(
          error.message === "session"
            ? t("sessionExpired", "Session expired. Please sign in again.")
            : error.message || t("couldNotRename", "Could not rename that conversation."),
          "error"
        );
      }
    };

    field.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        finish(true);
      } else if (event.key === "Escape") {
        event.preventDefault();
        finish(false);
      }
    });
    field.addEventListener("blur", () => finish(true));
  }

  function demoResponse(prompt) {
    const needle = prompt.toLowerCase();
    if (needle.indexOf("explain") !== -1) return suggestions.explain.reply;
    if (needle.indexOf("plan") !== -1) return suggestions.plan.reply;
    if (needle.indexOf("critique") !== -1) return suggestions.critique.reply;
    return t(
      "demoGeneric",
      "Demo reply — NOVA would clarify the goal, outline two or three options and suggest a next step. This is a scripted example, not an AI-generated answer."
    );
  }

  if (demoToggle) {
    demoToggle.addEventListener("click", () => setDemoMode(!demoActive, true));
  }
  setDemoMode(false, false);

  bindSuggestions(document);

  if (newBtn) {
    newBtn.addEventListener("click", async () => {
      newBtn.disabled = true;
      try {
        const response = await post(urls.newConversation);
        const data = await readData(response);
        conversationId = String(data.id);
        if (messages) messages.dataset.conversationId = conversationId;
        if (chatTitle) chatTitle.textContent = data.title || t("newConversation", "New conversation");
        showEmptyState();
        updateSidebar(data);
        window.history.replaceState(null, "", data.url);
      } catch (error) {
        toast(
          error.message === "session"
            ? t("sessionExpired", "Session expired. Please sign in again.")
            : error.message || t("couldNotCreate", "Could not create conversation."),
          "error"
        );
      } finally {
        newBtn.disabled = false;
      }
    });
  }

  if (conversationList) {
    conversationList.addEventListener("click", async (event) => {
      const rename = event.target.closest("[data-rename]");
      if (rename) {
        event.preventDefault();
        startRename(rename);
        return;
      }
      const remove = event.target.closest("[data-delete]");
      if (!remove) return;
      event.preventDefault();
      event.stopPropagation();
      if (!window.confirm(t("confirmDelete", "Delete this conversation permanently?"))) return;
      try {
        const response = await post(remove.dataset.deleteUrl);
        const data = await readData(response);
        const item = remove.closest(".conversation-item");
        const wasActive = item?.classList.contains("is-active");
        item?.remove();
        if (wasActive) window.location.href = urls.studio;
        else if (!conversationList.querySelector(".conversation-item")) {
          conversationList.innerHTML = `<p class="dim" style="padding:12px;font-size:.78rem"></p>`;
          conversationList.querySelector(".dim").textContent = t(
            "noConversations",
            "No conversations yet. Start one below."
          );
        }
        if (data && data.id && String(data.id) === conversationId && !wasActive) {
          conversationId = "";
        }
      } catch (error) {
        toast(
          error.message === "session"
            ? t("sessionExpired", "Session expired. Please sign in again.")
            : error.message || t("couldNotDelete", "Could not delete that conversation."),
          "error"
        );
      }
    });
  }

  if (input) {
    input.addEventListener("input", () => {
      input.style.height = "auto";
      input.style.height = `${Math.min(input.scrollHeight, 160)}px`;
    });
    input.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        form?.requestSubmit();
      }
    });
  }

  if (form) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (busy || !input) return;
      const content = input.value.trim();
      if (!content) return;
      if (!providerEnabled && !demoActive) setDemoMode(true, true);

      const target = ensureThread();
      if (!target) return;
      const userMessage = buildMessage("user", content, null, {
        demo: demoActive,
        badge: demoActive
          ? t("demoUnsavedBadge", "DEMO · NOT SAVED")
          : ""
      });
      target.append(userMessage);
      input.value = "";
      input.style.height = "auto";
      showTyping();
      setBusy(true);
      scrollToBottom();

      if (demoActive) {
        window.setTimeout(() => {
          removeTyping();
          target.append(
            buildMessage("assistant", demoResponse(content), null, {
              demo: true,
              badge: t("demoBadge", "DEMO · NOT AI")
            })
          );
          setBusy(false);
          scrollToBottom();
          input.focus();
        }, 420);
        return;
      }

      try {
        const response = await post(urls.message, {
          message: content,
          conversation_id: conversationId ? Number(conversationId) : null
        });
        const data = await readData(response);
        removeTyping();
        if (typeof data.reply !== "string") {
          throw new Error("invalid");
        }
        const created = data.created_at ? new Date(data.created_at) : new Date();
        const stamp = Number.isNaN(created.getTime())
          ? ""
          : created.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
        target.append(buildMessage("assistant", data.reply, stamp));
        if (!conversationId && data.conversation_id) {
          conversationId = String(data.conversation_id);
          messages.dataset.conversationId = conversationId;
          updateSidebar({
            id: data.conversation_id,
            title: chatTitle?.textContent || t("newConversation", "New conversation")
          });
          window.history.replaceState(null, "", `${urls.studio}?c=${data.conversation_id}`);
        }
        setBusy(false);
        scrollToBottom();
        input.focus();
      } catch (error) {
        removeTyping();
        userMessage.classList.add("msg--failed");
        userMessage.querySelector(".msg-body")?.append(
          Object.assign(document.createElement("span"), {
            className: "msg-note",
            textContent: t("notSaved", "Not saved — your message was not sent.")
          })
        );
        const message = error.message === "session"
          ? t("sessionExpired", "Session expired. Please sign in again.")
          : error.message === "invalid"
            ? t("invalidResponse", "Invalid response from the server.")
            : error.message || t("networkMessage", "Network error — your message was not sent.");
        toast(message, "error");
        if (error.data && (error.data.code === "ai_not_configured" || error.data.message)) {
          appendNotice(error.data.message || error.data.error, "warning");
        }
        setBusy(false);
        input.focus();
      }
    });
  }

  scrollToBottom();
})();
