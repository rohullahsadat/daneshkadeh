# Smoke test checklist

- [ ] Open each of the 14 HTML pages directly and check the browser console.
- [ ] Switch Dari → Pashto → English and confirm RTL/LTR changes.
- [ ] Test navigation on mobile width and keyboard focus for the menu.
- [ ] Search courses, filter by category, toggle free-only, sort, and reset.
- [ ] Open a course detail URL with a valid and invalid ID.
- [ ] Save/unsave a course and reload the page.
- [ ] Confirm demo forms clearly state that no server submission occurred.
- [ ] Confirm API calls use `/api/v1/` and no credentials are written to localStorage.
- [ ] Test on current Chrome, Edge, Firefox, Safari, Android Chrome, and iOS Safari.

Automated JavaScript syntax check (Node.js):

```bash
find . -name '*.js' -print0 | xargs -0 -n1 node --check
```

## Course catalogue v0.3
- [ ] Search by title, category, and instructor in Dari, Pashto, and English.
- [ ] Category, exact course level, instructor, price, lesson-count, and minimum-rating filters work together.
- [ ] Sorting works for popularity, rating, name, and price in both directions.
- [ ] Pagination shows 9 courses per page and disables Previous/Next at boundaries.
- [ ] Query parameters restore search, filters, sorting, and page after refresh.
- [ ] Reset clears every filter and returns to the first page.
- [ ] Saved-course buttons update their pressed state and persist across refreshes.
- [ ] Empty state appears when no courses match.
- [ ] Switching language updates catalogue labels, categories, instructor names, and course cards without breaking selected filters.
- [ ] Sample-data notice remains visible; sample ratings and learner counts are not represented as verified live metrics.
- [ ] Test at mobile (360px), tablet (768px), and desktop (1440px) widths.
