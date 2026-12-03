// Adapted from Osmo's Parallax Image Layers: https://codepen.io/osmosupply/pen/NWQevrB
function animateCampus(layers) {
    const timeline = gsap.timeline({
        defaults: { ease: 'none' },
        scrollTrigger: {
            trigger: layers,
            start: 'top top',
            end: 'bottom top',
            scrub: 0
        }
    });

    const plane = number => layers.querySelector(`[data-parallax-layer="${number}"]`);
    // Counter the page scroll most strongly for the far peaks. The roadside
    // also drifts across the glass, while the bus interior stays on its axis.
    timeline.to(plane(1), { yPercent: 80 }, 0)
        .to(plane(2), { yPercent: 44, xPercent: -2.5 }, 0)
        .to(plane(3), { yPercent: 27 }, 0)
        .to(plane(4), { yPercent: 5 }, 0);
}

async function prepareCampus() {
    const layers = document.querySelector('[data-parallax-layers]');
    try {
        await Promise.all(Array.from(layers.querySelectorAll('img'), image => image.decode()));
    } catch {
        // Keep the static landscape if a layer cannot be loaded.
        return;
    }

    layers.dataset.ready = '';
    if (window.gsap && window.ScrollTrigger) {
        gsap.registerPlugin(ScrollTrigger);
        gsap.matchMedia().add('(prefers-reduced-motion: no-preference)', () => animateCampus(layers));
    }
}

prepareCampus();
