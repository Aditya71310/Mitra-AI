/**
 * AI Job Mentor Agent — Chat Interface JS
 * Handles sessions, messaging, streaming, quick actions
 */

let currentSessionId = null;
let isSending = false;
const chatMessages = document.getElementById('chat-messages');
const chatInput    = document.getElementById('chat-input');
const sendBtn      = document.getElementById('send-btn');
const typingIndicator = document.getElementById('typing-indicator');
const chatWelcome  = document.getElementById('chat-welcome');
const agentStatus  = document.getElementById('agent-status');

// ── Session Management ──────────────────────────────────────────────────────
document.getElementById('new-chat-btn').addEventListener('click', () => createNewSession());

function createNewSession() {
  const lang = document.getElementById('chat-lang-select').value;
  fetch('/chat/new', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
    body: JSON.stringify({ language: lang }),
  })
  .then(r => r.json())
  .then(data => {
    currentSessionId = data.session_id;
    clearMessages();
    addSessionToList(data.session_id, 'New Chat');
    setActiveSession(data.session_id);
    chatInput.focus();
  });
}

function loadSession(sessionId) {
  currentSessionId = sessionId;
  clearMessages();
  setActiveSession(sessionId);

  fetch(`/chat/${sessionId}/messages`)
    .then(r => r.json())
    .then(messages => {
      if (messages.length === 0) {
        showWelcome();
      } else {
        hideWelcome();
        messages.forEach(m => appendMessage(m.role, m.content, m.timestamp, false));
        scrollToBottom();
      }
    });

  if (window.innerWidth < 992) {
    document.getElementById('chat-sidebar').classList.remove('open');
  }
}

function deleteSession(event, sessionId) {
  event.stopPropagation();
  if (!confirm('Delete this conversation?')) return;
  fetch(`/chat/${sessionId}/delete`, {
    method: 'POST', headers: { 'X-CSRFToken': getCsrfToken() }
  }).then(() => {
    document.querySelector(`.session-item[data-sid="${sessionId}"]`).remove();
    if (currentSessionId === sessionId) {
      currentSessionId = null;
      clearMessages();
      showWelcome();
    }
  });
}

function setActiveSession(id) {
  document.querySelectorAll('.session-item').forEach(el => el.classList.remove('active'));
  const el = document.querySelector(`.session-item[data-sid="${id}"]`);
  if (el) el.classList.add('active');
}

function addSessionToList(id, title) {
  const list = document.getElementById('session-list');
  const emptyMsg = list.querySelector('p');
  if (emptyMsg) emptyMsg.remove();

  const item = document.createElement('div');
  item.className = 'session-item active';
  item.setAttribute('data-sid', id);
  item.onclick = () => loadSession(id);
  item.innerHTML = `
    <div class="session-title">${escapeHtml(title)}</div>
    <div class="session-meta">Just now</div>
    <button class="session-delete btn btn-ghost btn-xs" onclick="deleteSession(event, ${id})">
      <i class="bi bi-trash3"></i>
    </button>
  `;
  list.insertBefore(item, list.firstChild);
}

// ── Sending Messages ────────────────────────────────────────────────────────
async function sendMessage() {
  const text = chatInput.value.trim();
  if (!text || isSending) return;

  // Create session if none active
  if (!currentSessionId) {
    await new Promise(resolve => {
      const lang = document.getElementById('chat-lang-select').value;
      fetch('/chat/new', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
        body: JSON.stringify({ language: lang }),
      })
      .then(r => r.json())
      .then(data => {
        currentSessionId = data.session_id;
        addSessionToList(data.session_id, 'New Chat');
        setActiveSession(data.session_id);
        resolve();
      });
    });
  }

  isSending = true;
  sendBtn.disabled = true;
  chatInput.value = '';
  chatInput.style.height = 'auto';

  hideWelcome();
  appendMessage('user', text);
  showTyping();
  setStatus('thinking…');

  const lang = document.getElementById('chat-lang-select').value;

  try {
    const res = await fetch(`/chat/${currentSessionId}/send`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
      body: JSON.stringify({ message: text, language: lang }),
    });

    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    hideTyping();
    setStatus('Ready');
    appendMessage('assistant', data.message, data.timestamp);

    // Update session title in sidebar
    const sidebarTitle = document.querySelector(`.session-item[data-sid="${currentSessionId}"] .session-title`);
    if (sidebarTitle && sidebarTitle.textContent === 'New Chat') {
      sidebarTitle.textContent = text.slice(0, 40) + (text.length > 40 ? '…' : '');
    }
  } catch (err) {
    hideTyping();
    setStatus('Error — retry');
    appendMessage('assistant', '⚠️ Something went wrong. Please try again.');
    showToast('Failed to send message. Check your connection.', 'danger');
  }

  isSending = false;
  sendBtn.disabled = false;
  chatInput.focus();
}

