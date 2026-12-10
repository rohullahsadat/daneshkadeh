
/*
 * Daneshkadeh Course Service
 * Temporary local demo service.
 * Reads courses directly from course-data.js.
 */

(function (window) {
  'use strict';

  console.log('TEST 1 - Course Service Loaded');
console.log('TEST 2 - Course Data:', window.DANESHKADEH_COURSES);
console.log(
  'TEST 3 - Course Data Is Array:',
  Array.isArray(window.DANESHKАDEH_COURSES)
);

  function getCourses() {
    const courses = window.DANESHKADEH_COURSES;

    return Array.isArray(courses) ? courses : [];
  }
async function list() {
  const courses = window.DANESHKАDEH_COURSES;

  return {
    results: Array.isArray(courses) ? courses : [],
    count: Array.isArray(courses) ? courses.length : 0,
    next: null,
    previous: null,
    source: 'demo',
    warning: null
  };
}
  async function retrieve(identifier) {
    if (
      identifier === undefined ||
      identifier === null ||
      String(identifier).trim() === ''
    ) {
      throw new Error('شناسه دوره معتبر نیست.');
    }

    const course = getCourses().find(item =>
      String(item.id) === String(identifier) ||
      String(item.slug) === String(identifier)
    );

    if (!course) {
      throw new Error('دوره موردنظر پیدا نشد.');
    }

    return {
      course,
      source: 'demo',
      warning: null
    };
  }

  root.courses = Object.freeze({
    list,
    retrieve
  });

})(window);
