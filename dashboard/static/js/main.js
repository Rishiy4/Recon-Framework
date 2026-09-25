/**
 * dashboard/static/js/main.js
 *
 * Minimal vanilla JS for:
 *   1. Hamburger nav toggle (with aria-expanded)
 *   2. Client-side table sorting
 *
 * No external libraries. No scan triggering. No fetch to backend.
 */

"use strict";

// -----------------------------------------------------------------------
// Hamburger toggle
// -----------------------------------------------------------------------
(function () {
  const hamburger = document.getElementById("hamburger");
  const navLinks  = document.getElementById("nav-links");

  if (hamburger && navLinks) {
    hamburger.addEventListener("click", function () {
      const isOpen = navLinks.classList.toggle("open");
      hamburger.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
  }
})();

// -----------------------------------------------------------------------
// Table sorting
// -----------------------------------------------------------------------
(function () {
  /**
   * Attach click-sorting to every <th data-sort> inside a .data-table.
   */
  function makeTableSortable(table) {
    const headers = table.querySelectorAll("th[data-sort]");
    const tbody   = table.querySelector("tbody");

    if (!tbody) return;

    headers.forEach(function (th) {
      th.addEventListener("click", function () {
        const ascending = !th.classList.contains("sort-asc");

        // Clear all sort classes
        headers.forEach(function (h) {
          h.classList.remove("sort-asc", "sort-desc");
        });

        th.classList.add(ascending ? "sort-asc" : "sort-desc");

        const colIndex = Array.from(th.parentElement.children).indexOf(th);

        const rows = Array.from(tbody.querySelectorAll("tr"));

        rows.sort(function (a, b) {
          const aText = (a.cells[colIndex] ? a.cells[colIndex].textContent : "").trim().toLowerCase();
          const bText = (b.cells[colIndex] ? b.cells[colIndex].textContent : "").trim().toLowerCase();

          // Numeric sort if both cells look like numbers
          const aNum = parseFloat(aText);
          const bNum = parseFloat(bText);

          if (!isNaN(aNum) && !isNaN(bNum)) {
            return ascending ? aNum - bNum : bNum - aNum;
          }

          return ascending
            ? aText.localeCompare(bText)
            : bText.localeCompare(aText);
        });

        rows.forEach(function (row) {
          tbody.appendChild(row);
        });
      });
    });
  }

  document.querySelectorAll(".data-table").forEach(makeTableSortable);
})();
