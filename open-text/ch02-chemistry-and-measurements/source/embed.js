/* When a figure is shown inside another page, tell that page how tall the figure is,
   so the frame can fit it exactly. Harmless when the figure is opened by itself. */
(function () {
  "use strict";
  if (window.parent === window) return;
  var last = 0;
  function post() {
    var h = Math.ceil(document.body.getBoundingClientRect().height);
    if (h && h !== last) { last = h; window.parent.postMessage({ type: "live-figure-height", height: h }, "*"); }
  }
  if (window.ResizeObserver) new ResizeObserver(post).observe(document.body);
  window.addEventListener("load", post);
  post();
})();
