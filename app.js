/**
 * AI Job Mentor Agent — Main Application JS
 * Global utilities: theme, language, notifications, toasts, CSRF
 */

// ── CSRF Token ─────────────────────────────────────────────────────────────
function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (meta) return meta.getAttribute('content');
  const form = document.querySelector('input[name="csrf_token"]');
  return form ? form.value : '';
}

// ── Toast Notifications ─────────────────────────────────────────────────────
const toastContainer = (() => {
  const el = document.createElement('div');
  el.className = 'toast-container-custom';
  document.body.appendChild(el);
  return el;
})();

function showToast(message, type = 'info', duration = 3500) {
  const icons = { success: 'check-circle-fill', danger: 'exclamation-triangle-fill',
                  warning: 'exclamation-circle-fill', info: 'info-circle-fill' };
  const colors = { success: '#22c55e', danger: '#ef4444', warning: '#f59e0b', info: '#06b6d4' };

  const toast = document.createElement('div');
  toast.className = `toast-custom toast-${type}`;
  toast.innerHTML = `
    <i class="bi bi-${icons[type] || icons.info}" style="color:${colors[type]};font-size:1.1rem;flex-shrink:0;"></i>
    <span>${message}</span>
    <button onclick="this.parentElement.remove()" style="background:none;border:none;margin-left:auto;cursor:pointer;padding:0 2px;opacity:0.6;">✕</button>
  `;
  toastContainer.appendChild(toast);
  setTimeout(() => { toast.style.opacity = '0'; toast.style.transform = 'translateX(100%)';
    toast.style.transition = '0.3s ease'; setTimeout(() => toast.remove(), 300); }, duration);
}

// ── Dark Mode ───────────────────────────────────────────────────────────────
const htmlRoot   = document.getElementById('html-root');
const themeBtn   = document.getElementById('theme-toggle');
const themeIcon  = document.getElementById('theme-icon');

function setTheme(theme, save = true) {
  htmlRoot && (htmlRoot.setAttribute('data-bs-theme', theme));
  if (themeIcon) {
    themeIcon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
  }
  if (save) {
    localStorage.setItem('theme', theme);
    fetch('/api/settings/theme', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
      body: JSON.stringify({ theme }),
    }).catch(() => {});
  }
}

function initTheme() {
  const saved = localStorage.getItem('theme') || 'light';
  setTheme(saved, false);
}

themeBtn && themeBtn.addEventListener('click', () => {
  const current = htmlRoot ? htmlRoot.getAttribute('data-bs-theme') : 'light';
  setTheme(current === 'dark' ? 'light' : 'dark');
});

initTheme();

// ── Language Switcher ───────────────────────────────────────────────────────
document.querySelectorAll('.lang-switch').forEach(el => {
  el.addEventListener('click', (e) => {
    e.preventDefault();
    const lang = el.getAttribute('data-lang');
    fetch('/api/settings/language', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
      body: JSON.stringify({ language: lang }),
    }).then(() => location.reload());
  });
});

// ── Notifications Panel ─────────────────────────────────────────────────────
const notifPanel = document.getElementById('notif-panel');

if (notifPanel) {
  // Load notifications on dropdown open
  notifPanel.closest('.dropdown').addEventListener('show.bs.dropdown', loadNotifications);
}

function loadNotifications() {
  const list = document.getElementById('notif-list');
  if (!list) return;

  fetch('/api/notifications')
    .then(r => r.json())
    .then(data => {
      if (!data.length) {
        list.innerHTML = '<p class="text-center text-muted py-3 small">No notifications yet.</p>';
        return;
      }
      list.innerHTML = data.map(n => `
        <div class="notif-item ${n.is_read ? '' : 'unread'}" onclick="markRead(${n.id}, this)">
          <div class="notif-title small fw-medium">${escapeHtml(n.title)}</div>
          <div class="notif-msg x-small text-muted">${escapeHtml(n.message.slice(0, 70))}</div>
          <div class="notif-time x-small text-muted">${n.created_at}</div>
        </div>
      `).join('');
    })
    .catch(() => { if (list) list.innerHTML = '<p class="text-center text-muted py-2 small">Failed to load.</p>'; });
}

function markRead(id, el) {
  fetch(`/api/notifications/${id}/read`, {
    method: 'POST', headers: { 'X-CSRFToken': getCsrfToken() }
  }).then(() => {
    el.classList.remove('unread');
    updateBadge();
  });
}

const markAllBtn = document.getElementById('mark-all-read');
markAllBtn && markAllBtn.addEventListener('click', (e) => {
  e.preventDefault();
  fetch('/api/notifications/read-all', { method: 'POST', headers: { 'X-CSRFToken': getCsrfToken() } })
    .then(() => {
      document.querySelectorAll('.notif-item.unread').forEach(el => el.classList.remove('unread'));
      updateBadge(0);
    });
});

function updateBadge(count) {
  const badge = document.getElementById('notif-badge');
  const remaining = count !== undefined ? count :
    document.querySelectorAll('.notif-item.unread').length;
  if (badge) {
    if (remaining > 0) { badge.textContent = remaining; badge.style.display = ''; }
    else badge.style.display = 'none';
  }
}

// ── Auto-dismiss flash messages ─────────────────────────────────────────────
document.querySelectorAll('.flash-container .alert').forEach(alert => {
  setTimeout(() => {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
    bsAlert.close();
  }, 5000);
});

// ── Utility: HTML escape ────────────────────────────────────────────────────
function escapeHtml(text) {
  const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
  return String(text).replace(/[&<>"']/g, m => map[m]);
}

// ── Auto-resize textarea ────────────────────────────────────────────────────
document.querySelectorAll('textarea.chat-input, textarea[data-autoresize]').forEach(el => {
  el.addEventListener('input', () => {
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 140) + 'px';
  });
});
