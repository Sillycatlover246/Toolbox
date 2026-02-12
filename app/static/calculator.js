(() => {
    "use strict";

    const exprEl = document.getElementById("expr");
    const resultEl = document.getElementById("result");
    const keysEl = document.getElementById("keys");

    let expr = "0";
    let justEvaluated = false;

    function isTypingContext(target) {
        if (!target) return false;

        // If user is typing in a form field, do NOT hijack keyboard events
        const tag = (target.tagName || "").toLowerCase();
        if (tag === "input" || tag === "textarea" || tag === "select") return true;

        // Contenteditable elements
        if (target.isContentEditable) return true;

        // If inside an editable element
        const closestEditable = target.closest && target.closest("input, textarea, select, [contenteditable='true']");
        return Boolean(closestEditable);
    }

    function setExpr(next) {
        expr = next;
        exprEl.textContent = expr || "0";
        preview();
    }

    function append(ch) {
        if (justEvaluated) {
            if (/[0-9.]/.test(ch)) expr = "0";
            justEvaluated = false;
        }

        if (expr === "0" && /[0-9]/.test(ch)) {
            expr = ch;
        } else if (expr === "0" && ch === ".") {
            expr = "0.";
        } else {
            expr += ch;
        }
        setExpr(expr);
    }

    function clearAll() {
        justEvaluated = false;
        setExpr("0");
        resultEl.textContent = "";
    }

    function backspace() {
        justEvaluated = false;
        if (expr.length <= 1) return setExpr("0");
        setExpr(expr.slice(0, -1));
    }

    function toggleParens() {
        const opens = (expr.match(/\(/g) || []).length;
        const closes = (expr.match(/\)/g) || []).length;
        if (opens > closes) append(")");
        else {
            if (/[0-9.)%]$/.test(expr)) append("*(");
            else append("(");
        }
    }

    function percent() {
        if (/[0-9.)]$/.test(expr)) append("%");
    }

    function normalizeOperators(s) {
        return s.replace(/÷/g, "/").replace(/×/g, "*").replace(/−/g, "-");
    }

    // ---- Safe evaluator (no eval) ----
    function tokenize(s) {
        s = normalizeOperators(s);
        const tokens = [];
        let i = 0;

        const isDigit = (c) => c >= "0" && c <= "9";

        while (i < s.length) {
            const c = s[i];

            if (c === " " || c === "\t" || c === "\n") {
                i++;
                continue;
            }

            if (isDigit(c) || c === ".") {
                let num = "";
                let dotCount = 0;
                while (i < s.length && (isDigit(s[i]) || s[i] === ".")) {
                    if (s[i] === ".") dotCount++;
                    if (dotCount > 1) return { error: "Invalid number format." };
                    num += s[i];
                    i++;
                }
                if (num === ".") return { error: "Invalid number format." };
                tokens.push({ type: "num", value: parseFloat(num) });
                continue;
            }

            if ("+-*/()%".includes(c)) {
                tokens.push({ type: "op", value: c });
                i++;
                continue;
            }

            return { error: `Unsupported character: "${c}"` };
        }

        return { tokens };
    }

    function toRPN(tokens) {
        const out = [];
        const stack = [];

        const prec = { "u-": 3, "%": 3, "*": 2, "/": 2, "+": 1, "-": 1 };
        const assoc = { "u-": "right", "%": "left", "*": "left", "/": "left", "+": "left", "-": "left" };

        function isOperator(t) {
            return t.type === "op" && "+-*/%u-".includes(t.value);
        }

        for (let i = 0; i < tokens.length; i++) {
            const t = tokens[i];

            if (t.type === "num") {
                out.push(t);
                continue;
            }

            if (t.type === "op") {
                const v = t.value;

                if (v === "(") { stack.push(t); continue; }
                if (v === ")") {
                    while (stack.length && stack[stack.length - 1].value !== "(") out.push(stack.pop());
                    if (!stack.length) return { error: "Mismatched parentheses." };
                    stack.pop();
                    continue;
                }

                let op = v;
                if (op === "-") {
                    const prev = tokens[i - 1];
                    const prevIsOp = !prev || (prev.type === "op" && prev.value !== ")" && prev.value !== "%");
                    if (prevIsOp) op = "u-";
                }

                if (op === "%") {
                    const prev = tokens[i - 1];
                    if (!prev || (prev.type === "op" && prev.value !== ")" && prev.value !== "%")) {
                        return { error: "Percent must follow a number or ')'." };
                    }
                }

                const o1 = { type: "op", value: op };

                while (stack.length) {
                    const top = stack[stack.length - 1];
                    if (top.value === "(") break;
                    if (!isOperator(top)) break;

                    const p1 = prec[o1.value];
                    const p2 = prec[top.value];

                    if (
                        (assoc[o1.value] === "left" && p1 <= p2) ||
                        (assoc[o1.value] === "right" && p1 < p2)
                    ) out.push(stack.pop());
                    else break;
                }

                stack.push(o1);
            }
        }

        while (stack.length) {
            const t = stack.pop();
            if (t.value === "(" || t.value === ")") return { error: "Mismatched parentheses." };
            out.push(t);
        }

        return { rpn: out };
    }

    function evalRPN(rpn) {
        const st = [];

        for (const t of rpn) {
            if (t.type === "num") { st.push(t.value); continue; }

            const op = t.value;

            if (op === "u-") {
                if (st.length < 1) return { error: "Invalid expression." };
                st.push(-st.pop());
                continue;
            }

            if (op === "%") {
                if (st.length < 1) return { error: "Invalid expression." };
                st.push(st.pop() / 100);
                continue;
            }

            if (st.length < 2) return { error: "Invalid expression." };
            const b = st.pop();
            const a = st.pop();

            if (op === "+") st.push(a + b);
            else if (op === "-") st.push(a - b);
            else if (op === "*") st.push(a * b);
            else if (op === "/") {
                if (b === 0) return { error: "Division by zero." };
                st.push(a / b);
            } else return { error: "Unknown operator." };
        }

        if (st.length !== 1) return { error: "Invalid expression." };
        return { value: st[0] };
    }

    function evaluateExpression(s) {
        const t = tokenize(s);
        if (t.error) return { error: t.error };
        const r = toRPN(t.tokens);
        if (r.error) return { error: r.error };
        return evalRPN(r.rpn);
    }

    function formatNumber(n) {
        if (!Number.isFinite(n)) return "Error";
        const abs = Math.abs(n);
        if (abs !== 0 && (abs >= 1e12 || abs < 1e-9)) return n.toExponential(8);
        return parseFloat(n.toFixed(10)).toString();
    }

    function preview() {
        const cleaned = exprEl.textContent === "0" ? "" : expr;
        if (!cleaned) { resultEl.textContent = ""; return; }

        const res = evaluateExpression(cleaned);
        if (res.error) { resultEl.textContent = ""; return; }
        resultEl.textContent = formatNumber(res.value);
    }

    function equals() {
        const res = evaluateExpression(expr);
        if (res.error) { resultEl.textContent = res.error; return; }
        setExpr(formatNumber(res.value));
        resultEl.textContent = "";
        justEvaluated = true;
    }

    function handleOperator(op) {
        justEvaluated = false;
        if (/[+\-*/]$/.test(expr)) {
            expr = expr.slice(0, -1) + op;
            setExpr(expr);
            return;
        }
        append(op);
    }

    // Click handling
    if (keysEl) {
        keysEl.addEventListener("click", (e) => {
            const btn = e.target.closest("button");
            if (!btn) return;

            const action = btn.dataset.action;
            const value = btn.dataset.value;

            if (action === "clear") return clearAll();
            if (action === "backspace") return backspace();
            if (action === "equals") return equals();
            if (action === "paren") return toggleParens();
            if (action === "percent") return percent();

            if (value) {
                if ("+-*/".includes(value)) handleOperator(value);
                else append(value);
            }
        });
    }

    // Keyboard handling (ONLY when not typing in a field)
    window.addEventListener("keydown", (e) => {
        if (e.ctrlKey || e.metaKey || e.altKey) return;

        // Critical fix: if the user is focused in an input/textarea/etc, don't hijack keys
        if (isTypingContext(e.target) || isTypingContext(document.activeElement)) return;

        const k = e.key;

        if (k >= "0" && k <= "9") { e.preventDefault(); append(k); return; }
        if (k === ".") { e.preventDefault(); append("."); return; }

        if (k === "+" || k === "-" || k === "*" || k === "/") {
            e.preventDefault();
            handleOperator(k);
            return;
        }

        if (k === "Enter" || k === "=") { e.preventDefault(); equals(); return; }
        if (k === "Backspace") { e.preventDefault(); backspace(); return; }
        if (k === "Escape") { e.preventDefault(); clearAll(); return; }

        if (k === "(" || k === ")") { e.preventDefault(); append(k); return; }
        if (k === "%") { e.preventDefault(); percent(); return; }
    });

    // Init
    setExpr("0");
})();