function sendQuickAction(prompt) {
  if (!chatInput) return;
  chatInput.value = prompt;
  sendMessage();
}

// ── UI Helpers ──────────────────────────────────────────────────────────────
function appendMessage(role, content, time = '', animate = true) {
  const now = time || new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
  const isUser = role === 'user';

  // Format content: convert **bold** and basic markdown
  const formatted = formatMarkdown(content);

  const row = document.createElement('div');
  row.className = `message-row ${isUser ? 'user' : 'assistant'} ${animate ? 'animate-fadein' : ''}`;
  row.innerHTML = `
    ${!isUser ? `<div class="agent-avatar-xs"><i class="bi bi-mortarboard-fill"></i></div>` : ''}
    <div>
      <div class="message-bubble ${isUser ? 'user' : 'assistant'}">${formatted}</div>
      <div class="message-time">${now}</div>
    </div>
    ${isUser ? `<div class="agent-avatar-xs" style="background:linear-gradient(135deg,#6b7280,#374151);">
      <i class="bi bi-person-fill"></i></div>` : ''}
  `;
  chatMessages.appendChild(row);
  scrollToBottom();
}

function formatMarkdown(text) {
  return escapeHtml(text)
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/🔹 (.*?)(?=\n|$)/g, '<div style="border-left:3px solid #3b82d4;padding:4px 10px;margin:4px 0;background:rgba(59,130,212,0.06);border-radius:4px;">🔹 $1</div>')
    .replace(/\n/g, '<br/>');
}

function clearMessages() {
  chatMessages.innerHTML = `<div class="chat-welcome" id="chat-welcome">
    <div class="agent-avatar-lg"><i class="bi bi-mortarboard-fill"></i></div>
    <h5 class="fw-bold mt-3">What can I help you with?</h5>
    <p class="text-muted">Ask me about jobs, schemes, skill courses, your resume, or career advice.</p>
  </div>`;
  typingIndicator.classList.add('d-none');
}

function showWelcome() {
  const w = document.getElementById('chat-welcome');
  if (w) w.style.display = 'flex';
}
function hideWelcome() {
  const w = document.getElementById('chat-welcome');
  if (w) w.style.display = 'none';
}

function showTyping() { typingIndicator.classList.remove('d-none'); scrollToBottom(); }
function hideTyping()  { typingIndicator.classList.add('d-none'); }

function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function setStatus(text) {
  if (agentStatus) agentStatus.textContent = `AI Job Mentor • ${text}`;
}

// ── Keyboard shortcuts ──────────────────────────────────────────────────────
chatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

sendBtn.addEventListener('click', sendMessage);

// ── Sidebar toggle (mobile) ─────────────────────────────────────────────────
const sidebarToggle = document.getElementById('sidebar-toggle');
const chatSidebar   = document.getElementById('chat-sidebar');

sidebarToggle && sidebarToggle.addEventListener('click', () => {
  chatSidebar.classList.toggle('open');
});

// Close sidebar on outside click (mobile)
document.addEventListener('click', (e) => {
  if (chatSidebar && chatSidebar.classList.contains('open') &&
      !chatSidebar.contains(e.target) && e.target !== sidebarToggle) {
    chatSidebar.classList.remove('open');
  }
});

// ── Clear chat button ───────────────────────────────────────────────────────
document.getElementById('clear-chat-btn') && document.getElementById('clear-chat-btn').addEventListener('click', () => {
  if (confirm('Clear this chat?')) {
    clearMessages();
    currentSessionId = null;
    document.querySelectorAll('.session-item').forEach(el => el.classList.remove('active'));
  }
});

// ── Language change reloads session ─────────────────────────────────────────
document.getElementById('chat-lang-select').addEventListener('change', () => {
  if (currentSessionId) showToast('Language changed. New messages will be in the selected language.', 'info');
});
