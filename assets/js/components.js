
(() => {
  'use strict';

  const COMPONENTS = {
    header: {
      selector: '[data-component="header"]',
      url: 'components/header.html'
    },
    footer: {
      selector: '[data-component="footer"]',
      url: 'components/footer.html'
    }
  };

  async function loadComponent(name, config) {
    const target = document.querySelector(config.selector);

    if (!target) return;

    try {
      const response = await fetch(config.url);

      if (!response.ok) {
        throw new Error(
          `Failed to load ${name}: ${response.status}`
        );
      }

      target.innerHTML = await response.text();
      if (name === 'footer') {
        const languageSelect = target.querySelector('#footer-language');
        if (languageSelect) {
          languageSelect.value =
            window.DaneshkadehI18n?.getLang?.() ||
            document.documentElement.lang ||
            'fa';
          if (languageSelect.dataset.languageBound !== 'true') {
            languageSelect.dataset.languageBound = 'true';
            languageSelect.addEventListener('change', () => {
              window.DaneshkadehI18n?.setLang?.(languageSelect.value);
            });
          }
        }
      }
      target.dataset.loaded = 'true';

      document.dispatchEvent(
        new CustomEvent('daneshkadeh:component-loaded', {
          detail: { name, element: target }
        })
      );

    } catch (error) {
      console.error(`Daneshkadeh ${name} component error:`, error);
      target.dataset.loadError = 'true';
    }
  }

  async function initComponents() {
    await Promise.all(
      Object.entries(COMPONENTS).map(([name, config]) =>
        loadComponent(name, config)
      )
    );

    document.dispatchEvent(
      new CustomEvent('daneshkadeh:components-loaded')
    );
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initComponents, {
      once: true
    });
  } else {
    initComponents();
  }
})();

