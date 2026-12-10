
(() => {
  'use strict';

  const THEME_KEY = 'daneshkadeh-theme';
  const LANGUAGE_KEY = 'daneshkadeh-language';
  const SUPPORTED_LANGUAGES = ['fa', 'ps', 'en'];

  // Safe localStorage access
  function readStorage(key, fallback = null) {
    try {
      return localStorage.getItem(key) || fallback;
    } catch {
      return fallback;
    }
  }

  function writeStorage(key, value) {
    try {
      localStorage.setItem(key, value);
    } catch (error) {
      console.warn('Daneshkadeh: Could not save preference.', error);
    }
  }

  function getCurrentLanguage() {
    const engineLanguage = window.DaneshkadehI18n?.getLang?.();

    if (SUPPORTED_LANGUAGES.includes(engineLanguage)) {
      return engineLanguage;
    }

    const savedLanguage = readStorage(LANGUAGE_KEY, 'fa');

    return SUPPORTED_LANGUAGES.includes(savedLanguage)
      ? savedLanguage
      : 'fa';
  }

  function initHeader() {
    const header = document.querySelector('#site-header');

    if (!header || header.dataset.initialized === 'true') return;

    const menuButton = header.querySelector('#dk-menu-toggle');
    const navigation = header.querySelector('#dk-navigation');
    const themeButton = header.querySelector('#dk-theme-toggle');
    const themeIcon = header.querySelector('.dk-theme-icon');

    header.dataset.initialized = 'true';

    // Mobile navigation
    function closeMenu() {
      menuButton?.classList.remove('is-open');
      navigation?.classList.remove('is-open');
      menuButton?.setAttribute('aria-expanded', 'false');
    }

    if (menuButton && navigation) {
      menuButton.addEventListener('click', () => {
        const isOpen = navigation.classList.toggle('is-open');

        menuButton.classList.toggle('is-open', isOpen);
        menuButton.setAttribute('aria-expanded', String(isOpen));
      });

      navigation.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', closeMenu);
      });
    }

    document.addEventListener('click', event => {
      if (!header.contains(event.target)) {
        closeMenu();
      }
    });

    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        closeMenu();
      }
    });

    // Active navigation link
    const currentPage =
      window.location.pathname.split('/').filter(Boolean).pop() ||
      'index.html';

    header.querySelectorAll('.dk-nav-links a').forEach(link => {
      const href = link.getAttribute('href');

      if (!href) return;

      const linkPage = href.split('?')[0].split('#')[0]
        .split('/').filter(Boolean).pop();

      const isActive =
        linkPage === currentPage ||
        (currentPage === 'index' && linkPage === 'index.html');

      link.classList.toggle('active', isActive);

      if (isActive) {
        link.setAttribute('aria-current', 'page');
      } else {
        link.removeAttribute('aria-current');
      }
    });

    // Language controls
    function updateLanguageButtons() {
      const language = getCurrentLanguage();

      header.querySelectorAll('[data-lang]').forEach(button => {
        const active = button.dataset.lang === language;

        button.classList.toggle('active', active);
        button.setAttribute('aria-pressed', String(active));
      });
    }

    header.querySelectorAll('[data-lang]').forEach(button => {
      if (button.dataset.languageBound === 'true') return;

      button.dataset.languageBound = 'true';

      button.addEventListener('click', () => {
        const language = button.dataset.lang;

        if (!SUPPORTED_LANGUAGES.includes(language)) return;

        if (typeof window.DaneshkadehI18n?.setLang === 'function') {
          window.DaneshkadehI18n.setLang(language);
        } else {
          writeStorage(LANGUAGE_KEY, language);
          document.documentElement.lang = language;
          document.documentElement.dir =
            language === 'en' ? 'ltr' : 'rtl';
        }

        updateLanguageButtons();
        closeMenu();
      });
    });

    document.addEventListener(
      'daneshkadeh:language',
      updateLanguageButtons
    );

    updateLanguageButtons();

    // Dark mode
    function applyTheme(theme) {
      const validTheme = theme === 'dark' ? 'dark' : 'light';
      const isDark = validTheme === 'dark';

      document.documentElement.dataset.theme = validTheme;

      if (themeIcon) {
        themeIcon.textContent = isDark ? '☀' : '☾';
      }

      themeButton?.setAttribute(
        'aria-label',
        isDark
          ? 'فعال‌کردن حالت روشن'
          : 'فعال‌کردن حالت تاریک'
      );

      themeButton?.setAttribute(
        'aria-pressed',
        String(isDark)
      );

      writeStorage(THEME_KEY, validTheme);
    }

    const savedTheme = readStorage(THEME_KEY);

    const initialTheme =
      savedTheme === 'dark' || savedTheme === 'light'
        ? savedTheme
        : (
            window.matchMedia?.('(prefers-color-scheme: dark)').matches
              ? 'dark'
              : 'light'
          );

    applyTheme(initialTheme);

    themeButton?.addEventListener('click', () => {
      const currentTheme =
        document.documentElement.dataset.theme;

      applyTheme(currentTheme === 'dark' ? 'light' : 'dark');
    });
  }

  // Header is loaded dynamically by components.js
  document.addEventListener('daneshkadeh:component-loaded', event => {
    if (event.detail?.name === 'header') {
      initHeader();
    }
  });

  // Support an existing header
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initHeader, {
      once: true
    });
  } else {
    initHeader();
  }
})();
