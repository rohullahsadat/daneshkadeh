
document.addEventListener("DOMContentLoaded", () => {
  "use strict";

  const searchInput = document.querySelector(".instructor-search");
  const instructorCards = document.querySelectorAll(".instructor-card");
  const emptyState = document.querySelector("#instructors-empty");

  /*
   * شناسه اختصاصی هر مدرس
   * نام کارت‌ها از HTML خوانده می‌شود تا ترتیب کارت‌ها مهم نباشد.
   */
  const instructorIds = {
    "احمد کریمی": "ahmad-karimi",
    "سارا محمدی": "sara-mohammadi",
    "مریم احمدی": "maryam-ahmadi",
    "علی رضایی": "ali-rezaei"
  };

  instructorCards.forEach((card) => {
    const nameElement = card.querySelector("h3");
    if (!nameElement) return;

    const instructorName = nameElement.textContent.trim();
    const instructorId = instructorIds[instructorName];

    if (!instructorId) {
      console.warn("شناسه‌ای برای این مدرس تعریف نشده است:", instructorName);
      return;
    }

    card.href = `instructor-profile.html?id=${encodeURIComponent(instructorId)}`;
    card.dataset.instructorId = instructorId;
  });

  /*
   * جست‌وجوی مدرس بر اساس نام، تخصص و توضیحات
   */
  function filterInstructors() {
    const query = searchInput
      ? searchInput.value.trim().toLocaleLowerCase()
      : "";

    let visibleCount = 0;

    instructorCards.forEach((card) => {
      const searchableText = card.textContent.toLocaleLowerCase();
      const matches = searchableText.includes(query);
      
card.hidden = !matches;
card.style.display = matches ? "" : "none";

      if (matches) {
        visibleCount++;
      }
    });

    if (emptyState) {
      emptyState.hidden = visibleCount !== 0;
    }
  }

  searchInput?.addEventListener("input", filterInstructors);
});
