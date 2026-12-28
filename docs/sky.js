// Subtle moving glints over the photographic night sky.
(() => {
  const canvas = document.getElementById('starfield');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let seed = 7241, width = 0, height = 0, frame = 0;
  const rand = () => ((seed = seed * 16807 % 2147483647) - 1) / 2147483646;
  const period = 5600;
  const stars = Array.from({length: 360}, () => ({
    x: rand(), y: rand() * period, r: .35 + rand() ** 3 * .8, phase: rand() * 6.28
  }));
  // Twelve meteors take turns appearing once per second.
  const meteors = Array.from({length: 12}, (_, i) => ({
    delay: i, x: rand(), drift: .42 + rand() * .38, size: .75 + rand() * .45,
    bend: (rand() - .5) * .10
  }));
  function drawMeteors(t) {
    if (reduced.matches) return;
    for (let i = 0; i < meteors.length; i++) {
      const m = meteors[i];
      const age = ((t - m.delay) % 12 + 12) % 12;
      if (age > 2.7) continue;
      const p = age / 2.7;
      const cycle = Math.floor((t - m.delay) / 12);
      const x0 = ((m.x + cycle * .381966) % 1 + 1) % 1;
      const travelX = (height + 90) * m.drift;
      const x = x0 * (width + travelX) - travelX + travelX * p;
      const y = -45 + p * (height + 90);
      const alpha = Math.min(1, p * 7, (1 - p) * 6) * .48;
      const length = Math.min(width < 600 ? 190 : 360, height * .30) * m.size;
      const direction = Math.atan2(1, m.drift);
      const dx = Math.cos(direction) * length, dy = Math.sin(direction) * length;
      const tx = x - dx, ty = y - dy;
      const cx = x - dx * .5 + dy * m.bend, cy = y - dy * .5;
      const trail = ctx.createLinearGradient(tx, ty, x, y);
      trail.addColorStop(0, 'rgba(93,143,255,0)');
      trail.addColorStop(.35, 'rgba(100,153,255,' + alpha * .16 + ')');
      trail.addColorStop(.76, 'rgba(155,200,255,' + alpha * .65 + ')');
      trail.addColorStop(1, 'rgba(255,248,220,' + alpha + ')');
      ctx.save();
      ctx.lineCap = 'round'; ctx.strokeStyle = trail;
      ctx.beginPath(); ctx.moveTo(tx, ty); ctx.quadraticCurveTo(cx, cy, x, y);
      for (const thickness of [5, 2, .8]) {
        ctx.globalAlpha = thickness === 5 ? .16 : thickness === 2 ? .38 : 1;
        ctx.lineWidth = thickness * m.size; ctx.stroke();
      }
      ctx.globalAlpha = 1;
      const radius = 6 * m.size;
      const halo = ctx.createRadialGradient(x, y, 0, x, y, radius);
      halo.addColorStop(0, 'rgba(255,255,235,' + alpha + ')');
      halo.addColorStop(.18, 'rgba(255,234,188,' + alpha * .9 + ')');
      halo.addColorStop(.48, 'rgba(151,190,255,' + alpha * .38 + ')');
      halo.addColorStop(1, 'rgba(110,160,255,0)');
      ctx.fillStyle = halo; ctx.beginPath(); ctx.arc(x, y, radius, 0, Math.PI * 2); ctx.fill();
      // Small embers along the fading curved tail.
      for (let j = 1; j <= 3; j++) {
        const q = j / 7, u = 1 - q;
        const sx = u*u*x + 2*u*q*cx + q*q*tx + Math.sin(t * 2 + j * 5 + i) * 3 * q;
        const sy = u*u*y + 2*u*q*cy + q*q*ty;
        ctx.fillStyle = 'rgba(190,215,255,' + alpha * (1-q) * .55 + ')';
        ctx.beginPath(); ctx.arc(sx, sy, (1-q) * .8 * m.size, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }
  }
  function resize() {
    width = innerWidth; height = innerHeight;
    const dpr = Math.min(devicePixelRatio || 1, innerWidth < 600 ? 1.5 : 2);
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
    drawMeteors(t);
  }
  function tick(time) {
    draw(time);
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
