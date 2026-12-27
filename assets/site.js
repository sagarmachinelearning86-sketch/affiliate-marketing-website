(function () {
  "use strict";

  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".site-nav");

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var input = document.querySelector("[data-filter-input]");
  var cards = document.querySelectorAll("[data-filter-card]");
  var status = document.querySelector("[data-filter-status]");

  if (input && cards.length) {
    input.addEventListener("input", function () {
      var term = input.value.trim().toLowerCase();
      var shown = 0;

      cards.forEach(function (card) {
        var text = (card.textContent || "").toLowerCase();
        var match = !term || text.indexOf(term) !== -1;
        card.hidden = !match;
        if (match) shown += 1;
      });

      if (status) {
        status.textContent = term
          ? "Showing " + shown + " of " + cards.length + " tools."
          : "";
      }
    });
  }
})();
