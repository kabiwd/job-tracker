/**
 * JobTrack – main.js
 *
 * Fixes / improvements over original:
 * - Delete modal wired via data attributes (no inline onclick handlers in templates)
 * - Password toggle moved out of login.html inline script into here
 * - Mobile sidebar toggle
 * - Auto-dismiss non-critical flash messages
 * - Search debounce
 * - Priority card toggle on form page
 * - Pipeline bar animation
 */

document.addEventListener('DOMContentLoaded', () => {

  // ── Mobile Sidebar Toggle ─────────────────────────────────────
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.querySelector('.sidebar');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
    document.addEventListener('click', (e) => {
      if (sidebar.classList.contains('open') &&
          !sidebar.contains(e.target) &&
          !sidebarToggle.contains(e.target)) {
        sidebar.classList.remove('open');
      }
    });
  }

  // ── Auto-dismiss success / info alerts after 4s ───────────────
  document.querySelectorAll('.alert-success, .alert-info').forEach(el => {
    setTimeout(() => {
      const instance = bootstrap.Alert.getOrCreateInstance(el);
      if (instance) instance.close();
    }, 4000);
  });

  // ── Search debounce (500ms) ───────────────────────────────────
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    let timer;
    searchInput.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(() => searchInput.closest('form').submit(), 500);
    });
  }

  // ── Password toggle on login page ────────────────────────────
  const toggleBtn = document.getElementById('passwordToggleBtn');
  const pwdInput  = document.getElementById('passwordInput');
  const eyeIcon   = document.getElementById('eyeIcon');
  if (toggleBtn && pwdInput && eyeIcon) {
    toggleBtn.addEventListener('click', () => {
      const isPassword = pwdInput.type === 'password';
      pwdInput.type    = isPassword ? 'text' : 'password';
      eyeIcon.className = isPassword ? 'bi bi-eye-slash' : 'bi bi-eye';
    });
  }

  // ── Delete confirmation modal (data-attribute driven) ────────
  // Any button with data-delete-url and data-delete-company opens the modal.
  const deleteModal   = document.getElementById('deleteModal');
  const deleteForm    = document.getElementById('deleteForm');
  const deleteCompany = document.getElementById('deleteCompanyName');

  if (deleteModal && deleteForm) {
    const bsModal = new bootstrap.Modal(deleteModal);

    document.querySelectorAll('[data-delete-url]').forEach(btn => {
      btn.addEventListener('click', () => {
        deleteForm.action    = btn.dataset.deleteUrl;
        if (deleteCompany) {
          deleteCompany.textContent = btn.dataset.deleteCompany || '';
        }
        bsModal.show();
      });
    });
  }

  // ── Priority toggle card style ────────────────────────────────
  const priorityCheck = document.getElementById('priorityCheck');
  const priorityCard  = document.getElementById('priorityToggle');
  if (priorityCheck && priorityCard) {
    priorityCheck.addEventListener('change', () => {
      priorityCard.classList.toggle('priority-active', priorityCheck.checked);
    });
  }

  // ── Stat card entrance animation ─────────────────────────────
  document.querySelectorAll('.stat-card').forEach((card, i) => {
    card.style.opacity   = '0';
    card.style.transform = 'translateY(12px)';
    setTimeout(() => {
      card.style.transition = 'opacity .3s ease, transform .3s ease';
      card.style.opacity    = '1';
      card.style.transform  = 'translateY(0)';
    }, i * 55);
  });

  // ── Pipeline bar animation ────────────────────────────────────
  document.querySelectorAll('.pipeline-bar').forEach(bar => {
    const target = bar.style.width;
    bar.style.width = '0';
    setTimeout(() => { bar.style.width = target; }, 300);
  });

  // ── Bootstrap tooltips ────────────────────────────────────────
  document.querySelectorAll('[title]').forEach(el => {
    if (!el.closest('.dropdown')) {
      new bootstrap.Tooltip(el, { trigger: 'hover', placement: 'top' });
    }
  });

});
