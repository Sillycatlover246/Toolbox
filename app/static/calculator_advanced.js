(() => {
    "use strict";

    const panel = document.getElementById("advPanel");
    if (!panel) return;

    const endpoint = panel.dataset.endpoint;
    const csrfToken = document.getElementById("csrfToken")?.value || "";
    const exprInput = document.getElementById("advExpr");

    const box = document.getElementById("advOutput");
    const txt = document.getElementById("advText");
    const mode = document.getElementById("advMode");

    function setState(kind, title, message) {
        box.classList.remove("is-error", "is-ok");
        if (kind === "error") box.classList.add("is-error");
        if (kind === "ok") box.classList.add("is-ok");
        mode.textContent = title || "";
        txt.textContent = message || "";
    }

    async function runAction(action) {
        const expr = (exprInput.value || "").trim();
        if (!expr) {
            setState("error", "Error", "Expression is empty.");
            return;
        }

        setState("", "Working…", ""); // clear while loading

        try {
            const res = await fetch(endpoint, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken,
                },
                body: JSON.stringify({ action, expr }),
            });

            const data = await res.json().catch(() => null);

            if (!res.ok) {
                const msg = (data && data.error) ? data.error : `Request failed (${res.status})`;
                setState("error", "Error", msg);
                return;
            }

            if (data && data.ok) {
                setState("ok", action, data.output);
            } else {
                setState("error", "Error", (data && data.error) ? data.error : "Unknown error.");
            }
        } catch {
            setState("error", "Error", "Network error.");
        }
    }

    // Button clicks
    panel.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-action]");
        if (!btn) return;
        e.preventDefault();
        runAction(btn.dataset.action);
    });

    // Enter should evaluate, not refresh or submit
    exprInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            runAction("evaluate");
        }
    });

    // Default state
    setState("", "", "Type an expression and click an action.");
})();
