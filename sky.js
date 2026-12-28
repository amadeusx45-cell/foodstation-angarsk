// Subtle moving glints over the photographic night sky.
(() => {
  const canvas = document.getElementById('starfield');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let seed = 7241, width = 0, height = 0, frame = 0, last = 0;
  const rand = () => ((seed = seed * 16807 % 2147483647) - 1) / 2147483646;
  const period = 5600;
  const stars = Array.from({length: 360}, () => ({
    x: rand(), y: rand() * period, r: .35 + rand() ** 3 * .8, phase: rand() * 6.28
  }));
  function resize() {
    width = innerWidth; height = innerHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw(0);
  }
  function draw(time) {
    const t = reduced.matches ? 0 : time / 1000;
    ctx.clearRect(0, 0, width, height);
    for (const s of stars) {
      const y = ((s.y - scrollY * .78 + height + period) % period) - height;
      if (y < 0 || y > height) continue;
      const x = s.x * width + Math.sin(t * .10 + s.phase) * 2;
      const alpha = .20 + .15 * Math.sin(t * .65 + s.phase);
      ctx.fillStyle = 'rgba(220,230,255,' + alpha + ')';
      ctx.beginPath(); ctx.arc(x, y, s.r, 0, Math.PI * 2); ctx.fill();
    }
  }
  function tick(time) {
    if (time - last > 50) { draw(time); last = time; }
    if (!document.hidden && !reduced.matches) frame = requestAnimationFrame(tick);
  }
  function start() {
    cancelAnimationFrame(frame);
    if (!document.hidden && !reduced.matches) frame = requestAnimationFrame(tick);
    else draw(0);
  }
  addEventListener('resize', resize);
  addEventListener('scroll', () => { if (reduced.matches) draw(0); }, {passive:true});
  document.addEventListener('visibilitychange', start);
  reduced.addEventListener('change', start);
  resize(); start();
})();
