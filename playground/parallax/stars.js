'use strict';

(() => {
  const canvas = document.getElementById('sky');
  const ctx = canvas.getContext('2d');
  const control = document.getElementById('motion');
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  let moving = !media.matches;
  let stars, w, h, previous, frame, time = 0;

  function paint() {
    ctx.clearRect(0, 0, w, h);
    for (const star of stars) {
      const {x, y, r, phase, color} = star;
      const speed = r * r * 3.1;
      const px = ((x + time * speed) % (w + 10)) - 5;
      const py = ((y + time * speed * 0.18) % (h + 10)) - 5;
      ctx.fillStyle = color;
      ctx.globalAlpha = 0.52 + 0.26 * Math.sin(phase + time * 0.65);
      ctx.beginPath();
      ctx.arc(px, py, r, 0, Math.PI * 2);
      ctx.fill();
      if (r > 1.25) {
        ctx.globalAlpha *= 0.35;
        ctx.fillRect(px - 4, py - 0.4, 8, 0.8);
        ctx.fillRect(px - 0.4, py - 4, 0.8, 8);
      }
    }
  }
  function resize() {
    w = innerWidth;
    h = innerHeight;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = w * ratio;
    canvas.height = h * ratio;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    stars = Array.from({length:Math.min(1900, Math.ceil(w * h / 820))}, () => ({
      x: Math.random() * (w + 10), y: Math.random() * (h + 10),
      r: 0.32 + Math.random() ** 4 * 1.12, phase: Math.random() * 6.28,
      color: ['#fff','#cee4ff','#9cc5fc','#faf5e9'][Math.floor(Math.random()*4)]
    }));
    paint();
  }
  function tick(now) {
    if (now - previous >= 32) {
      time += Math.min(now - previous, 100) / 1000;
      previous = now;
      paint();
    }
    frame = requestAnimationFrame(tick);
  }
  function update() {
    cancelAnimationFrame(frame);
    control.textContent = moving ? 'Pause stars' : 'Move stars';
    if (moving && !document.hidden) {
      previous = performance.now();
      frame = requestAnimationFrame(tick);
    }
  }
  control.onclick = () => { moving = !moving; update(); };
  media.addEventListener('change', () => { moving = !media.matches; update(); });
  document.addEventListener('visibilitychange', update);
  addEventListener('resize', resize);
  resize();
  update();
})();
