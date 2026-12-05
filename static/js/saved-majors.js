(() => {
    const storageKey = "ksh.saved-majors";
    const buttons = document.querySelectorAll("[data-save-major]");
    const form = document.querySelector("[data-saved-form]");
    const data = document.querySelector("#saved-program-data");
    const programs = data ? JSON.parse(data.textContent) : {};
    const list = form?.querySelector("[data-saved-programs]");
    const submit = form?.querySelector("button[type=submit]");
    const unavailable = document.querySelector("[data-storage-unavailable]");
    const empty = document.querySelector("[data-saved-empty]");

    function readSaved() {
        const value = localStorage.getItem(storageKey);
        try {
            const ids = JSON.parse(value);
            return new Set(Array.isArray(ids) ? ids.filter((id) => typeof id === "string") : []);
        } catch {
            return new Set();
        }
    }

    function updateComparison() {
        const choices = [...form.querySelectorAll("input[name=compare]")];
        const full = choices.filter((choice) => choice.checked).length === 2;
        submit.disabled = !full;
        for (const choice of choices) choice.disabled = full && !choice.checked;
    }

    function renderSaved(ids) {
        const selected = new Set([...form.querySelectorAll("input:checked")].map((input) => input.value));
        const template = document.querySelector("#saved-program-template");
        list.replaceChildren();
        for (const id of ids) {
            if (!Object.hasOwn(programs, id)) continue;
            const program = programs[id];
            const card = template.content.cloneNode(true);
            const link = card.querySelector("[data-saved-link]");
            link.href = program.url;
            link.textContent = program.name;
            card.querySelector("[data-saved-university]").textContent = program.university;
            card.querySelector("[data-saved-campus]").textContent = [program.college, program.location].join(" · ");
            const choice = card.querySelector("input");
            choice.value = id;
            choice.checked = selected.has(id);
            choice.setAttribute("aria-describedby", "saved-compare-hint");
            const remove = card.querySelector("[data-remove-major]");
            remove.dataset.removeMajor = id;
            remove.setAttribute("aria-label", remove.textContent + " — " + program.name + " (" + program.university + ")");
            list.append(card);
        }
        empty.hidden = list.children.length !== 0;
        form.hidden = !empty.hidden;
        updateComparison();
    }

    function refresh() {
        let ids;
        try {
            ids = readSaved();
        } catch {
            if (unavailable) unavailable.hidden = false;
            return;
        }
        for (const button of buttons) {
            const saved = ids.has(button.dataset.saveMajor);
            button.hidden = false;
            button.setAttribute("aria-pressed", String(saved));
            button.querySelector("[data-save-label]").hidden = saved;
            button.querySelector("[data-saved-label]").hidden = !saved;
        }
        if (form) renderSaved(ids);
    }

    function changeSaved(id, control) {
        try {
            const ids = readSaved();
            if (ids.has(id)) ids.delete(id);
            else ids.add(id);
            localStorage.setItem(storageKey, JSON.stringify([...ids]));
        } catch {
            if (unavailable) {
                unavailable.hidden = false;
            } else if (!control.nextElementSibling?.matches("[data-save-status]")) {
                const message = document.createElement("span");
                message.dataset.saveStatus = "";
                message.setAttribute("role", "status");
                control.after(message);
                message.textContent = control.dataset.saveError;
            }
            return false;
        }
        refresh();
        return true;
    }

    for (const button of buttons) {
        button.addEventListener("click", () => changeSaved(button.dataset.saveMajor, button));
    }
    if (form) {
        form.addEventListener("change", updateComparison);
        list.addEventListener("click", (event) => {
            const remove = event.target.closest("[data-remove-major]");
            if (!remove) return;
            const index = [...list.children].indexOf(remove.closest("li"));
            if (changeSaved(remove.dataset.removeMajor, remove)) {
                const next = list.children[Math.min(index, list.children.length - 1)];
                (next?.querySelector("[data-remove-major]") ?? document.querySelector("#saved-heading")).focus();
            }
        });
    }
    window.addEventListener("storage", (event) => {
        if (!event.key || event.key === storageKey) refresh();
    });
    window.addEventListener("pageshow", (event) => {
        if (event.persisted) refresh();
    });
    refresh();
})();
