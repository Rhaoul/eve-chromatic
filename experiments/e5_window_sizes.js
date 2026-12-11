"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {stimulus, pack} = require("./e5_delay_confirmation");
const {trainOnly, trainWindow} = require("./e5_lag_selection");
const {laws, makeBand} = require("./e5_lag_robustness");
const {catalogue} = require("./e5_catalogue_abstention");
const {units} = require("./e5_calibrate_abstention");
const {student, wilson, readThreshold, frozenSha256} = require("./e5_large_frozen_test");
const {width, stride, horizon, tapeLength, ticks, bands, measureBlock, checkPrefixes, describeMethod} =
  require("./e5_sliding_window");

const protocolCommit = "464045fc7c9ce96dee92bc82ccbb139894ab69f1";
const first = 1217, last = 1280, tCritical = 1.998340542520741;
const windows = [1024, 2048, width];
const methods = ["frozen", ...windows.map(n => "window" + n)];
const reference = "window" + width;
const weak = laws.find(law => law.name === "weak");
const autonomous = laws.find(law => law.name === "autonomous");
const sha256 = value => createHash("sha256").update(value).digest("hex");
const exact = (block, delay) => block.retain && block.lag === delay;

function arm(band, emit, threshold) {
  const initial = trainOnly(band, emit, catalogue, width);
  const blocks = {frozen: ticks.map(start => measureBlock(band, emit, threshold, initial, start, width))};
  for (const n of windows) {
    blocks["window" + n] = ticks.map(start => {
      const recent = trainWindow(band, emit, catalogue, start - n, start);
      return measureBlock(band, emit, threshold, recent, start, n);
    });
  }
  assert.deepEqual(blocks.frozen[0], blocks[reference][0]);
  return blocks;
}

function stability(pairs, method, recovery, to) {
  const perBand = pairs.map(([r], i) => {
    const blocks = r[method];
    const event = recovery.perBand[i];
    const exactAtEnd = exact(blocks.at(-1), to);
    const after = event.censored ? [] : blocks.slice(event.time / stride + 1);
    const everAbstained = after.some(b => !b.retain);
    const everWrong = after.some(b => b.retain && b.lag !== to);
    const uninterrupted = !event.censored && !everAbstained && !everWrong;
    return {uninterrupted, exactAtEnd, everAbstained, everWrong,
      noFollowUp: !event.censored && after.length === 0,
      recoveredNotExactAtEnd: !event.censored && !exactAtEnd,
      recoveredWithRelapse: everAbstained || everWrong};
  });
  const totals = Object.fromEntries(Object.keys(perBand[0]).map(key =>
    [key, perBand.filter(band => band[key]).length]));
  return {...totals, perBand};
}

function conditionSummary(runs, index) {
  const {from, to} = bands[index];
  const pairs = runs.map(run => run.entries[index].arms);
  const details = Object.fromEntries(methods.map(method => {
    const stats = describeMethod(pairs, method, from, to);
    if (from !== to) stats.stability = stability(pairs, method, stats.recovery, to);
    return [method, stats];
  }));
  const comparisons = windows.slice(0, -1).map(n => {
    const method = "window" + n;
    const newReplayBands = pairs.flatMap((arms, i) => arms[1][method].some(b => b.retain) &&
      !arms[1][reference].some(b => b.retain) ? [runs[i].seed] : []);
    const result = {width: n, newReplayBands};
    if (from !== to) {
      const a = details[method], b = details[reference];
      result.cappedDifference = student(a.recovery.perBand.map((x, i) =>
        x.time - b.recovery.perBand[i].time), tCritical);
      result.uninterruptedDifference = student(a.stability.perBand.map((x, i) =>
        Number(x.uninterrupted) - Number(b.stability.perBand[i].uninterrupted)), tCritical);
    }
    return result;
  });
  const replayCases = Object.fromEntries(methods.map(method => [method, pairs.flatMap((arms, i) => {
    const decisions = ticks.filter((_, j) => arms[1][method][j].retain);
    return decisions.length ? [{seed: runs[i].seed, decisions}] : [];
  })]));
  return {from, to, methods: details, comparisons, replayCases};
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
  const summary = {results, anyReplay};
  const result = {protocolCommit, frozenSha256, node: process.version, threshold, units, bands, windows,
    stride, horizon, ticks, summary, runs};
  writeFileSync(outputPath, JSON.stringify(result) + "\n");
  console.table(results.filter(r => r.from !== r.to).flatMap(({from, to, methods: stats}) =>
    methods.map(method => ({from, to, method, recovered: stats[method].recovery.recovered,
      capped: stats[method].recovery.cappedMean, stable: stats[method].stability.uninterrupted,
      replay: stats[method].replayBands}))));
  console.log({anyReplay});
}

if (process.argv.length === 4) {
  run(process.argv[2], process.argv[3]);
} else {
  console.error("Usage: node experiments/e5_window_sizes.js FROZEN.json OUTPUT.json");
  process.exitCode = 2;
}
