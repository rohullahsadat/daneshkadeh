
document.addEventListener("DOMContentLoaded", async () => {
  "use strict";

  const courses = Array.isArray(window.DANESHKADEH_COURSES)
    ? window.DANESHKADEH_COURSES
    : [];

  const supportedLanguages = ["fa", "ps", "en"];

  let translations = {};
  let currentLanguage = getLanguage();

  function getLanguage() {
    const htmlLanguage = document.documentElement.lang
      ?.slice(0, 2)
      .toLowerCase();

    if (supportedLanguages.includes(htmlLanguage)) {
      return htmlLanguage;
    }

    return "fa";
  }

  function t(key, fallback = "") {
    return (
      translations[currentLanguage]?.[`instructor_profile.${key}`] ||
      fallback ||
      key
    );
  }

  function localizedValue(item, field, fallback = "") {
    return (
      item?.[currentLanguage]?.[field] ??
      item?.fa?.[field] ??
      item?.[field] ??
      fallback
    );
  }

  function formatNumber(value) {
    const number = Number(
      String(value ?? 0).replace(/[^\d.-]/g, "")
    );

    if (!Number.isFinite(number)) {
      return String(value ?? "0");
    }

    const locale = {
      fa: "fa-IR",
      ps: "ps-AF",
      en: "en-US"
    }[currentLanguage];

    return new Intl.NumberFormat(locale).format(number);
  }

  // ساخت مسیر تصاویر محلی
  function getLocalImage(image) {
    if (!image) return "";

    const value = String(image).trim();

    // حفظ مسیرهای کامل و مسیرهای محلی موجود
    if (/^https?:\/\//i.test(value) || value.startsWith("/")) {
      return value;
    }

    // حذف پارامترها و پسوند احتمالی
    const imageName = value
      .split("?")[0]
      .replace(/\.jpg$/i, "");

    return `assets/images/unsplash/${encodeURIComponent(imageName)}.jpg`;
  }

  // دریافت ترجمه‌های اختصاصی این صفحه
  try {
    const response = await fetch(
      "assets/js/translations/instructor-profile.json"
    );

    if (!response.ok) {
      throw new Error("Translation file could not be loaded.");
    }

    translations = await response.json();
  } catch (error) {
    console.error("خطا در بارگذاری ترجمه پروفایل مدرس:", error);
  }

  // اطلاعات اختصاصی مدرسان
  const instructors = {
    "ahmad-karimi": {
      key: "ahmad",
      teacherNames: [
        "احمد کریمی",
        "احمد کریمي",
        "Ahmad Karimi",
        "Ahmed Karimi"
      ],
      rating: 4.9,
      students: 2400,
      image:
        "assets/images/unsplash/photo-1534528741775-53994a69daeb.jpg"
    },

    "sara-mohammadi": {
      key: "sara",
      teacherNames: [
        "سارا محمدی",
        "سارا محمدي",
        "Sara Mohammadi"
      ],
      rating: 4.8,
      students: 1920,
      image:
        "assets/images/unsplash/photo-1500648767791-00dcc994a43e.jpg"
    },

    "maryam-ahmadi": {
      key: "maryam",
      teacherNames: [
        "مریم احمدی",
        "مریم احمدي",
        "Maryam Ahmadi"
      ],
      rating: 4.7,
      students: 980,
      image:
        "assets/images/unsplash/photo-1531123897727-8f129e1688ce.jpg"
    },

    "ali-rezaei": {
      key: "ali",
      teacherNames: [
        "علی رضایی",
        "علي رضايي",
        "Ali Rezaei"
      ],
      rating: 4.9,
      students: 1310,
      image:
        "assets/images/unsplash/photo-1506794778202-cad84cf45f1d.jpg"
    }
  };

  function instructorText(instructor, field) {
    return t(
      `instructor_${instructor.key}_${field}`,
      ""
    );
  }

  const params = new URLSearchParams(window.location.search);

  const instructorId =
    params.get("id") || "ahmad-karimi";

  const instructor = instructors[instructorId];

  const profileSection =
    document.querySelector(".profile-section");

  const profileCard =
    document.querySelector(".profile-card");

  const profileAvatar =
    document.querySelector(".profile-avatar");

  const profileName =
    document.querySelector(".profile-content h1");

  const profileSubtitle =
    document.querySelector(".profile-subtitle");

  const profileSpecialty =
    document.querySelector(".profile-specialty");

  const profileDescription =
    document.querySelector(".profile-description");

  const stats =
    document.querySelectorAll(".detail-stat strong");

  const courseGrid =
    document.querySelector(".instructor-courses .course-grid");

  const courseHeading =
    document.querySelector(".instructor-courses .section-title");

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

  // نمایش پیام مدرس نامعتبر
  function showInvalidInstructor() {
    if (profileCard) {
      profileCard.hidden = true;
    }

    const coursesSection =
      document.querySelector(".instructor-courses");

    if (coursesSection) {
      coursesSection.hidden = true;
    }

    const message = createElement("div", "profile-not-found");

    message.setAttribute("role", "alert");

    const container = createElement("div", "container");

    const heading = createElement(
      "h1",
      "",
      t("not_found_title", "Instructor Not Found")
    );

    const description = createElement(
      "p",
      "",
      t("not_found_description")
    );

    const link = createElement(
      "a",
      "btn btn-primary",
      t("back_to_instructors")
    );

    link.href = "instructors.html";

    container.append(heading, description, link);

    message.appendChild(container);

    if (profileSection) {
      profileSection.prepend(message);
    } else {
      document.querySelector("main")?.prepend(message);
    }

    document.title =
      `${t("not_found_title")} | Daneshkadeh`;
  }

  if (!instructor || !profileSection) {
    showInvalidInstructor();
    return;
  }

  // پیدا کردن دوره‌های متعلق به مدرس
  function getInstructorCourses() {
    return courses.filter((course) => {
      const teacherNames = [
        course?.fa?.teacher,
        course?.ps?.teacher,
        course?.en?.teacher
      ]
        .filter(Boolean)
        .map((name) =>
          String(name).trim().toLocaleLowerCase()
        );

      return teacherNames.some((name) =>
        instructor.teacherNames.some(
          (knownName) =>
            name === knownName.trim().toLocaleLowerCase()
        )
      );
    });
  }

  // ترجمه سطح دوره
  function getLevelLabel(level) {
    const value = String(level || "")
      .trim()
      .toLowerCase();

    const levelMap = {
      "beginner": "level_beginner",
      "مقدماتی": "level_beginner",
      "ابتدایي": "level_beginner",

      "intermediate": "level_intermediate",
      "متوسط": "level_intermediate",
      "منځنۍ کچه": "level_intermediate",

      "beginner to advanced": "level_beginner_advanced",
      "مقدماتی تا پیشرفته": "level_beginner_advanced",

      "beginner to intermediate": "level_beginner_intermediate",
      "مقدماتی تا متوسط": "level_beginner_intermediate",

      "all": "level_all",
      "all levels": "level_all",
      "همه سطوح": "level_all"
    };

    const key = levelMap[value];

    return key
      ? t(key, level)
      : level || t("level_unknown", "All levels");
  }

  // نمایش قیمت
  function getPrice(course) {
    const price = localizedValue(course, "price", "");

    if (price === "" || price === null || price === undefined) {
      return t("price_not_set", "Price not set");
    }

    if (
      typeof price === "string" &&
      /[^\d.,٬٫\s]/u.test(price)
    ) {
      return price;
    }

    const numericPrice = Number(
      String(price).replace(/[^\d.-]/g, "")
    );

    if (!Number.isFinite(numericPrice)) {
      return String(price);
    }

    return (
      `${formatNumber(numericPrice)} ` +
      t("currency", "AFN")
    );
  }

  // ساخت کارت دوره
  function createCourseCard(course) {
    const card = createElement("article", "course-card");

    card.dataset.courseId = course.id;

    const art = createElement("div", "course-art");

    const image = createElement("img");

    image.loading = "lazy";

    image.alt = localizedValue(
      course,
      "title",
      t("course_image_alt", "Course image")
    );

    image.src = getLocalImage(
      course.thumbnail_url ||
      course.thumbnail ||
      course.image_url ||
      course.image
    );

    const brand = createElement(
      "span",
      "course-brand",
      t("brand", "Daneshkadeh")
    );

    const rawLevel = localizedValue(course, "level", "");

    const level = createElement(
      "span",
      "course-level",
      getLevelLabel(rawLevel)
    );

    art.append(image, brand, level);

    const body = createElement("div", "course-body");

    const meta = createElement("div", "course-meta");

    const rating = createElement(
      "span",
      "",
      `★ ${course.rating || t("no_rating", "New")}`
    );

    const lessonValue = localizedValue(
      course,
      "lessons",
      ""
    );

    let lessonText;

    if (
      typeof lessonValue === "number" ||
      /^\d+$/.test(String(lessonValue))
    ) {
      lessonText =
        `${formatNumber(lessonValue)} ${t("lessons", "Lessons")}`;
    } else {
      lessonText =
        lessonValue ||
        t("lessons_coming_soon", "Lessons coming soon");
    }

    const lessons = createElement(
      "span",
      "",
      lessonText
    );

    meta.append(rating, lessons);

    const title = createElement("h3");

    const titleText = localizedValue(
      course,
      "title",
      t("untitled_course", "Untitled course")
    );

    const titleLink = createElement(
      "a",
      "",
      titleText
    );

    titleLink.href =
      `course-details.html?id=${encodeURIComponent(course.id)}`;

    title.appendChild(titleLink);

    const teacher = createElement(
      "p",
      "muted",
      `${t("instructor", "Instructor:")} ${instructorText(instructor, "name")}`
    );

    const bottom = createElement("div", "course-bottom");

    const price = createElement(
      "strong",
      "",
      getPrice(course)
    );

    const studentValue = localizedValue(
      course,
      "students",
      0
    );

    const students = createElement(
      "span",
      "",
      `${formatNumber(studentValue)} ${t("student_count", "students")}`
    );

    bottom.append(price, students);

    body.append(meta, title, teacher, bottom);

    card.append(art, body);

    return card;
  }

  // به‌روزرسانی صفحه با زبان انتخاب‌شده
  function renderProfile() {
    currentLanguage = getLanguage();

    const name = instructorText(instructor, "name");
    const title = instructorText(instructor, "title");
    const specialty = instructorText(instructor, "specialty");
    const description = instructorText(instructor, "description");

    if (profileName) {
      profileName.textContent = name;
    }

    if (profileSubtitle) {
      profileSubtitle.textContent = title;
    }

    if (profileSpecialty) {
      profileSpecialty.textContent = specialty;
    }

    if (profileDescription) {
      profileDescription.textContent = description;
    }

    if (profileAvatar) {
      profileAvatar.src = instructor.image;
      profileAvatar.alt =
        `${t("avatar_alt", "Instructor photo")}: ${name}`;
    }

    const instructorCourses = getInstructorCourses();

    if (stats.length >= 3) {
      const locale = {
        fa: "fa-IR",
        ps: "ps-AF",
        en: "en-US"
      }[currentLanguage];

      stats[0].textContent = Number(
        instructor.rating
      ).toLocaleString(locale, {
        minimumFractionDigits: 1,
        maximumFractionDigits: 1
      });

      stats[1].textContent =
        formatNumber(instructor.students);

      stats[2].textContent =
        formatNumber(instructorCourses.length);
    }

    document.title =
      `${name} | ${t("page_title_for", "Instructor Profile")} | Daneshkadeh`;

    if (courseHeading) {
      courseHeading.textContent =
        `${t("section_title", "Courses by This Instructor")}: ${name}`;
    }

    if (courseGrid) {
      courseGrid.replaceChildren();

      if (instructorCourses.length > 0) {
        instructorCourses.forEach((course) => {
          courseGrid.appendChild(
            createCourseCard(course)
          );
        });
      } else {
        const emptyMessage = createElement(
          "div",
          "instructor-courses-empty"
        );

        const heading = createElement(
          "h3",
          "",
          t("no_courses_title", "No courses have been published yet")
        );

        const description = createElement(
          "p",
          "",
          t("no_courses_description")
        );

        emptyMessage.append(heading, description);

        courseGrid.appendChild(emptyMessage);
      }
    }
  }

  renderProfile();

  // تشخیص تغییر زبان از طریق تغییر lang در HTML
  let previousLanguage = document.documentElement.lang;

  const languageObserver = new MutationObserver(() => {
    const newLanguage = document.documentElement.lang;

    if (newLanguage !== previousLanguage) {
      previousLanguage = newLanguage;
      renderProfile();
    }
  });

  languageObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["lang"]
  });

  if (!Array.isArray(window.DANESHKADEH_COURSES)) {
    console.error(
      "course-data.js بارگذاری نشده یا ساختار داده‌ها معتبر نیست."
    );
  }
});
