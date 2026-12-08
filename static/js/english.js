/* NOVA English Academy interactions.
   Objective answers are always sent to the server for validation; this script
   only collects inputs, presents feedback and drives local study helpers.
   Placement difficulty and all scoring stay server-side. */
(function () {
  "use strict";

  var NOVA = window.NOVA || {};
  var S = NOVA.i18n || {};
  var prefix = NOVA.languagePrefix || "";
  var endpoints = {
    exercise: prefix + "/english/exercises/check/",
    status: prefix + "/english/vocabulary/status/",
    review: prefix + "/english/vocabulary/review/",
    reflection: prefix + "/english/reflections/",
    placementStart: prefix + "/english/placement/start/",
    placementAnswer: prefix + "/english/placement/answer/"
  };
  var DEFAULT_AUDIO_LABEL = "Synthesized browser speech from transcript";

  function text(key, fallback) {
    return S[key] || fallback;
  }

  function toast(message, kind) {
    if (NOVA.toast) NOVA.toast(message, kind || "info");
  }

  function csrfToken() {
    if (NOVA && typeof NOVA.csrf === "function") {
      var fromForm = NOVA.csrf();
      if (fromForm) return fromForm;
    }
    var input = document.querySelector('[name="csrfmiddlewaretoken"]');
    if (input && input.value) return input.value;
    var match = document.cookie.match(/(^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[2]) : "";
  }

  async function postJSON(url, payload) {
    var response = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken(),
        "X-Requested-With": "XMLHttpRequest"
      },
      body: JSON.stringify(payload || {})
    });
    var data = null;
    try {
      data = await response.json();
    } catch (error) {
      throw new Error(text("englishInvalidResponse", "Invalid response from the server."));
    }
    if (!response.ok || !data.ok) {
      throw new Error(data.error || text("englishRequestFailed", "Could not save your answer. Please try again."));
    }
    return data;
  }

  function uniqueId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return window.crypto.randomUUID();
    }
    return "eng-" + Date.now() + "-" + Math.random().toString(36).slice(2);
  }

  /* --- small DOM helpers (all queries are guarded) ------------------------ */
  function each(nodes, callback) {
    if (!nodes) return;
    Array.prototype.forEach.call(nodes, callback);
  }

  function query(root, selector) {
    var scope = root && typeof root.querySelector === "function" ? root : document;
    return scope.querySelector(selector) || null;
  }

  function queryAll(root, selector) {
    var scope = root && typeof root.querySelectorAll === "function" ? root : document;
    return scope.querySelectorAll(selector);
  }

  function matches(node, selector) {
    if (!node || node.nodeType !== 1) return false;
    var fn = node.matches || node.msMatchesSelector || node.webkitMatchesSelector;
    return fn ? fn.call(node, selector) : false;
  }

  function closest(node, selector) {
    var current = node;
    while (current && current.nodeType === 1) {
      if (matches(current, selector)) return current;
      current = current.parentNode;
    }
    return null;
  }

  function setFeedback(node, message, state) {
    if (!node) return;
    node.textContent = message || "";
    node.classList.remove("is-correct", "is-incorrect");
    if (state) node.classList.add(state === "correct" ? "is-correct" : "is-incorrect");
  }

  function disableFormControls(form) {
    each(queryAll(form, "input, select, textarea, button"), function (node) {
      node.disabled = true;
    });
  }

  function appendCompletionBadge(scopeNode) {
    var block = closest(scopeNode, ".english-daily-block");
    if (!block) return;
    var head = query(block, ".english-daily-block__head");
    if (!head || query(head, ".english-complete-badge")) return;
    var badge = document.createElement("span");
    badge.className = "english-complete-badge";
    badge.textContent = "✓ " + text("englishTaskSaved", "Task saved.");
    head.appendChild(badge);
  }

  function collectAnswer(card) {
    if (!card) return null;
    var type = card.getAttribute("data-type") || "";
    if (type === "multiple_choice" || type === "vocabulary_test" || type === "reading_comprehension" || type === "true_false") {
      var chosen = card.querySelector('input[name="answer"]:checked');
      return chosen ? chosen.value : null;
    }

    if (type === "fill_blanks" || type === "translation" || type === "grammar_correction") {
      var input = card.querySelector("[data-answer-input]");
      if (!input) return null;
      var value = String(input.value || "").trim();
      if (!value) return null;
      if (input.getAttribute("data-split") === "comma") {
        var parts = value.split(/[,;\n]+/).map(function (item) { return item.trim(); }).filter(Boolean);
        return parts.length ? parts : null;
      }
      return value;
    }

    if (type === "sentence_ordering") {
      var widget = card.querySelector("[data-order-widget]");
      if (!widget) return null;
      var order = [];
      try { order = JSON.parse(widget.getAttribute("data-order") || "[]"); } catch (error) { order = []; }
      return order.length ? order : null;
    }

    if (type === "matching") {
      var answer = {};
      var rows = card.querySelectorAll("[data-match-left]");
      for (var i = 0; i < rows.length; i += 1) {
        var select = rows[i].querySelector("select");
        if (!select || !select.value) return null;
        answer[rows[i].getAttribute("data-match-left")] = select.value;
      }
      return Object.keys(answer).length ? answer : null;
    }

    return null;
  }

  async function submitExercise(card) {
    var form = card && card.querySelector("[data-exercise-form]");
    var button = card && card.querySelector("[data-check-exercise]");
    var feedback = card && card.querySelector("[data-feedback]");
    if (!form || !button) return;

    var answer = collectAnswer(card);
    if (answer === null) {
      setFeedback(feedback, text("englishNoAnswer", "Select an answer before checking."), "incorrect");
      return;
    }

    if (button.disabled) return;
    button.disabled = true;
    var clientId = button.getAttribute("data-client-id") || uniqueId();
    button.setAttribute("data-client-id", clientId);
    setFeedback(feedback, text("englishAnswerSaved", "Answer saved."), null);

    try {
      var result = await postJSON(endpoints.exercise, {
        exercise_id: card.getAttribute("data-exercise-id"),
        task_key: card.getAttribute("data-task-key") || "",
        client_id: clientId,
        answer: { answer: answer }
      });
      var prefixMessage = result.correct
        ? text("englishCorrect", "Correct!")
        : text("englishIncorrect", "Not quite.");
      setFeedback(feedback, prefixMessage + " " + (result.feedback || ""), result.correct ? "correct" : "incorrect");
      if (!result.already_saved && result.xp_awarded) {
        toast("+" + result.xp_awarded + " XP", "success");
      }
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
      toast(error.message || text("englishNetworkError", "Network error. Please try again."), "error");
    } finally {
      button.removeAttribute("data-client-id");
      button.disabled = false;
    }
  }

  async function submitSelf(form) {
    if (!form) return;
    var scoreNode = form.querySelector("[data-self-score]");
    var reflectionNode = form.querySelector("[data-self-reflection]");
    var feedback = form.querySelector("[data-feedback]");
    var button = form.querySelector("[data-self-submit]");
    if (!button) return;
    var score = scoreNode ? parseInt(scoreNode.value, 10) : 0;
    var reflection = reflectionNode ? String(reflectionNode.value || "").trim() : "";
    if (!score || score < 1 || score > 5) {
      setFeedback(feedback, text("englishChooseScore", "Choose a score from 1 to 5."), "incorrect");
      return;
    }
    if (!reflection) {
      setFeedback(feedback, text("englishWriteResponse", "Write your response before saving."), "incorrect");
      return;
    }
    var checklist = [];
    form.querySelectorAll("[data-self-check]:checked").forEach(function (node) { checklist.push(node.value); });
    if (button.disabled) return;
    button.disabled = true;
    try {
      await postJSON(endpoints.reflection, {
        kind: form.getAttribute("data-kind"),
        prompt_id: form.getAttribute("data-prompt-id"),
        task_key: form.getAttribute("data-task-key") || "",
        self_score: score,
        checklist: checklist,
        reflection: reflection
      });
      setFeedback(feedback, text("englishSelfSaved", "Self-assessment saved."), "correct");
      toast(text("englishResponseSaved", "Your response was saved."), "success");
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
      toast(error.message || text("englishNetworkError", "Network error. Please try again."), "error");
    } finally {
      button.disabled = false;
    }
  }

  /* --- vocabulary: server-checked quiz + honest self-report fallback ----- */
  async function submitVocabQuiz(form) {
    if (!form) return;
    var task = closest(form, "[data-vocab-task]");
    var card = closest(form, "[data-word-card]");
    /* Feedback may live outside the form (e.g. the daily vocab task wrapper). */
    var feedback = query(form, "[data-feedback]") ||
      (task ? query(task, "[data-feedback]") : null) ||
      (card ? query(card, "[data-feedback]") : null);
    if (form.getAttribute("data-reviewed") === "true") return;

    var chosen = query(form, 'input[name="answer"]:checked');
    if (!chosen) {
      setFeedback(feedback, text("englishNoAnswer", "Select an answer before checking."), "incorrect");
      return;
    }
    var wordId = form.getAttribute("data-word-id") ||
      (task ? task.getAttribute("data-word-id") : (card ? card.getAttribute("data-word-id") : ""));
    var taskKey = form.getAttribute("data-task-key") || (task ? task.getAttribute("data-task-key") : "");
    if (!wordId) {
      setFeedback(feedback, text("englishRequestFailed", "Could not save your answer. Please try again."), "incorrect");
      return;
    }

    var button = query(form, '[data-vocab-quiz-submit], button[type="submit"]');
    if (button && button.disabled) return;
    if (button) button.disabled = true;
    setFeedback(feedback, text("englishAnswerSaved", "Answer saved."), null);

    try {
      var result = await postJSON(endpoints.review, {
        word_id: wordId,
        answer: chosen.value,
        task_key: taskKey || ""
      });
      var correct = result.correct === true;
      var lead = correct
        ? text("englishCorrect", "Correct!")
        : text("englishIncorrect", "Not quite.");
      var note = correct
        ? text("englishVocabMatched", "Your translation matches the word.")
        : text("englishVocabRetry", "Review the word and try again later.");
      setFeedback(feedback, lead + " " + note, correct ? "correct" : "incorrect");
      form.setAttribute("data-reviewed", "true");
      disableFormControls(form);
      appendCompletionBadge(form);
      if (!result.already_saved && result.xp_awarded) toast("+" + result.xp_awarded + " XP", "success");
    } catch (error) {
      if (button) button.disabled = false;
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
    }
  }

  async function submitVocabReview(button) {
    if (!button) return;
    var task = closest(button, "[data-vocab-task]");
    var card = closest(button, "[data-word-card]");
    var wordId = button.getAttribute("data-word-id") ||
      (task ? task.getAttribute("data-word-id") : (card ? card.getAttribute("data-word-id") : ""));
    if (!wordId) return;
    var feedback = card ? card.querySelector("[data-feedback]") : (task ? task.querySelector("[data-feedback]") : null);
    var correct = button.getAttribute("data-correct") === "true";
    var scope = task || card || button;
    if (scope.getAttribute("data-reviewed") === "true") return;
    if (button.disabled) return;
    button.disabled = true;
    try {
      var result = await postJSON(endpoints.review, {
        word_id: wordId,
        correct: correct,
        task_key: button.getAttribute("data-task-key") || ""
      });
      var report = correct
        ? text("englishRemembered", "I remembered it")
        : text("englishPracticeAgain", "I need more practice");
      /* The button path is a self-report. Never present it as server checking. */
      setFeedback(
        feedback,
        text("englishSelfReported", "Self-reported (not checked by the server):") + " " + report,
        correct ? "correct" : "incorrect"
      );
      scope.setAttribute("data-reviewed", "true");
      if (task) appendCompletionBadge(task);
      if (result.xp_awarded) toast("+" + result.xp_awarded + " XP", "success");
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
    } finally {
      button.disabled = false;
    }
  }

  async function submitVocabStatus(button) {
    var card = button.closest("[data-word-card]");
    if (!card || button.disabled) return;
    button.disabled = true;
    try {
      var result = await postJSON(endpoints.status, {
        word_id: button.getAttribute("data-word-id"),
        status: button.getAttribute("data-status")
      });
      card.querySelectorAll("[data-vocab-status]").forEach(function (node) {
        node.classList.toggle("is-active", node.getAttribute("data-status") === result.status);
      });
      var label = card.querySelector(".english-status-label");
      if (label) {
        label.textContent = button.textContent.trim();
        label.className = "english-status-label " + result.status;
      }
      toast(text("englishTaskSaved", "Task saved."), "success");
    } catch (error) {
      toast(error.message || text("englishNetworkError", "Network error. Please try again."), "error");
    } finally {
      button.disabled = false;
    }
  }

  function initSentenceOrdering(widget) {
    if (!widget || widget.__novaOrderReady) return;
    widget.__novaOrderReady = true;

    function render() {
      var order = [];
      try { order = JSON.parse(widget.getAttribute("data-order") || "[]"); } catch (error) { order = []; }
      var target = widget.querySelector("[data-order-target]");
      if (!target) return;
      target.innerHTML = "";
      if (!order.length) {
        var empty = document.createElement("span");
        empty.className = "english-order-empty";
        empty.textContent = "Tap the words in the correct order";
        target.appendChild(empty);
      } else {
        order.forEach(function (value) {
          var chip = document.createElement("button");
          chip.type = "button";
          chip.className = "english-order-chip";
          chip.textContent = value;
          chip.setAttribute("data-remove-token", value);
          chip.addEventListener("click", function () {
            var current = [];
            try { current = JSON.parse(widget.getAttribute("data-order") || "[]"); } catch (error) { current = []; }
            var index = current.indexOf(value);
            if (index >= 0) current.splice(index, 1);
            widget.setAttribute("data-order", JSON.stringify(current));
            render();
          });
          target.appendChild(chip);
        });
      }
      widget.querySelectorAll("[data-token-button]").forEach(function (node) {
        node.classList.toggle("is-used", order.indexOf(node.getAttribute("data-value")) >= 0);
      });
    }
    widget.querySelectorAll("[data-token-button]").forEach(function (node) {
      node.addEventListener("click", function () {
        var order = [];
        try { order = JSON.parse(widget.getAttribute("data-order") || "[]"); } catch (error) { order = []; }
        var value = node.getAttribute("data-value");
        if (order.indexOf(value) < 0) order.push(value);
        widget.setAttribute("data-order", JSON.stringify(order));
        render();
      });
    });
    var reset = widget.querySelector("[data-reset-order]");
    if (reset) reset.addEventListener("click", function () {
      widget.setAttribute("data-order", "[]");
      render();
    });
    render();
  }

  function initTranscript(button) {
    if (!button || button.__novaTranscriptReady) return;
    button.__novaTranscriptReady = true;
    var detail = button.closest(".english-source-text, .english-exam-item");
    var node = detail ? detail.querySelector(".english-details summary") : null;
    if (!node) return;
    button.addEventListener("click", function () {
      node.textContent = detail.querySelector(".english-details").open
        ? text("englishTranscriptShow", "Show transcript")
        : text("englishTranscriptHide", "Hide transcript");
    });
  }

  var activeUtterance = null;
  function speak(textValue) {
    if (!("speechSynthesis" in window)) {
      toast(text("englishNetworkError", "Audio is not supported in this browser."), "info");
      return;
    }
    window.speechSynthesis.cancel();
    var utterance = new SpeechSynthesisUtterance(String(textValue || ""));
    utterance.lang = "en-US";
    utterance.rate = 0.9;
    activeUtterance = utterance;
    window.speechSynthesis.speak(utterance);
  }

  function initTtsLabels() {
    each(queryAll(document, "[data-tts-target]"), function (button, index) {
      if (!button || !button.parentNode) return;
      var labelSource = button;
      while (labelSource && labelSource.nodeType === 1 && !labelSource.getAttribute("data-audio-label")) {
        labelSource = labelSource.parentNode;
      }
      var labelText = (labelSource && typeof labelSource.getAttribute === "function" &&
        labelSource.getAttribute("data-audio-label")) ||
        text("englishSynthesizedSpeech", DEFAULT_AUDIO_LABEL);
      var sibling = button.nextElementSibling;
      var label = sibling && matches(sibling, ".english-audio-label") ? sibling : null;
      if (!label) {
        label = document.createElement("span");
        label.className = "english-audio-label";
        button.parentNode.insertBefore(label, button.nextSibling);
      }
      label.textContent = labelText;
      var labelId = label.id || ("english-audio-label-" + (index + 1));
      label.id = labelId;
      var described = button.getAttribute("aria-describedby") || "";
      if (described.indexOf(labelId) < 0) {
        button.setAttribute("aria-describedby", described ? described + " " + labelId : labelId);
      }
    });
  }

  function initFlashcards() {
    var deck = document.querySelector("[data-flashcard-deck]");
    var card = document.querySelector("[data-flashcard]");
    if (!deck || !card) return;
    var words = Array.prototype.map.call(document.querySelectorAll("[data-word-card]"), function (node) {
      return {
        word: node.getAttribute("data-word") || "",
        pronunciation: node.getAttribute("data-pronunciation") || "",
        translation: node.getAttribute("data-translation") || "",
        example: node.getAttribute("data-example") || ""
      };
    });
    if (!words.length) return;
    var index = 0;
    var flipButton = deck.querySelector("[data-flip-card]");
    var speakButton = deck.querySelector("[data-speak-word]");

    function render() {
      var word = words[index];
      card.classList.remove("is-flipped");
      card.querySelector("[data-flashcard-word]").textContent = word.word;
      card.querySelector("[data-flashcard-pronunciation]").textContent = word.pronunciation;
      card.querySelector("[data-flashcard-translation]").textContent = word.translation;
      card.querySelector(".english-flashcard__face.is-back span").textContent = word.example;
      if (speakButton) speakButton.setAttribute("data-text", word.word);
    }
    function flip() { card.classList.toggle("is-flipped"); }
    function move(step) { index = (index + step + words.length) % words.length; render(); }

    if (flipButton) flipButton.addEventListener("click", flip);
    card.addEventListener("click", flip);
    card.addEventListener("keydown", function (event) {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); flip(); }
    });
    var previous = deck.querySelector("[data-prev-card]");
    var next = deck.querySelector("[data-next-card]");
    if (previous) previous.addEventListener("click", function () { move(-1); });
    if (next) next.addEventListener("click", function () { move(1); });
    render();
  }

  /* --- timers: honest elapsed time, no server-side enforcement ---------- */
  var timerControllers = [];

  function formatClock(seconds) {
    var value = Math.max(0, Math.floor(seconds || 0));
    var minutes = Math.floor(value / 60);
    var remainder = value % 60;
    return (minutes < 10 ? "0" : "") + minutes + ":" + (remainder < 10 ? "0" : "") + remainder;
  }

  function timerScope(element) {
    return closest(element, "form, [data-lab-form], [data-mock-submit], [data-exercise-card], .english-card, .english-exam-item") || element;
  }

  function stopTimer(controller) {
    if (!controller) return;
    if (controller.interval) window.clearInterval(controller.interval);
    controller.interval = 0;
  }

  function tickTimer(controller) {
    if (!controller || !controller.started) return;
    var elapsed = Math.floor((Date.now() - controller.startedAt) / 1000);
    if (elapsed < 0) elapsed = 0;
    controller.elapsed = elapsed;
    var remaining = controller.countdown ? Math.max(0, controller.duration - elapsed) : elapsed;
    if (controller.display) controller.display.textContent = formatClock(remaining);
    controller.element.setAttribute("data-elapsed-seconds", String(elapsed));
    if (controller.scope) controller.scope.setAttribute("data-elapsed-seconds", String(elapsed));
    if (controller.countdown && remaining <= 0) {
      stopTimer(controller);
      if (controller.status) {
        setFeedback(controller.status, text("englishTimeUp", "Time is up. You can still submit your work."), "incorrect");
      }
    }
  }

  function startTimer(controller) {
    if (!controller || controller.running) return;
    controller.running = true;
    controller.startedAt = Date.now();
    controller.interval = window.setInterval(function () { tickTimer(controller); }, 500);
    tickTimer(controller);
  }

  function initTimer(element) {
    if (!element) return;
    if (element.__novaTimer) return element.__novaTimer;
    var raw = element.getAttribute("data-exam-timer");
    var parsed = parseInt(raw, 10);
    if (isNaN(parsed) || parsed < 0) parsed = 0;
    var scope = timerScope(element);
    var controller = {
      element: element,
      scope: scope,
      display: query(element, "[data-timer-display]") || query(scope, "[data-timer-display]"),
      status: query(scope, "[data-timer-status]"),
      duration: parsed,
      countdown: parsed > 0,
      elapsed: 0,
      startedAt: 0,
      running: false,
      interval: 0
    };
    element.__novaTimer = controller;
    timerControllers.push(controller);
    controller.display = controller.display || element;
    if (parsed > 0) controller.display.textContent = formatClock(parsed);
    else controller.display.textContent = "00:00";
    element.setAttribute("data-elapsed-seconds", "0");
    if (scope) scope.setAttribute("data-elapsed-seconds", "0");

    var hasStartButton = queryAll(scope, "[data-timer-start]").length > 0;
    if (!hasStartButton) startTimer(controller);
    return controller;
  }

  function elapsedFor(node) {
    var candidates = [];
    var scope = timerScope(node);
    if (scope) candidates.push(scope);
    var card = closest(node, ".english-card, .english-exam-item, [data-exercise-card]");
    if (card && candidates.indexOf(card) < 0) candidates.push(card);
    if (node && candidates.indexOf(node) < 0) candidates.push(node);
    for (var i = 0; i < candidates.length; i += 1) {
      var current = candidates[i];
      if (!current || !current.getAttribute) continue;
      var stored = current.getAttribute("data-elapsed-seconds");
      if (stored !== null && !isNaN(parseInt(stored, 10))) return parseInt(stored, 10);
      var timer = query(current, "[data-exam-timer]");
      if (!timer && matches(current, "[data-exam-timer]")) timer = current;
      if (timer) {
        var storedTimer = timer.getAttribute("data-elapsed-seconds");
        if (storedTimer !== null && !isNaN(parseInt(storedTimer, 10))) return parseInt(storedTimer, 10);
        if (timer.__novaTimer) return timer.__novaTimer.elapsed;
      }
    }
    return 0;
  }

  /* --- mock tests: authoritative submission ------------------------------ */
  function firstNumber() {
    for (var i = 0; i < arguments.length; i += 1) {
      var value = arguments[i];
      if (value === null || value === undefined || value === "") continue;
      var number = parseInt(value, 10);
      if (!isNaN(number)) return number;
    }
    return null;
  }

  function mockResultMessage(result) {
    var attempt = result.attempt || {};
    var score = firstNumber(result.score, attempt.score);
    var maxScore = firstNumber(result.max_score, attempt.max_score);
    var correct = firstNumber(result.correct_count, attempt.correct_count);
    var total = firstNumber(result.total_count, attempt.total_count);
    var parts = [];
    if (result.already_saved) parts.push(text("englishAlreadySaved", "Already saved."));
    if (score !== null && maxScore !== null) {
      parts.push(text("englishScoreLabel", "Score") + ": " + score + " / " + maxScore);
    } else if (score !== null) {
      parts.push(text("englishScoreLabel", "Score") + ": " + score);
    }
    if (correct !== null && total !== null) {
      parts.push(text("englishCorrectCount", "Correct") + ": " + correct + " / " + total);
    } else if (correct !== null) {
      parts.push(text("englishCorrectCount", "Correct") + ": " + correct);
    }
    if (!parts.length) {
      return text("englishMockSaved", "Your attempt was saved. Your score is shown in your attempt history.");
    }
    return parts.join(" · ");
  }

  async function submitMock(form) {
    if (!form || form.__novaMockBusy) return;
    form.__novaMockBusy = true;
    var feedback = query(form, "[data-mock-feedback]") || query(document, "[data-mock-feedback]");
    var button = query(form, '[data-mock-submit], button[type="submit"]');
    if (button && button.disabled) { form.__novaMockBusy = false; return; }
    if (button) button.disabled = true;

    var url = form.getAttribute("data-submit-url") || form.getAttribute("action") || "";
    if (!url) {
      url = prefix + "/english/mock-tests/" + (form.getAttribute("data-mock-id") || "") + "/submit/";
    }
    var cards = queryAll(form, "[data-exercise-card]:not([data-placement-answer])");
    if (!cards.length) cards = queryAll(document, ".english-exam-items [data-exercise-card]:not([data-placement-answer])");
    if (!cards.length) cards = queryAll(document, "[data-exercise-card]:not([data-placement-answer])");

    var answers = {};
    each(cards, function (card) {
      var exerciseId = card.getAttribute("data-exercise-id");
      if (!exerciseId) return;
      var answer = collectAnswer(card);
      if (answer !== null && answer !== undefined) answers[exerciseId] = answer;
    });
    var clientId = form.getAttribute("data-client-id") || uniqueId();
    form.setAttribute("data-client-id", clientId);

    try {
      var result = await postJSON(url, {
        answers: answers,
        elapsed_seconds: elapsedFor(form),
        client_id: clientId
      });
      var state = result.correct === true || result.passed === true ? "correct" : null;
      setFeedback(feedback, mockResultMessage(result), state);
      if (!result.already_saved && result.xp_awarded) toast("+" + result.xp_awarded + " XP", "success");
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
      toast(error.message || text("englishNetworkError", "Network error. Please try again."), "error");
    } finally {
      form.__novaMockBusy = false;
      if (button) button.disabled = false;
    }
  }

  async function initMockCheck(button) {
    var cards = Array.prototype.slice.call(document.querySelectorAll(".english-mock-hero ~ .english-exam-items [data-exercise-card]"));
    if (!cards.length) cards = Array.prototype.slice.call(document.querySelectorAll("[data-exercise-card]"));
    var feedback = document.querySelector("[data-mock-feedback]");
    if (button.disabled) return;
    button.disabled = true;
    var correct = 0;
    for (var i = 0; i < cards.length; i += 1) {
      await submitExercise(cards[i]);
      var note = cards[i].querySelector("[data-feedback]");
      if (note && note.classList.contains("is-correct")) correct += 1;
    }
    if (feedback) {
      feedback.textContent = correct + " / " + cards.length + " " + text("englishCorrect", "Correct!");
      feedback.classList.add(correct === cards.length ? "is-correct" : "is-incorrect");
    }
    button.disabled = false;
  }

  /* --- lab / exam self-assessment --------------------------------------- */
  async function submitLabForm(form) {
    if (!form || form.__novaLabBusy) return;
    var feedback = query(form, "[data-feedback]");
    var reflectionNode = query(form, 'textarea[name="reflection"]') || query(form, "[data-self-reflection]");
    var scoreNode = query(form, 'select[name="self_score"]') || query(form, "[data-self-score]");
    var checklistNodes = queryAll(form, 'input[type="checkbox"][name="checklist"]:checked');
    if (!checklistNodes.length) checklistNodes = queryAll(form, "[data-self-check]:checked");

    var reflection = reflectionNode ? String(reflectionNode.value || "").trim() : "";
    if (reflectionNode && !reflection) {
      setFeedback(feedback, text("englishWriteResponse", "Write your response before saving."), "incorrect");
      return;
    }
    var score = null;
    if (scoreNode) {
      score = parseInt(scoreNode.value, 10);
      if (isNaN(score) || score < 1 || score > 5) {
        setFeedback(feedback, text("englishChooseScore", "Choose a score from 1 to 5."), "incorrect");
        return;
      }
    }
    var checklist = [];
    each(checklistNodes, function (node) { checklist.push(node.value); });

    var hidden = query(form, 'input[name="client_id"]');
    if (!hidden) {
      hidden = document.createElement("input");
      hidden.type = "hidden";
      hidden.name = "client_id";
      form.appendChild(hidden);
    }
    if (!hidden.value) hidden.value = uniqueId();

    var url = form.getAttribute("data-submit-url") || form.getAttribute("action") || "";
    if (!url) {
      setFeedback(feedback, text("englishRequestFailed", "Could not save your answer. Please try again."), "incorrect");
      return;
    }
    var button = query(form, '[data-lab-submit], button[type="submit"]');
    if (button && button.disabled) return;
    if (button) button.disabled = true;
    form.__novaLabBusy = true;
    setFeedback(feedback, text("englishAnswerSaved", "Answer saved."), null);

    try {
      var result = await postJSON(url, {
        reflection: reflection,
        checklist: checklist,
        self_score: score,
        elapsed_seconds: elapsedFor(form),
        client_id: hidden.value
      });
      if (result.already_saved) {
        setFeedback(feedback, text("englishAlreadySaved", "Already saved."), "correct");
      } else {
        setFeedback(feedback, text("englishSelfSaved", "Self-assessment saved."), "correct");
      }
      if (!result.already_saved && result.xp_awarded) toast("+" + result.xp_awarded + " XP", "success");
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
      toast(error.message || text("englishNetworkError", "Network error. Please try again."), "error");
    } finally {
      form.__novaLabBusy = false;
      if (button) button.disabled = false;
    }
  }

  /* --- placement: server-driven adaptive questions ---------------------- */
  function placementContainer(node) {
    if (!node) return document.body;
    var runtimeWidget = closest(node, "[data-placement-widget]");
    if (runtimeWidget) return runtimeWidget;
    var declared = closest(node, "[data-placement]");
    if (declared) return matches(declared, "form") ? (declared.parentNode || declared) : declared;
    if (matches(node, "[data-placement-answer]")) {
      var mount = closest(node.parentNode, "[data-placement-question]");
      return (mount && mount.parentNode) || node.parentNode || node;
    }
    var form = closest(node, "form");
    if (form) return form.parentNode || form;
    return node;
  }

  function placementState(container) {
    if (!container) return { sessionId: "", busy: false, clientId: uniqueId(), answered: 0, total: 0 };
    if (!container.__novaPlacement) {
      var hidden = query(container, 'input[name="session_id"], [data-placement-session]');
      if (!hidden) {
        hidden = document.createElement("input");
        hidden.type = "hidden";
        hidden.name = "session_id";
        container.appendChild(hidden);
      }
      container.__novaPlacement = {
        sessionId: "",
        busy: false,
        clientId: uniqueId(),
        answered: 0,
        total: 0,
        hidden: hidden
      };
    }
    return container.__novaPlacement;
  }

  function placementMount(container) {
    var mount = query(container, "[data-placement-question]");
    if (!mount) {
      mount = document.createElement("div");
      mount.className = "english-placement-question";
      mount.setAttribute("data-placement-question", "");
      container.appendChild(mount);
    }
    return mount;
  }

  function placementProgress(container, answered, total) {
    var state = placementState(container);
    if (typeof answered === "number" && isFinite(answered)) state.answered = answered;
    if (typeof total === "number" && isFinite(total) && total > 0) state.total = total;
    var row = query(container, "[data-placement-progress]");
    if (!row) {
      row = document.createElement("div");
      row.className = "english-progress-row";
      row.setAttribute("data-placement-progress", "");
      var mount = query(container, "[data-placement-question]");
      if (mount && mount.parentNode) mount.parentNode.insertBefore(row, mount);
      else container.insertBefore(row, container.firstChild);
    }
    var percent = state.total ? Math.min(100, Math.round(state.answered / state.total * 100)) : 0;
    row.innerHTML = "";
    var label = document.createElement("span");
    label.className = "english-progress-label";
    label.textContent = text("englishAnswered", "Answered") + " " + state.answered + " / " + state.total;
    var track = document.createElement("span");
    track.className = "english-progress";
    track.setAttribute("role", "progressbar");
    track.setAttribute("aria-valuemin", "0");
    track.setAttribute("aria-valuemax", String(state.total));
    track.setAttribute("aria-valuenow", String(state.answered));
    track.setAttribute("aria-label", label.textContent);
    var fill = document.createElement("span");
    fill.style.width = percent + "%";
    track.appendChild(fill);
    row.appendChild(label);
    row.appendChild(track);
  }

  function placementResultUrl(root, sessionId) {
    var template = "";
    var direct = "";
    var sources = [root, closest(root, "form"), query(document, "[data-result-template]")];
    each(sources, function (node) {
      if (!node || !node.getAttribute) return;
      if (!template) template = node.getAttribute("data-result-template") || "";
      if (!direct) direct = node.getAttribute("data-result-url") || "";
    });
    var url = template || direct || (prefix + "/english/placement/result/" + sessionId + "/");
    url = String(url)
      .replace(/\{session_id\}/g, sessionId)
      .replace(/\{sessionId\}/g, sessionId)
      .replace(/__SESSION_ID__/g, sessionId)
      .replace(/\{\{session_id\}\}/g, sessionId);
    if (template && url === template && /\/(\d+)\/$/.test(url)) {
      url = url.replace(/\/\d+\/$/, "/" + sessionId + "/");
    } else if (template && /\/(?:placement\/)?result\/$/.test(url)) {
      url += sessionId + "/";
    }
    if (url.charAt(0) === "/" && prefix && url.indexOf("/english/") < 0 && url.indexOf(prefix + "/") !== 0) {
      url = prefix + url;
    }
    return url;
  }

  function placementOptionValue(option) {
    if (option === null || option === undefined) return "";
    if (typeof option === "string" || typeof option === "number") return String(option);
    if (option.value !== undefined && option.value !== null) return String(option.value);
    if (option.label !== undefined && option.label !== null) return String(option.label);
    return "";
  }

  function renderPlacementQuestion(container, question) {
    var mount = placementMount(container);
    mount.innerHTML = "";
    if (!question) return;
    var view = question.exercise || {};
    var ex = view.data ? view.data : view;
    if (!ex) return;
    var type = String(ex.type || "");
    var uid = "placement-" + String(question.question_id || "").replace(/[^a-zA-Z0-9_-]/g, "-") + "-" + Math.random().toString(36).slice(2, 7);

    var card = document.createElement("form");
    card.className = "english-placement-card";
    card.setAttribute("data-placement-answer", "");
    card.setAttribute("data-question-id", String(question.question_id || ""));
    card.setAttribute("data-type", type);
    card.setAttribute("data-exercise-id", String(ex.id || ""));
    card.setAttribute("novalidate", "novalidate");

    var head = document.createElement("div");
    head.className = "english-exercise__head";
    var headCopy = document.createElement("div");
    var label = document.createElement("span");
    label.className = "english-label";
    label.textContent = text("englishPlacementQuestion", "Placement question");
    var prompt = document.createElement("h3");
    prompt.textContent = String(ex.prompt || "");
    headCopy.appendChild(label);
    headCopy.appendChild(prompt);
    if (ex.prompt_uz) {
      var uz = document.createElement("p");
      uz.className = "english-exercise__uz";
      uz.textContent = String(ex.prompt_uz);
      headCopy.appendChild(uz);
    }
    head.appendChild(headCopy);
    card.appendChild(head);

    var radioTypes = ["multiple_choice", "vocabulary_test", "reading_comprehension", "true_false"];
    if (radioTypes.indexOf(type) >= 0) {
      var options = ex.options;
      if (!options || !options.length) {
        options = type === "true_false"
          ? [{ value: "true", label: "True" }, { value: "false", label: "False" }]
          : [];
      }
      var fieldset = document.createElement("fieldset");
      fieldset.className = "english-check-fieldset";
      var legend = document.createElement("legend");
      legend.textContent = text("englishChooseOne", "Choose one answer.");
      fieldset.appendChild(legend);
      var optionsWrap = document.createElement("div");
      optionsWrap.className = "english-options";
      each(options, function (option, index) {
        var value = placementOptionValue(option);
        var optionLabel = (option && typeof option === "object" && option.label !== undefined && option.label !== null)
          ? String(option.label)
          : value;
        var row = document.createElement("label");
        row.className = "english-option";
        var input = document.createElement("input");
        input.type = "radio";
        input.name = "answer";
        input.value = value;
        input.id = uid + "-opt-" + index;
        row.setAttribute("for", input.id);
        var span = document.createElement("span");
        span.textContent = optionLabel;
        row.appendChild(input);
        row.appendChild(span);
        optionsWrap.appendChild(row);
      });
      fieldset.appendChild(optionsWrap);
      card.appendChild(fieldset);
    } else if (type === "fill_blanks" || type === "translation" || type === "grammar_correction") {
      var isList = String(ex.answer_shape || "") === "list";
      var field = document.createElement("label");
      field.className = "english-field";
      var fieldLabel = document.createElement("span");
      fieldLabel.textContent = isList
        ? text("englishListHint", "Write the answers in order, separated by commas")
        : text("englishYourAnswer", "Your answer");
      var inputNode = isList ? document.createElement("input") : document.createElement("textarea");
      if (isList) {
        inputNode.type = "text";
        inputNode.setAttribute("data-split", "comma");
        inputNode.placeholder = "a, b, c";
        inputNode.autocomplete = "off";
      } else {
        inputNode.rows = 3;
      }
      inputNode.setAttribute("data-answer-input", "");
      inputNode.setAttribute("aria-label", fieldLabel.textContent);
      field.appendChild(fieldLabel);
      field.appendChild(inputNode);
      card.appendChild(field);
    } else if (type === "sentence_ordering") {
      var orderWrap = document.createElement("div");
      orderWrap.className = "english-order";
      orderWrap.setAttribute("data-order-widget", "");
      orderWrap.setAttribute("data-order", "[]");
      var bank = document.createElement("div");
      bank.className = "english-token-bank";
      each(ex.tokens || [], function (token) {
        var value = placementOptionValue(token);
        var tokenLabel = (token && typeof token === "object" && token.label !== undefined && token.label !== null)
          ? String(token.label)
          : value;
        var tokenButton = document.createElement("button");
        tokenButton.type = "button";
        tokenButton.className = "english-token";
        tokenButton.setAttribute("data-token-button", "");
        tokenButton.setAttribute("data-value", value);
        tokenButton.textContent = tokenLabel;
        bank.appendChild(tokenButton);
      });
      var target = document.createElement("div");
      target.className = "english-order-target";
      target.setAttribute("data-order-target", "");
      target.setAttribute("aria-live", "polite");
      target.innerHTML = '<span class="english-order-empty">Tap the words in the correct order</span>';
      var reset = document.createElement("button");
      reset.type = "button";
      reset.className = "english-link-button";
      reset.setAttribute("data-reset-order", "");
      reset.textContent = text("englishResetOrder", "Reset order");
      orderWrap.appendChild(bank);
      orderWrap.appendChild(target);
      orderWrap.appendChild(reset);
      card.appendChild(orderWrap);
      initSentenceOrdering(orderWrap);
    } else if (type === "matching") {
      var pairs = ex.pairs || [];
      var rights = [];
      each(pairs, function (pair) {
        var right = placementOptionValue(pair && typeof pair === "object" ? pair.right : pair);
        if (rights.indexOf(right) < 0) rights.push(right);
      });
      var matchWrap = document.createElement("div");
      matchWrap.className = "english-matching";
      each(pairs, function (pair) {
        var left = pair && typeof pair === "object" ? placementOptionValue(pair.left) : placementOptionValue(pair);
        var row = document.createElement("div");
        row.className = "english-match-row";
        row.setAttribute("data-match-left", left);
        var leftNode = document.createElement("span");
        leftNode.className = "english-match-left";
        leftNode.textContent = left;
        var select = document.createElement("select");
        select.className = "english-match-select";
        select.setAttribute("aria-label", text("englishMatchFor", "Choose the match for") + " " + left);
        var empty = document.createElement("option");
        empty.value = "";
        empty.textContent = text("englishChoosePlaceholder", "Choose...");
        select.appendChild(empty);
        each(rights, function (right) {
          var option = document.createElement("option");
          option.value = right;
          option.textContent = right;
          select.appendChild(option);
        });
        row.appendChild(leftNode);
        row.appendChild(select);
        matchWrap.appendChild(row);
      });
      card.appendChild(matchWrap);
    } else {
      var fallbackField = document.createElement("label");
      fallbackField.className = "english-field";
      var fallbackLabel = document.createElement("span");
      fallbackLabel.textContent = text("englishYourAnswer", "Your answer");
      var fallbackInput = document.createElement("input");
      fallbackInput.type = "text";
      fallbackInput.setAttribute("data-answer-input", "");
      fallbackInput.setAttribute("aria-label", fallbackLabel.textContent);
      fallbackField.appendChild(fallbackLabel);
      fallbackField.appendChild(fallbackInput);
      card.appendChild(fallbackField);
    }

    var actions = document.createElement("div");
    actions.className = "english-exercise__actions";
    var submitButton = document.createElement("button");
    submitButton.type = "submit";
    submitButton.className = "btn btn--primary btn--sm";
    submitButton.setAttribute("data-placement-submit", "");
    submitButton.textContent = text("englishCheckAnswer", "Check answer");
    var feedback = document.createElement("span");
    feedback.className = "english-feedback";
    feedback.setAttribute("data-feedback", "");
    feedback.setAttribute("aria-live", "polite");
    actions.appendChild(submitButton);
    actions.appendChild(feedback);
    card.appendChild(actions);

    mount.appendChild(card);
    var firstControl = query(card, 'input:not([type="hidden"]), textarea, select, button');
    if (firstControl && typeof firstControl.focus === "function") {
      try { firstControl.focus(); } catch (error) { /* focus is best effort */ }
    }
  }

  async function startPlacement(source) {
    var container = placementContainer(source);
    var state = placementState(container);
    /* Pin the resolved container so later answer cards share this state. */
    container.setAttribute("data-placement-widget", "");
    if (state.busy || state.sessionId) return;
    state.busy = true;
    var button = source && matches(source, "form") ? query(container, "[data-placement-start]") : source;
    if (button && button.tagName !== "FORM") button.disabled = true;
    var feedback = query(container, "[data-placement-status]") || query(container, "[data-feedback]");
    setFeedback(feedback, text("englishPlacementStarting", "Starting placement…"), null);

    try {
      var result = await postJSON(endpoints.placementStart, { client_id: state.clientId });
      state.sessionId = result.session_id;
      if (state.hidden) state.hidden.value = String(result.session_id);
      container.setAttribute("data-session-id", String(result.session_id));
      placementProgress(container, result.answered, result.total);
      if (result.question) {
        renderPlacementQuestion(container, result.question);
      } else {
        setFeedback(feedback, text("englishPlacementUnavailable", "No placement questions are available right now."), "incorrect");
      }
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
    } finally {
      state.busy = false;
      if (button && button.tagName !== "FORM") button.disabled = false;
    }
  }

  async function submitPlacementAnswer(form) {
    var container = placementContainer(form);
    var state = placementState(container);
    var feedback = query(form, "[data-feedback]");
    if (state.busy) return;
    if (!state.sessionId) {
      setFeedback(feedback, text("englishPlacementRestart", "Start the placement again before answering."), "incorrect");
      return;
    }
    var answer = collectAnswer(form);
    if (answer === null) {
      setFeedback(feedback, text("englishNoAnswer", "Select an answer before checking."), "incorrect");
      return;
    }
    state.busy = true;
    var button = query(form, '[data-placement-submit], button[type="submit"]');
    if (button) button.disabled = true;
    setFeedback(feedback, text("englishAnswerSaved", "Answer saved."), null);

    try {
      var result = await postJSON(endpoints.placementAnswer, {
        session_id: state.sessionId,
        question_id: form.getAttribute("data-question-id") || "",
        answer: { answer: answer }
      });
      var lead = result.correct
        ? text("englishCorrect", "Correct!")
        : text("englishIncorrect", "Not quite.");
      setFeedback(feedback, lead + " " + (result.feedback || ""), result.correct ? "correct" : "incorrect");

      if (typeof result.answered === "number" || typeof result.total === "number") {
        placementProgress(container, result.answered, result.total);
      } else {
        state.answered = Math.min(state.total || state.answered + 1, state.answered + 1);
        placementProgress(container, state.answered, state.total);
      }

      if (result.completed === true) {
        var resultUrl = placementResultUrl(container, state.sessionId);
        if (resultUrl) {
          window.location.assign(resultUrl);
        } else {
          setFeedback(feedback, text("englishPlacementFinished", "Placement complete."), "correct");
        }
        return;
      }
      if (result.question) {
        renderPlacementQuestion(container, result.question);
      } else {
        setFeedback(feedback, text("englishPlacementFinished", "Placement complete."), "correct");
        var finishUrl = placementResultUrl(container, state.sessionId);
        if (finishUrl) window.location.assign(finishUrl);
      }
    } catch (error) {
      setFeedback(feedback, error.message || text("englishNetworkError", "Network error. Please try again."), "incorrect");
    } finally {
      state.busy = false;
      if (button) button.disabled = false;
    }
  }

  /* --- local-only microphone recording ---------------------------------- */
  var recordingStates = [];

  function recordingScope(node) {
    return closest(node, "[data-record-panel], .english-record-panel") || closest(node, ".english-card") || node.parentNode;
  }

  function getRecordingState(button) {
    var scope = recordingScope(button);
    if (!scope) return null;
    if (scope.__novaRecording) return scope.__novaRecording;
    var start = query(scope, "[data-record-start]");
    var stop = query(scope, "[data-record-stop]");
    var status = query(scope, "[data-record-status]");
    if (!status) {
      status = document.createElement("p");
      status.className = "english-feedback";
      status.setAttribute("data-record-status", "");
      status.setAttribute("aria-live", "polite");
      scope.appendChild(status);
    }
    var playback = query(scope, "[data-record-playback]");
    if (!playback) {
      playback = document.createElement("audio");
      playback.className = "english-record-playback";
      playback.setAttribute("data-record-playback", "");
      playback.controls = true;
      playback.hidden = true;
      scope.appendChild(playback);
    }
    var state = {
      scope: scope,
      start: start,
      stop: stop,
      status: status,
      playback: playback,
      recorder: null,
      stream: null,
      chunks: [],
      url: ""
    };
    scope.__novaRecording = state;
    recordingStates.push(state);
    if (start) { start.setAttribute("aria-pressed", "false"); }
    if (stop) { stop.setAttribute("aria-pressed", "false"); stop.disabled = true; }

    var supported = !!(navigator.mediaDevices &&
      typeof navigator.mediaDevices.getUserMedia === "function" &&
      window.MediaRecorder);
    if (!supported) {
      if (start) start.disabled = true;
      if (stop) stop.disabled = true;
      setFeedback(status, text("englishRecordUnsupported", "Recording is not supported in this browser. No audio was captured."), "incorrect");
    }
    return state;
  }

  function releaseRecording(state) {
    if (!state) return;
    if (state.stream && typeof state.stream.getTracks === "function") {
      each(state.stream.getTracks(), function (track) {
        if (typeof track.stop === "function") track.stop();
      });
    }
    state.stream = null;
    if (state.recorder && state.recorder.state && state.recorder.state !== "inactive") {
      try { state.recorder.stop(); } catch (error) { /* already stopped */ }
    }
  }

  function stopRecording(state) {
    if (!state || !state.recorder || state.recorder.state === "inactive") return;
    try { state.recorder.stop(); } catch (error) { /* ignore */ }
    if (state.start) { state.start.disabled = false; state.start.setAttribute("aria-pressed", "false"); }
    if (state.stop) { state.stop.disabled = true; state.stop.setAttribute("aria-pressed", "false"); }
  }

  async function startRecording(state) {
    if (!state || !state.start || state.start.disabled) return;
    if (state.recorder && state.recorder.state === "recording") return;
    if (!(navigator.mediaDevices && typeof navigator.mediaDevices.getUserMedia === "function" && window.MediaRecorder)) return;

    if (state.start) { state.start.disabled = true; state.start.setAttribute("aria-pressed", "true"); }
    if (state.stop) state.stop.disabled = false;
    setFeedback(state.status, text("englishRecordRequesting", "Requesting microphone access…"), null);

    try {
      var stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      state.stream = stream;
      state.chunks = [];
      var recorder = new window.MediaRecorder(stream);
      state.recorder = recorder;
      recorder.ondataavailable = function (event) {
        if (event.data && event.data.size) state.chunks.push(event.data);
      };
      recorder.onstop = function () {
        if (state.chunks.length) {
          var mimeType = recorder.mimeType || "audio/webm";
          var blob = new Blob(state.chunks, { type: mimeType });
          if (state.url && window.URL && window.URL.revokeObjectURL) window.URL.revokeObjectURL(state.url);
          state.url = window.URL && window.URL.createObjectURL ? window.URL.createObjectURL(blob) : "";
          if (state.url && state.playback) {
            state.playback.src = state.url;
            state.playback.hidden = false;
            state.playback.removeAttribute("hidden");
            state.playback.controls = true;
          }
          setFeedback(state.status, text("englishRecordSaved", "Saved on this device only. Nothing was uploaded or transcribed."), "correct");
        } else {
          setFeedback(state.status, text("englishRecordEmpty", "No audio was captured."), "incorrect");
        }
        releaseRecording(state);
      };
      recorder.onerror = function () {
        setFeedback(state.status, text("englishRecordFailed", "Recording failed. Nothing was uploaded."), "incorrect");
        releaseRecording(state);
      };
      recorder.start();
      setFeedback(state.status, text("englishRecording", "Recording… press Stop when finished."), null);
    } catch (error) {
      setFeedback(state.status, text("englishRecordDenied", "Microphone access was not granted. No audio was captured."), "incorrect");
      if (state.start) { state.start.disabled = false; state.start.setAttribute("aria-pressed", "false"); }
      if (state.stop) state.stop.disabled = true;
      state.recorder = null;
    }
  }

  function cleanupRecordings() {
    each(recordingStates, function (state) {
      releaseRecording(state);
      if (state.url && window.URL && window.URL.revokeObjectURL) {
        window.URL.revokeObjectURL(state.url);
        state.url = "";
      }
    });
  }

  /* --- delegated handlers: registered once, no duplicates --------------- */
  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (!form || !form.getAttribute) return;

    if (form.hasAttribute("data-placement-answer")) {
      event.preventDefault();
      submitPlacementAnswer(form);
      return;
    }
    if (form.hasAttribute("data-placement-start")) {
      event.preventDefault();
      startPlacement(form);
      return;
    }
    if (query(form, "[data-placement-start]") && !query(placementContainer(form), "[data-placement-answer]")) {
      event.preventDefault();
      startPlacement(query(form, "[data-placement-start]"));
      return;
    }
    if (form.hasAttribute("data-vocab-quiz")) {
      event.preventDefault();
      submitVocabQuiz(form);
      return;
    }
    var mockForm = matches(form, "form[data-mock-submit]") || query(form, "[data-mock-submit]");
    if (mockForm) {
      event.preventDefault();
      submitMock(form);
      return;
    }
    if (matches(form, "form[data-lab-form], form[data-exam-task-form], form[data-task-complete]")) {
      event.preventDefault();
      submitLabForm(form);
      return;
    }
    var exerciseForm = closest(form, "[data-exercise-form]");
    if (exerciseForm) {
      event.preventDefault();
      submitExercise(exerciseForm.closest("[data-exercise-card]"));
    }
  });

  document.addEventListener("click", function (event) {
    var target = event.target;
    if (!target || typeof target.closest !== "function") return;

    var placementStart = target.closest("[data-placement-start]");
    if (placementStart) {
      event.preventDefault();
      startPlacement(placementStart);
      return;
    }
    var timerStart = target.closest("[data-timer-start]");
    if (timerStart) {
      var timerScopeNode = timerScope(timerStart);
      var timerElement = query(timerScopeNode, "[data-exam-timer]");
      if (timerElement && timerElement.__novaTimer) startTimer(timerElement.__novaTimer);
      return;
    }
    var mockSubmit = target.closest("[data-mock-submit]");
    if (mockSubmit) {
      event.preventDefault();
      submitMock(matches(mockSubmit, "form") ? mockSubmit : (closest(mockSubmit, "form") || mockSubmit));
      return;
    }
    var labButton = target.closest("[data-lab-submit]");
    if (labButton) {
      var labForm = closest(labButton, "form");
      if (labForm) { event.preventDefault(); submitLabForm(labForm); return; }
    }
    var recordStart = target.closest("[data-record-start]");
    if (recordStart) {
      startRecording(getRecordingState(recordStart));
      return;
    }
    var recordStop = target.closest("[data-record-stop]");
    if (recordStop) {
      stopRecording(getRecordingState(recordStop));
      return;
    }
    var selfButton = target.closest("[data-self-submit]");
    if (selfButton) {
      var selfOwner = closest(selfButton, "form");
      if (selfOwner && selfOwner.getAttribute("data-submit-url")) {
        event.preventDefault();
        submitLabForm(selfOwner);
        return;
      }
      submitSelf(selfButton.closest("[data-self-form]"));
      return;
    }

    var review = target.closest("[data-vocab-review]");
    if (review) { submitVocabReview(review); return; }

    var status = target.closest("[data-vocab-status]");
    if (status) { submitVocabStatus(status); return; }

    var speakButton = target.closest("[data-speak-word]");
    if (speakButton) { speak(speakButton.getAttribute("data-text")); return; }

    var tts = target.closest("[data-tts-target]");
    if (tts) {
      var source = document.getElementById(tts.getAttribute("data-tts-target"));
      if (source) {
        try { speak(JSON.parse(source.textContent)); } catch (error) { speak(source.textContent); }
      }
      initTranscript(tts);
      return;
    }

    var mock = target.closest("[data-check-mock]");
    if (mock) { initMockCheck(mock); }
  });

  window.addEventListener("pagehide", function () {
    each(timerControllers, stopTimer);
    cleanupRecordings();
  });
  window.addEventListener("beforeunload", cleanupRecordings);

  function initAcademySubnav() {
    var nav = document.querySelector(".english-subnav");
    if (!nav) return;
    var shell = nav.closest(".english-subnav-shell");
    var prev = shell ? shell.querySelector("[data-subnav-prev]") : null;
    var next = shell ? shell.querySelector("[data-subnav-next]") : null;
    var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

    function maxScroll() {
      return Math.max(0, nav.scrollWidth - nav.clientWidth);
    }

    function update() {
      var max = maxScroll();
      var scrollable = max > 2;
      if (shell) shell.classList.toggle("is-scrollable", scrollable);
      if (prev) {
        prev.disabled = !scrollable || nav.scrollLeft <= 2;
        prev.setAttribute("aria-disabled", String(prev.disabled));
      }
      if (next) {
        next.disabled = !scrollable || nav.scrollLeft >= max - 2;
        next.setAttribute("aria-disabled", String(next.disabled));
      }
    }

    function nudge(direction) {
      var distance = Math.max(160, Math.round(nav.clientWidth * 0.7));
      if (typeof nav.scrollBy === "function") {
        nav.scrollBy({
          left: direction * distance,
          behavior: reduced.matches ? "auto" : "smooth"
        });
      } else {
        nav.scrollLeft += direction * distance;
      }
    }

    if (prev) prev.addEventListener("click", function () { nudge(-1); });
    if (next) next.addEventListener("click", function () { nudge(1); });
    nav.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update, { passive: true });

    var active = nav.querySelector(".is-active");
    if (active) {
      var max = maxScroll();
      if (max > 2) {
        var target = active.offsetLeft - (nav.clientWidth - active.offsetWidth) / 2;
        var previousBehavior = nav.style.scrollBehavior;
        nav.style.scrollBehavior = "auto";
        nav.scrollLeft = Math.max(0, Math.min(target, max));
        nav.style.scrollBehavior = previousBehavior;
      }
    }
    update();
  }

  function ready(callback) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", callback);
    else callback();
  }

  ready(function () {
    initAcademySubnav();
    each(document.querySelectorAll("[data-order-widget]"), function (widget) { initSentenceOrdering(widget); });
    initFlashcards();
    initTtsLabels();
    each(document.querySelectorAll("[data-tts-target]"), function (button) { initTranscript(button); });
    each(document.querySelectorAll("[data-exam-timer]"), function (element) { initTimer(element); });
    each(document.querySelectorAll("[data-record-start], [data-record-stop]"), function (button) {
      getRecordingState(button);
    });
  });
})();
