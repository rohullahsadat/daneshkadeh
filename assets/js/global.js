
(() => {
  'use strict';

  const languages = [
    { value: 'fa', label: 'فارسی' },
    { value: 'ps', label: 'پښتو' },
    { value: 'en', label: 'English' }
  ];

  // Mobile navigation
  function initMobileNavigation() {
    const toggle = document.querySelector('.mobile-toggle');
    const nav = document.querySelector('.main-nav');

    if (!toggle || !nav || toggle.dataset.bound === 'true') return;

    toggle.dataset.bound = 'true';

    toggle.addEventListener('click', () => {
      const open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute(
        'aria-label',
        open ? 'بستن منو' : 'باز کردن منو'
      );
      toggle.textContent = open ? '×' : '☰';
    });

    document.addEventListener('click', event => {
      if (!nav.contains(event.target) && !toggle.contains(event.target)) {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.textContent = '☰';
      }
    });
  }

  // Language system
  function getCurrentLanguage() {
    if (window.DaneshkadehI18n) {
      return window.DaneshkadehI18n.getLang();
    }

    try {
      return localStorage.getItem('daneshkadeh-language') || 'fa';
    } catch {
      return 'fa';
    }
  }

  function createLanguageSelector() {
    const navActions = document.querySelector('.nav-actions');
    if (!navActions || document.getElementById('header-language')) return;

    const wrapper = document.createElement('div');
    wrapper.className = 'header-language-control';

    const label = document.createElement('label');
    label.className = 'sr-only';
    label.htmlFor = 'header-language';
    label.textContent = 'انتخاب زبان';

    const select = document.createElement('select');
    select.id = 'header-language';
    select.className = 'language-select';
    select.setAttribute('aria-label', 'انتخاب زبان');

    languages.forEach(language => {
      const option = document.createElement('option');
      option.value = language.value;
      option.textContent = language.label;
      select.appendChild(option);
    });

    select.value = getCurrentLanguage();

    wrapper.append(label, select);

    const loginLink = navActions.querySelector('.login-link');

    if (loginLink) {
      navActions.insertBefore(wrapper, loginLink);
    } else {
      navActions.appendChild(wrapper);
    }
  }

  function syncLanguageSelectors() {
    const language = getCurrentLanguage();

    ['header-language', 'footer-language'].forEach(id => {
      const select = document.getElementById(id);
      if (select) select.value = language;
    });
  }

  function bindLanguageSelectors() {
    ['header-language', 'footer-language'].forEach(id => {
      const select = document.getElementById(id);

      if (!select || select.dataset.languageBound === 'true') return;

      select.dataset.languageBound = 'true';

      select.addEventListener('change', () => {
        if (window.DaneshkadehI18n?.setLang) {
          window.DaneshkadehI18n.setLang(select.value);
        }
      });
    });
  }

  function initGlobalLanguage() {
    createLanguageSelector();
    bindLanguageSelectors();
    syncLanguageSelectors();
  }

  // Saved courses
  function readSavedCourses() {
    try {
      return JSON.parse(localStorage.getItem('saved-courses') || '[]');
    } catch {
      return [];
    }
  }

  function bindSave() {
    document.querySelectorAll('.save-course').forEach(button => {
      if (button.dataset.bound === 'true') return;

      button.dataset.bound = 'true';

      const id = button.dataset.save;

      function updateButton(saved) {
        button.classList.toggle('is-saved', saved);
        button.textContent = saved ? '♥' : '♡';
        button.setAttribute('aria-pressed', String(saved));
      }

      updateButton(readSavedCourses().includes(id));

      button.addEventListener('click', () => {
        const saved = readSavedCourses();
        const exists = saved.includes(id);

        const updated = exists
          ? saved.filter(item => item !== id)
          : [...saved, id];

        try {
          localStorage.setItem('saved-courses', JSON.stringify(updated));
          updateButton(!exists);
        } catch (error) {
          console.error('Unable to save course:', error);
        }
      });
    });
  }

  // Search forms
  function initSearchForms() {
    document.querySelectorAll('.search-form').forEach(form => {
      if (form.dataset.searchBound === 'true') return;

      form.dataset.searchBound = 'true';

      form.addEventListener('submit', event => {
        event.preventDefault();

        const input = form.querySelector('input[type="search"], input');
        const query = input?.value.trim() || '';

        if (!query) return;

        window.location.href =
          'courses.html?q=' + encodeURIComponent(query);
      });
    });
  }

  // Demo forms
  function initDemoForms() {
    document.querySelectorAll('.demo-form').forEach(form => {
      if (form.dataset.demoBound === 'true') return;

      form.dataset.demoBound = 'true';

      form.addEventListener('submit', event => {
        event.preventDefault();

        if (!form.reportValidity()) return;

        const message =
          'اطلاعات بررسی شد. این نسخه نمایشی است و داده‌ای به سرور ارسال نشده است.';

        const feedback = form.querySelector('.form-feedback');

        if (feedback) {
          feedback.textContent = message;
        } else {
          alert(message);
        }
      });
    });
  }

  // Main initialization
  function initGlobal() {
    initMobileNavigation();
    initGlobalLanguage();
    bindSave();
    initSearchForms();
    initDemoForms();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initGlobal, { once: true });
  } else {
    initGlobal();
  }

  // Reinitialize after shared components are inserted.
  document.addEventListener('daneshkadeh:components-loaded', initGlobal);

  document.addEventListener('daneshkadeh:language', syncLanguageSelectors);

  document.addEventListener('daneshkadeh:cards-rendered', bindSave);

})();
