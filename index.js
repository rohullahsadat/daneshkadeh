
document.addEventListener('DOMContentLoaded', () => {
  const mount = document.getElementById('home-course-list');

  if (!mount || !window.DANESHKADEH_COURSES) return;

  const data = window.DANESHKADEH_COURSES.slice(0, 9);

  function render() {
    const lang = window.DaneshkadehI18n?.getLang() || 'fa';

    mount.innerHTML = data.map(course => {
      const localized = course[lang];

      const price = course.price === 'رایگان'
        ? (lang === 'en' ? 'Free' : lang === 'ps' ? 'وړیا' : 'رایگان')
        : (
          lang === 'en'
            ? course.price.replace('افغانی', 'AFN')
            : lang === 'ps'
              ? course.price.replace('افغانی', 'افغانۍ')
              : course.price
        );

      const imageUrl = course.image
        ? `assets/images/unsplash/${encodeURIComponent(course.image)}.jpg`
        : '';

      return `
        <article class="course-card">
          <div class="course-art">
            <img
              loading="lazy"
              src="${imageUrl}"
              alt="${localized.title}"
            >

            <small>${localized.category}</small>

            <button
              class="save-course"
              aria-label="Save course"
              data-save="${course.id}"
            >♡</button>
          </div>

          <div class="course-body">
            <div class="course-meta">
              <span>★ ${course.rating}</span>
              <span>${course.lessons}</span>
            </div>

            <h3>
              <a href="course-details.html?id=${course.id}">
                ${localized.title}
              </a>
            </h3>

            <p class="muted">
              ${
                lang === 'en'
                  ? 'Instructor: '
                  : lang === 'ps'
                    ? 'ښوونکی: '
                    : 'مدرس: '
              }${localized.teacher}
            </p>

            <div class="course-bottom">
              <strong>${price}</strong>
              <span>
                ${course.students}
                ${
                  lang === 'en'
                    ? 'learners'
                    : lang === 'ps'
                      ? 'زده کوونکي'
                      : 'دانشجو'
                }
              </span>
            </div>
          </div>
        </article>
      `;
    }).join('');

    document.dispatchEvent(
      new Event('daneshkadeh:cards-rendered')
    );
  }

  render();

  document.addEventListener('daneshkadeh:language', render);
});
