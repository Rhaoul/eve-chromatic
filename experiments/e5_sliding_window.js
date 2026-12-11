"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {stimulus, pack} = require("./e5_delay_confirmation");
const {trainOnly, trainWindow, evaluate} = require("./e5_lag_selection");
const {laws, makeBand} = require("./e5_lag_robustness");
const {catalogue, decide} = require("./e5_catalogue_abstention");
const {units, retain} = require("./e5_calibrate_abstention");
const {student, wilson, readThreshold, frozenSha256} = require("./e5_large_frozen_test");

const protocolCommit = "d886a76d0a856a5ce73a0a76d72ff19243d26b86";
const first = 1153, last = 1216, tCritical = 1.998340542520741;
const width = 4096, stride = 256, horizon = 8192, tapeLength = width + horizon + stride;
const testDenominator = stride * 255 ** 2;
const ticks = Array.from({length: 1 + horizon / stride}, (_, i) => width + i * stride);
const weak = laws.find(law => law.name === "weak");
const autonomous = laws.find(law => law.name === "autonomous");
const bands = [{from: 1, to: 1}, {from: 6, to: 6}, {from: 1, to: 6}, {from: 6, to: 1},
  {from: null, to: null}];
const mean = xs => xs.reduce((sum, item) => sum + item, 0) / xs.length;
const methods = ["frozen", "window"];
const sha256 = value => createHash("sha256").update(value).digest("hex");

function blockChoice(model, threshold, trainingWidth) {
  const {gain, margin} = decide(model, trainingWidth * 255 ** 2);
  return {lag: catalogue[model.selected], gain, margin,
    retain: retain({gain, margin}, threshold, trainingWidth * 255 ** 2)};
}

function measureBlock(band, emit, threshold, model, start, trainingWidth) {
  const choice = blockChoice(model, threshold, trainingWidth);
  const blockTape = band.subarray(0, start + stride);
  const {baseline, selected} = evaluate(blockTape, emit, model, model.selected, catalogue, start);
  return {...choice, baseline, selected};
}

function windowBlocks(band, emit, threshold, size) {
  return ticks.map(start => measureBlock(band, emit, threshold,
    trainWindow(band, emit, catalogue, start - size, start), start, size));
}

function arm(band, emit, threshold) {
  const initial = trainOnly(band, emit, catalogue, width);
  const blocks = {frozen: [], window: []};
  for (const start of ticks) {
    const recent = trainWindow(band, emit, catalogue, start - width, start);
    if (start === width) assert.deepEqual(initial, recent);
    for (const [method, model] of [["frozen", initial], ["window", recent]]) {
      blocks[method].push(measureBlock(band, emit, threshold, model, start, width));
    }
  }
  assert.deepEqual(blocks.frozen[0], blocks.window[0]);
  return blocks;
}

function checkPrefixes(runs) {
  for (const {entries} of runs) {
    for (const [i, {from, to}] of bands.entries()) {
      if (from === to) continue;
      const fixed = bands.findIndex(b => b.from === from && b.to === from);
      const prefix = j => Buffer.from(entries[j].tape, "base64").subarray(0, width / 8);
      assert.deepEqual(prefix(i), prefix(fixed));
    }
  }
}

const exact = (block, delay) => block.retain && block.lag === delay;
const blockGain = block => block.retain ? (block.baseline - block.selected) / testDenominator : 0;

function estimateRecovery(blocks, delay) {
  const index = blocks.findIndex((b, i) => i > 0 && exact(b, delay) && exact(blocks[i - 1], delay));
  return index < 0 ? {time: horizon, censored: true} : {time: ticks[index] - width, censored: false};
}

