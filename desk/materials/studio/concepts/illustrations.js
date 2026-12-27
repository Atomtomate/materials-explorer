/* Small, repeatable illustrations of visual cues. These draw on a 2D canvas,
 * independent of the scene engines, and never enter a design or render. */
globalThis.conceptIllustration = function illustrate(id, after) {
  'use strict';
  const canvas = document.createElement('canvas');
  const w = canvas.width = 1080, h = canvas.height = 486, water = 306;
  const g = canvas.getContext('2d');
  const on = key => after && id === key;
  let seed = 43;
  const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const stops = (gradient, colors) => {
    colors.forEach((c, i) => gradient.addColorStop(i / (colors.length - 1), c));
    return gradient;
  };
  function wash(y, bottom, ...colors) {
    g.fillStyle = stops(g.createLinearGradient(0, y, 0, bottom), colors);
    g.fillRect(0, y, w, bottom - y);
  }
  function oval(x, y, rx, ry, color) {
    g.fillStyle = color;
    g.beginPath();
    g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    g.fill();
  }
  function glow(x, y, r, ...colors) {
    return stops(g.createRadialGradient(x, y, 0, x, y, r), colors);
  }
  function polygon(color, points, ctx = g) {
    ctx.fillStyle = color;
    ctx.beginPath();
    for (const [x, y] of points) ctx.lineTo(x, y);
    ctx.closePath();
    ctx.fill();
  }
  function tree(x, bottom, size, color, ctx) {
    const points = [[x, bottom - size]];
    for (let i = 1; i <= 8; i++) {
      const y = bottom - size + size * i / 8;
      const r = size * i * (0.014 + rand() * 0.008);
      points.unshift([x - r, y], [x - r * 0.63, y - size / 26]);
      points.push([x + r * 0.63, y - size / 26], [x + r, y]);
    }
    polygon(color, points, ctx);
  }

  if (id === 'occlusion') {
    wash(0, 298, '#bacbc6', '#849a9b');
    wash(298, h, '#a3b6b5', '#d2dad0');
    if (after) {
      wash(191, 298, '#26383f00', '#26383f18', '#26383f80');
      wash(298, 362, '#26383f80', '#26383f18', '#26383f00');
    }
    const balls = [[400, 340, 140], [680, 340, 140], [540, 407, 86]];
    for (const [x, base, r] of balls) {
      if (after) {
        g.save();
        g.translate(x, base);
        g.scale(1, 0.26);
        oval(0, 0, r * 1.6, r * 1.6, glow(0, 0, r * 1.6, '#15212a', '#26383f6b', '#26383f18', '#26383f00'));
        g.restore();
      }
      oval(x, base - r, r, r, glow(x - r * 0.3, base - r * 1.56, r * 1.64,
        '#f6f1db', '#c4cdc1', '#849699', after ? '#3d525a' : '#697e81'));
      if (after && r === 140) {
        g.save();
        g.clip();
        oval(540, 200, r, r, glow(540, 200, r, '#17252c85', '#273c421c', '#273c4200'));
        oval(540, 330, 172, 172, glow(540, 330, 172, '#17252cb3', '#273c4285', '#273c4200'));
        g.restore();
      }
    }
    return canvas;
  }

  // A backlit sphere isolates the warm transition inside the silhouette.
  if (id === 'scattering') {
    wash(0, h, '#132331', '#45545a', '#b08a69');
    oval(627, 142, 390, 390, glow(627, 142, 390, '#fff5ce', '#f8aa6166', '#e4a95c00'));
    oval(515, 416, 402, 25, glow(515, 416, 402, '#171827', '#563f40a1', '#37243800'));
    const ball = g.createRadialGradient(471, 284, 12, 540, 242, 174);
    oval(540, 242, 174, 174, stops(ball, after ?
      ['#402430', '#723134', '#bf5234', '#fa9948', '#fff4af'] :
      ['#232334', '#262530', '#292831', '#353039', '#e8a465']));
    oval(619, 116, 22, 8, '#fffad880');
    return canvas;
  }

  // Interpolate a fixed lattice at several scales so each pair shares its terrain.
  const values = Array.from({length: 2048}, rand);
  function noise(x) {
    const i = Math.floor(x), t = x - i;
    return values[i] + (values[i + 1] - values[i]) * t * t * (3 - 2 * t);
  }
  const sunX = 695, sunY = id === 'ssr' ? (after ? -50 : 64) : 126;
  wash(0, water, '#274863', '#6b9096', '#e7aa7a', '#fbe5ad');
  oval(sunX, sunY, 350, 350, glow(sunX, sunY, 350, '#ffebae', '#ffbc6c66', '#eeb27800'));
  oval(sunX, sunY, 42, 42, '#fff4c4');
  if (id === 'rays' || on('clouds')) {
    for (let i = 0; i < 270; i++) {
      const x = rand() * w;
      const y = 44 + 75 * noise(x / 179) - rand() * 50;
      const r = 30 + rand() * 139;
      oval(x, y, r, r * 0.33, glow(x, y, r, '#31455698', '#43515a83', '#5e596100'));
      oval(x, y + r * 0.24, r * 0.8, 6, glow(x, y, r, '#ffd8a241', '#ffc79100'));
    }
  }
  for (let layer = 0; layer < 4; layer++) {
    const color = ['#907777', '#595e6a', '#324956', '#183541'][layer];
    const points = [[-1, water]];
    for (let x = 0; x <= w; x += 2) {
      let sum = 0;
      const octaves = id === 'noise' || id === 'terrain' ? (after ? 7 : 1) : 6;
      for (let k = 0; k < octaves; k++) {
        const sample = noise(210 * layer + x / 215 * (2 ** k) + 10 * k);
        sum += (on('terrain') ? 1 - Math.abs(2 * sample - 1) : sample) / (2 ** k);
      }
      const valley = Math.min(1, Math.abs(x - sunX) / 490);
      let y = 222 + layer * 34 - (40 + 75 * valley) * sum * (1 - layer * 0.13) + 59 * (1 - valley);
      y = Math.min(water, y);
      points.push([x, y]);
      if (layer === 3 && on('foliage') && y < water - 3 && noise(54 + x / 66) > 0.28)
        tree(x, y + 3, 10 + rand() * 58, color);
    }
    polygon(color, [...points, [w, water]]);
    wash(186 + layer * 30, water, '#f4b77a00', '#f4b77a24');
  }

  if (on('city')) {
    for (let x = 0; x < w; x += 19 + rand() * 14) {
      const width = 15 + Math.floor(rand() * 20);
      const center = Math.max(0, 1 - Math.abs(x - 730) / 205);
      const top = water - 19 - (47 + 127 * center + 40 * noise(x / 125)) * rand();
      g.fillStyle = '#132e39';
      g.fillRect(x, top, width, water - top);
      g.fillStyle = '#ad7960';
      g.fillRect(x, top, 3, water - top);
      g.fillStyle = '#ffd58c';
      for (let y = top + 6; y < water; y += 8)
        for (let u = x + 6; u < x + width - 2; u += 6)
          if (rand() > 0.55) g.fillRect(u, y, 3, 3);
    }
  }
  if (on('rays')) {
    g.globalCompositeOperation = 'screen';
    for (const slope of [-2.7, -2.35, -1.5, -0.75, 0.6, 1.7]) {
      const beam = stops(g.createLinearGradient(0, 108, 0, water), ['#fff8cd00', '#ffdf8f20', '#ffd78400']);
      for (let r = 9; r < 66; r += 8)
        polygon(beam, [[sunX, 90], [sunX + slope * 220 - r, 310], [sunX + slope * 220 + r, 310]]);
    }
    g.globalCompositeOperation = 'source-over';
  }
  // Keep the small ripples registered even if the second scene adds trees or clouds.
  seed = 92;
  wash(water, h, '#deab83', '#70868c', '#214555');
  if (id !== 'planar' || after) {
    // A mirrored strip drawing illustrates the result, including the screen-edge failure.
    g.globalAlpha = 0.78;
    for (let y = 0; y < h - water; y++) {
      const shift = (rand() - 0.5) * (on('ocean') ? 95 : 8) * (1 + y / 70);
      const srcY = Math.round(water - 1 - y * (id === 'ssr' ? 1.66 : 1));
      g.drawImage(canvas, 0, srcY, w, 1, shift, water + y, w, 1);
    }
    g.globalAlpha = 1;
  }
  for (let i = 0; i < 1100; i++) {
    const y = rand(), x = rand() * w, r = (2 + 23 * y) * rand();
    const glint = Math.abs(x - sunX) < rand() * 180 && !on('ssr') && id !== 'planar';
    const color = glint ? '#ffdd91bc' : '#a9cad339';
    if (on('ocean')) {
      polygon(color, [[x - r * 2, water + y * 180], [x, water + y * 172], [x + r, water + y * 181]]);
    } else oval(x, water + y * 180, r, 0.45 + y, color);
  }
  if (on('vapor')) {
    for (let i = 0; i < 110; i++) {
      const x = rand() * w, y = 298 - 38 * noise(x / 160) + 42 * rand();
      const radius = 30 + 118 * noise(65 + x / 75);
      g.save();
      g.translate(x, y);
      g.scale(1, 0.09 + rand() * 0.24);
      oval(0, 0, radius, radius, glow(0, 0, radius, '#ffeadb4a', '#b6dce829', '#a6cfe700'));
      g.restore();
    }
  }
  if (id === 'particles') {
    polygon('#d9e3e1', [[0, 373], [w, 340], [w, h], [0, h]]);
    polygon('#7298ad', [[0, 468], [685, 369], [773, 370], [154, h]]);
    polygon('#162837', [[460, 359], [713, 368], [790, 343], [766, 369], [667, 378]]);
    if (after) for (let i = 0; i < 1800; i++) {
      const t = rand(), size = rand() * 4 + 0.5;
      const x = 733 - t * (597 - size * 54) + rand() * 32;
      const y = 367 - (900 - size * 120) * t * (1 - t) * rand() - rand() * 38;
      oval(x, y, size, size, '#fffff4c9');
    }
  }
  if (id === 'blur') {
    const trees = document.createElement('canvas');
    trees.width = w;
    trees.height = h;
    const ctx = trees.getContext('2d');
    for (let i = 0; i < 21; i++) tree(rand() * w, h + 40, 90 + rand() * 220, '#0f2834', ctx);
    if (after) {
      g.globalAlpha = 0.09;
      for (let i = -36; i < 36; i += 2) g.drawImage(trees, i, 0);
      g.globalAlpha = 1;
    } else g.drawImage(trees, 0, 0);
  }
  if (id === 'anamorphic') {
    for (let i = 0; i < 27; i++) {
      const x = rand() * w, r = rand() * 17 + 5;
      oval(x, 355 + rand() * 150, after ? r * 0.7 : r, after ? r * 1.35 : r, '#ffcf7e94');
    }
    if (after) oval(sunX, sunY, 590, 4, glow(sunX, sunY, 590, '#eeffff', '#83dcffa1', '#5da5ff00'));
  }
  if (on('grade')) {
    g.globalCompositeOperation = 'overlay';
    wash(0, h, '#32608d', '#ff9531', '#274171');
  }
  return canvas;
};
