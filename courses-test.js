
(() => {
  'use strict';

  document.addEventListener('DOMContentLoaded', () => {
    const list = document.getElementById('test-course-list');
    const status = document.getElementById('test-course-status');
    const search = document.getElementById('test-course-search');
    const categoryFilter = document.getElementById('test-category-filter');
    const levelFilter = document.getElementById('test-level-filter');
    const sortSelect = document.getElementById('test-sort');

    if (!list || !status) return;

    const courses = window.DANESHKADEH_COURSES;

    if (!Array.isArray(courses)) {
      status.textContent =
        'خطا: اطلاعات دوره‌ها از course-data.js دریافت نشد.';
      console.error('Daneshkadeh: Course data is not an array.');
      return;
    }

    let currentLanguage = 'fa';

    function getContent(course) {
      return course[currentLanguage] ||
        course.fa ||
        course.en ||
        course.ps ||
        {};
    }

    function getTitle(course) {
      const content = getContent(course);
      return content.title || course.title || 'دوره بدون عنوان';
    }

    function getCategory(course) {
      const content = getContent(course);
      return content.category || course.category || 'سایر';
    }

    function getTeacher(course) {
      const content = getContent(course);
      return content.teacher || course.teacher || 'مدرس مشخص نشده';
    }

    function getLevel(course) {
      const content = getContent(course);
      return content.level || course.level || 'مشخص نشده';
    }

    function getImage(course) {
      const image = course.image || '';

      if (!image) return '';

      if (/^https?:\/\//i.test(image)) {
        return image;
      }

      if (image.startsWith('/')) {
        return image;
      }

      return `https://images.unsplash.com/${encodeURIComponent(image)}?auto=format&fit=crop&w=700&q=80`;
    }

    function toLatinDigits(value) {
      return String(value ?? '').replace(/[۰-۹]/g, digit =>
        String('۰۱۲۳۴۵۶۷۸۹'.indexOf(digit))
      );
    }

    function getPrice(course) {
      const raw = course.price;

      if (raw && typeof raw === 'object') {
        return Number(toLatinDigits(raw.amount)) || 0;
      }

      const normalized = toLatinDigits(raw);
      const number = normalized.replace(/[^0-9.]/g, '');

      return Number(number) || 0;
    }

    function getRating(course) {
      return Number(toLatinDigits(course.rating)) || 0;
    }

    function getStudents(course) {
      return Number(toLatinDigits(course.students)) || 0;
    }

    function formatPrice(course) {
      const price = getPrice(course);

      if (price === 0) return 'رایگان';

      return `${price.toLocaleString('fa-IR')} تومان`;
    }

    function createElement(tag, className, text) {
      const element = document.createElement(tag);

      if (className) {
        element.className = className;
      }

      if (text !== undefined) {
        element.textContent = text;
      }

      return element;
    }

    function createCard(course) {
      const card = createElement('article', 'test-course-card');

      const image = document.createElement('img');
      const imageUrl = getImage(course);

      image.alt = getTitle(course);
      image.loading = 'lazy';

      if (imageUrl) {
        image.src = imageUrl;
      } else {
        image.hidden = true;
      }

      image.onerror = () => {
        image.hidden = true;
      };

      const content = createElement('div', 'test-course-content');

      const title = createElement('h3', '', getTitle(course));
      const category = createElement('p', '', `دسته‌بندی: ${getCategory(course)}`);
      const teacher = createElement('p', '', `مدرس: ${getTeacher(course)}`);
      const level = createElement('p', '', `سطح: ${getLevel(course)}`);
      const price = createElement('p', '', `قیمت: ${formatPrice(course)}`);
      const rating = createElement('p', '', `امتیاز: ${getRating(course)}`);
      const students = createElement(
        'p',
        '',
        `دانشجویان: ${getStudents(course).toLocaleString('fa-IR')}`
      );

      content.append(
        title,
        category,
        teacher,
        level,
        price,
        rating,
        students
      );

      card.append(image, content);

      return card;
    }

    function populateFilters() {
      const categories = new Set();
      const levels = new Set();

      courses.forEach(course => {
        categories.add(getCategory(course));
        levels.add(getLevel(course));
      });

      categoryFilter.replaceChildren(
        new Option('همه دسته‌بندی‌ها', '')
      );

      levelFilter.replaceChildren(
        new Option('همه سطوح', '')
      );

      [...categories].sort().forEach(category => {
        categoryFilter.add(
          new Option(category, category)
        );
      });

      [...levels].sort().forEach(level => {
        levelFilter.add(
          new Option(level, level)
        );
      });
    }

    function getFilteredCourses() {
      const query = search.value.trim().toLocaleLowerCase();
      const category = categoryFilter.value;
      const level = levelFilter.value;

      let result = courses.filter(course => {
        const searchableText = [
          getTitle(course),
          getCategory(course),
          getTeacher(course)
        ].join(' ').toLocaleLowerCase();

        return (
          (!query || searchableText.includes(query)) &&
          (!category || getCategory(course) === category) &&
          (!level || getLevel(course) === level)
        );
      });

      switch (sortSelect.value) {
        case 'rating':
          result.sort((a, b) => getRating(b) - getRating(a));
          break;

        case 'price-low':
          result.sort((a, b) => getPrice(a) - getPrice(b));
          break;

        case 'price-high':
          result.sort((a, b) => getPrice(b) - getPrice(a));
          break;

        case 'popular':
        default:
          result.sort((a, b) => getStudents(b) - getStudents(a));
          break;
      }

      return result;
    }

    function render() {
      const filteredCourses = getFilteredCourses();

      list.replaceChildren();

      if (!filteredCourses.length) {
        list.append(
          createElement('p', '', 'هیچ دوره‌ای با این مشخصات پیدا نشد.')
        );
      } else {
        const fragment = document.createDocumentFragment();

        filteredCourses.forEach(course => {
          fragment.append(createCard(course));
        });

        list.append(fragment);
      }

      status.textContent =
        `${filteredCourses.length.toLocaleString('fa-IR')} دوره از مجموع ${courses.length.toLocaleString('fa-IR')} دوره`;
    }

    search.addEventListener('input', render);
    categoryFilter.addEventListener('change', render);
    levelFilter.addEventListener('change', render);
    sortSelect.addEventListener('change', render);

    populateFilters();
    render();

    console.log('Daneshkadeh test catalogue initialized.');
    console.log('Total courses:', courses.length);
  });
})();
