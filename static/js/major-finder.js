(() => {
    const input = document.querySelector("#major-input");
    const list = document.querySelector("#major-options");
    const data = document.querySelector("#major-suggestions-data");
    if (!input || !list || !data) return;

    const suggestions = JSON.parse(data.textContent);
    const abbreviations = new Map(Object.entries(JSON.parse(data.dataset.abbreviations ?? "{}")));
    const form = input.form;
    const campus = form.elements.campus;
    const sorani = document.documentElement.lang === "ckb";
    const fold = (text) => text.trim().toLowerCase();
    const normalizeMajorTerm = (text) => fold(text).replaceAll("ك", "ک").replaceAll("ي", "ی")
        .replace(/[^\p{L}\p{N}]+/gu, " ").trim();
    let active = -1;

    function withinOneEdit(first, second) {
        if (Math.abs(first.length - second.length) > 1) return false;
        if (first.length > second.length) [first, second] = [second, first];
        let mismatch = 0;
        while (mismatch < first.length && first[mismatch] === second[mismatch]) mismatch++;
        if (first.length < second.length) return first.slice(mismatch) === second.slice(mismatch + 1);
        if (first.slice(mismatch + 1) === second.slice(mismatch + 1)) return true;
        return first[mismatch] === second[mismatch + 1] && first[mismatch + 1] === second[mismatch]
            && first.slice(mismatch + 2) === second.slice(mismatch + 2);
    }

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
        if (query.length === 1) return;
        const normalized = normalizeMajorTerm(query);
        const abbreviation = abbreviations.get(normalized);
        const available = suggestions.filter(([, , university]) => !campus.value || campus.value === university);

        const matches = new Map();
        for (const [english, kurdish, , aliases] of available) {
            const label = sorani ? kurdish : english;
            if (abbreviation) {
                if (!aliases && Object.hasOwn(abbreviation, english)) matches.set(label, abbreviation[english]);
                continue;
            }
            if (!query && !aliases) continue;
            const term = aliases ? normalized : query;
            if (query && term.length < 2) continue;
            const names = aliases ? [english, kurdish, ...aliases].map(normalizeMajorTerm)
                : [fold(english), fold(kurdish)];
            const rank = !term || names.includes(term) ? 0
                : names.some((name) => name.startsWith(term)) ? 1
                : names.some((name) => name.includes(term)) ? 2 : -1;
            if (rank >= 0 && rank < (matches.get(label) ?? Infinity)) matches.set(label, rank);
        }

        if (!matches.size && !abbreviation && normalized.length >= 4) {
            for (const [english, kurdish, , aliases] of available) {
                if (!aliases && [english, kurdish].some((name) => withinOneEdit(normalized, normalizeMajorTerm(name)))) {
                    matches.set(sorani ? kurdish : english, 0);
                }
            }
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
