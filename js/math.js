/* Typesets LaTeX with the self-hosted KaTeX (assets/vendor/katex).
   Include only on pages that contain mathematics, after katex.min.js and
   contrib/auto-render.min.js, all with `defer`.

   Delimiters:  \( ... \)  inline     \[ ... \]  or  $$ ... $$  display
   Code blocks (<pre>, <code>) are never touched. */
(function () {
  "use strict";
  if (typeof window.renderMathInElement !== "function") { return; }
  var targets = document.querySelectorAll(".prose, [data-math]");
  Array.prototype.forEach.call(targets, function (el) {
    window.renderMathInElement(el, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "\\(", right: "\\)", display: false }
      ],
      ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "option"],
      throwOnError: false,
      strict: "ignore",
      output: "htmlAndMathml"
    });
  });
  document.documentElement.classList.add("math-ready");
})();
