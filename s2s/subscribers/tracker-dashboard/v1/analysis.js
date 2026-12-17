// Tangential acceleration from two consecutive GPS speeds, at their midpoints.
// No device-to-world alignment is available on testbench.
const rad = Math.PI / 180;
function distance(a, b) {
  const h =
    Math.sin(((b.lat - a.lat) * rad) / 2) ** 2 +
    Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin(((b.lon - a.lon) * rad) / 2) ** 2;
  return 12742000 * Math.asin(Math.sqrt(Math.min(1, h)));
}
export function tracks(frame) {
  const view = frame.viewport ?? frame.section;
  const series = new Map();
  for (const row of frame.samples) {
    if (
      row.time > (view?.end ?? frame.at) ||
      row.time < (view?.start ?? frame.at - 20000) ||
      row.lat === undefined
    )
      continue;
    const points = series.get(row.stream) ?? [];
    series.set(row.stream, points);
    const prev = points.at(-1);
    if (!Number.isFinite(row.lat) || !Number.isFinite(row.lon)) {
      points.push(null);
      continue;
    }
    const dt = prev ? (row.time - prev.time) / 1000 : 0;
    const connected = prev && prev.segment === row.segment && dt > 0 && dt <= 6;
    const speed = connected ? distance(prev, row) / dt : undefined;
    const acceleration =
      connected && prev.speed !== undefined ? (2 * (speed - prev.speed)) / (dt + prev.dt) : undefined;
    const x = (row.lon + 180) / 360;
    const y =
      (1 - Math.asinh(Math.tan(Math.max(-85.05112878, Math.min(85.05112878, row.lat)) * rad)) / Math.PI) / 2;
    points.push({
      x,
      y,
      lat: row.lat,
      lon: row.lon,
      time: row.time,
      player: row.player,
      segment: row.segment,
      speed,
      dt,
      acceleration,
    });
  }
  return [...series.values()].filter((p) => p.some(Boolean));
}
const palette = ['#1760c9', '#00a894', '#ffb000', '#e33a22', '#931250'];
const tint = (value) =>
  value === undefined ? '#748497' : palette[[0.5, 1, 2, 4].filter((t) => Math.abs(value) >= t).length];
