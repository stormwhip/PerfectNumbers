"use strict";

const $ = id => document.getElementById(id);
const fmt = new Intl.NumberFormat("zh-CN").format;
const timeZone = "Asia/Shanghai";
const fullDate = new Intl.DateTimeFormat("zh-CN", {
  timeZone, month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23"
}).format;
const dayDate = new Intl.DateTimeFormat("zh-CN", {timeZone, month: "2-digit", day: "2-digit"}).format;
const timeDate = new Intl.DateTimeFormat("zh-CN", {
  timeZone, hour: "2-digit", minute: "2-digit", hourCycle: "h23"
}).format;
const modelColors = {"GPT 6.2 Astra": "#2947a9", "Gemini 4 Neon": "#396954", Claude: "#a85236", Human: "#946c3c", "多个模型共同证明": "#765681", "待核实": "#858780"};
const day = 86_400_000;
const pageSize = 15;
let data, selectedKey, days = 0, page = 0;

function el(tag, text = "", cls = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function link(text, href) {
  const node = el("a", text);
  node.href = href;
  return node;
}

function svg(tag, attributes = {}, text = "") {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  node.textContent = text;
  return node;
}

function segment(amount, total) {
  const node = el("span");
  node.style.width = 100 * amount / Math.max(1, total) + "%";
  return node;
}

function percent(part, total) {
  return (100 * part / total).toFixed(2) + "%";
}

function overview() {
  const status = $("project-status");
  status.textContent = {
    PROVED: "全局下界已证明",
    INCOMPLETE_FRONTIER: "全局下界仍待证明"
  }[data.status] || data.status;
  status.classList.toggle("complete", data.status === "PROVED");
  $("snapshot").replaceChildren(fullDate(new Date(data.source.timestamp)) + " UTC+8 · ",
    link(data.source.sha.slice(0, 8), data.source.url));
  $("ledger").href = data.ledgerUrl;
  $("source").href = data.source.url;
  const metrics = [
    ["闭合规范分片", fmt(data.closed)],
    ["开放规范分片", fmt(data.open), "open-value"],
    ["不同开放键", fmt(data.keys), "open-value"],
    ["分片闭合率", percent(data.closed, data.total)]
  ];
  $("metrics").replaceChildren(...metrics.map(([label, value, cls], index) => {
    const node = el("dl", "", "metric");
    const metric = el("dd", value, cls);
    if (index === 0) metric.append(el("span", " / " + fmt(data.total), "denominator"));
    node.append(el("dt", label), metric);
    return node;
  }));
  $("completion").replaceChildren(segment(data.closed, data.total), segment(data.open, data.total));
  $("completion").setAttribute("aria-hidden", "true");
}

// Cubic Hermite interpolation. Zero or reversing secants get a zero tangent.
// The tangent bounds keep each segment inside the interval of its two observations.
function smoothPath(points) {
  if (!points.length) return "";
  const slope = points.slice(1).map(([x, y], i) => {
    const dx = x - points[i][0];
    return dx ? (y - points[i][1]) / dx : 0;
  });
  const tangent = points.map((_, i) => {
    if (!i) return slope[0] || 0;
    if (i === points.length - 1) return slope[i - 1] || 0;
    const a = slope[i - 1], b = slope[i];
    return a * b > 0 ? Math.sign(a) * Math.min(Math.abs(a), Math.abs(b)) : 0;
  });
  let path = "M" + points[0].join(",");
  points.slice(1).forEach(([x, y], i) => {
    const [x0, y0] = points[i];
    const h = (x - x0) / 3;
    path += " C" + [x0 + h, y0 + tangent[i] * h, x - h, y - tangent[i + 1] * h, x, y].join(",");
  });
  return path;
}

function range() {
  const all = data.history.map(row => ({...row, time: Date.parse(row.timestamp)}));
  const end = Math.max(all.at(-1).time, Date.parse(data.source.timestamp));
  const start = Math.max(all[0].time, days ? end - days * day : all[0].time);
  const actual = all.filter(row => row.time >= start);
  const prior = all.findLast(row => row.time < start);
  const points = prior ? [{...prior, time: start}, ...actual] : [...actual];
  if (points.at(-1).time < end) points.push({...points.at(-1), time: end});
  const pulses = all.slice(1).filter(row => row.time >= start).map(row => {
    const preceding = all[all.indexOf(row) - 1];
    return {...row, delta: row.closed - preceding.closed};
  }).filter(row => row.delta);
  return {start, end, points, actual, pulses};
}

function axes(container, limits, opts = {}) {
  const w = container.clientWidth, h = container.clientHeight;
  if (!w || !h) return null;
  const left = w < 370 ? 41 : 51, right = w - 12;
  const top = 14, bottom = h - 27;
  const x = time => left + (right - left) * (time - limits.start) / Math.max(1, limits.end - limits.start);
  const chart = svg("svg", {width: w, height: h, "aria-label": opts.label || "主线里程碑"});
  const tip = el("div", "", "chart-tip");
  tip.hidden = true;
  container.replaceChildren(chart, tip);
  const labels = w < 420 ? 3 : 5;
  const format = days === 1 ? timeDate : dayDate;
  for (let i = 0; i < labels; i++) {
    const t = limits.start + (limits.end - limits.start) * i / (labels - 1);
    chart.append(svg("text", {
      x: x(t), y: h - 7, class: "axis-text",
      "text-anchor": !i ? "start" : i === labels - 1 ? "end" : "middle"
    }, format(new Date(t))));
  }
  return {w, chart, tip, x, left, right, top, bottom};
}

function axisLine(graph, y, value) {
  graph.chart.append(svg("line", {x1: graph.left, x2: graph.right, y1: y, y2: y, class: "gridline"}),
    svg("text", {x: graph.left - 7, y: y + 4, class: "axis-text", "text-anchor": "end"}, fmt(value)));
}

function point(graph, x, y, label, radius = 3.6) {
  graph.chart.append(svg("circle", {cx: x, cy: y, r: radius, class: "chart-point"}));
  const target = svg("circle", {cx: x, cy: y, r: 8, tabindex: 0, class: "point-target", "aria-label": label, role: "img"});
  const show = () => {
    graph.tip.textContent = label;
    graph.tip.hidden = false;
    graph.tip.style.left = Math.max(0, Math.min(x - graph.tip.offsetWidth / 2, graph.w - graph.tip.offsetWidth)) + "px";
  };
  const hide = () => { graph.tip.hidden = true; };
  for (const event of ["pointerenter", "focus", "click"]) target.addEventListener(event, show);
  for (const event of ["pointerleave", "blur"]) target.addEventListener(event, hide);
  target.addEventListener("keydown", event => { if (event.key === "Escape") hide(); });
  graph.chart.append(target);
}

function trajectory(id, limits, remaining) {
  const graph = axes($(id), limits, {label: remaining ? "开放分片对数趋势" : "闭合分片累计趋势"});
  if (!graph) return;
  graph.chart.style.color = remaining ? "var(--open)" : "var(--closed)";
  const count = row => remaining ? data.total - row.closed : row.closed;
  const vals = limits.points.map(count);
  const transform = remaining ? Math.log1p : (!days ? value => value <= 3000 ? value : 3000 + 20 * (value - 3000) : value => value);
  const tickSet = remaining ? [0, 3, 10, 30, 100, 300, 1000, 3000] : [];
  const minimum = Math.min(...vals), maximum = Math.max(...vals);
  let low, high;
  if (remaining) {
    low = days ? (tickSet.findLast(v => v <= minimum) ?? 0) : 0;
    high = tickSet.find(v => v >= maximum && v > low) ?? Math.max(maximum, low + 1);
  } else if (!days && maximum > 3000) {
    low = Math.floor(minimum / 500) * 500;
    high = data.total;
    for (const value of [1500, 2000, 2500, 3000, 3020, 3040, 3060, 3072])
      if (value >= low && value <= high) tickSet.push(value);
  } else {
    const step = (maximum - minimum > 100) ? 400 : (maximum - minimum > 15 ? 10 : 5);
    low = Math.floor(minimum / step) * step;
    high = Math.ceil(maximum / step) * step;
    if (high === low) low -= step;
    for (let val = low; val <= high; val += step) tickSet.push(val);
  }
  const y = v => graph.bottom - (graph.bottom - graph.top) * (transform(v) - transform(low)) / (transform(high) - transform(low));
  for (const tick of tickSet.filter(v => v >= low && v <= high)) axisLine(graph, y(tick), tick);
  const coordinates = limits.points.map(row => [graph.x(row.time), y(count(row))]);
  const path = smoothPath(coordinates);
  if (!remaining && coordinates.length > 1) {
    const base = graph.bottom;
    graph.chart.append(svg("path", {d: path + " L" + coordinates.at(-1)[0] + "," + base +
      " L" + coordinates[0][0] + "," + base + " Z", class: "chart-area"}));
  }
  graph.chart.append(svg("path", {d: path, class: "chart-line"}));
  for (const row of limits.actual) point(graph, graph.x(row.time), y(count(row)),
    fullDate(new Date(row.time)) + " · " + fmt(count(row)) + " 片", remaining ? 3.2 : 3.8);
}

function rhythm(limits) {
  const graph = axes($("rhythm-plot"), limits, {label: "里程碑闭合净增量"});
  if (!graph) return;
  const max = Math.max(1, ...limits.pulses.map(row => Math.abs(row.delta)));
  const hasNegative = limits.pulses.some(row => row.delta < 0);
  const base = hasNegative ? (graph.bottom + graph.top) / 2 : graph.bottom;
  axisLine(graph, base, 0);
  graph.chart.style.color = "var(--closed)";
  for (const row of limits.pulses) {
    const x = graph.x(row.time);
    const y = base - row.delta / max * (base - graph.top);
    graph.chart.append(svg("line", {x1: x, x2: x, y1: base, y2: y, class: "chart-line"}));
    point(graph, x, y, fullDate(new Date(row.time)) + " · " + (row.delta > 0 ? "+" : "") + fmt(row.delta) + " 片", 3);
  }
  if (!limits.pulses.length) graph.chart.append(svg("text", {x: graph.left + 9, y: 34, class: "axis-text"}, "区间内无闭片净增量"));
}

function drawHistory() {
  if (!data) return;
  const limits = range();
  $("trend-summary").textContent = fmt(data.closed) + " / " + fmt(data.total);
  trajectory("closed-plot", limits, false);
  trajectory("open-plot", limits, true);
  rhythm(limits);
  $("milestones").replaceChildren(...limits.actual.slice().reverse().map(row => {
    const li = el("li", fullDate(new Date(row.time)) + " · " + fmt(row.closed) + " 片 · ");
    li.append(link(row.label || row.title, row.url));
    return li;
  }));
}

const keyString = row => row.root + ":" + row.exponent;
const seriesKey = row => row.key.join(":");
const bench = row => row.samples.at(-1);

function sparkline(samples) {
  const dates = samples.map(sample => Date.parse(sample.timestamp));
  const values = samples.map(sample => sample.value);
  const min = Math.min(...values), max = Math.max(...values);
  const timeSpan = dates.at(-1) - dates[0];
  const coords = samples.map((sample, i) => [
    5 + 150 * (timeSpan ? (dates[i] - dates[0]) / timeSpan : i / (samples.length - 1)),
    28 - 22 * (sample.value - min) / (max - min || 1)
  ]);
  const plot = svg("svg", {width: 160, height: 34, class: "scope-trend", role: "img", "aria-label":
    samples.map(sample => fullDate(new Date(sample.timestamp)) + "：" + sample.value).join("，")});
  plot.append(svg("path", {d: "M" + coords.map(pair => pair.join(",")).join(" L"), class: "chart-line"}));
  coords.forEach(([cx, cy], i) => {
    const circle = svg("circle", {cx, cy, r: 3.2, class: "chart-point"});
    circle.append(svg("title", {}, fullDate(new Date(samples[i].timestamp)) + " · " + fmt(samples[i].value)));
    plot.append(circle);
  });
  return plot;
}

function scopeSummary(row) {
  const node = el("div", "", "scope");
  const sample = bench(row);
  const top = el("div", "", "scope-top");
  top.append(el("span", row.label), el("strong", "剩余 " + fmt(sample.value) + " " + row.unit));
  node.append(top, el("p", row.scope, "note"));
  if (row.total) {
    const label = "已排除 " + fmt(row.total - sample.value) + " / " + fmt(row.total) + " · " +
      percent(row.total - sample.value, row.total);
    const bar = el("div", "", "scope-bar");
    bar.setAttribute("aria-hidden", "true");
    bar.append(segment(row.total - sample.value, row.total), segment(sample.value, row.total));
    node.append(bar, el("p", label, "note"));
  }
  if (row.samples.length > 1) {
    node.append(sparkline(row.samples), el("p", row.samples.map(point => fmt(point.value)).join(" → "), "note"));
  }
  node.append(el("p", row.method, "note"));
  if (row.task) node.append(el("p", row.task, "note"));
  const links = el("div", "", "scope-links");
  links.append(link("最新记录 · " + fullDate(new Date(sample.timestamp)), sample.evidence));
  if (row.proofUrl) links.append(link("证明与复验", row.proofUrl));
  node.append(links);
  return node;
}

function showKey(id) {
  selectedKey = id;
  for (const button of $("key-matrix").querySelectorAll("button")) {
    button.setAttribute("aria-pressed", String(button.dataset.key === id));
  }
  const row = data.frontier.find(row => keyString(row) === id);
  const detail = $("key-detail");
  if (!row) {
    detail.replaceChildren(el("p", "当前主线无开放键。", "note"));
    return;
  }
  const header = el("div", "", "key-heading");
  header.append(el("h3", "(" + row.root + ", " + row.exponent + ")"), el("span", "开放精确键", "note"));
  const shards = el("p", row.shards.join(" · "), "key-shards");
  const scopes = data.series.filter(item => seriesKey(item) === id);
  detail.replaceChildren(header, shards, ...(scopes.length ? scopes.map(scopeSummary) :
    [el("p", "暂未登记可比较的内部计数。", "note"), link("查看主线逐片余集", data.ledgerUrl)]));
}

function renderFrontier() {
  $("frontier-count").textContent = fmt(data.keys) + " 个开放键 · " + fmt(data.open) + " 个开放分片";
  const tracked = new Set(data.series.map(seriesKey));
  const roots = data.roots.filter(row => row.keys);
  $("key-matrix").replaceChildren(...roots.map(({root}) => {
    const line = el("div", "", "key-row");
    const cells = el("div", "", "key-cells");
    for (const row of data.frontier.filter(row => row.root === root)) {
      const id = keyString(row);
      const button = el("button", fmt(row.exponent), tracked.has(id) ? "has-record" : "");
      button.type = "button";
      button.dataset.key = id;
      button.setAttribute("aria-label", "开放键 (" + row.root + ", " + row.exponent + ")" +
        (tracked.has(id) ? "，有内部量化记录" : ""));
      button.addEventListener("click", () => showKey(id));
      cells.append(button);
    }
    line.append(el("span", "p = " + root), cells);
    return line;
  }));
  showKey(data.frontier.some(row => keyString(row) === selectedKey) ? selectedKey :
    (tracked.has("7:12") ? "7:12" : tracked.values().next().value || (data.frontier[0] && keyString(data.frontier[0]))));
  const scopes = data.series.slice().sort((a, b) => bench(b).value - bench(a).value);
  $("scale-details").hidden = !scopes.length;
  const max = Math.max(1, ...scopes.map(row => bench(row).value));
  $("scope-scale").replaceChildren(
    el("p", "位置按 log(1 + 余量) 缩放。每个点对应表中具名的条件域和计数单位。", "note"),
    ...scopes.map(row => {
      const value = bench(row).value;
      const item = el("div", "", "scale-row");
      const axis = el("div", "", "scale-axis");
      const dot = el("span");
      dot.style.setProperty("--x", 100 * Math.log1p(value) / Math.log1p(max) + "%");
      axis.setAttribute("aria-hidden", "true");
      axis.append(dot);
      item.append(el("span", "(" + row.key.join(", ") + ") · " + row.label), axis,
        el("strong", fmt(value) + " " + row.unit));
      return item;
    }));
}

function contributors() {
  const strip = $("contribution-strip");
  const list = $("model-list");
  strip.replaceChildren();
  list.replaceChildren();
  for (const {model, closed} of data.contributors) {
    const color = modelColors[model] || "var(--ink)";
    const portion = segment(closed, data.closed);
    portion.style.background = color;
    strip.append(portion);
    const row = el("div", "", "model-row");
    const name = el("strong", model, "model-name");
    name.style.setProperty("--mark", color);
    row.append(name, el("span", fmt(closed) + " 片"), el("span", percent(closed, data.closed)));
    list.append(row);
  }
  if (!data.contributors.length) list.append(el("p", "当前无独立闭片记录。", "note"));
}

function atlas() {
  const columns = 32, spacing = 8, size = 6;
  $("atlas-grid").replaceChildren(...data.roots.map(({root, total, open}) => {
    const group = el("button", "", "atlas-root");
    group.type = "button";
    group.setAttribute("aria-label", "规范根 " + root + "，" + open + " 片开放，共 " + total + " 片");
    const label = el("span", "", "atlas-label");
    label.append(el("strong", "p = " + root), el("span", fmt(open) + " / " + fmt(total) + " 开放"));
    const art = svg("svg", {viewBox: "0 0 " + columns * spacing + " " + Math.ceil(total / columns) * spacing, "aria-hidden": "true"});
    data.shards.filter(shard => shard.root === root).forEach((shard, i) => {
      art.append(svg("rect", {x: i % columns * spacing, y: Math.floor(i / columns) * spacing,
        width: size, height: size, class: shard.exponents.length ? "tile-open" : "tile-closed"}));
    });
    group.append(label, art);
    group.addEventListener("click", () => {
      $("shard-details").open = true;
      $("root").value = root;
      $("state").value = "";
      $("query").value = "";
      page = 0;
      renderTable();
      $("query").focus();
    });
    return group;
  }));
}

function renderTable() {
  if (!data) return;
  const query = $("query").value.trim().toUpperCase();
  const key = query.match(/^\(?\s*(\d+)\s*[:,，：^]\s*(\d+)\s*\)?$/);
  const root = $("root").value, state = $("state").value;
  const filtered = data.shards.filter(shard => {
    const open = shard.exponents.length > 0;
    if (root && Number(root) !== shard.root) return false;
    if (state && (state === "open") !== open) return false;
    if (key) return shard.root === Number(key[1]) && shard.exponents.includes(Number(key[2]));
    return shard.id.includes(query) || shard.exponents.some(e => String(e) === query);
  });
  if ($("difficulty-sort").value === "high") filtered.sort((a,b) => (b.difficulty?.low ?? -1) - (a.difficulty?.low ?? -1) || a.id.localeCompare(b.id));
  if ($("difficulty-sort").value === "low") filtered.sort((a,b) => (a.difficulty?.low ?? 101) - (b.difficulty?.low ?? 101) || a.id.localeCompare(b.id));
  const last = Math.max(0, Math.ceil(filtered.length / pageSize) - 1);
  page = Math.max(0, Math.min(page, last));
  const rows = filtered.slice(page * pageSize, (page + 1) * pageSize).map(shard => {
    const row = el("tr");
    row.append(el("td", shard.id), el("td", shard.root),
      el("td", shard.exponents.length ? "开放" : "闭合"), el("td", shard.exponents.join(" · ") || "—"));
    const d = shard.difficulty;
    if (!d) { row.append(el("td", "—")); return row; }
    const display = ([lo, hi]) => lo === hi ? String(lo) : lo + "–" + hi;
    const score = el("td", "", "difficulty-score");
    const label = d.low === d.high ? String(d.low) : d.low + "–" + d.high;
    const info = el("details", "", "rating-detail");
    info.append(el("summary", label));
    for (const [key, name] of [["B", "分支复杂度"], ["M", "方法缺口"], ["G", "尺寸差距"], ["E", "Euler 与供给难度"]])
      info.append(el("div", name + " " + display(d.dimensions[key]) + " / 10" + (d.reasons ? " · " + d.reasons[key] : "")));
    info.append(el("div", "剩余键 " + d.keys + " · 附加 " + d.keyTerm));
    info.append(el("div", d.status === "direct_size" ? "依据：直接尺寸矛盾" : d.status === "direct_forbidden" ? "依据：直接禁素矛盾" : d.status === "partial_size" ? "尺寸下界已验证，其余维度待评" : d.status === "reviewed" ? "单次估计 · " + d.reviewer : "尚待逐项评审"));
    if (d.evidence) info.append(link("评分依据", d.evidence));
    for (const url of d.additionalEvidence || []) info.append(el("span", " · "), link("补充依据", url));
    score.append(info);
    row.append(score);
    return row;
  });
  if (!rows.length) {
    const row = el("tr"), cell = el("td", "没有符合条件的分片");
    cell.colSpan = 5;
    row.append(cell);
    rows.push(row);
  }
  $("shard-rows").replaceChildren(...rows);
  $("table-count").textContent = "共 " + fmt(filtered.length) + " 片 · 第 " + (page + 1) + " / " + (last + 1) + " 页";
  $("prev").disabled = page === 0;
  $("next").disabled = page === last;
}

let refreshPending = false;
async function refresh() {
  if (refreshPending) return;
  refreshPending = true;
  try {
    const response = await fetch("data.json", {cache: "no-store"});
    if (!response.ok) throw new Error("HTTP " + response.status);
    const update = await response.json();
    if (!update.source?.sha || !update.history?.length || !Array.isArray(update.frontier)) throw new Error("Invalid snapshot");
    $("notice").hidden = true;
    if (data?.source.sha === update.source.sha) return;
    data = update;
    const root = $("root").value;
    $("root").replaceChildren(new Option("全部", ""), ...data.roots.map(row => new Option(row.root, row.root)));
    $("root").value = root;
    for (const id of ["dashboard", "metrics", "completion"]) $(id).hidden = false;
    overview();
    renderFrontier();
    contributors();
    atlas();
    renderTable();
    drawHistory();
  } catch (error) {
    $("notice").hidden = false;
    $("notice").textContent = data ? "刷新失败，当前显示上次读取的主线快照。" : "主线快照暂不可用，请刷新页面。";
    if (!data) $("project-status").textContent = "账本暂不可用";
    console.error(error);
  } finally {
    refreshPending = false;
  }
}

for (const id of ["query", "root", "state", "difficulty-sort"]) $(id).addEventListener("input", () => { page = 0; renderTable(); });
$("prev").addEventListener("click", () => { page--; renderTable(); });
$("next").addEventListener("click", () => { page++; renderTable(); });
$("ranges").addEventListener("click", event => {
  if (!event.target.matches("button")) return;
  days = Number(event.target.dataset.days);
  for (const button of $("ranges").querySelectorAll("button")) button.setAttribute("aria-pressed", String(button === event.target));
  drawHistory();
});
const observer = new ResizeObserver(drawHistory);
observer.observe($("closed-plot"));
observer.observe($("open-plot"));
document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
setInterval(() => { if (!document.hidden) refresh(); }, 60_000);
refresh();
