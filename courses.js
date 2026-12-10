
/*
 * Daneshkadeh — Academy Course Catalogue
 * API-first catalogue with explicit demo fallback.
 * Multilingual filters, cards and language-aware controls.
 */

(() => {
  'use strict';

  document.addEventListener('DOMContentLoaded', () => {
    const list = document.getElementById('course-list');

    if (!list) return;

    const $ = (selector) => document.querySelector(selector);

    const ui = {
      search: $('.catalog-search input'),
      category: $('#category-filter'),
      level: $('#level-filter'),
      instructor: $('#instructor-filter'),
      price: $('#price-filter'),
      lessons: $('#lessons-filter'),
      rating: $('#rating-filter'),
      sort: $('#sort-courses'),
      reset: $('#reset-filters'),
      count: $('#result-count'),
      summary: $('#catalog-summary'),
      empty: $('#empty-state'),
      pagination: $('#catalog-pagination'),
      previous: $('#page-previous'),
      next: $('#page-next'),
      pageInfo: $('#page-info'),
      headerLanguage: $('#header-language'),
      footerLanguage: $('#footer-language')
    };

    const PAGE_SIZE = 9;

    let currentPage = 1;
    let totalPages = 1;
    let requestNumber = 0;
    let currentSource = 'api';

    const service = window.Daneshkadeh?.courses;
    const storage = window.Daneshkadeh?.storage;

    const supportedLanguages = ['fa', 'ps', 'en'];

    const lang = () => {
      const current = window.DaneshkadehI18n?.getLang?.() || 'fa';
      return supportedLanguages.includes(current) ? current : 'fa';
    };

    // --------------------------------------------------
    // Translations
    // --------------------------------------------------

    const words = {
      fa: {
        allCategories: 'همه دسته‌ها',
        allLevels: 'همه سطوح',
        allInstructors: 'همه مدرسان',
        anyPrice: 'همه قیمت‌ها',
        anyLessons: 'همه دوره‌ها',
        anyRating: 'همه امتیازها',

        beginner: 'مبتدی',
        intermediate: 'متوسط',
        advanced: 'پیشرفته',

        free: 'رایگان',
        paid: 'پولی',

        under10: 'کمتر از ۱۰ درس',
        from10to30: '۱۰ تا ۳۰ درس',
        over30: 'بیشتر از ۳۰ درس',

        rating4: '۴ به بالا',
        rating45: '۴٫۵ به بالا',

        popular: 'محبوب‌ترین',
        ratingSort: 'بالاترین امتیاز',
        name: 'نام دوره',
        priceLow: 'ارزان‌ترین',
        priceHigh: 'گران‌ترین',

        results: 'دوره',
        page: 'صفحه',
        noResults: 'دوره‌ای با این مشخصات پیدا نشد.',
        noResultsHint: 'فیلترها را تغییر بده یا همه را پاک کن.',
        reset: 'پاک کردن فیلترها',

        lessons: 'درس',
        learners: 'دانشجو',
        instructor: 'مدرس',

        sample: 'اطلاعات نمونه نمایش داده می‌شود؛ سامانه هنوز به بک‌اند متصل نیست.',

        previous: 'قبلی',
        next: 'بعدی',

        save: 'ذخیره دوره',
        unsave: 'حذف از ذخیره‌ها',

        freeLabel: 'رایگان',
        afn: 'افغانی',

        courseCount: 'دوره پیدا شد',
        loading: 'در حال دریافت دوره‌ها...',
        error: 'دریافت دوره‌ها با مشکل مواجه شد.',
        retry: 'دوباره تلاش کن',

        priceUnavailable: 'قیمت نامشخص',
        unknown: 'نامشخص',

        ratingOutOf: 'از ۵',
        searchPlaceholder: 'جستجوی عنوان دوره یا مهارت...',
        searchButton: 'جستجو',
        resultLabel: 'دوره‌های منتخب برای شروع'
      },

      ps: {
        allCategories: 'ټولې څانګې',
        allLevels: 'ټولې کچې',
        allInstructors: 'ټول ښوونکي',
        anyPrice: 'ټولې بیې',
        anyLessons: 'ټول کورسونه',
        anyRating: 'ټولې نمرې',

        beginner: 'پیلنی',
        intermediate: 'منځنۍ',
        advanced: 'پرمختللې',

        free: 'وړیا',
        paid: 'پیسې لرونکی',

        under10: 'له ۱۰ درسونو کم',
        from10to30: '۱۰ تر ۳۰ درسونه',
        over30: 'له ۳۰ درسونو ډېر',

        rating4: '۴ او پورته',
        rating45: '۴٫۵ او پورته',

        popular: 'ډېر مشهور',
        ratingSort: 'لوړه نمره',
        name: 'د کورس نوم',
        priceLow: 'ارزانه بیه',
        priceHigh: 'لوړه بیه',

        results: 'کورس',
        page: 'پاڼه',
        noResults: 'د دې ځانګړنو له مخې کورس ونه موندل شو.',
        noResultsHint: 'فلټرونه بدل کړئ یا ټول پاک کړئ.',
        reset: 'فلټرونه پاک کړئ',

        lessons: 'درسونه',
        learners: 'زده کوونکي',
        instructor: 'ښوونکی',

        sample: 'نمونوي معلومات ښودل کېږي؛ سیسټم لا له شاتني سیستم سره نه دی نښلول شوی.',

        previous: 'مخکینی',
        next: 'بل',

        save: 'کورس خوندي کړئ',
        unsave: 'له خوندي شویو لرې کړئ',

        freeLabel: 'وړیا',
        afn: 'افغانۍ',

        courseCount: 'کورسونه وموندل شول',
        loading: 'کورسونه ترلاسه کېږي...',
        error: 'د کورسونو په ترلاسه کولو کې ستونزه رامنځته شوه.',
        retry: 'بیا هڅه وکړئ',

        priceUnavailable: 'بیه معلومه نه ده',
        unknown: 'نامعلوم',

        ratingOutOf: 'له ۵ څخه',
        searchPlaceholder: 'د کورس نوم یا مهارت ولټوئ...',
        searchButton: 'لټون',
        resultLabel: 'د پیل لپاره غوره شوي کورسونه'
      },

      en: {
        allCategories: 'All categories',
        allLevels: 'All levels',
        allInstructors: 'All instructors',
        anyPrice: 'Any price',
        anyLessons: 'Any course length',
        anyRating: 'Any rating',

        beginner: 'Beginner',
        intermediate: 'Intermediate',
        advanced: 'Advanced',

        free: 'Free',
        paid: 'Paid',

        under10: 'Fewer than 10 lessons',
        from10to30: '10–30 lessons',
        over30: 'More than 30 lessons',

        rating4: '4.0 and above',
        rating45: '4.5 and above',

        popular: 'Most popular',
        ratingSort: 'Highest rated',
        name: 'Course name',
        priceLow: 'Lowest price',
        priceHigh: 'Highest price',

        results: 'courses',
        page: 'Page',
        noResults: 'No courses match these filters.',
        noResultsHint: 'Try changing your filters or clear them all.',
        reset: 'Clear filters',

        lessons: 'lessons',
        learners: 'learners',
        instructor: 'Instructor',

        sample: 'Sample data is displayed; the platform is not connected to its backend yet.',

        previous: 'Previous',
        next: 'Next',

        save: 'Save course',
        unsave: 'Remove saved course',

        freeLabel: 'Free',
        afn: 'AFN',

        courseCount: 'courses found',
        loading: 'Loading courses...',
        error: 'There was a problem loading courses.',
        retry: 'Try again',

        priceUnavailable: 'Price unavailable',
        unknown: 'Unknown',

        ratingOutOf: 'out of 5',
        searchPlaceholder: 'Search course title or skill...',
        searchButton: 'Search',
        resultLabel: 'Selected courses to get started'
      }
    };

    const t = (key) =>
      (words[lang()] || words.fa)[key] ||
      words.fa[key] ||
      key;

    // --------------------------------------------------
    // Category translations
    // Keys are canonical Persian category names.
    // --------------------------------------------------

    const categoryTranslations = {
      'کشاورزی و محیط زیست': {
        en: 'Agriculture & Environment',
        ps: 'کرنه او چاپېریال'
      },
      'هوش مصنوعی و داده': {
        en: 'AI & Data',
        ps: 'مصنوعي ځیرکتیا او معلومات'
      },
      'هنر و طراحی': {
        en: 'Art & Design',
        ps: 'هنر او ډیزاین'
      },
      'کسب‌وکار و امور مالی': {
        en: 'Business & Finance',
        ps: 'سوداګري او مالي چارې'
      },
      'علوم کامپیوتر و فناوری': {
        en: 'Computer Science & Technology',
        ps: 'کمپیوټر ساینس او ټکنالوژي'
      },
      'آشپزی و مهارت‌های زندگی': {
        en: 'Cooking & Life Skills',
        ps: 'پخلی او د ژوند مهارتونه'
      },
      'آموزش و تدریس': {
        en: 'Education & Teaching',
        ps: 'زده کړه او تدریس'
      },
      'مهندسی و فناوری': {
        en: 'Engineering & Technology',
        ps: 'انجنیري او ټکنالوژي'
      },
      'مد و صنایع دستی': {
        en: 'Fashion & Crafts',
        ps: 'فېشن او لاسي صنایع'
      },
      'علوم انسانی و رشد فردی': {
        en: 'Humanities & Personal Growth',
        ps: 'بشري علوم او شخصي پرمختګ'
      },
      'زبان‌ها': {
        en: 'Languages',
        ps: 'ژبې'
      },
      'حقوق و علوم اجتماعی': {
        en: 'Law & Social Sciences',
        ps: 'حقوق او ټولنیز علوم'
      },
      'ریاضیات و علوم': {
        en: 'Mathematics & Science',
        ps: 'ریاضیات او ساینس'
      },
      'پزشکی و مراقبت‌های سلامت': {
        en: 'Medicine & Healthcare',
        ps: 'طب او روغتیايي پاملرنه'
      },
      'موسیقی و هنرهای نمایشی': {
        en: 'Music & Performing Arts',
        ps: 'موسیقي او تمثیلي هنرونه'
      },
      'عکاسی و رسانه': {
        en: 'Photography & Media',
        ps: 'عکاسي او رسنۍ'
      },
      'برنامه‌نویسی و فناوری': {
        en: 'Programming & Technology',
        ps: 'پروګرام جوړونه او ټکنالوژي'
      },
      'ورزش و تندرستی': {
        en: 'Sports & Wellness',
        ps: 'ورزش او روغتیا'
      },
      'مهارت‌های فنی': {
        en: 'Technical Skills',
        ps: 'تخنیکي مهارتونه'
      },
      'گردشگری و هتلداری': {
        en: 'Tourism & Hospitality',
        ps: 'سیاحت او مېلمه پالنه'
      }
    };

    const categoryAliases = {
      'Agriculture & Environment': 'کشاورزی و محیط زیست',
      'AI & Data': 'هوش مصنوعی و داده',
      'Art & Design': 'هنر و طراحی',
      'Business & Finance': 'کسب‌وکار و امور مالی',
      'Computer Science & Technology': 'علوم کامپیوتر و فناوری',
      'Cooking & Life Skills': 'آشپزی و مهارت‌های زندگی',
      'Education & Teaching': 'آموزش و تدریس',
      'Engineering & Technology': 'مهندسی و فناوری',
      'Fashion & Crafts': 'مد و صنایع دستی',
      'Humanities & Personal Growth': 'علوم انسانی و رشد فردی',
      'Languages': 'زبان‌ها',
      'Law & Social Sciences': 'حقوق و علوم اجتماعی',
      'Mathematics & Science': 'ریاضیات و علوم',
      'Medicine & Healthcare': 'پزشکی و مراقبت‌های سلامت',
      'Music & Performing Arts': 'موسیقی و هنرهای نمایشی',
      'Photography & Media': 'عکاسی و رسانه',
      'Programming & Technology': 'برنامه‌نویسی و فناوری',
      'Sports & Wellness': 'ورزش و تندرستی',
      'Technical Skills': 'مهارت‌های فنی',
      'Tourism & Hospitality': 'گردشگری و هتلداری'
    };

    function localizedCategory(value) {
      const original = String(value ?? '').trim();

      if (!original) return t('unknown');

      const canonical =
        categoryAliases[original] || original;

      if (lang() === 'fa') return canonical;

      return categoryTranslations[canonical]?.[lang()] ||
        original;
    }

    // --------------------------------------------------
    // General helpers
    // --------------------------------------------------

    function normalize(value) {
      return String(value ?? '')
        .toLocaleLowerCase()
        .trim();
    }

    function escapeHtml(value) {
      return String(value ?? '').replace(
        /[&<>"']/g,
        (char) => ({
          '&': '&amp;',
          '<': '&lt;',
          '>': '&gt;',
          '"': '&quot;',
          "'": '&#39;'
        })[char]
      );
    }

    function toLatinDigits(value) {
      return String(value ?? '')
        .replace(/[۰-۹]/g, digit =>
          '۰۱۲۳۴۵۶۷۸۹'.indexOf(digit)
        )
        .replace(/[٠-٩]/g, digit =>
          '٠١٢٣٤٥٦٧٨٩'.indexOf(digit)
        );
    }

    function getContent(course) {
      const language = lang();

      return (
        course?.translations?.[language] ||
        course?.[language] ||
        course?.translations?.fa ||
        course?.fa ||
        course?.translations?.en ||
        course?.en ||
        course ||
        {}
      );
    }

    function getCanonicalContent(course) {
      return (
        course?.translations?.fa ||
        course?.fa ||
        course?.translations?.en ||
        course?.en ||
        course ||
        {}
      );
    }

    function getTitle(course) {
      const content = getContent(course);

      return content.title ||
        course.title ||
        t('unknown');
    }

    function getCategoryValue(course) {
      const content = getCanonicalContent(course);

      return (
        content.category_name ||
        content.category ||
        course.category_name ||
        course.category ||
        t('unknown')
      );
    }

    function getCategory(course) {
      const content = getContent(course);

      const value =
        content.category_name ||
        content.category ||
        getCategoryValue(course);

      return localizedCategory(value);
    }

    function getInstructorValue(course) {
      const content = getCanonicalContent(course);

      if (content.teacher) return content.teacher;
      if (content.instructor_name) return content.instructor_name;

      if (course.instructor_name) {
        return course.instructor_name;
      }

      if (typeof course.instructor === 'string') {
        return course.instructor;
      }

      if (course.instructor?.name) {
        return course.instructor.name;
      }

      if (Array.isArray(course.instructors) && course.instructors.length) {
        return course.instructors[0].name || t('unknown');
      }

      return t('unknown');
    }

    function getInstructor(course) {
      const content = getContent(course);

      if (content.teacher) return content.teacher;
      if (content.instructor_name) return content.instructor_name;

      if (course.instructor_name) {
        return course.instructor_name;
      }

      if (typeof course.instructor === 'string') {
        return course.instructor;
      }

      if (course.instructor?.name) {
        return course.instructor.name;
      }

      if (Array.isArray(course.instructors) && course.instructors.length) {
        return course.instructors[0].name || t('unknown');
      }

      return t('unknown');
    }

    function getLevelValue(course) {
      const content = getCanonicalContent(course);

      return content.level ||
        course.level ||
        t('unknown');
    }

    function getLevel(course) {
      const content = getContent(course);

      return content.level ||
        course.level ||
        t('unknown');
    }

    function getLessons(course) {
      const value =
        course.lesson_count ??
        course.lessons_count ??
        course.lessons ??
        0;

      if (typeof value === 'number') return value;

      const digits = toLatinDigits(value)
        .replace(/[^0-9]/g, '');

      return Number(digits) || 0;
    }

    function getRating(course) {
      return Number(
        course.rating_average ??
        course.rating ??
        0
      ) || 0;
    }

    function getStudents(course) {
      return Number(
        course.enrollment_count ??
        course.students ??
        0
      ) || 0;
    }

    function getIdentifier(course) {
      return course.slug ?? course.id;
    }

    function getPriceAmount(course) {
      if (course.is_free === true) return 0;

      const amount =
        course.price_amount ??
        course.price?.amount ??
        course.price;

      if (typeof amount === 'number') {
        return amount;
      }

      const digits = toLatinDigits(amount)
        .replace(/[^0-9.]/g, '');

      return Number(digits) || 0;
    }

    function isFree(course) {
      if (typeof course.is_free === 'boolean') {
        return course.is_free;
      }

      const price = String(course.price ?? '').trim();

      return (
        price === 'رایگان' ||
        price === 'وړیا' ||
        price.toLowerCase() === 'free' ||
        getPriceAmount(course) === 0
      );
    }

    function formatNumber(value) {
      const locale = {
        fa: 'fa-IR',
        ps: 'ps-AF',
        en: 'en-US'
      }[lang()] || 'fa-IR';

      return Number(value || 0).toLocaleString(locale);
    }

    function localizedPrice(course) {
      if (isFree(course)) return t('freeLabel');

      const content = getContent(course);

      const displayPrice =
        content.price_display ||
        course.price_display;

      if (displayPrice) return displayPrice;

      const amount = getPriceAmount(course);

      if (!amount) return t('priceUnavailable');

      const currency =
        course.currency ||
        course.price?.currency ||
        'AFN';

      return `${formatNumber(amount)} ${currency}`;
    }

    // --------------------------------------------------
    // Level translations
    // --------------------------------------------------

    const levelTranslations = {
      fa: {
        'مبتدی': 'مبتدی',
        'مقدماتی': 'مقدماتی',
        'متوسط': 'متوسط',
        'مبتدی تا متوسط': 'مبتدی تا متوسط',
        'مقدماتی تا پیشرفته': 'مقدماتی تا پیشرفته',
        'حرفه‌ای': 'حرفه‌ای',
        'کاربردی': 'کاربردی',
        'دانشگاهی': 'دانشگاهی',
        'همه سطوح': 'همه سطوح',
        'عملی': 'عملی'
      },

      en: {
        'مبتدی': 'Beginner',
        'مقدماتی': 'Introductory',
        'متوسط': 'Intermediate',
        'مبتدی تا متوسط': 'Beginner to Intermediate',
        'مقدماتی تا پیشرفته': 'Introductory to Advanced',
        'حرفه‌ای': 'Professional',
        'کاربردی': 'Practical',
        'دانشگاهی': 'Academic',
        'همه سطوح': 'All levels',
        'عملی': 'Hands-on'
      },

      ps: {
        'مبتدی': 'پیلنی',
        'مقدماتی': 'لومړنۍ',
        'متوسط': 'منځنۍ',
        'مبتدی تا متوسط': 'له پیلني تر منځنۍ',
        'مقدماتی تا پیشرفته': 'له لومړنۍ تر پرمختللې',
        'حرفه‌ای': 'مسلکي',
        'کاربردی': 'عملي',
        'دانشگاهی': 'اکاډمیک',
        'همه سطوح': 'ټولې کچې',
        'عملی': 'عملي'
      }
    };

    const levelAliases = {
      'Beginner': 'مبتدی',
      'Introductory': 'مقدماتی',
      'Intermediate': 'متوسط',
      'Beginner to Intermediate': 'مبتدی تا متوسط',
      'Introductory to Advanced': 'مقدماتی تا پیشرفته',
      'Professional': 'حرفه‌ای',
      'Practical': 'کاربردی',
      'Academic': 'دانشگاهی',
      'All levels': 'همه سطوح',
      'Hands-on': 'عملی'
    };

    function localizedLevelValue(value) {
      const original = String(value ?? '').trim();
      const canonical = levelAliases[original] || original;

      return levelTranslations[lang()]?.[canonical] || original;
    }

    function localizedLevel(course) {
      return localizedLevelValue(getLevel(course));
    }

    // --------------------------------------------------
    // Course data helpers
    // --------------------------------------------------

    function getDemoCourses() {
      return Array.isArray(window.DANESHKADEH_COURSES)
        ? window.DANESHKADEH_COURSES
        : [];
    }

    function uniqueValues(values) {
      const seen = new Set();

      return values.filter(value => {
        const key = normalize(value);

        if (!key || seen.has(key)) return false;

        seen.add(key);
        return true;
      });
    }

    // --------------------------------------------------
    // Filter controls
    // --------------------------------------------------

    function setOptions(
      select,
      values,
      firstLabel,
      getValue = value => value,
      getLabel = value => value
    ) {
      if (!select) return;

      const previous = select.value;

      select.replaceChildren(
        new Option(firstLabel, '')
      );

      values.forEach(value => {
        select.add(
          new Option(
            getLabel(value),
            getValue(value)
          )
        );
      });

      if (
        [...select.options].some(
          option => option.value === previous
        )
      ) {
        select.value = previous;
      }
    }

    function populateFilters() {
      const demoCourses = getDemoCourses();

      const categories = uniqueValues(
        demoCourses.map(getCategoryValue)
      ).sort((a, b) => a.localeCompare(b));

      const instructors = uniqueValues(
        demoCourses.map(getInstructorValue)
      ).sort((a, b) => a.localeCompare(b));

      const levels = uniqueValues(
        demoCourses.map(getLevelValue)
      ).sort((a, b) => a.localeCompare(b));

      // Category options use stable canonical values.
      // Only their visible labels change with the language.
      setOptions(
        ui.category,
        categories,
        t('allCategories'),
        value => value,
        value => localizedCategory(value)
      );

      // Instructor values remain stable across languages.
      setOptions(
        ui.instructor,
        instructors,
        t('allInstructors'),
        value => value,
        value => {
          const course = demoCourses.find(
            item => getInstructorValue(item) === value
          );

          return course ? getInstructor(course) : value;
        }
      );

      // Level values remain stable across languages.
      setOptions(
        ui.level,
        levels,
        t('allLevels'),
        value => value,
        value => localizedLevelValue(value)
      );

      if (ui.price) {
        const selected = ui.price.value;

        ui.price.replaceChildren(
          new Option(t('anyPrice'), ''),
          new Option(t('free'), 'free'),
          new Option(t('paid'), 'paid')
        );

        ui.price.value = selected;
      }

      if (ui.lessons) {
        const selected = ui.lessons.value;

        ui.lessons.replaceChildren(
          new Option(t('anyLessons'), ''),
          new Option(t('under10'), 'short'),
          new Option(t('from10to30'), 'medium'),
          new Option(t('over30'), 'long')
        );

        ui.lessons.value = selected;
      }

      if (ui.rating) {
        const selected = ui.rating.value;

        ui.rating.replaceChildren(
          new Option(t('anyRating'), ''),
          new Option(t('rating4'), '4'),
          new Option(t('rating45'), '4.5')
        );

        ui.rating.value = selected;
      }

      if (ui.sort) {
        const selected = ui.sort.value || 'popular';

        ui.sort.replaceChildren(
          new Option(t('popular'), 'popular'),
          new Option(t('ratingSort'), 'rating'),
          new Option(t('name'), 'name'),
          new Option(t('priceLow'), 'price-asc'),
          new Option(t('priceHigh'), 'price-desc')
        );

        ui.sort.value = selected;
      }
    }

    // --------------------------------------------------
    // Synchronize language controls
    // --------------------------------------------------

    function syncLanguageControls() {
      const currentLanguage = lang();

      if (ui.headerLanguage) {
        ui.headerLanguage.value = currentLanguage;
      }

      if (ui.footerLanguage) {
        ui.footerLanguage.value = currentLanguage;
      }
    }

    function bindHeaderLanguage() {
      if (!ui.headerLanguage) return;

      ui.headerLanguage.value = lang();

      if (ui.headerLanguage.dataset.languageBound === 'true') {
        return;
      }

      ui.headerLanguage.dataset.languageBound = 'true';

      ui.headerLanguage.addEventListener('change', event => {
        const selectedLanguage = event.target.value;

        if (!supportedLanguages.includes(selectedLanguage)) {
          event.target.value = lang();
          return;
        }

        if (window.DaneshkadehI18n?.setLang) {
          window.DaneshkadehI18n.setLang(selectedLanguage);
        }

        syncLanguageControls();
      });
    }

    // --------------------------------------------------
    // URL state
    // --------------------------------------------------

    function readUrlState() {
      const params = new URLSearchParams(location.search);

      if (ui.search) {
        ui.search.value = params.get('q') || '';
      }

      [
        'category',
        'level',
        'instructor',
        'price',
        'lessons',
        'rating',
        'sort'
      ].forEach(key => {
        const control = ui[key];

        if (control && params.has(key)) {
          control.value = params.get(key);
        }
      });

      currentPage = Math.max(
        1,
        Number(params.get('page')) || 1
      );
    }

    function writeUrlState() {
      const params = new URLSearchParams();

      const values = {
        q: ui.search?.value.trim(),
        category: ui.category?.value,
        level: ui.level?.value,
        instructor: ui.instructor?.value,
        price: ui.price?.value,
        lessons: ui.lessons?.value,
        rating: ui.rating?.value,
        sort: ui.sort?.value,
        page: currentPage > 1 ? currentPage : ''
      };

      Object.entries(values).forEach(([key, value]) => {
        if (value) params.set(key, value);
      });

      const query = params.toString();

      history.replaceState(
        null,
        '',
        `${location.pathname}${query ? `?${query}` : ''}${location.hash}`
      );
    }

    // --------------------------------------------------
    // API query parameters
    // --------------------------------------------------

    function buildApiParams() {
      const params = {
        page: currentPage,
        page_size: PAGE_SIZE
      };

      if (ui.search?.value.trim()) {
        params.search = ui.search.value.trim();
      }

      if (ui.category?.value) {
        params.category = ui.category.value;
      }

      if (ui.level?.value) {
        params.level = ui.level.value;
      }

      if (ui.instructor?.value) {
        params.instructor = ui.instructor.value;
      }

      if (ui.price?.value) {
        params.price_type = ui.price.value;
      }

      if (ui.rating?.value) {
        params.min_rating = ui.rating.value;
      }

      if (ui.lessons?.value === 'short') {
        params.max_lessons = 9;
      }

      if (ui.lessons?.value === 'medium') {
        params.min_lessons = 10;
        params.max_lessons = 30;
      }

      if (ui.lessons?.value === 'long') {
        params.min_lessons = 31;
      }

      const ordering = {
        popular: '-enrollment_count',
        rating: '-rating_average',
        name: 'title',
        'price-asc': 'price_amount',
        'price-desc': '-price_amount'
      };

      params.ordering = ordering[ui.sort?.value || 'popular'];
      params.language = lang();

      return params;
    }

    // --------------------------------------------------
    // Demo filtering
    // --------------------------------------------------

    function filterDemoCourses(courses) {
      const query = normalize(ui.search?.value);

      return courses.filter(course => {
        const searchable = normalize([
          getTitle(course),
          getCategory(course),
          getInstructor(course),
          getCategoryValue(course),
          getInstructorValue(course),
          course.fa?.title,
          course.en?.title,
          course.ps?.title
        ].join(' '));

        if (query && !searchable.includes(query)) {
          return false;
        }

        if (
          ui.category?.value &&
          normalize(getCategoryValue(course)) !== normalize(ui.category.value)
        ) {
          return false;
        }

        if (
          ui.instructor?.value &&
          normalize(getInstructorValue(course)) !== normalize(ui.instructor.value)
        ) {
          return false;
        }

        if (
          ui.level?.value &&
          normalize(getLevelValue(course)) !== normalize(ui.level.value)
        ) {
          return false;
        }

        if (
          ui.price?.value === 'free' &&
          !isFree(course)
        ) {
          return false;
        }

        if (
          ui.price?.value === 'paid' &&
          isFree(course)
        ) {
          return false;
        }

        const lessons = getLessons(course);

        if (
          ui.lessons?.value === 'short' &&
          lessons >= 10
        ) {
          return false;
        }

        if (
          ui.lessons?.value === 'medium' &&
          (lessons < 10 || lessons > 30)
        ) {
          return false;
        }

        if (
          ui.lessons?.value === 'long' &&
          lessons <= 30
        ) {
          return false;
        }

        if (
          ui.rating?.value &&
          getRating(course) < Number(ui.rating.value)
        ) {
          return false;
        }

        return true;
      });
    }

    function sortDemoCourses(courses) {
      const sort = ui.sort?.value || 'popular';
      const result = [...courses];

      if (sort === 'name') {
        result.sort((a, b) =>
          getTitle(a).localeCompare(getTitle(b))
        );
      }

      if (sort === 'rating') {
        result.sort((a, b) =>
          getRating(b) - getRating(a)
        );
      }

      if (sort === 'price-asc') {
        result.sort((a, b) =>
          getPriceAmount(a) - getPriceAmount(b)
        );
      }

      if (sort === 'price-desc') {
        result.sort((a, b) =>
          getPriceAmount(b) - getPriceAmount(a)
        );
      }

      if (sort === 'popular') {
        result.sort((a, b) =>
          getStudents(b) - getStudents(a)
        );
      }

      return result;
    }

    // --------------------------------------------------
    // Course card
    // --------------------------------------------------

    function courseCard(course) {
      const title = getTitle(course);
      const category = getCategory(course);
      const instructor = getInstructor(course);
      const identifier = getIdentifier(course);

      const rating = getRating(course);
      const lessons = getLessons(course);
      const students = getStudents(course);

      const imageSource =
        course.thumbnail ||
        course.thumbnail_url ||
        course.image_url ||
        (
          course.image
            ? `https://images.unsplash.com/${course.image}?auto=format&fit=crop&w=700&q=80`
            : ''
        );

      const image = imageSource
        ? `<img loading="lazy" src="${escapeHtml(imageSource)}" alt="${escapeHtml(title)}">`
        : '';

      const detailsUrl =
        `course-details.html?id=${encodeURIComponent(identifier ?? '')}`;

      return `
        <article class="course-card">

          <div class="course-art">
            ${image}

            <small>${escapeHtml(category)}</small>

            <button
              class="save-course"
              type="button"
              aria-label="${escapeHtml(t('save'))}"
              aria-pressed="false"
              data-save="${escapeHtml(identifier)}"
            >♡</button>
          </div>

          <div class="course-body">

            <div class="course-meta">
              <span aria-label="${rating} ${escapeHtml(t('ratingOutOf'))}">
                ★ ${rating.toFixed(1)}
              </span>

              <span>
                ${formatNumber(lessons)} ${escapeHtml(t('lessons'))}
                · ${escapeHtml(localizedLevel(course))}
              </span>
            </div>

            <h3>
              <a href="${detailsUrl}">
                ${escapeHtml(title)}
              </a>
            </h3>

            <p class="muted">
              ${escapeHtml(t('instructor'))}: ${escapeHtml(instructor)}
            </p>

            <div class="course-bottom">
              <strong>${escapeHtml(localizedPrice(course))}</strong>

              <span>
                ${formatNumber(students)} ${escapeHtml(t('learners'))}
              </span>
            </div>

          </div>
        </article>
      `;
    }

    // --------------------------------------------------
    // Saved courses
    // --------------------------------------------------

    function getSavedCourses() {
      if (storage?.get) {
        const saved = storage.get('saved-courses', []);
        return Array.isArray(saved) ? saved : [];
      }

      try {
        const saved = JSON.parse(
          localStorage.getItem('saved-courses') || '[]'
        );

        return Array.isArray(saved) ? saved : [];

      } catch (_) {
        return [];
      }
    }

    function saveCourses(courses) {
      if (storage?.set) {
        storage.set('saved-courses', courses);
        return;
      }

      try {
        localStorage.setItem(
          'saved-courses',
          JSON.stringify(courses)
        );
      } catch (_) {
        // Storage might be unavailable.
      }
    }

    function syncSaveButtons() {
      const saved = getSavedCourses().map(String);

      document.querySelectorAll('.save-course').forEach(button => {
        const isSaved = saved.includes(
          String(button.dataset.save)
        );

        button.classList.toggle('is-saved', isSaved);
        button.textContent = isSaved ? '♥' : '♡';

        button.setAttribute(
          'aria-pressed',
          String(isSaved)
        );

        button.setAttribute(
          'aria-label',
          isSaved ? t('unsave') : t('save')
        );
      });
    }

    // --------------------------------------------------
    // Rendering
    // --------------------------------------------------

    function renderPagination() {
      if (!ui.pagination) return;

      ui.pagination.hidden = totalPages <= 1;

      if (ui.previous) {
        ui.previous.disabled = currentPage <= 1;
        ui.previous.textContent = t('previous');
      }

      if (ui.next) {
        ui.next.disabled = currentPage >= totalPages;
        ui.next.textContent = t('next');
      }

      if (ui.pageInfo) {
        ui.pageInfo.textContent =
          `${t('page')} ${formatNumber(currentPage)} / ${formatNumber(totalPages)}`;
      }
    }

    function renderEmptyState() {
      list.innerHTML = '';

      if (ui.count) {
        ui.count.textContent = `0 ${t('courseCount')}`;
      }

      if (ui.empty) {
        ui.empty.hidden = false;

        ui.empty.innerHTML = `
          <strong>${escapeHtml(t('noResults'))}</strong>
          <span>${escapeHtml(t('noResultsHint'))}</span>
        `;
      }

      if (ui.pagination) {
        ui.pagination.hidden = true;
      }
    }

    function renderError(error) {
      console.error(
        '[Daneshkadeh] Course catalogue error:',
        error
      );

      list.innerHTML = '';

      if (ui.count) {
        ui.count.textContent = t('error');
      }

      if (ui.empty) {
        ui.empty.hidden = false;

        ui.empty.innerHTML = `
          <strong>${escapeHtml(t('error'))}</strong>
          <button type="button" id="retry-courses">
            ${escapeHtml(t('retry'))}
          </button>
        `;

        document
          .getElementById('retry-courses')
          ?.addEventListener('click', loadCourses);
      }

      if (ui.pagination) {
        ui.pagination.hidden = true;
      }
    }

    function showLoading() {
      if (ui.empty) {
        ui.empty.hidden = false;
        ui.empty.textContent = t('loading');
      }

      list.innerHTML = '';
    }

    function renderCourses(courses, count, warning = null) {
      const total = Number(count) || 0;

      totalPages = Math.max(
        1,
        Math.ceil(total / PAGE_SIZE)
      );

      currentPage = Math.min(
        currentPage,
        totalPages
      );

      if (!courses.length) {
        renderEmptyState();

      } else {
        list.innerHTML = courses
          .map(courseCard)
          .join('');

        if (ui.empty) {
          ui.empty.hidden = true;
        }

        if (ui.pagination) {
          ui.pagination.hidden = totalPages <= 1;
        }
      }

      if (ui.count) {
        ui.count.textContent =
          `${formatNumber(total)} ${t('courseCount')}`;
      }

      if (ui.summary) {
        ui.summary.textContent =
          warning || '';
      }

      renderPagination();
      writeUrlState();

      document.dispatchEvent(
        new Event('daneshkadeh:cards-rendered')
      );

      syncSaveButtons();
    }

    // --------------------------------------------------
    // Load courses
    // --------------------------------------------------

async function loadCourses() {
  const thisRequest = ++requestNumber;

  showLoading();

  try {
    // Read local course data directly.
    const allCourses = window.DANESHKADEH_COURSES;

    if (!Array.isArray(allCourses)) {
      throw new Error(
        'اطلاعات دوره‌ها از course-data.js دریافت نشد.'
      );
    }

    // Use the existing filters and sorting logic.
    currentSource = 'demo';

    let courses = filterDemoCourses(allCourses);
    courses = sortDemoCourses(courses);

    if (thisRequest !== requestNumber) return;

    const count = courses.length;
    const start = (currentPage - 1) * PAGE_SIZE;
    const paginatedCourses = courses.slice(
      start,
      start + PAGE_SIZE
    );

    renderCourses(
      paginatedCourses,
      count,
      null
    );

  } catch (error) {
    if (thisRequest !== requestNumber) return;

    console.error('Course loading error:', error);
    renderError(error);
  }
}


    // --------------------------------------------------
    // Reset
    // --------------------------------------------------

    function resetFilters() {
      if (ui.search) {
        ui.search.value = '';
      }

      [
        'category',
        'level',
        'instructor',
        'price',
        'lessons',
        'rating'
      ].forEach(key => {
        if (ui[key]) ui[key].value = '';
      });

      if (ui.sort) {
        ui.sort.value = 'popular';
      }

      currentPage = 1;

      loadCourses();
    }

    // --------------------------------------------------
    // Events
    // --------------------------------------------------

    populateFilters();
    readUrlState();

    bindHeaderLanguage();
    syncLanguageControls();

    [
      ui.category,
      ui.level,
      ui.instructor,
      ui.price,
      ui.lessons,
      ui.rating,
      ui.sort
    ].forEach(control => {
      control?.addEventListener('change', () => {
        currentPage = 1;
        loadCourses();
      });
    });

    ui.search?.addEventListener('input', () => {
      currentPage = 1;
      loadCourses();
    });

    $('.catalog-search')?.addEventListener('submit', event => {
      event.preventDefault();
      currentPage = 1;
      loadCourses();
    });

    ui.reset?.addEventListener(
      'click',
      resetFilters
    );

    ui.previous?.addEventListener('click', () => {
      if (currentPage > 1) {
        currentPage--;
        loadCourses();
      }
    });

    ui.next?.addEventListener('click', () => {
      if (currentPage < totalPages) {
        currentPage++;
        loadCourses();
      }
    });

    // Rebuild dynamic filters and cards when language changes.
    document.addEventListener(
      'daneshkadeh:language',
      () => {
        syncLanguageControls();
        populateFilters();

        currentPage = 1;
        loadCourses();
      }
    );

    window.addEventListener('popstate', () => {
      populateFilters();
      readUrlState();
      loadCourses();
    });

    // Save / unsave course buttons.
    list.addEventListener('click', event => {
      const button = event.target.closest('.save-course');

      if (!button) return;

      const identifier = String(button.dataset.save);

      const saved = getSavedCourses().map(String);

      const index = saved.indexOf(identifier);

      if (index >= 0) {
        saved.splice(index, 1);
      } else {
        saved.push(identifier);
      }

      saveCourses(saved);
      syncSaveButtons();
    });

    // Initial catalogue load.
    loadCourses();
  });

})();