function node(tag, text) {
  const el = document.createElement(tag);
  if (text != null) el.textContent = text;
  return el;
}
function svg(name, attrs) {
  const n = document.createElementNS('http://www.w3.org/2000/svg', name);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  return n;
}
export function mount(host, context) {
  host.classList.add('card', 'trajectory-map');
  const map = node('div'),
    tiles = node('div'),
    title = node('strong', '進行方向の加速度'),
    legend = node('div'),
    list = node('div'),
    notice = node('small');
  const overlay = svg('svg', { 'aria-label': '選手の移動軌跡', role: 'img' });
  const copyright = node('a', '© OpenStreetMap contributors');
  copyright.href = 'https://www.openstreetmap.org/copyright';
  copyright.target = '_blank';
  copyright.rel = 'noopener noreferrer';
  map.className = 'map-window';
  legend.className = 'row';
  for (const [i, label] of ['0〜', '0.5〜', '1〜', '2〜', '4以上', '算出前'].entries()) {
    const item = node('span', label);
    item.style.borderBottom = '4px solid ' + (palette[i] ?? '#748497');
    legend.append(item);
  }
  map.append(tiles, overlay, copyright);
  const caption = node('small', '');
  host.append(title, caption, map, legend, list, notice);
  let latest,
    previous = '',
    projection = '',
    failed = false;
  const images = new Map();
  function draw(frame, resize = false) {
    latest = frame;
    const w = map.clientWidth,
      h = map.clientHeight;
    if (!w || !h) return;
    const rows = tracks(frame);
    const interval = frame.viewport ?? frame.section;
    const positions = rows.map((row) =>
      interval && (frame.at < interval.start || frame.at > interval.end)
        ? undefined
        : row.findLast((p) => p && p.time <= frame.at),
    );
    const valid = rows.flat().filter(Boolean);
    const key = JSON.stringify([
      w,
      h,
      !!interval,
      positions.map((p) => p?.time),
      frame.players.map((p) => p.key),
      rows.map((a) => a.map((p) => p && [p.time, p.segment, p.x, p.y])),
    ]);
    if (!resize && previous === key) return;
    previous = key;
    caption.textContent =
      (interval ? 'タイムラインの表示範囲' : '選択時刻までの20秒間') +
      ' · GPSから推定した加減速の大きさ（m/s²）';
    overlay.replaceChildren();
    list.replaceChildren();
    if (!valid.length) {
      tiles.replaceChildren();
      images.clear();
      projection = '';
      notice.textContent = frame.players.length
        ? 'この時刻付近には測位済みの記録がありません。'
        : '選手を選択してください。';
      return;
    }
    notice.textContent = failed
      ? '背景地図を取得できません。軌跡のみ表示しています。'
      : '線を選ぶとその時刻に移動します。番号は選手に対応します。';
    const wrap = (x) => x + Math.round(valid[0].x - x);
    const xs = valid.map((p) => wrap(p.x)),
      ys = valid.map((p) => p.y);
    const minX = Math.min(...xs),
      maxX = Math.max(...xs),
      minY = Math.min(...ys),
      maxY = Math.max(...ys);
    const z = Math.max(
      0,
      Math.min(
        18,
        Math.floor(
          Math.log2(Math.max(1, Math.min((w - 52) / (maxX - minX), (h - 52) / (maxY - minY))) / 256),
        ),
      ),
    );
    const size = 2 ** z,
      scale = size * 256;
    const left = Math.round((scale * (minX + maxX)) / 2 - w / 2),
      top = Math.round((scale * (minY + maxY)) / 2 - h / 2);
    const view = [z, left, top, w, h].join('/');
    if (view !== projection) {
      projection = view;
      const keep = new Set();
      for (let y = Math.max(0, Math.floor(top / 256)); y < Math.min(size, (top + h) / 256); y++) {
        for (let x = Math.floor(left / 256); x < (left + w) / 256; x++) {
          const id = [z, x, y].join('/');
          keep.add(id);
          if (!images.has(id)) {
            const image = node('img');
            image.alt = '';
            image.draggable = false;
            image.referrerPolicy = 'origin';
            image.onerror = () => {
              if (image.isConnected) {
                failed = true;
                notice.textContent = '背景地図を取得できません。軌跡のみ表示しています。';
              }
            };
            image.src =
              'https://tile.openstreetmap.org/' + z + '/' + (((x % size) + size) % size) + '/' + y + '.png';
            images.set(id, image);
            tiles.append(image);
          }
          const img = images.get(id);
          img.style.left = x * 256 - left + 'px';
          img.style.top = y * 256 - top + 'px';
        }
      }
      for (const [k, img] of images)
        if (!keep.has(k)) {
          img.remove();
          images.delete(k);
        }
    }
    const xy = (p) => [wrap(p.x) * scale - left, p.y * scale - top];
    const heads = [];
    for (const [index, row] of rows.entries()) {
      const last = positions[index];
      const i = frame.players.findIndex((p) => p.key === row.find(Boolean)?.player);
      if (i < 0) continue;
      const player = frame.players[i];
      for (let j = 1; j < row.length; j++) {
        const a = row[j - 1],
          b = row[j];
        if (!a || b?.speed === undefined) continue;
        const [x1, y1] = xy(a),
          [x2, y2] = xy(b);
        const attrs = { x1, y1, x2, y2, 'stroke-linecap': 'round' };
        overlay.append(svg('line', { ...attrs, stroke: '#172637', 'stroke-width': 8 }));
        const line = svg('line', { ...attrs, stroke: tint(b.acceleration), 'stroke-width': 5 });
        const label = svg('title', {});
        label.textContent =
          player.name +
          ' · ' +
          (b.acceleration === undefined ? '算出前' : b.acceleration.toFixed(2) + ' m/s²');
        line.append(label);
        line.addEventListener('click', () => context.seek(b.time));
        overlay.append(line);
      }
      if (!last || frame.at - last.time > 6000) {
        list.append(node('div', i + 1 + ' · ' + player.name + '　—'));
        continue;
      }
      const [x, y] = xy(last);
      const marker = svg('g', { transform: 'translate(' + x + ',' + y + ')' });
      const number = svg('text', { 'text-anchor': 'middle', y: 5 });
      number.textContent = String(i + 1);
      marker.append(
        svg('circle', { r: 13, fill: player.color || '#16334b', stroke: 'white', 'stroke-width': 3 }),
        number,
      );
      heads.push(marker);
      list.append(
        node(
          'div',
          i +
            1 +
            ' · ' +
            player.name +
            '　' +
            (last.acceleration === undefined ? '算出前' : last.acceleration.toFixed(2) + ' m/s²'),
        ),
      );
    }
    overlay.append(...heads);
  }
  const observer = new ResizeObserver(() => {
    if (latest) draw(latest, true);
  });
  observer.observe(map);
  const unsubscribe = context.subscribe(draw);
  return () => {
    unsubscribe();
    observer.disconnect();
    images.clear();
  };
}
