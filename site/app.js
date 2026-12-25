/* ============================================================================
   IONITY - FORMAT - site interactions
   - pointer-tracking 3D tilt on blocks ([data-tilt]) - mouse and touch
   - pointer spotlight (--mx/--my) on cards and section heads
   - glare sweep follows the pointer
   Everything degrades silently; reduced motion and coarse pointers respected.
   (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
   ========================================================================== */
(() => {
  'use strict';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(pointer:fine)').matches;
  const root = document.documentElement;
  const tilts = [...document.querySelectorAll('[data-tilt]')];
  const heads = [...document.querySelectorAll('.sec-head')];
  const cards = [...document.querySelectorAll('.card')];

  /* ---- reduced motion: nothing to do ------------------------------------------ */
  if (reduce || !tilts.length) return;

  const MAX = 7; // degrees

  /* ---- shared rAF loop --------------------------------------------------------- */
  let raf = 0, last = null, lastTarget = null, lastTilt = null;

  function point(ev) {
    last = ev; lastTarget = ev.target;
    if (raf) return;
    raf = requestAnimationFrame(tick);
  }

  function tick() {
    raf = 0;
    if (!last) return;

    /* spotlight + glare variables */
    const el = lastTarget && lastTarget.closest ? lastTarget.closest('.card') : null;
    if (el) {
      const r = el.getBoundingClientRect();
      el.style.setProperty('--mx', ((last.clientX - r.left) / r.width * 100).toFixed(1) + '%');
      el.style.setProperty('--my', ((last.clientY - r.top) / r.height * 100).toFixed(1) + '%');
    }
    const h = lastTarget && lastTarget.closest ? lastTarget.closest('.sec-head') : null;
    if (h) {
      const r = h.getBoundingClientRect();
      h.style.setProperty('--mx', ((last.clientX - r.left) / r.width * 100).toFixed(1) + '%');
      h.style.setProperty('--my', ((last.clientY - r.top) / r.height * 100).toFixed(1) + '%');
    }
  }

  /* ---- tilt --------------------------------------------------------------------- */
  if (fine) {
    document.addEventListener('pointermove', (ev) => {
      point(ev);
      const t = ev.target && ev.target.closest ? ev.target.closest('[data-tilt]') : null;
      if (t !== lastTilt) {
        if (lastTilt) { lastTilt.style.transform = ''; lastTilt.classList.remove('is-tilting'); }
        lastTilt = t;
        if (t) t.classList.add('is-tilting');
      }
      if (t) {
        const r = t.getBoundingClientRect();
        const px = (ev.clientX - r.left) / r.width - 0.5;
        const py = (ev.clientY - r.top) / r.height - 0.5;
        const rx = (-py * MAX).toFixed(2);
        const ry = (px * MAX).toFixed(2);
        t.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateZ(6px)`;
      }
    }, { passive: true });
    document.addEventListener('pointerleave', () => {
      if (lastTilt) { lastTilt.style.transform = ''; lastTilt.classList.remove('is-tilting'); lastTilt = null; }
    });
  }

  /* touch: coarse pointers get the same tilt while a finger drags on a block */
  if (!fine) {
    document.addEventListener('touchmove', (ev) => {
      const t = ev.target && ev.target.closest ? ev.target.closest('[data-tilt]') : null;
      if (!t || !ev.touches.length) return;
      const tc = ev.touches[0];
      const r = t.getBoundingClientRect();
      const px = (tc.clientX - r.left) / r.width - 0.5;
      const py = (tc.clientY - r.top) / r.height - 0.5;
      t.style.transform = `perspective(900px) rotateX(${(-py * MAX).toFixed(2)}deg) rotateY(${(px * MAX).toFixed(2)}deg)`;
    }, { passive: true });
    document.addEventListener('touchend', () => {
      tilts.forEach(t => { t.style.transform = ''; });
    }, { passive: true });
  }

  /* ---- pointer "glare" on section heads follows the mouse ----------------------- */
  if (fine) document.addEventListener('pointermove', point, { passive: true });
})();
