// Shared, external JS for the whole app. Pulled out of inline <script>/
// onclick attributes so the Content-Security-Policy in app.py can run
// without 'unsafe-inline' -- see the CSP header for why this matters.

(function () {
  // "None of the above" groups: checking it clears the other checkboxes
  // in the group. data-none-group="auto" also submits the form right
  // away (the plain symptom pages, where there's nothing else on the
  // page); "manual" just clears and waits for the Continue button (the
  // emergency-check page, which has the "About you" section below the
  // checklist -- auto-submitting there would skip past it).
  document.querySelectorAll("[data-none-group]").forEach(function (group) {
    var none = group.querySelector("[data-none-option]");
    if (!none) return;
    var autoSubmit = group.dataset.noneGroup === "auto";
    var others = group.querySelectorAll('input[type="checkbox"]:not([data-none-option])');

    none.addEventListener("change", function () {
      if (none.checked) {
        others.forEach(function (box) { box.checked = false; });
        if (autoSubmit) none.closest("form").submit();
      }
    });

    others.forEach(function (box) {
      box.addEventListener("change", function () {
        if (box.checked) none.checked = false;
      });
    });
  });

  // Print button on the results page.
  document.querySelectorAll('[data-action="print"]').forEach(function (btn) {
    btn.addEventListener("click", function () {
      window.print();
    });
  });
})();
