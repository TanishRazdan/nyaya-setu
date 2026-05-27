/**
 * Nyay AI — Frontend chat with session-based conversational memory.
 * Full chat history is sent with every /chat request.
 */

(function () {
  "use strict";

  const chatHistory = [];

  const els = {
    form: document.getElementById("chatForm"),
    input: document.getElementById("messageInput"),
    sendBtn: document.getElementById("sendBtn"),
    messages: document.getElementById("messages"),
    chatContainer: document.getElementById("chatContainer"),
    welcome: document.getElementById("welcome"),
    clearChat: document.getElementById("clearChat"),
    menuToggle: document.getElementById("menuToggle"),
    sidebarClose: document.getElementById("sidebarClose"),
    sidebar: document.getElementById("sidebar"),
    overlay: document.getElementById("overlay"),
    statusDot: document.getElementById("statusDot"),
  };

  let isLoading = false;

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function formatAssistantText(text) {
    const escaped = escapeHtml(text);
    return escaped.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  }

  function updateWelcomeVisibility() {
    if (els.welcome) {
      els.welcome.classList.toggle("hidden", chatHistory.length > 0);
    }
  }

  function scrollToBottom() {
    requestAnimationFrame(() => {
      els.chatContainer.scrollTop = els.chatContainer.scrollHeight;
    });
  }

  function autoResizeInput() {
    els.input.style.height = "auto";
    els.input.style.height = Math.min(els.input.scrollHeight, 160) + "px";
  }

  function updateSendButton() {
    const hasText = els.input.value.trim().length > 0;
    els.sendBtn.disabled = !hasText || isLoading;
  }

  function appendMessage(role, content) {
    const wrap = document.createElement("div");
    wrap.className = `message ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = role === "user" ? "You" : "⚖";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    if (role === "assistant") {
      bubble.innerHTML = formatAssistantText(content);
    } else {
      bubble.textContent = content;
    }

    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    els.messages.appendChild(wrap);
    scrollToBottom();
  }

  function showTypingIndicator() {
    const wrap = document.createElement("div");
    wrap.className = "typing-indicator";
    wrap.id = "typingIndicator";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "⚖";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.innerHTML =
      '<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>';

    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    els.messages.appendChild(wrap);
    scrollToBottom();
  }

  function hideTypingIndicator() {
    const el = document.getElementById("typingIndicator");
    if (el) el.remove();
  }

  function getHistoryForApi() {
    return chatHistory.map(({ role, content }) => ({ role, content }));
  }

  async function sendMessage(text) {
    const message = text.trim();
    if (!message || isLoading) return;

    isLoading = true;
    updateSendButton();

    appendMessage("user", message);
    chatHistory.push({ role: "user", content: message });
    updateWelcomeVisibility();

    els.input.value = "";
    autoResizeInput();

    showTypingIndicator();

    try {
      const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          history: getHistoryForApi().slice(0, -1),
        }),
      });

      const data = await res.json().catch(() => ({}));

      hideTypingIndicator();

      if (!res.ok) {
        const err = data.error || "Something went wrong. Please try again.";
        appendMessage("assistant", err);
        chatHistory.push({ role: "assistant", content: err });
        return;
      }

      const reply = data.response || "No response received.";
      appendMessage("assistant", reply);
      chatHistory.push({ role: "assistant", content: reply });
    } catch {
      hideTypingIndicator();
      const err =
        "Unable to reach the server. Make sure Flask is running on this host.";
      appendMessage("assistant", err);
      chatHistory.push({ role: "assistant", content: err });
    } finally {
      isLoading = false;
      updateSendButton();
      els.input.focus();
    }
  }

  function clearConversation() {
    chatHistory.length = 0;
    els.messages.innerHTML = "";
    updateWelcomeVisibility();
    els.input.focus();
  }

  function openSidebar() {
    els.sidebar.classList.add("open");
    els.overlay.hidden = false;
  }

  function closeSidebar() {
    els.sidebar.classList.remove("open");
    els.overlay.hidden = true;
  }

  async function checkHealth() {
    try {
      const res = await fetch("/health");
      if (res.ok) {
        els.statusDot.classList.add("online");
        els.statusDot.classList.remove("offline");
        els.statusDot.title = "Connected";
      } else {
        throw new Error();
      }
    } catch {
      els.statusDot.classList.add("offline");
      els.statusDot.classList.remove("online");
      els.statusDot.title = "Server offline";
    }
  }

  els.form.addEventListener("submit", (e) => {
    e.preventDefault();
    sendMessage(els.input.value);
  });

  els.input.addEventListener("input", () => {
    autoResizeInput();
    updateSendButton();
  });

  els.input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (!els.sendBtn.disabled) {
        sendMessage(els.input.value);
      }
    }
  });

  els.clearChat.addEventListener("click", clearConversation);

  els.menuToggle.addEventListener("click", openSidebar);
  els.sidebarClose.addEventListener("click", closeSidebar);
  els.overlay.addEventListener("click", closeSidebar);

  document.querySelectorAll(".hint-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const prompt = btn.getAttribute("data-prompt");
      if (prompt) {
        closeSidebar();
        sendMessage(prompt);
      }
    });
  });

  updateSendButton();
  checkHealth();
  els.input.focus();
})();
