/* n-bermparis.xyz — shared behaviour (no dependencies).
   Loaded with `defer` on every page. Everything here is an enhancement:
   the site remains fully readable and navigable without JavaScript. */
(function () {
  "use strict";

  var root = document.documentElement;
  root.classList.add("js");

  /* Draft placeholders (.draft, .draft-inline) are hidden by CSS.
     Reveal them only in local previews or when the URL contains ?drafts. */
  var host = window.location.hostname;
  var isLocal = host === "localhost" || host === "127.0.0.1" || host === "[::1]" ||
    host === "" || /\.(localhost|test)$/.test(host);
  if (isLocal || /[?&]drafts(=|&|$)/.test(window.location.search)) {
    root.classList.add("show-drafts");
  }

  /* Mobile navigation ---------------------------------------------------- */
  var toggle = document.querySelector(".nav__toggle");
  var menu = document.getElementById("nav-menu");

  if (toggle && menu) {
    var setOpen = function (open) {
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      menu.classList.toggle("is-open", open);
    };

    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        toggle.focus();
      }
    });

    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) { setOpen(false); }
    });

    document.addEventListener("click", function (event) {
      if (toggle.getAttribute("aria-expanded") === "true" &&
          !menu.contains(event.target) && !toggle.contains(event.target)) {
        setOpen(false);
      }
    });

    var wide = window.matchMedia("(min-width: 48rem)");
    var onWide = function () { if (wide.matches) { setOpen(false); } };
    if (wide.addEventListener) { wide.addEventListener("change", onWide); }
    else if (wide.addListener) { wide.addListener(onWide); }
  }

  /* Category filters ------------------------------------------------------
     Markup: <div class="filters" data-filter-for="LIST_ID" hidden>
               <button type="button" data-filter="all">All</button>
               <button type="button" data-filter="slug">Label</button>
             </div>
     Items in #LIST_ID carry data-category="slug" (space-separated for
     several). ?category=slug in the URL preselects a filter. */
  var bars = document.querySelectorAll("[data-filter-for]");
  Array.prototype.forEach.call(bars, function (bar) {
    var list = document.getElementById(bar.getAttribute("data-filter-for"));
    if (!list) { return; }
    var items = list.querySelectorAll("[data-category]");
    var buttons = bar.querySelectorAll("button[data-filter]");
    var status = document.querySelector("[data-filter-status='" + list.id + "']");
    var empty = document.querySelector("[data-filter-empty='" + list.id + "']");

    Array.prototype.forEach.call(buttons, function (button) {
      var slug = button.getAttribute("data-filter");
      if (slug === "all") { return; }
      var n = 0;
      Array.prototype.forEach.call(items, function (item) {
        if ((" " + item.getAttribute("data-category") + " ").indexOf(" " + slug + " ") > -1) { n += 1; }
      });
      var count = document.createElement("span");
      count.className = "count";
      count.textContent = String(n);
      count.setAttribute("aria-hidden", "true");
      button.appendChild(count);
      button.setAttribute("aria-label", button.textContent.replace(/\d+$/, "").trim() + ", " + n + (n === 1 ? " entry" : " entries"));
    });

    var apply = function (slug, announce) {
      var shown = 0;
      Array.prototype.forEach.call(items, function (item) {
        var cats = " " + item.getAttribute("data-category") + " ";
        var match = slug === "all" || cats.indexOf(" " + slug + " ") > -1;
        item.hidden = !match;
        if (match) { shown += 1; }
      });
      Array.prototype.forEach.call(buttons, function (button) {
        button.setAttribute("aria-pressed", button.getAttribute("data-filter") === slug ? "true" : "false");
      });
      if (empty) { empty.hidden = shown !== 0; }
      if (status && announce) {
        status.textContent = slug === "all"
          ? "Showing all " + shown + " entries."
          : "Showing " + shown + (shown === 1 ? " entry" : " entries") + " in this category.";
      }
    };

    bar.addEventListener("click", function (event) {
      var button = event.target.closest("button[data-filter]");
      if (!button) { return; }
      var slug = button.getAttribute("data-filter");
      apply(slug, true);
      if (window.history && window.history.replaceState) {
        var url = new URL(window.location.href);
        if (slug === "all") { url.searchParams.delete("category"); }
        else { url.searchParams.set("category", slug); }
        window.history.replaceState(null, "", url.pathname + url.search + url.hash);
      }
    });

    bar.hidden = false;
    var initial = new URLSearchParams(window.location.search).get("category");
    var known = initial && bar.querySelector("button[data-filter='" + initial.replace(/[^a-z0-9-]/g, "") + "']");
    apply(known ? initial : "all", false);
  });
})();
