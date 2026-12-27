/* SALMA 2027: mobile menu, deadline status in the timeline, next-deadline countdown. */
(function () {
  "use strict";

  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  var now = Date.now();

  // Timeline: dim past milestones, highlight the next one.
  var items = Array.prototype.slice.call(document.querySelectorAll(".timeline-item[data-deadline]"));
  var nextTime = null;
  items.forEach(function (el) {
    var t = Date.parse(el.getAttribute("data-deadline"));
    if (isNaN(t)) return;
    if (t < now) {
      el.classList.add("is-past");
    } else if (nextTime === null || t < nextTime) {
      nextTime = t;
    }
  });
  items.forEach(function (el) {
    if (Date.parse(el.getAttribute("data-deadline")) === nextTime) el.classList.add("is-next");
  });

  // Hero countdown to the next author deadline.
  var box = document.querySelector("[data-countdown]");
  var source = document.getElementById("salma-dates");
  if (!box || !source) return;
  var dates = [];
  try {
    dates = JSON.parse(source.textContent);
  } catch (err) {
    return;
  }
  var upcoming = dates
    .filter(function (d) { return d.countdown && Date.parse(d.deadline) > now; })
    .sort(function (a, b) { return Date.parse(a.deadline) - Date.parse(b.deadline); })[0];
  if (!upcoming) return;
  var days = Math.ceil((Date.parse(upcoming.deadline) - now) / 86400000);
  box.querySelector("[data-countdown-event]").textContent = upcoming.event;
  box.querySelector("[data-countdown-date]").textContent = upcoming.label;
  box.querySelector("[data-countdown-days]").textContent = days <= 1 ? "Final day" : days + " days to go";
  box.hidden = false;
})();
