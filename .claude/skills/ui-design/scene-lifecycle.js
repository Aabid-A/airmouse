// Reference lifecycle for the lead of a screen: a WebGL scene (mountScene) or a film (mountFilm),
// and the pause control that stops both (motionToggle). Copy it into the project and adapt it.
// `3d.md` explains the rules it encodes; `scripts/ui-check.sh` measures every one of them.
// It knows nothing about the engine: `create` returns your three.js (or raw WebGL) scene.
//
//   <div class="scene" data-motion="lead">
//     <img src="poster.avif" alt="" width="1600" height="900">   <!-- shows first, and whenever the scene cannot -->
//   </div>
//
//   const scene = mountScene(host, {
//     create: async (canvas) => {
//       const { build } = await import('./hero-scene.js');        // the engine loads only when the scene does
//       return build(canvas);                                     // { render(seconds), resize(width, height, dpr), dispose() }
//     },
//     animated: true,   // false: a frame is drawn only after scene.invalidate()
//   });
//
// What mountScene guarantees:
//   - nothing loads until the host is near the viewport
//   - reduced motion, no WebGL or a failed load: the poster stays, nothing throws
//   - frames are drawn only while the host is on screen, the tab is visible and motion is not paused
//   - the drawing buffer is capped at 2x, and follows the host's size
//   - one place to stop everything: the [data-motion-paused] attribute on <html> (see motionToggle)

export function mountScene(host, { create, animated = true, maxDpr = 2, margin = '200px' }) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const paused = () => document.documentElement.hasAttribute('data-motion-paused');
  let scene = null, canvas = null, frame = 0, nearby = false, onScreen = false, dirty = true, clock = 0, last = 0, starting = false, dead = false;

  const wanted = () => scene && onScreen && !document.hidden && (dirty || (animated && !paused() && !reduced.matches));
  function schedule() {
    if (!frame && wanted()) frame = requestAnimationFrame(draw);
  }
  function draw(now) {
    frame = 0;
    if (!wanted()) return;
    if (animated && !paused()) clock += Math.min((now - (last || now)) / 1000, 0.1); // time stands still while nothing is drawn
    last = now;
    scene.render(clock);
    dirty = false;
    schedule();
  }
  function invalidate() {
    dirty = true;
    last = 0;
    schedule();
  }
  function resize() {
    const dpr = Math.min(devicePixelRatio, maxDpr);
    canvas.width = Math.round(host.clientWidth * dpr);
    canvas.height = Math.round(host.clientHeight * dpr);
    scene.resize(host.clientWidth, host.clientHeight, dpr);
    invalidate();
  }
  async function start() {
    if (scene || starting || dead || reduced.matches) return; // reduced motion: the poster is the scene
    starting = true;
    canvas = document.createElement('canvas');
    canvas.setAttribute('aria-hidden', 'true'); // decoration; a scene that carries meaning gets role="img" and a label
    try {
      scene = await create(canvas);
    } catch {
      dead = true; // no WebGL, or the asset failed: the poster stays
      return;
    }
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); destroy(); });
    host.append(canvas);
    sizes.observe(host);
    resize();
    host.setAttribute('data-scene-ready', ''); // CSS fades the canvas in over the poster
  }
  function destroy() {
    dead = true;
    cancelAnimationFrame(frame);
    near.disconnect(); seen.disconnect(); sizes.disconnect(); attrs.disconnect();
    document.removeEventListener('visibilitychange', schedule);
    reduced.removeEventListener('change', motionChanged);
    scene?.dispose();
    canvas?.remove();
    host.removeAttribute('data-scene-ready');
    scene = null;
  }

  function motionChanged() {
    if (nearby) start();
    schedule();
  }
  const near = new IntersectionObserver(([e]) => { nearby = e.isIntersecting; if (nearby) start(); }, { rootMargin: margin });
  const seen = new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; last = 0; schedule(); });
  const sizes = new ResizeObserver(() => scene && resize());
  const attrs = new MutationObserver(() => { last = 0; schedule(); });
  near.observe(host);
  seen.observe(host);
  attrs.observe(document.documentElement, { attributes: true, attributeFilter: ['data-motion-paused'] });
  document.addEventListener('visibilitychange', schedule);
  reduced.addEventListener('change', motionChanged);

  return { invalidate, destroy };
}

/** A film as the lead. No autoplay attribute: this starts it, so it can also not start it.
 *
 *    <div data-motion="lead">
 *      <video muted loop playsinline preload="none" poster="poster.avif" width="1600" height="900" aria-hidden="true">
 *        <source src="film.webm" type="video/webm"><source src="film.mp4" type="video/mp4">
 *      </video>
 *    </div>
 *
 *  Nothing downloads until the film is near the viewport. It plays only while it is on screen and the tab is
 *  visible, and never under reduced motion or while motion is paused: the poster, or the frame it stopped on, shows. */
export function mountFilm(video, { margin = '200px' } = {}) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const paused = () => document.documentElement.hasAttribute('data-motion-paused');
  let onScreen = false;
  function sync() {
    if (onScreen && !document.hidden && !paused() && !reduced.matches) video.play().catch(() => {}); // refused (data saver, low power): the poster stays
    else video.pause();
  }
  const near = new IntersectionObserver(([e]) => { if (e.isIntersecting && !reduced.matches && video.preload === 'none') video.preload = 'metadata'; }, { rootMargin: margin });
  const seen = new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; sync(); });
  const attrs = new MutationObserver(sync);
  near.observe(video);
  seen.observe(video);
  attrs.observe(document.documentElement, { attributes: true, attributeFilter: ['data-motion-paused'] });
  document.addEventListener('visibilitychange', sync);
  reduced.addEventListener('change', sync);
  return {
    destroy() {
      near.disconnect(); seen.disconnect(); attrs.disconnect();
      document.removeEventListener('visibilitychange', sync);
      reduced.removeEventListener('change', sync);
      video.pause();
    },
  };
}

/** Wire the pause control: <button data-motion-toggle aria-pressed="false">Pause motion</button>.
 *  Scenes and films mounted above stop by themselves; CSS stops the animations:
 *    [data-motion-paused] * { animation-play-state: paused !important; }  */
export function motionToggle(button) {
  button.addEventListener('click', () => {
    const paused = document.documentElement.toggleAttribute('data-motion-paused');
    button.setAttribute('aria-pressed', String(paused));
  });
}
