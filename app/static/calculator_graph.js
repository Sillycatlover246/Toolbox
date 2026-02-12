(() => {
    "use strict";

    const form = document.getElementById("graphForm");
    const img = document.getElementById("graphImg");
    const expr = document.getElementById("gExpr");
    const xmin = document.getElementById("gMin");
    const xmax = document.getElementById("gMax");

    if (!form || !img) return;

    const base = img.dataset.base;

    function update() {
        const q = new URLSearchParams({
            expr: expr.value,
            xmin: xmin.value,
            xmax: xmax.value,
        });
        img.src = base + "?" + q.toString();
    }

    form.addEventListener("submit", (e) => {
        e.preventDefault();
        update();
    });

    update();
})();
