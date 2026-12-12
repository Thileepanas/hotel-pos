// Global helpers (CSRF token already in meta)
// Auto-dismiss flash messages
document.querySelectorAll('.flash').forEach(el => {
  setTimeout(() => el.style.display = 'none', 4000);
});