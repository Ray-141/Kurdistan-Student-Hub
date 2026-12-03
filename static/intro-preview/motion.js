const runway = document.querySelector('.runway');
const stage = document.querySelector('.stage');
const progressBar = document.querySelector('#progress');
const playButton = document.querySelector('#play');
const choices = document.querySelectorAll('[data-preview]');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

let scrollFrame = 0;
let playbackFrame = 0;

const clamp = value => Math.min(1, Math.max(0, value));
const travel = () => Math.max(1, runway.offsetHeight - stage.offsetHeight);

function drawScene() {
    const progress = reducedMotion.matches ? 0 : clamp(window.scrollY / travel());
    const light = reducedMotion.matches ? 1 : clamp((progress - 0.03) / 0.7);
    document.documentElement.style.setProperty('--motion', progress);
    document.documentElement.style.setProperty('--light', light);
    document.documentElement.style.setProperty('--reveal', clamp((progress - 0.65) / 0.35));
    progressBar.value = Math.round(progress * 100);
}

function requestScene() {
    if (!scrollFrame) {
        scrollFrame = requestAnimationFrame(() => {
            scrollFrame = 0;
            drawScene();
        });
    }
}

function stopPlayback() {
    if (playbackFrame) cancelAnimationFrame(playbackFrame);
    playbackFrame = 0;
}

function selectConcept() {
    const requested = new URLSearchParams(location.search).get('concept');
    const concept = requested === 'bulb' ? 'bulb' : 'atlas';
    document.body.dataset.concept = concept;
    choices.forEach(choice => {
        if (choice.dataset.preview === concept) choice.setAttribute('aria-current', 'true');
        else choice.removeAttribute('aria-current');
    });
    drawScene();
}

choices.forEach(choice => {
    choice.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        stopPlayback();
        history.pushState(null, '', choice.href);
        window.scrollTo(0, 0);
        selectConcept();
    });
});

playButton.addEventListener('click', () => {
    if (reducedMotion.matches) return;
    stopPlayback();
    window.scrollTo(0, 0);

    const distance = travel() + 176;
    const startTime = performance.now();
    const duration = 1550;

    function playFrame(now) {
        const progress = clamp((now - startTime) / duration);
        const eased = progress * progress * (3 - 2 * progress);
        window.scrollTo(0, distance * eased);
        drawScene();
        playbackFrame = progress < 1 ? requestAnimationFrame(playFrame) : 0;
    }

    playbackFrame = requestAnimationFrame(playFrame);
});

document.querySelectorAll('a[href^="#"]').forEach(link => link.addEventListener('click', stopPlayback));
window.addEventListener('wheel', stopPlayback, { passive: true });
window.addEventListener('touchstart', stopPlayback, { passive: true });
window.addEventListener('keydown', event => {
    if (['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' '].includes(event.key)) stopPlayback();
});
window.addEventListener('scroll', requestScene, { passive: true });
window.addEventListener('resize', requestScene);
window.addEventListener('popstate', () => {
    stopPlayback();
    selectConcept();
});
reducedMotion.addEventListener('change', () => {
    stopPlayback();
    drawScene();
});

selectConcept();
