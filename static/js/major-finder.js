(() => {
    const input = document.querySelector("#major-input");
    const list = document.querySelector("#major-options");
    const data = document.querySelector("#major-suggestions-data");
    if (!input || !list || !data) return;

    const majors = JSON.parse(data.textContent);
    const form = input.form;
    const campus = form.elements.campus;
    const sorani = document.documentElement.lang === "ckb";
    const fold = (text) => text.trim().toLowerCase();
    let active = -1;

    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-controls", list.id);
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("autocomplete", "off");

    function setActive(index) {
        active = index;
        for (const [position, option] of Array.from(list.children).entries()) {
            option.setAttribute("aria-selected", String(position === index));
        }
        if (index < 0) {
            input.removeAttribute("aria-activedescendant");
        } else {
            input.setAttribute("aria-activedescendant", list.children[index].id);
            list.children[index].scrollIntoView({block: "nearest"});
        }
    }

    function close() {
        setActive(-1);
        list.hidden = true;
        input.setAttribute("aria-expanded", "false");
    }

    function choose(option) {
        input.value = option.textContent;
        close();
        form.requestSubmit();
    }

    function suggest() {
        close();
        list.replaceChildren();
        const query = fold(input.value);
        if (query.length < 2) return;

        const matches = new Map();
        for (const [english, kurdish, university] of majors) {
            if (campus.value && campus.value !== university) continue;
            const names = [fold(english), fold(kurdish)];
            const rank = names.includes(query) ? 0
                : names.some((name) => name.startsWith(query)) ? 1
                : names.some((name) => name.includes(query)) ? 2 : -1;
            const label = sorani ? kurdish : english;
            if (rank >= 0 && rank < (matches.get(label) ?? Infinity)) matches.set(label, rank);
        }

        const options = [...matches].sort(([left, a], [right, b]) => a - b || left.localeCompare(right));
        for (const [index, [label]] of options.slice(0, 5).entries()) {
            const option = document.createElement("li");
            option.id = "major-option-" + index;
            option.setAttribute("role", "option");
            option.setAttribute("aria-selected", "false");
            option.textContent = label;
            option.addEventListener("mousedown", (event) => event.preventDefault());
            option.addEventListener("click", () => choose(option));
            list.append(option);
        }
        list.hidden = list.childElementCount === 0;
        input.setAttribute("aria-expanded", String(!list.hidden));
    }

    input.addEventListener("input", suggest);
    input.addEventListener("focus", suggest);
    input.addEventListener("blur", close);
    input.addEventListener("keydown", (event) => {
        if (event.isComposing) return;
        if (event.key === "Escape" && !list.hidden) {
            event.preventDefault();
            close();
        } else if (event.key === "Enter" && active >= 0) {
            event.preventDefault();
            choose(list.children[active]);
        } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
            if (list.hidden) suggest();
            if (list.hidden) return;
            event.preventDefault();
            const count = list.childElementCount;
            const next = event.key === "ArrowDown" ? (active + 1) % count : active <= 0 ? count - 1 : active - 1;
            setActive(next);
        }
    });
})();
