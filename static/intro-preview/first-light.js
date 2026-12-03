const hero = document.querySelector('.first-light-atlas');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
let scrollDistance;
let frame = 0;

function drawAtlas() {
    frame = 0;
    const progress = Math.min(1, Math.max(0, window.scrollY / scrollDistance));
    hero.style.setProperty('--atlas-progress', progress);
}

function queueAtlasFrame() {
    if (!frame) frame = requestAnimationFrame(drawAtlas);
}

function measureTravel() {
    scrollDistance = parseFloat(getComputedStyle(hero).getPropertyValue('--atlas-travel'));
    queueAtlasFrame();
}

function followMotionPreference() {
    if (reducedMotion.matches) {
        window.removeEventListener('scroll', queueAtlasFrame);
        window.removeEventListener('resize', measureTravel);
        cancelAnimationFrame(frame);
        frame = 0;
        hero.style.removeProperty('--atlas-progress');
        return;
    }

    measureTravel();
    window.addEventListener('scroll', queueAtlasFrame, { passive: true });
    window.addEventListener('resize', measureTravel);
}

reducedMotion.addEventListener('change', followMotionPreference);
followMotionPreference();
