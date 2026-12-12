"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {delays, warmup, train, denominator, stimulus, pack, summarize} =
  require("./e5_delay_confirmation");
const {trainOnly, evaluate, archiveFit} = require("./e5_lag_selection");

const protocolCommit = "2e6d39e57f09061ab4495de6f5da0aef6371d5d3";
const copy = x => x;
const laws = [
  {name: "copy", gate: 128, persistence: 224, transform: copy},
  {name: "weak", gate: 32, persistence: 128, transform: copy},
  {name: "invert", gate: 128, persistence: 224, transform: x => 1 - x},
  {name: "xor", gate: 128, persistence: 224, transform: (x, previous) => x ^ previous},
  {name: "autonomous", gate: 0, persistence: 96, transform: copy},
];
const conditions = laws.flatMap(law => (law.gate ? [3, 2, 5, 6] : [null]).map(delay => ({law, delay})));

function response(law, bit, previous, roll) {
  if (roll < law.gate) return law.transform(bit, previous);
  if (roll < law.persistence) return previous;
  return roll & 1;
}

function makeBand(law, delay, own, rolls) {
  let previous = 0, interventions = 0;
  const delayAt = typeof delay === "function" ? delay : () => delay;
  const band = Uint8Array.from({length: rolls.length - warmup}, (_, t) => {
    const roll = rolls[t + warmup];
    const activeDelay = delayAt(t);
    const bit = activeDelay === null ? 0 : own[t + warmup - activeDelay];
    const changes = response(law, 0, previous, roll) !== response(law, 1, previous, roll);
    assert.equal(changes, roll < law.gate);
    interventions += Number(changes);
    previous = response(law, bit, previous, roll);
    return previous;
  });
  return {band, interventions};
}

function measureArm(band, emit, delay) {
  const selected = trainOnly(band, emit);
  const alteredBand = band.map((bit, t) => t >= train ? 1 - bit : bit);
  const alteredEmit = emit.map((bit, i) => i >= warmup + train ? 1 - bit : bit);
  assert.deepEqual(trainOnly(alteredBand, alteredEmit), selected);
  const sums = evaluate(band, emit, selected, selected.selected);
  const result = {training: archiveFit(selected), baseline: sums.baseline, selected: sums.selected};
  if (delay !== null) {
    const reference = trainOnly(band, emit, [delay]);
    assert.deepEqual(trainOnly(alteredBand, alteredEmit, [delay]), reference);
    const referenceSums = evaluate(band, emit, reference, 0, [delay]);
    assert.equal(referenceSums.baseline, sums.baseline);
    result.referenceTraining = archiveFit(reference, [delay]);
    result.reference = referenceSums.selected;
  }
  return result;
}

function metrics(entries, key) {
  const gain = arm => (arm.baseline - arm[key]) / denominator;
  const reactive = summarize(entries.map(({arms}) => gain(arms[0])));
  const replay = summarize(entries.map(({arms}) => gain(arms[1])));
  const contrast = summarize(entries.map(({arms}) => gain(arms[0]) - gain(arms[1])));
  const criteria = {reactive: reactive.mean >= 0.03, replay: Math.abs(replay.mean) <= 0.01,
    contrast: contrast.ci95[0] > 0};
  return {reactive, replay, contrast, criteria, pass: Object.values(criteria).every(Boolean)};
}

function summarizeCondition({law, delay}, entries) {
  const choices = [0, 1].map(arm =>
    delays.map(lag => entries.filter(e => e.arms[arm].training.lag === lag).length));
  const ties = [0, 1].map(arm => entries.filter(e => e.arms[arm].training.tied).length);
  const selected = metrics(entries, "selected");
  const exact = delay === null ? null : (choices[0][delays.indexOf(delay)] ?? 0);
  const result = {law: law.name, delay, exact, choices, ties, selected,
    interventions: entries.reduce((sum, e) => sum + e.interventions, 0)};
  if (delay === null) {
    const {mean, ci95} = selected.contrast;
    result.pass = Math.abs(mean) <= 0.01 && ci95[0] <= 0 && ci95[1] >= 0;
  } else {
    result.reference = metrics(entries, "reference");
    result.pass = selected.pass && (!delays.includes(delay) || exact >= 58);
  }
  return result;
}

function run() {
  const runs = [];
  for (let seed = 193; seed <= 256; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed);
    assert(!initial.includes(0));
    assert(own.some((bit, i) => bit !== other[i]));
    const entries = conditions.map(({law, delay}) => {
      const {band, interventions} = makeBand(law, delay, own, rolls);
      const replay = band.slice();
      const replayAt = (t, _bit) => replay[t];
      assert(band.every((y, t) => y === replayAt(t, 0) && y === replayAt(t, 1)));
      const arms = [measureArm(band, own, delay), measureArm(replay, other, delay)];
      assert.deepEqual(band, replay);
      assert.equal(arms[0].baseline, arms[1].baseline);
      assert.equal(arms[0].training.baselineError, arms[1].training.baselineError);
      const sha256 = createHash("sha256").update(band).digest("hex");
      return {tape: pack(band), sha256, interventions, arms};
    });
    runs.push({seed, initial, entries});
  }
  const summary = conditions.map((condition, i) => summarizeCondition(condition, runs.map(r => r.entries[i])));
  const controls = {pairs: runs.length * conditions.length, arms: 2 * runs.length * conditions.length};
  return {protocolCommit, node: process.version, delays, denominator, controls, summary, runs};
}

module.exports = {laws, makeBand};

if (require.main === module) {
  if (process.argv.length !== 3) {
    console.error("Usage: node experiments/e5_lag_robustness.js OUTPUT.json");
    process.exitCode = 2;
  } else {
    const result = run();
    writeFileSync(process.argv[2], JSON.stringify(result) + "\n");
    console.table(result.summary.map(({law, delay, exact, pass, selected, reference}) => ({
      law, delay, exact, pass, contrast: selected.contrast.mean, reference: reference?.contrast.mean,
    })));
  }
}
