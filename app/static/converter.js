(() => {
    "use strict";
    const cat = document.getElementById("categorySelect");
    if (!cat) return;

    cat.addEventListener("change", () => {
        const form = cat.closest("form");
        if (form) form.submit();
    });
})();
