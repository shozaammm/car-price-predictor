const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
const svg = (tag, attrs, text) => { const n = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const k in attrs) n.setAttribute(k, attrs[k]); if (text) n.textContent = text; return n; };
const lakh = (v) => (v >= 100 ? `₹${(v / 100).toFixed(2)} Cr` : `₹${v.toFixed(1)} L`);
let cars, curve = [], points = [], request = 0, timer;

function fill(select, items, value) {
  select.replaceChildren(...items.map(([v, t]) => new Option(t, v)));
  if (value != null) select.value = value;
}

async function get(url) {
  const reply = await fetch(url);
  const data = await reply.json();
  if (!reply.ok) throw new Error(data.detail || reply.status);
  return data;
}
const fail = (e) => { $("error").hidden = false; $("error").textContent = `Couldn't get a price: ${e.message}. Check that the server is running.`; };

function pickBrand(model) {
  const models = cars[$("brand").value];
  const names = Object.keys(models).sort((a, b) => models[b].count - models[a].count);
  fill($("model"), names.map((m) => [m, `${m} (${models[m].count} listings)`]), model ?? names[0]);
  pickModel();
}
function pickModel() {
  fill($("variant"), cars[$("brand").value][$("model").value].variants.map((v, i) => [i, v]));
}

function photo(p) {
  $("photo").hidden = !p;
  if (!p || $("shot").getAttribute("src") === p.url) return;
  $("shot").classList.remove("in");
  $("shot").onload = () => $("shot").classList.add("in");
  $("shot").src = p.url;
  $("shot").alt = `${$("brand").value} ${$("model").value} ${p.code}`;
  const link = el("a", null, p.by);
  link.href = p.page;
  $("credit").replaceChildren(`${p.code ? `${p.code} generation. ` : ""}Photo: `, link, `, ${p.licence}`);
}

// Rolling digits, like an odometer.
function odometer(value) {
  const crore = value >= 100;
  const text = (crore ? value / 100 : value).toFixed(crore ? 2 : 1);
  const shape = text.replace(/\d/g, "0") + crore;
  const odo = $("odo");
  if (odo.dataset.shape !== shape) {
    odo.dataset.shape = shape;
    odo.replaceChildren(el("span", "sym", "₹"), ...[...text].map((c) => {
      if (c === ".") return el("span", null, ".");
      const digit = el("span", "digit"), reel = el("span", "reel");
      for (let i = 0; i <= 9; i++) reel.append(el("span", null, i));
      digit.append(reel);
      return digit;
    }), el("span", "unit", crore ? "crore" : "lakh"));
    odo.offsetHeight; // let the zeros paint first, so the first value rolls in
  }
  const digits = text.replace(".", "");
  odo.querySelectorAll(".reel").forEach((r, i) => { r.style.transitionDelay = `${i * 60}ms`; r.style.transform = `translateY(-${digits[i]}em)`; });
  odo.setAttribute("aria-label", `${text} ${crore ? "crore" : "lakh"} rupees`);
}

function drawCurve(age) {
  const top = Math.max(...curve.map((p) => p.price)) * 1.15;
  points = curve.map((p, i) => ({ ...p, x: 55 + (i * 725) / (curve.length - 1), y: 260 - (p.price / top) * 240 }));
  $("grid").replaceChildren(...[0, 1, 2, 3].flatMap((i) => {
    const y = 260 - i * 80;
    return [svg("line", { x1: 55, x2: 780, y1: y, y2: y }), svg("text", { x: 0, y: y + 5 }, lakh((top * i) / 3))];
  }), ...points.filter((p) => p.age % 2).map((p) => svg("text", { x: p.x, y: 290, "text-anchor": "middle" }, `${p.age} yr`)));
  const path = "M" + points.map((p) => `${p.x} ${p.y}`).join(" L");
  $("line").setAttribute("d", path);
  $("area").setAttribute("d", `${path} L780 260 L55 260 Z`);
  $("line").classList.remove("draw"); $("line").getBoundingClientRect(); $("line").classList.add("draw");
  point(age);
}
function point(age) {
  const p = points[age - 1];
  if (!p) return;
  $("dot").setAttribute("cx", p.x); $("dot").setAttribute("cy", p.y);
  $("cursor").setAttribute("x1", p.x); $("cursor").setAttribute("x2", p.x);
  $("tip").textContent = `${p.age} ${p.age === 1 ? "year" : "years"}: ${lakh(p.price)}`;
  $("tip").setAttribute("x", Math.min(p.x + 12, 640)); $("tip").setAttribute("y", Math.max(p.y - 16, 18));
}

