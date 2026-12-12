/**
 * LessonEmbed parent: resize iframes from qm-embed-child postMessage.
 * Load once per preview page (.crossnote/head.html).
 */
(function () {
  "use strict";

  if (window.__qmEmbedHostInstalled) {
    return;
  }
  window.__qmEmbedHostInstalled = true;

  var MESSAGE_TYPE = "qm-embed-height";
  var MIN_DELTA = 1;

  function isQmEmbedFrame(frame) {
    if (frame.getAttribute("data-qm-embed") !== null) {
      return true;
    }
    var src = frame.getAttribute("src") || "";
    return /[?&]embed=1(?:&|$)/.test(src);
  }

  function applyHeight(frame, targetHeight) {
    var next = Math.max(1, Math.ceil(targetHeight));
    var current =
      parseInt(frame.getAttribute("height"), 10) ||
      parseInt(frame.style.height, 10) ||
      frame.getBoundingClientRect().height;

    if (Math.abs(next - current) < MIN_DELTA) {
      return;
    }

    frame.style.height = next + "px";
    frame.setAttribute("height", String(next));
  }

  window.addEventListener("message", function (event) {
    var data = event.data;
    if (!data || data.type !== MESSAGE_TYPE || typeof data.height !== "number") {
      return;
    }
    if (!event.source) {
      return;
    }
    /* Same-site embeds only (static Astro host). */
    if (
      event.origin &&
      event.origin !== "null" &&
      event.origin !== window.location.origin
    ) {
      return;
    }

    var embedId = data.id || "";
    var frames = document.querySelectorAll("iframe");

    for (var i = 0; i < frames.length; i++) {
      var frame = frames[i];
      if (frame.contentWindow !== event.source) {
        continue;
      }
      if (!isQmEmbedFrame(frame)) {
        continue;
      }
      if (embedId) {
        var frameId = frame.getAttribute("data-embed-id") || "";
        if (frameId && frameId !== embedId) {
          continue;
        }
      }
      applyHeight(frame, data.height);
      return;
    }
  });

  function requestResize(frame) {
    try {
      var win = frame.contentWindow;
      if (win && typeof win.qmEmbedNotify === "function") {
        win.qmEmbedNotify();
      }
    } catch (ignore) {}
  }

  function wireFrame(frame) {
    if (frame.getAttribute("data-qm-wired") === "1") {
      return;
    }
    frame.setAttribute("data-qm-wired", "1");
    frame.addEventListener("load", function () {
      requestResize(frame);
    });
    if (frame.contentDocument && frame.contentDocument.readyState === "complete") {
      requestResize(frame);
    }
  }

  function wireAll() {
    var frames = document.querySelectorAll(
      'iframe[data-qm-embed], iframe[src*="embed=1"]'
    );
    for (var i = 0; i < frames.length; i++) {
      wireFrame(frames[i]);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", wireAll);
  } else {
    wireAll();
  }

  new MutationObserver(wireAll).observe(document.documentElement, {
    childList: true,
    subtree: true,
  });
})();