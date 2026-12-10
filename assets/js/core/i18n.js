(() => {
  'use strict';

  const SUPPORTED = ['fa', 'ps', 'en'];
  const STORAGE_KEY = 'daneshkadeh-language';

  const dictionaries = {
    fa: {},
    ps: {},
    en: {}
  };

  let currentLang = 'fa';
  let dictionariesReady = null;

  function pageName() {
    const raw = document.body?.dataset.page || 'index';
    return /^[a-z0-9-]+$/i.test(raw) ? raw : 'index';
  }

  async function loadDictionaries() {
    if (dictionariesReady) return dictionariesReady;

    dictionariesReady = (async () => {
      const files = [
        'assets/js/translations/common.json',
        `assets/js/translations/${pageName()}.json`
      ];

      for (const file of files) {
        try {
          const response = await fetch(file, { cache: 'no-cache' });
          if (!response.ok) throw new Error(`HTTP ${response.status}`);

          const data = await response.json();

          for (const lang of SUPPORTED) {
            Object.assign(dictionaries[lang], data[lang] || {});
          }
        } catch (error) {
          console.error(`Translation loading failed: ${file}`, error);
        }
      }
    })();

    return dictionariesReady;
  }

  
  function getNestedValue(dictionary, key) {
    if (!dictionary || !key) return undefined;

    // ابتدا کلید مستقیم را بررسی می‌کنیم.
    if (dictionary[key] !== undefined) {
      return dictionary[key];
    }

    // سپس کلیدهای تو‌در‌تو را بررسی می‌کنیم.
    return key.split('.').reduce((value, part) => {
      return value?.[part];
    }, dictionary);
  }

  function valueFor(key, lang) {
    return getNestedValue(dictionaries[lang], key) ??
           getNestedValue(dictionaries.fa, key) ??
           undefined;
  }


  function translateElement(element, lang) {
    if (!(element instanceof Element)) return;

    const key = element.getAttribute('data-i18n');

    if (key) {
      const value = valueFor(key, lang);
      if (value !== undefined) element.textContent = value;
    }

    const beforeKey = element.getAttribute('data-i18n-before');

    if (beforeKey) {
      const value = valueFor(beforeKey, lang);
      const textNode = Array.from(element.childNodes).find(
        node => node.nodeType === Node.TEXT_NODE && node.nodeValue.trim()
      );

      if (value !== undefined && textNode) {
        textNode.nodeValue = textNode.nodeValue.replace(/\S[\s\S]*\S/, value);
      }
    }

    ['placeholder', 'aria-label', 'title', 'alt', 'content'].forEach(attr => {
      const attrKey = element.getAttribute(`data-i18n-${attr}`);
      if (!attrKey) return;

      const value = valueFor(attrKey, lang);
      if (value !== undefined) element.setAttribute(attr, value);
    });
  }

  function applyTranslations(lang = currentLang, root = document) {
    if (!SUPPORTED.includes(lang)) return;

    currentLang = lang;

    if (root === document) {
      document.documentElement.lang = lang;
      document.documentElement.dir = lang === 'en' ? 'ltr' : 'rtl';

      if (document.body) document.body.dataset.lang = lang;
    }

    const selector = [
      '[data-i18n]',
      '[data-i18n-before]',
      '[data-i18n-placeholder]',
      '[data-i18n-aria-label]',
      '[data-i18n-title]',
      '[data-i18n-alt]',
      '[data-i18n-content]'
    ].join(', ');

    if (root instanceof Element && root.matches(selector)) {
      translateElement(root, lang);
    }

    root.querySelectorAll?.(selector).forEach(element => {
      translateElement(element, lang);
    });

    if (root === document) {
      const footerSelect = document.getElementById('footer-language');
      if (footerSelect) footerSelect.value = lang;

      document.querySelectorAll('[data-lang]').forEach(button => {
        const active = button.dataset.lang === lang;
        button.classList.toggle('active', active);
        button.setAttribute('aria-pressed', String(active));
      });

      document.dispatchEvent(
        new CustomEvent('daneshkadeh:language', { detail: { lang } })
      );
    }
  }

  async function setLang(lang) {
    if (!SUPPORTED.includes(lang)) return;

    await loadDictionaries();

    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch (error) {
      console.warn('Language preference could not be saved.');
    }

    applyTranslations(lang);
  }

  function getLang() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return SUPPORTED.includes(saved) ? saved : 'fa';
    } catch (error) {
      return 'fa';
    }
  }

  document.addEventListener('change', event => {
    if (event.target?.id === 'footer-language') {
      setLang(event.target.value);
    }
  });

  document.addEventListener('daneshkadeh:component-loaded', event => {
    if (['header', 'footer'].includes(event.detail?.name)) {
      applyTranslations(currentLang);
    }
  });

  document.addEventListener('daneshkadeh:cards-rendered', () => {
    applyTranslations(currentLang);
  });

  document.addEventListener('daneshkadeh:filters-rendered', () => {
    applyTranslations(currentLang);
  });

  async function initialize() {
    await loadDictionaries();
    applyTranslations(getLang());
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize, { once: true });
  } else {
    initialize();
  }

  window.DaneshkadehI18n = {
    setLang,
    getLang,
    apply: applyTranslations,
    translate: root => applyTranslations(currentLang, root)
  };
})();

