import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Arm = "binary" | "mean";
interface ArmCase { explanation: number[]; hits: number }
interface SeedCases { seed: number; targets: Record<string, Record<Arm, ArmCase>> }
interface HouseRule { first_node: number; last_node: number; size: number }

const PREFS_KEY = "pgm-explainer-syn1-inspector";
const ARM_LABEL: Record<Arm, string> = { binary: "Random 0/1 perturbation (released code)", mean: "Mean perturbation (paper, Section 3.1)" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function claimValue(data: StudyData, id: string, index: number): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c || c.display_values[index] === undefined) throw new Error(`claim ${id} value ${index} missing`);
  return c.display_values[index];
}

function houseOf(rule: HouseRule, t: number): number[] {
  const b = rule.first_node + rule.size * Math.floor((t - rule.first_node) / rule.size);
  return Array.from({ length: rule.size }, (_, i) => b + i);
}

const SVG_NS = "http://www.w3.org/2000/svg";
function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>): SVGElementTagNameMap[K] {
  const e = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

function renderChart(data: StudyData): void {
  const rows = [
    { label: "Paper, reported (released code setting)", value: claimValue(data, "C6", 1), cls: "dot-paper" },
    { label: "Ours, random 0/1 perturbation", value: claimValue(data, "C1", 3), cls: "dot-binary" },
    { label: "Ours, random explainer (control)", value: claimValue(data, "C3", 0), cls: "dot-control" },
    { label: "Ours, mean perturbation", value: claimValue(data, "C1", 4), cls: "dot-mean" },
  ];
  const host = $("#chart");
  host.replaceChildren();
  const list = document.createElement("ul");
  list.className = "dotplot";
  for (const r of rows) {
    const li = document.createElement("li");
    const name = document.createElement("span");
    name.className = "dot-label";
    name.textContent = r.label;
    const track = document.createElement("span");
    track.className = "dot-track";
    track.setAttribute("aria-hidden", "true");
    const dot = document.createElement("span");
    dot.className = `dot ${r.cls}`;
    dot.style.left = `${Number(r.value) * 100}%`;
    track.append(dot);
    const val = document.createElement("span");
    val.className = "dot-value";
    val.textContent = r.value;
    li.append(name, track, val);
    list.append(li);
  }
  const axis = document.createElement("p");
  axis.className = "dot-axis";
  axis.setAttribute("aria-hidden", "true");
  axis.innerHTML = "<span>0</span><span>1</span>";
  host.append(list, axis);
}

function houseGlyph(house: number[], named: Set<number>, target: number, arm: Arm): SVGSVGElement {
  // positions follow the motif drawing: roof apex, two eaves, two base corners
  const pos = [[60, 14], [24, 50], [96, 50], [24, 100], [96, 100]];
  const svg = el("svg", { viewBox: "0 0 120 120", class: `house house-${arm}`, "aria-hidden": "true", focusable: "false" });
  svg.append(el("path", { d: "M24 50 L60 14 L96 50 L96 100 L24 100 Z", class: "house-line" }));
  svg.append(el("path", { d: "M24 50 L96 50", class: "house-line" }));
  house.forEach((n, i) => {
    const [x, y] = pos[i];
    const found = named.has(n);
    svg.append(el("circle", { cx: x, cy: y, r: n === target ? 11 : 9, class: found ? "node-found" : "node-missed" }));
    const label = el("text", { x, y: y + 4, class: found ? "node-text-found" : "node-text-missed", "text-anchor": "middle" });
    label.textContent = String(n);
    svg.append(label);
  });
  return svg;
}

function start(): void {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  loadData().then(render).catch(() => {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    $("#example").textContent = "The saved example could not be loaded.";
    document.documentElement.classList.add("ready");
  });
}

let playback: Playback | undefined;

function render(data: StudyData): void {
  const cases = data.cases as SeedCases[];
  const rule = data.house_rule as HouseRule;
  if (!Array.isArray(cases) || !rule || typeof rule.first_node !== "number") throw new Error("unexpected data shape");
  const targets = Array.from({ length: rule.last_node - rule.first_node + 1 }, (_, i) => rule.first_node + i);
  const prefs = readPrefs(PREFS_KEY, { seed: cases[0].seed, target: targets[0] });
  let seedIdx = Math.max(0, cases.findIndex((c) => c.seed === prefs.seed));
  let target = targets.includes(Number(prefs.target)) ? Number(prefs.target) : targets[0];

  renderChart(data);

  const first = cases[0].targets[String(targets[0])];
  $("#example").textContent = `Saved example, seed ${cases[0].seed}, target node ${targets[0]}: random 0/1 perturbation named ${first.binary.hits} of ${rule.size} house nodes; mean perturbation named ${first.mean.hits} of ${rule.size}.`;

  const claimList = $("#claim-list");
  claimList.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const k = document.createElement("span");
    k.textContent = c.id;
    const v = document.createElement("span");
    v.textContent = c.text;
    li.append(k, v);
    return li;
  }));

  const seedRow = $("#seed-buttons");
  const select = $<HTMLSelectElement>("#target");
  select.replaceChildren(...targets.map((t) => {
    const o = document.createElement("option");
    o.value = String(t);
    o.textContent = `Node ${t} (house ${houseOf(rule, t)[0]} to ${houseOf(rule, t)[rule.size - 1]})`;
    return o;
  }));
  seedRow.replaceChildren(...cases.map((c, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.seed = String(c.seed);
    b.textContent = `Seed ${c.seed}`;
    b.addEventListener("click", () => { seedIdx = i; show(); });
    return b;
  }));

  function show(): void {
    const c = cases[seedIdx].targets[String(target)];
    const house = houseOf(rule, target);
    select.value = String(target);
    seedRow.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-pressed", String(i === seedIdx)));
    const cards = $("#cards");
    cards.replaceChildren(...(["binary", "mean"] as Arm[]).map((arm) => {
      const named = new Set(c[arm].explanation);
      const outside = c[arm].explanation.filter((n) => !house.includes(n));
      const card = document.createElement("article");
      card.className = `card card-${arm}`;
      const h = document.createElement("h3");
      h.textContent = ARM_LABEL[arm];
      const score = document.createElement("p");
      score.className = "score";
      score.textContent = `${c[arm].hits} of ${rule.size} house nodes named`;
      const nodes = document.createElement("p");
      nodes.className = "muted";
      nodes.innerHTML = `Explanation: <code>${c[arm].explanation.join(", ")}</code>`;
      const tray = document.createElement("p");
      tray.className = "tray";
      tray.textContent = outside.length ? `Named outside the house: ${outside.join(", ")}` : "Named outside the house: none";
      card.append(h, houseGlyph(house, named, target, arm), score, nodes, tray);
      return card;
    }));
    const diff = c.binary.hits - c.mean.hits;
    $("#result").textContent = `Seed ${cases[seedIdx].seed}, node ${target}: random 0/1 ${c.binary.hits} of ${rule.size}, mean ${c.mean.hits} of ${rule.size}, difference ${diff}.`;
    writePrefs(PREFS_KEY, { seed: cases[seedIdx].seed, target });
  }

  select.addEventListener("change", () => { target = Number(select.value); show(); });
  $("#next-diff").addEventListener("click", () => {
    const seed = cases[seedIdx].targets;
    const start = targets.indexOf(target);
    for (let k = 1; k <= targets.length; k++) {
      const t = targets[(start + k) % targets.length];
      if (seed[String(t)].binary.hits !== seed[String(t)].mean.hits) { target = t; break; }
    }
    show();
  });

  // walk the first node of each house, so a play-through visits every house once
  const houseStarts = targets.filter((t) => (t - rule.first_node) % rule.size === 0);
  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const playState = $("#playstate");
  playback = new Playback(houseStarts.length, 600, (i) => { target = houseStarts[i]; show(); }, (s) => {
    playState.textContent = s === "playing" ? "Playing, one house every 0.6 seconds" : s === "done" ? "Playback finished at the last house" : "Playback paused";
    pauseBtn.disabled = s !== "playing";
    playBtn.disabled = s === "playing";
  });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { playback!.jump(Math.max(0, houseStarts.indexOf(houseOf(rule, target)[0]))); playback!.play(); });
  pauseBtn.addEventListener("click", () => playback!.pause());

  $("#export").addEventListener("click", () => {
    const c = cases[seedIdx].targets[String(target)];
    const seed = cases[seedIdx].seed;
    downloadJson(`pgm-explainer-syn1-seed${seed}-node${target}.json`, {
      case: { seed, target, house_nodes: houseOf(rule, target), binary: c.binary, mean: c.mean },
      comparison: { binary_minus_mean_hits: c.binary.hits - c.mean.hits },
      source: data.source, source_sha256: data.source_sha256,
    }, data, ["C1", "C4", "C5", "C9"]);
  });

  show();
  app.hidden = false;
  app.setAttribute("data-ready", "");
  document.documentElement.classList.add("ready");
  status.setAttribute("aria-busy", "false");
  status.textContent = "Saved results loaded";
}

document.querySelector("#retry")!.addEventListener("click", () => start());
start();