async function update() {
  const id = ++request, age = +$("age").value;
  const query = new URLSearchParams({ brand: $("brand").value, model: $("model").value, variant: $("variant").value, age, km: $("km").value, seller: $("seller").value });
  try {
    const d = await get(`/api/price?${query}`);
    if (id !== request) return;
    $("error").hidden = true;
    $("carName").textContent = `${$("brand").value} ${$("model").value}, ${age} ${age === 1 ? "year" : "years"} old`;
    photo(d.photo);
    odometer(d.price);
    const max = d.high * 1.25, left = (100 * d.low) / max;
    $("bandFill").style.left = `${left}%`;
    $("bandFill").style.width = `${(100 * (d.high - d.low)) / max}%`;
    document.querySelector(".track").style.setProperty("--at", `${(100 * d.price) / max}%`);
    $("low").textContent = lakh(d.low); $("high").textContent = lakh(d.high);
    $("missText").textContent = `typical miss ±${Math.round(d.miss * 100)}%`;
    $("similar").textContent = (d.similar ? `Middle asking price of ${d.similar.listings} listed at this age: ${lakh(d.similar.median)}.` : "No listing of this model at this age, so the model is filling the gap.")
      + (d.listings < 25 ? ` Only ${d.listings} listings of this model: treat the estimate loosely.` : "");
    $("whatif").replaceChildren(...d.what_if.map((w) => {
      const li = el("li", null, w.label), flat = Math.abs(w.change) < 0.05;
      li.prepend(el("b", flat ? "" : w.change < 0 ? "down" : "up", flat ? "No change" : `${w.change > 0 ? "+" : "−"}${lakh(Math.abs(w.change))}`));
      return li;
    }));
    curve = d.curve;
    drawCurve(age);
  } catch (e) { fail(e); }
}

function scores(m) {
  const rows = [["Baseline, no AI", m.results.baseline], ["Ridge (straight line)", m.results.ridge], ["Gradient boosting", m.results.boosting], ["Boosting, unseen models", m.unseen_models.boosting]];
  const max = Math.max(...rows.map((r) => r[1].mape));
  $("scoreNote").textContent = `Average error on ${m.test_rows.toLocaleString("en-IN")} cars held back from training. Shorter is better.`;
  $("bars").replaceChildren(...rows.map(([name, r], i) => {
    const row = el("div", i === 2 ? "row best" : "row"), bar = el("div", "bar"), line = el("i");
    bar.append(line);
    row.append(el("span", null, name), bar, el("span", null, `${(r.mape * 100).toFixed(1)}% off`));
    line.dataset.w = `${(100 * r.mape) / max}%`;
    return row;
  }));
  new IntersectionObserver((seen, obs) => { if (seen[0].isIntersecting) { document.querySelectorAll(".bar i").forEach((i) => (i.style.width = i.dataset.w)); obs.disconnect(); } }).observe($("bars"));
}

function labels() {
  $("ageOut").textContent = `${$("age").value} years`;
  $("kmOut").textContent = `${(+$("km").value).toLocaleString("en-IN")} km`;
}

$("form").addEventListener("input", (e) => {
  if (e.target.id === "brand") pickBrand();
  if (e.target.id === "model") pickModel();
  labels();
  clearTimeout(timer);
  timer = setTimeout(update, 120);
});
$("form").addEventListener("submit", (e) => e.preventDefault());
$("chart").addEventListener("pointermove", (e) => {
  const box = $("chart").getBoundingClientRect(), x = ((e.clientX - box.left) * 800) / box.width;
  point(Math.min(curve.length, Math.max(1, Math.round(((x - 55) / 725) * (curve.length - 1)) + 1)));
});
$("chart").addEventListener("pointerleave", () => point(+$("age").value));

(async () => {
  try {
    const o = await get("/api/options");
    cars = o.cars;
    $("intro").textContent = `An estimate learned from ${o.metrics.rows.toLocaleString("en-IN")} used car listings in India.`;
    fill($("brand"), Object.keys(cars).sort().map((b) => [b, b]), "BMW" in cars ? "BMW" : null);
    fill($("seller"), o.sellers.map((s) => [s, s]), "Dealer");
    pickBrand("3" in cars[$("brand").value] ? "3" : null);
    labels(); scores(o.metrics); update();
  } catch (e) { fail(e); }
})();
