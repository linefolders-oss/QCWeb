/**
 * Workspace embed child: layout height of [data-qm-embed-root] → parent postMessage.
 * Standalone: inactive unless ?embed=1 or running inside an iframe.
 *
 * Canvas demos: if you set animation start with performance.now(), advance the
 * timeline with performance.now() inside the rAF loop — not the rAF timestamp
 * (it can disagree with performance.now() when the doc runs in a lesson iframe).
 */
(function () {
  "use strict";

  var MESSAGE_TYPE = "qm-embed-height";
  var params = new URLSearchParams(location.search);
  var inFrame = window.self !== window.top;

  if (params.get("embed") !== "1" && !inFrame) {
    return;
  }

  document.documentElement.classList.add("is-embed");

  var currentScript = document.currentScript;
  var embedBase =
    currentScript && currentScript.src
      ? currentScript.src.replace(/\/[^/]+$/, "/")
      : "";

  if (embedBase) {
    var link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = embedBase + "qm-embed.css";
    document.head.appendChild(link);
  }

  var embedId =
    (currentScript && currentScript.getAttribute("data-embed-id")) ||
    params.get("embedId") ||
    "";

  function findRoot() {
    return (
      document.querySelector("[data-qm-embed-root]") ||
      document.querySelector("main") ||
      document.body
    );
  }

  /** Layout height including body padding; independent of iframe assigned height. */
  function measureHeight() {
    var body = document.body;
    var root = findRoot();
    if (!body || !root) {
      return 0;
    }

    if (root === body) {
      return Math.ceil(body.getBoundingClientRect().height);
    }

    var bodyStyle = getComputedStyle(body);
    var rootStyle = getComputedStyle(root);
    var paddingBottom = parseFloat(bodyStyle.paddingBottom) || 0;
    var marginBottom = parseFloat(rootStyle.marginBottom) || 0;

    var fromRoot =
      root.offsetTop + root.offsetHeight + marginBottom + paddingBottom;
    var height = Math.ceil(fromRoot);
    var bodyBox = Math.ceil(body.getBoundingClientRect().height);
    if (bodyBox > height && bodyBox - height <= 8) {
      height = bodyBox;
    }
    return height;
  }

  var lastSent = -1;
  var rafId = 0;

  function publish() {
    if (rafId) {
      return;
    }
    rafId = requestAnimationFrame(function () {
      rafId = 0;
      var height = measureHeight();
      if (height < 1 || height === lastSent) {
        return;
      }
      lastSent = height;

      if (typeof window.dispatchEvent === "function") {
        try {
          window.dispatchEvent(new CustomEvent("qm-embed-layout"));
        } catch (ignore) {}
      }

      try {
        var frame = window.frameElement;
        if (frame) {
          frame.style.height = height + "px";
          frame.setAttribute("height", String(height));
        }
      } catch (ignore) {}

      var message = { type: MESSAGE_TYPE, id: embedId, height: height };
      var win = window;
      while (win.parent && win.parent !== win) {
        try {
          win.parent.postMessage(message, "*");
        } catch (ignore) {}
        win = win.parent;
      }
    });
  }

  window.qmEmbedNotify = publish;

  function wireImages(root) {
    var images = root.querySelectorAll("img");
    for (var i = 0; i < images.length; i++) {
      if (!images[i].complete) {
        images[i].addEventListener("load", publish, { once: true });
      }
    }
  }

  function wire() {
    var root = findRoot();
    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(publish).observe(root);
    }
    window.addEventListener("resize", publish);
    window.addEventListener("load", publish);
    wireImages(root);

    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(publish).catch(function () {});
    }

    publish();
    setTimeout(publish, 200);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", wire);
  } else {
    wire();
  }
})();