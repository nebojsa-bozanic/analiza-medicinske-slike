function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
}

function setLanguage(lang) {
  document.documentElement.setAttribute('data-lang', lang);
  localStorage.setItem('language', lang);
  const btn = document.querySelector('.language-toggle .lang-text');
  if (btn) btn.textContent = lang === 'sr' ? 'EN' : 'SR';
}

function toggleLanguage() {
  const current = document.documentElement.getAttribute('data-lang');
  setLanguage(current === 'sr' ? 'en' : 'sr');
}

document.addEventListener('DOMContentLoaded', () => {
  setLanguage(localStorage.getItem('language') || 'sr');

  // Mobile navbar toggle
  const burger = document.querySelector('.navbar-burger');
  const menu = document.querySelector('.navbar-menu');
  if (burger && menu) {
    burger.addEventListener('click', () => {
      burger.classList.toggle('is-active');
      menu.classList.toggle('is-active');
    });
  }
});
