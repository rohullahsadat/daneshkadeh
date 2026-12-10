
/* =========================================================
   DANESHKAD E — COURSE DETAILS
   API-first | Multilingual | Backend-ready
========================================================= */

document.addEventListener('DOMContentLoaded', () => {
  'use strict';

  const root = window.Daneshkadeh || {};
  const service = root.courses;

  const params = new URLSearchParams(window.location.search);
  const identifier = params.get('slug') || params.get('id');

  const state = {
    course: null,
    loading: false
  };

  const elements = {
    status: document.getElementById('course-detail-status'),

    category: document.getElementById('course-category'),
    title: document.getElementById('course-title'),
    description: document.getElementById('course-description'),

    rating: document.getElementById('course-rating'),
    students: document.getElementById('course-students'),
    level: document.getElementById('course-level'),
    duration: document.getElementById('course-duration'),

    instructorName: document.getElementById('course-instructor-name'),
    instructorRole: document.getElementById('course-instructor-role'),
    instructorImage: document.getElementById('course-instructor-image'),

    preview: document.getElementById('course-preview'),
    price: document.getElementById('course-price'),
    accessDescription: document.getElementById('course-access-description'),
    enrollButton: document.getElementById('course-enroll-button'),
    features: document.getElementById('course-features'),
    purchaseNote: document.getElementById('course-purchase-note'),

    aboutHeading: document.getElementById('about-heading'),
    fullDescription: document.getElementById('course-full-description'),

    outcomesHeading: document.getElementById('outcomes-heading'),
    outcomes: document.getElementById('course-outcomes'),

    requirementsHeading: document.getElementById('requirements-heading'),
    requirements: document.getElementById('course-requirements'),

    audienceHeading: document.getElementById('audience-heading'),
    audience: document.getElementById('course-audience'),

    curriculumHeading: document.getElementById('curriculum-heading'),
    curriculum: document.getElementById('course-curriculum-list')
  };

  const labels = {
    fa: {
      home: 'خانه',
      courses: 'دوره‌ها',
      instructor: 'مدرس دوره',
      preview: 'پیش‌نمایش دوره',
      free: 'رایگان',
      loading: 'در حال دریافت اطلاعات دوره...',
      error: 'دریافت اطلاعات دوره با مشکل مواجه شد.',
      notFound: 'دوره موردنظر پیدا نشد.',
      retry: 'تلاش دوباره',
      about: 'درباره این دوره',
      outcomes: 'آنچه یاد می‌گیری',
      requirements: 'پیش‌نیازهای دوره',
      audience: 'این دوره برای چه کسانی مناسب است؟',
      curriculum: 'سرفصل‌های دوره',
      students: 'دانشجو',
      lessons: 'درس',
      modules: 'بخش',
      noInformation: 'اطلاعاتی برای این بخش ثبت نشده است.',
      access: 'دسترسی به محتوای آموزشی',
      purchaseNote: 'اطلاعات خرید و پرداخت در نسخه آزمایشی فعال نیست.',
      enroll: 'ثبت‌نام و شروع یادگیری',
      duration: 'مدت دوره',
      level: 'سطح دوره',
      certificate: 'گواهی پایان دوره',
      resources: 'منابع آموزشی',
      exercises: 'تمرین و پروژه عملی'
    },

    ps: {
      home: 'کورپاڼه',
      courses: 'کورسونه',
      instructor: 'د کورس ښوونکی',
      preview: 'د کورس مخکتنه',
      free: 'وړیا',
      loading: 'د کورس معلومات ترلاسه کېږي...',
      error: 'د کورس معلوماتو ترلاسه کولو کې ستونزه رامنځته شوه.',
      notFound: 'غوښتل شوی کورس ونه موندل شو.',
      retry: 'بیا هڅه وکړئ',
      about: 'د دې کورس په اړه',
      outcomes: 'تاسو به څه زده کړئ',
      requirements: 'اړین شرطونه',
      audience: 'دا کورس د چا لپاره مناسب دی؟',
      curriculum: 'د کورس درسونه',
      students: 'زده کوونکي',
      lessons: 'درس',
      modules: 'برخه',
      noInformation: 'د دې برخې لپاره معلومات نشته.',
      access: 'د زده کړې منځپانګې ته لاسرسی',
      purchaseNote: 'پېرود او تادیه په ازمایښتي نسخه کې فعاله نه ده.',
      enroll: 'نوم لیکنه او زده کړه پیل کړئ',
      duration: 'د کورس موده',
      level: 'د کورس کچه',
      certificate: 'د کورس سند',
      resources: 'زده کړې سرچینې',
      exercises: 'عملي تمرینونه او پروژې'
    },

    en: {
      home: 'Home',
      courses: 'Courses',
      instructor: 'Course instructor',
      preview: 'Course preview',
      free: 'Free',
      loading: 'Loading course information...',
      error: 'There was a problem loading this course.',
      notFound: 'The requested course was not found.',
      retry: 'Try again',
      about: 'About this course',
      outcomes: 'What you will learn',
      requirements: 'Requirements',
      audience: 'Who this course is for',
      curriculum: 'Course curriculum',
      students: 'Students',
      lessons: 'Lessons',
      modules: 'Sections',
      noInformation: 'No information available for this section.',
      access: 'Access to course content',
      purchaseNote: 'Purchasing and payments are not active in the demo.',
      enroll: 'Enroll and start learning',
      duration: 'Course duration',
      level: 'Course level',
      certificate: 'Course completion certificate',
      resources: 'Learning resources',
      exercises: 'Practical exercises and projects'
    }
  };

  function language() {
    const current = window.DaneshkadehI18n?.getLang?.() || 'fa';
    return labels[current] ? current : 'fa';
  }

  function t(key) {
    return labels[language()][key] || key;
  }

  function localized(value, lang = language()) {
    if (value === null || value === undefined) return '';

    if (typeof value === 'string' || typeof value === 'number') {
      return String(value);
    }

    if (Array.isArray(value)) return '';

    if (typeof value === 'object') {
      return String(
        value[lang] ??
        value.fa ??
        value.en ??
        value.ps ??
        ''
      );
    }

    return '';
  }

  function getContent(course, lang = language()) {
    if (!course || typeof course !== 'object') {
      return {};
    }

    const translations = course.translations;

    if (translations && typeof translations === 'object') {
      return (
        translations[lang] ||
        translations.fa ||
        translations.en ||
        course
      );
    }

    return (
      course[lang] ||
      course.fa ||
      course.en ||
      course
    );
  }

  function getField(course, content, keys, fallback = '') {
    for (const key of keys) {
      if (content?.[key] !== undefined && content[key] !== null) {
        return localized(content[key]) || fallback;
      }

      if (course?.[key] !== undefined && course[key] !== null) {
        return localized(course[key]) || fallback;
      }
    }

    return fallback;
  }

  function setText(element, value) {
    if (element) {
      element.textContent = value === null || value === undefined
        ? ''
        : String(value);
    }
  }

  function setHidden(element, hidden) {
    if (element) element.hidden = hidden;
  }

  function formatNumber(value) {
    if (value === null || value === undefined || value === '') {
      return '—';
    }

    const number = Number(value);

    if (!Number.isFinite(number)) return String(value);

    return new Intl.NumberFormat(language()).format(number);
  }

function getImageUrl(course) {
  const image =
    course.thumbnail_url ||
    course.thumbnail ||
    course.image_url ||
    course.image ||
    '';

  if (!image) return '';

  // آدرس‌های کامل و مسیرهای محلی قبلی حفظ شوند.
  if (/^https?:\/\//i.test(image) || image.startsWith('/')) {
    return image;
  }

  // تصاویر دوره از پوشه محلی بارگذاری شوند.
  return `assets/images/unsplash/${encodeURIComponent(image)}.jpg`;
}

  function showStatus(message, retry = false) {
    const box = elements.status;
    if (!box) return;

    box.replaceChildren();

    const paragraph = document.createElement('p');
    paragraph.textContent = message;
    box.appendChild(paragraph);

    if (retry) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'btn btn-primary';
      button.textContent = t('retry');
      button.addEventListener('click', loadCourse);
      box.appendChild(button);
    }

    box.hidden = false;
  }

  function clearStatus() {
    if (elements.status) {
      elements.status.replaceChildren();
      elements.status.hidden = true;
    }
  }

  function renderBreadcrumbs(course, content) {
    const container = document.querySelector('.breadcrumbs');
    if (!container) return;

    const category = getField(
      course,
      content,
      ['category_name', 'category'],
      ''
    );

    container.replaceChildren();

    const home = document.createElement('a');
    home.href = 'index.html';
    home.textContent = t('home');

    const courses = document.createElement('a');
    courses.href = 'courses.html';
    courses.textContent = t('courses');

    container.append(
      home,
      document.createTextNode(' / '),
      courses
    );

    if (category) {
      container.append(
        document.createTextNode(' / ' + category)
      );
    }
  }

  function renderImage(course, content) {
    const box = elements.preview;
    if (!box) return;

    box.replaceChildren();

    const imageUrl = getImageUrl(course);

    if (imageUrl) {
      const image = document.createElement('img');

      image.src = imageUrl;
      image.alt = getField(course, content, ['title', 'name'], '');
      image.loading = 'lazy';
      image.style.width = '100%';
      image.style.height = '100%';
      image.style.objectFit = 'cover';
      image.style.borderRadius = '12px';

      image.addEventListener('error', () => {
        image.remove();
      }, { once: true });

      box.appendChild(image);
    } else {
      const play = document.createElement('span');
      play.textContent = '▶';
      box.appendChild(play);
    }

    const caption = document.createElement('small');
    caption.textContent = t('preview');
    box.appendChild(caption);
  }

  function renderInstructor(course, content) {
    const instructor =
      course.instructor_detail ||
      course.instructor_profile ||
      course.instructor ||
      content.instructor ||
      {};

    const name = typeof instructor === 'object'
      ? localized(instructor.name || instructor.full_name)
      : localized(instructor);

    const role = typeof instructor === 'object'
      ? localized(instructor.title || instructor.role)
      : '';

    const image = typeof instructor === 'object'
      ? instructor.avatar_url || instructor.image || instructor.photo || ''
      : '';

    setText(
      elements.instructorName,
      name || getField(course, content, ['teacher', 'instructor_name'], '—')
    );

    setText(elements.instructorRole, role || t('instructor'));

    if (image) {
      elements.instructorImage.src = image;
      elements.instructorImage.alt = name || t('instructor');
      setHidden(elements.instructorImage, false);
    } else {
      setHidden(elements.instructorImage, true);
    }
  }

  function renderStats(course, content) {
    const rating = course.rating_average ?? course.rating;
    const reviewCount = course.rating_count ?? course.review_count;
    const students = course.enrollment_count ?? course.students_count ?? course.students;
    const level = getField(course, content, ['level', 'difficulty'], '—');
    const duration = course.duration_display || course.duration || '';

    setText(
      elements.rating,
      rating !== undefined && rating !== null
        ? `★ ${rating}${reviewCount !== undefined ? ` (${formatNumber(reviewCount)})` : ''}`
        : '★ —'
    );

    setText(
      elements.students,
      students !== undefined && students !== null
        ? `${formatNumber(students)} ${t('students')}`
        : '—'
    );

    setText(elements.level, level);
    setText(
      elements.duration,
      duration ? String(duration) : '—'
    );
  }

  function renderPrice(course) {
    const isFree =
      course.is_free === true ||
      course.price === 'رایگان' ||
      course.price === 'وړیا' ||
      course.price === 'Free' ||
      Number(course.price) === 0;

    const price = isFree
      ? t('free')
      : course.display_price || course.price || '—';

    setText(elements.price, price);
    setText(elements.accessDescription, t('access'));
    setText(elements.purchaseNote, t('purchaseNote'));
    setText(elements.enrollButton, t('enroll'));
  }

  function renderList(element, values) {
    if (!element) return;

    element.replaceChildren();

    const list = Array.isArray(values)
      ? values
      : values
        ? [values]
        : [];

    if (!list.length) {
      const item = document.createElement('li');
      item.textContent = t('noInformation');
      element.appendChild(item);
      return;
    }

    list.forEach(value => {
      const item = document.createElement('li');

      if (typeof value === 'object' && value !== null) {
        item.textContent = localized(
          value.title || value.name || value.text
        );
      } else {
        item.textContent = String(value);
      }

      if (item.textContent) {
        element.appendChild(item);
      }
    });
  }

  function renderCurriculum(course, content) {
    const container = elements.curriculum;
    if (!container) return;

    container.replaceChildren();

    const modules =
      course.modules ||
      course.curriculum ||
      course.sections ||
      content.modules ||
      content.curriculum ||
      [];

    if (!Array.isArray(modules) || !modules.length) {
      const paragraph = document.createElement('p');
      paragraph.textContent = t('noInformation');
      container.appendChild(paragraph);
      return;
    }

    modules.forEach((module, index) => {
      const details = document.createElement('details');

      if (index === 0) details.open = true;

      const summary = document.createElement('summary');

      const title =
        localized(module.title || module.name) ||
        `${t('modules')} ${index + 1}`;

      const lessons = module.lessons || module.items || [];

      summary.textContent = title;

      if (Array.isArray(lessons)) {
        const count = document.createElement('span');
        count.textContent = `${formatNumber(lessons.length)} ${t('lessons')}`;
        summary.appendChild(document.createTextNode(' '));
        summary.appendChild(count);
      }

      details.appendChild(summary);

      if (Array.isArray(lessons) && lessons.length) {
        const list = document.createElement('ul');

        lessons.forEach(lesson => {
          const item = document.createElement('li');

          item.textContent = typeof lesson === 'object'
            ? localized(lesson.title || lesson.name)
            : String(lesson);

          list.appendChild(item);
        });

        details.appendChild(list);
      }

      container.appendChild(details);
    });
  }

  function renderFeatures(course) {
    if (!elements.features) return;

    elements.features.replaceChildren();

    const features = [];

    const lessonCount = course.lesson_count ?? course.lessons_count;
    const hasResources = course.has_resources;
    const hasExercises = course.has_exercises;
    const hasCertificate = course.has_certificate;

    if (lessonCount !== undefined && lessonCount !== null) {
      features.push(`${formatNumber(lessonCount)} ${t('lessons')}`);
    }

    if (hasResources) features.push(t('resources'));
    if (hasExercises) features.push(t('exercises'));
    if (hasCertificate) features.push(t('certificate'));

    if (!features.length) {
      features.push(t('access'));
    }

    features.forEach(feature => {
      const item = document.createElement('li');
      item.textContent = feature;
      elements.features.appendChild(item);
    });
  }

  function renderCourse(course) {
    if (!course || typeof course !== 'object') {
      showStatus(t('notFound'));
      return;
    }

    state.course = course;

    const content = getContent(course);

    const title = getField(
      course,
      content,
      ['title', 'name'],
      ''
    );

    const description = getField(
      course,
      content,
      ['short_description', 'shortDescription', 'intro'],
      ''
    );

    const fullDescription = getField(
      course,
      content,
      ['description', 'full_description', 'fullDescription'],
      description
    );

    const category = getField(
      course,
      content,
      ['category_name', 'category'],
      ''
    );

    setText(elements.title, title);
    setText(elements.description, description);
    setText(elements.fullDescription, fullDescription);
    setText(elements.category, category);

    setText(elements.aboutHeading, t('about'));
    setText(elements.outcomesHeading, t('outcomes'));
    setText(elements.requirementsHeading, t('requirements'));
    setText(elements.audienceHeading, t('audience'));
    setText(elements.curriculumHeading, t('curriculum'));

    renderBreadcrumbs(course, content);
    renderImage(course, content);
    renderInstructor(course, content);
    renderStats(course, content);
    renderPrice(course);
    renderFeatures(course);

    renderList(
      elements.outcomes,
      course.learning_outcomes ||
      course.learningOutcomes ||
      content.learning_outcomes ||
      content.learningOutcomes
    );

    renderList(
      elements.requirements,
      course.requirements ||
      content.requirements
    );

    renderList(
      elements.audience,
      course.target_audience ||
      course.targetAudience ||
      content.target_audience ||
      content.targetAudience
    );

    renderCurriculum(course, content);

    document.documentElement.lang = language();
    document.documentElement.dir = language() === 'en' ? 'ltr' : 'rtl';

    clearStatus();
  }

  async function loadCourse() {
    if (state.loading) return;

    if (!identifier) {
      showStatus(t('notFound'));
      return;
    }

    if (!service?.retrieve) {
      console.error('[Daneshkadeh] Course service is unavailable.');
      showStatus(t('error'), true);
      return;
    }

    state.loading = true;
    showStatus(t('loading'));

    try {
      const response = await service.retrieve(identifier);

      if (!response?.course) {
        showStatus(t('notFound'));
        return;
      }

      renderCourse(response.course);

    } catch (error) {
      console.error('[Daneshkadeh] Course detail error:', error);
      showStatus(t('error'), true);

    } finally {
      state.loading = false;
    }
  }

  function rerender() {
    if (state.course) {
      renderCourse(state.course);
    } else if (!state.loading) {
      showStatus(t('loading'));
    }
  }

  document.addEventListener('daneshkadeh:language', rerender);

  loadCourse();
});
