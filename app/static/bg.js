(() => {
    "use strict";

    // If user prefers reduced motion, don't animate
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) return;

    const el = document.getElementById("bg");
    if (!el) return;

    // VANTA needs THREE first for the Net/Waves effects.
    // We'll load via script tags in base.html (or self-host).
    if (!window.VANTA || !window.VANTA.NET) return;

    window.__vanta = window.VANTA.NET({
        el,
        mouseControls: true,
        touchControls: true,
        gyroControls: false,

        // More vibrant
        color: 0xff3ad2,        // brighter pink lines
        backgroundColor: 0x000000,
        backgroundAlpha: 0.0,

        points: 14.0,           // slightly more nodes
        maxDistance: 24.0,      // slightly more connections
        spacing: 17.0,
        speed: 0.9
    });
})();
