/* Wisp Forge title viewport. All display positions are in framebuffer pixels. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.WispTitleLayout = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const artCenter = 192;
  const wingWidth = 168;
  const sceneHeight = 180;
  const widths = { auto: [320, 720], standard: [320, 320], padded: [384, 384] };

  // A rectangle describes pixel edges. Right and bottom edges are exclusive.
  function fit(framebufferWidth, framebufferHeight, options = {}) {
    if (![framebufferWidth, framebufferHeight].every(n => Number.isSafeInteger(n) && n > 0)) {
      throw new RangeError("Framebuffer dimensions must be positive integers.");
    }
    const view = options.view === undefined ? "auto" : options.view;
    if (!Object.prototype.hasOwnProperty.call(widths, view)) {
      throw new RangeError("Use auto, standard, or padded for the title view.");
    }
    const [minimumWidth, maximumWidth] = widths[view];
    const fitScale = Math.min(framebufferWidth / minimumWidth, framebufferHeight / sceneHeight);
    const snap = options.integerScale === true && fitScale >= 1;
    const scale = snap ? Math.floor(fitScale) : fitScale;

    // At integer zoom, expose pairs of native columns. This keeps the source
    // edges on the native grid and maintains the original horizontal center.
    const availableWidth = framebufferWidth / scale;
    const usableWidth = snap ? 2 * Math.floor(availableWidth / 2) : availableWidth;
    const width = Math.max(minimumWidth, Math.min(maximumWidth, usableWidth));
    const source = { x: artCenter - width / 2, y: 0, width, height: sceneHeight };
    const destinationWidth = Math.min(framebufferWidth, width * scale);
    const destinationHeight = Math.min(framebufferHeight, sceneHeight * scale);
    const centerOffset = remainder => snap ? Math.floor(remainder / 2) : remainder / 2;
    const destination = {
      x: centerOffset(framebufferWidth - destinationWidth),
      y: centerOffset(framebufferHeight - destinationHeight),
      width: destinationWidth,
      height: destinationHeight
    };
    return {
      source, panoramaSource: { ...source, x: source.x + wingWidth }, destination, scale
    };
  }

  // In these helpers, (0,0) is the top left of the original 384 x 180 art.
  function sceneToScreen(layout, x, y) {
    return {
      x: layout.destination.x + (x - layout.source.x) * layout.scale,
      y: layout.destination.y + (y - layout.source.y) * layout.scale
    };
  }

  function screenToScene(layout, x, y) {
    const d = layout.destination;
    if (!(x >= d.x && x < d.x + d.width && y >= d.y && y < d.y + d.height)) return null;
    return {
      x: layout.source.x + (x - d.x) / layout.scale,
      y: layout.source.y + (y - d.y) / layout.scale
    };
  }

  return { fit, sceneToScreen, screenToScene };
});
