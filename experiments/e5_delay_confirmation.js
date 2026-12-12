"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");

const protocolCommit = "94db5473bb8218fce0b0529afe9b0f9af9d57692";
const delays = [0, 1, 3, 7];
const warmup = 7, ticks = 512, train = 256;
const denominator = (ticks - train) * 255 ** 2;
const tCritical = 1.998340542520741; // Student's 97.5th percentile, 63 df.

function bytes(seed) {
  let state = seed;
  return () => {
    state ^= state << 13;
    state ^= state >>> 17;
    state ^= state << 5;
    return state >>> 24;
  };
}

function source(x, previous, roll) {
  return roll < 128 ? x : roll < 224 ? previous : roll & 1;
}

function stimulus(seed, length = ticks) {
  const initial = [
    (Math.imul(seed, 0x9e3779b9) ^ 0x11223344) >>> 0,
    (Math.imul(seed, 0x85ebca6b) ^ 0x55667788) >>> 0,
    (Math.imul(seed, 0xc2b2ae35) ^ 0x99aabbcc) >>> 0,
  ];
  const generators = initial.map(bytes);
  const [own, other, rolls] = generators.map(next =>
    Uint8Array.from({length: warmup + length}, () => next()));
  return {initial, own: own.map(x => x & 1), other: other.map(x => x & 1), rolls};
}

function responseTape(own, rolls, delay) {
  let previous = 0;
  return Uint8Array.from({length: ticks}, (_, t) => {
    previous = source(own[warmup + t - delay], previous, rolls[warmup + t]);
    return previous;
  });
}

function score(tape, emit, lag) {
  const table = new Uint8Array(6).fill(128);
  assert(table.every(x => x === 128));
  const sums = [0, 0];
  const update = (p, target) => (7 * p + target + 4) >> 3;
  let previous = 0;
  let frozen;
  for (let t = 0; t < ticks; ++t) {
    const key = 2 + 2 * previous + emit[warmup + t - lag];
    const target = 255 * tape[t];
    if (t < train) {
      table[previous] = update(table[previous], target);
      table[key] = update(table[key], target);
    } else {
      if (t === train) frozen = table.slice();
      sums[0] += (table[previous] - target) ** 2;
      sums[1] += (table[key] - target) ** 2;
      assert.deepEqual(table, frozen);
    }
    previous = tape[t];
  }
  assert(sums.every(n => Number.isInteger(n) && n >= 0 && n <= denominator));
  return sums;
}

function pack(tape) {
  const data = Buffer.alloc(Math.ceil(tape.length / 8));
  tape.forEach((y, t) => { data[t >> 3] |= y << (t & 7); });
  return data.toString("base64");
}

function summarize(values) {
  const mean = values.reduce((a, b) => a + b, 0) / values.length;
  const sd = Math.sqrt(values.reduce((sum, n) => sum + (n - mean) ** 2, 0) / (values.length - 1));
  const margin = tCritical * sd / Math.sqrt(values.length);
  return {mean, sd, ci95: [mean - margin, mean + margin]};
}

function run() {
  const runs = [];
  const controls = {zeroStates: [], identicalEmissions: [], tapeMismatches: [],
    baselineMismatches: [], interventionMismatches: [], evaluatedFrozenTicks: 0};
  for (let seed = 65; seed <= 128; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed);
    if (initial.includes(0)) controls.zeroStates.push(seed);
    const equalBits = delays.map(lag => {
      const start = warmup - lag;
      const matches = own.subarray(start, start + ticks).filter((x, t) => x === other[start + t]).length;
      if (matches === ticks) controls.identicalEmissions.push([seed, lag]);
      return matches;
    });
    const entries = [];
    for (const delay of delays) {
      const tape = responseTape(own, rolls, delay);
      const replay = tape.slice();
      let reactiveChanges = 0, replayChanges = 0;
      const replayAt = (t, _intervenedBit) => replay[t];
      tape.forEach((y, t) => {
        const previous = t === 0 ? 0 : tape[t - 1];
        const roll = rolls[warmup + t];
        const x = own[warmup + t - delay];
        const changes = source(0, previous, roll) !== source(1, previous, roll);
        const replayDiffers = replayAt(t, 0) !== replayAt(t, 1);
        reactiveChanges += Number(changes);
        replayChanges += Number(replayDiffers);
        if (y !== replayAt(t, other[warmup + t - delay])) controls.tapeMismatches.push([seed, delay, t]);
        if (y !== source(x, previous, roll) || changes !== (roll < 128) || replayDiffers)
          controls.interventionMismatches.push([seed, delay, t]);
      });
      const scores = delays.map(lag => {
        const reactive = score(tape, own, lag);
        const repeated = score(replay, other, lag);
        if (reactive[0] !== repeated[0]) controls.baselineMismatches.push([seed, delay, lag]);
        controls.evaluatedFrozenTicks += 2 * (ticks - train);
        return [reactive, repeated];
      });
      const sha256 = createHash("sha256").update(tape).digest("hex");
      entries.push({tape: pack(tape), sha256, reactiveChanges, replayChanges, scores});
    }
    runs.push({seed, initial, equalBits, entries});
  }

  const gains = (run, d, l) => run.entries[d].scores[l].map(
    ([base, probe]) => (base - probe) / denominator);
  const contrast = (run, d, l) => {
    const [reactive, replay] = gains(run, d, l);
    return reactive - replay;
  };
  const matrix = delays.map((delay, d) => delays.map((lag, l) => ({
    delay, lag, reactive: summarize(runs.map(r => gains(r, d, l)[0])),
    replay: summarize(runs.map(r => gains(r, d, l)[1])),
    contrast: summarize(runs.map(r => contrast(r, d, l))),
  })));
  const three = delays.indexOf(3);
  const main = matrix[three][three];
  const alignment = summarize(runs.map(r => contrast(r, three, three) - contrast(r, three, 0)));
  const criteria = {
    reactiveMean: main.reactive.mean >= 0.03,
    replayMean: Math.abs(main.replay.mean) <= 0.01,
    contrastLower: main.contrast.ci95[0] > 0,
    alignmentLower: alignment.ci95[0] > 0,
    controls: Object.values(controls).filter(Array.isArray).every(x => x.length === 0),
  };
  const pass = Object.values(criteria).every(Boolean);
  return {protocolCommit, node: process.version, delays, denominator, controls,
    criteria, pass, alignment, matrix, runs};
}

module.exports = {delays, warmup, ticks, train, denominator, stimulus, responseTape, pack, summarize};

if (require.main === module) {
  if (process.argv.length !== 3) {
    console.error("Usage: node experiments/e5_delay_confirmation.js OUTPUT.json");
    process.exitCode = 2;
  } else {
    const result = run();
    writeFileSync(process.argv[2], JSON.stringify(result) + "\n");
    const {controls, criteria, pass, alignment, matrix} = result;
    console.log(JSON.stringify({controls, criteria, pass, alignment, matrix}, null, 2));
    process.exitCode = pass ? 0 : 1;
  }
}