function describeMethod(pairs, method, from, to) {
  const r = pairs.map(arms => arms[0][method]), j = pairs.map(arms => arms[1][method]);
  const reactive = r.flat(), replays = j.flat();
  const retained = reactive.filter(b => b.retain).length;
  const correct = to === null ? null : reactive.filter(b => exact(b, to)).length;
  const result = {correct, wrong: correct === null ? null : retained - correct,
    retained, abstained: reactive.length - retained, decisions: reactive.length,
    replayDecisions: replays.filter(b => b.retain).length,
    replayBands: j.filter(blocks => blocks.some(b => b.retain)).length,
    reactiveBands: r.filter(blocks => blocks.some(b => b.retain)).length,
    reactiveGain: student(r.map(blocks => mean(blocks.map(blockGain))), tCritical),
    replayGain: student(j.map(blocks => mean(blocks.map(blockGain))), tCritical),
    perTick: ticks.map((tick, i) => ({tick,
      correct: to === null ? null : r.filter(blocks => exact(blocks[i], to)).length,
      retained: r.filter(blocks => blocks[i].retain).length,
      replay: j.filter(blocks => blocks[i].retain).length})),
  };
  if (from !== to) {
    const recovery = r.map(blocks => estimateRecovery(blocks, to));
    const times = recovery.filter(x => !x.censored).map(x => x.time).sort((a, b) => a - b);
    const mid = Math.floor(times.length / 2);
    result.recovery = {recovered: times.length, censored: recovery.length - times.length,
      min: times[0] ?? null, median: times.length ? (times[mid] + times[Math.floor((times.length - 1) / 2)]) / 2 : null,
      max: times.at(-1) ?? null, cappedMean: mean(recovery.map(x => x.time)),
      initiallyExact: r.filter(blocks => exact(blocks[0], from)).length,
      recoveredAmongInitiallyExact: recovery.filter((x, i) => !x.censored && exact(r[i][0], from)).length,
      perBand: recovery};
  }
  return result;
}

function conditionSummary(runs, index) {
  const {from, to} = bands[index];
  const pairs = runs.map(run => run.entries[index].arms);
  const frozen = describeMethod(pairs, "frozen", from, to);
  const window = describeMethod(pairs, "window", from, to);
  const newReplayBands = pairs.flatMap((arms, i) => arms[1].window.some(b => b.retain) &&
    !arms[1].frozen.some(b => b.retain) ? [runs[i].seed] : []);
  const result = {from, to, frozen, window, newReplayBands};
  if (from !== to) {
    result.cappedDifference = student(window.recovery.perBand.map((x, i) =>
      x.time - frozen.recovery.perBand[i].time), tCritical);
    const criteria = {halfRecovered: window.recovery.recovered >= runs.length / 2,
      earlierRecovery: result.cappedDifference.ci95[1] < 0, noNewReplayBands: newReplayBands.length === 0};
    Object.assign(result, {criteria, pass: Object.values(criteria).every(Boolean)});
  }
  return result;
}

function run(frozenPath, outputPath) {
  const threshold = readThreshold(frozenPath);
  const runs = [];
  for (let seed = first; seed <= last; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed, tapeLength);
    assert(!initial.includes(0));
    assert(own.some((bit, i) => bit !== other[i]));
    const entries = bands.map(({from, to}) => {
      const law = from === null ? autonomous : weak;
      const {band, interventions} = makeBand(law, t => t < width ? from : to, own, rolls);
      const replay = band.slice();
      const replayAt = (t, _bit) => replay[t];
      assert(band.every((y, t) => y === replayAt(t, 0) && y === replayAt(t, 1)));
      const arms = [arm(band, own, threshold), arm(replay, other, threshold)];
      assert.deepEqual(band, replay);
      for (const method of methods) {
        assert.deepEqual(arms[0][method].map(b => b.baseline), arms[1][method].map(b => b.baseline));
      }
      return {tape: pack(band), sha256: sha256(band), interventions, arms};
    });
    runs.push({seed, initial, entries});
  }
  checkPrefixes(runs);
  const results = bands.map((_, i) => conditionSummary(runs, i));
  const anyReplay = Object.fromEntries(methods.map(method => [method, wilson(runs.filter(({entries}) =>
    entries.some(e => e.arms[1][method].some(b => b.retain))).length, runs.length)]));
  const summary = {results, anyReplay, pass: results.filter(r => r.criteria).every(r => r.pass)};
  const result = {protocolCommit, frozenSha256, node: process.version, threshold, units, bands,
    width, stride, horizon, ticks, summary, runs};
  writeFileSync(outputPath, JSON.stringify(result) + "\n");
  console.table(results.map(({from, to, window, frozen, newReplayBands, pass}) => ({
    from, to, windowRecovered: window.recovery?.recovered, frozenRecovered: frozen.recovery?.recovered,
    windowTime: window.recovery?.cappedMean, windowReplay: window.replayBands,
    frozenReplay: frozen.replayBands, newReplay: newReplayBands.length, pass,
  })));
  console.log({anyReplay, pass: summary.pass});
}

module.exports = {width, stride, horizon, tapeLength, ticks, bands, blockChoice, measureBlock,
  windowBlocks, checkPrefixes, describeMethod};

if (require.main === module) {
  if (process.argv.length === 4) {
    run(process.argv[2], process.argv[3]);
  } else {
    console.error("Usage: node experiments/e5_sliding_window.js FROZEN.json OUTPUT.json");
    process.exitCode = 2;
  }
}
