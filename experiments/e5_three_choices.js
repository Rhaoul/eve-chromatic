"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {stimulus, pack} = require("./e5_delay_confirmation");
const {trainWindow} = require("./e5_lag_selection");
const {laws, makeBand} = require("./e5_lag_robustness");
const {catalogue} = require("./e5_catalogue_abstention");
const {units} = require("./e5_calibrate_abstention");
const {student, wilson, readThreshold, frozenSha256} = require("./e5_large_frozen_test");
const {width, stride, horizon, tapeLength, ticks, bands, blockChoice, windowBlocks, checkPrefixes, describeMethod} =
  require("./e5_sliding_window");
const {stability} = require("./e5_window_sizes");

const protocolCommit = "9892548c017530a7e812ca43e7d4235afd503d33";
const twoChoiceProtocol = "f7d31f62c5973d50da8a6787600bf38295fc052e";
const middleProtocol = "4a2d66867c8395d68e31057642d64ab968b99d4a";
const tCritical = 1.998340542520741;
const short = 2048;
const primingTicks = [width - 2 * stride, width - stride];
const weak = laws.find(law => law.name === "weak");
const autonomous = laws.find(law => law.name === "autonomous");
const exact = (block, delay) => block.retain && block.lag === delay;
const mean = xs => xs.reduce((sum, item) => sum + item, 0) / xs.length;
const sha256 = value => createHash("sha256").update(value).digest("hex");

function arm(band, emit, threshold, includeTwo, includeMiddle) {
  const priming = primingTicks.map(t => blockChoice(trainWindow(band, emit, catalogue, t - short, t), threshold, short));
  const ordinary = windowBlocks(band, emit, threshold, short);
  const longer = windowBlocks(band, emit, threshold, width);
  const sequence = [...priming, ...ordinary];
  const confirm = count => ordinary.map((block, i) => {
    const end = i + priming.length + 1;
    const retain = sequence.slice(end - count, end).every(candidate => candidate.retain && candidate.lag === block.lag);
    assert(!retain || block.retain);
    return {...block, retain};
  });
  const confirmed = confirm(3);
  if (!includeTwo) return {priming, short: ordinary, confirmed, long: longer};
  const two = confirm(2);
  assert(confirmed.every((block, i) => !block.retain || two[i].retain));
  const result = {priming, short: ordinary, two, confirmed, long: longer};
  if (includeMiddle) result.middle = windowBlocks(band, emit, threshold, 3072);
  return result;
}

function firstExact(blocks, delay) {
  const i = blocks.findIndex(block => exact(block, delay));
  return i < 0 ? {time: horizon, censored: true} : {time: ticks[i] - width, censored: false};
}

function summarizeFirst(pairs, method, delay) {
  const perBand = pairs.map(([r]) => firstExact(r[method], delay));
  const events = perBand.filter(x => !x.censored).map(x => x.time).sort((a, b) => a - b);
  return {count: events.length, median: events.length ?
    (events[Math.floor(events.length / 2)] + events[Math.floor((events.length - 1) / 2)]) / 2 : null,
  cappedMean: mean(perBand.map(x => x.time)), perBand};
}

function summarizeCondition(runs, index, methods, includeTwo) {
  const {from, to} = bands[index];
  const pairs = runs.map(run => run.entries[index].arms);
  const details = Object.fromEntries(methods.map(method => {
    const stats = describeMethod(pairs, method, from, to);
    if (from !== to) {
      stats.firstExact = summarizeFirst(pairs, method, to);
      stats.stability = stability(pairs, method, stats.recovery, to);
    }
    return [method, stats];
  }));
  const replayCases = Object.fromEntries(methods.map(method => [method, pairs.flatMap((arms, i) => {
    const decisions = ticks.filter((_, j) => arms[1][method][j].retain);
    return decisions.length ? [{seed: runs[i].seed, decisions}] : [];
  })]));
  const compare = (method, reference) => {
    const before = new Set(replayCases[reference].map(row => row.seed));
    const after = new Set(replayCases[method].map(row => row.seed));
    const result = {reference, newReplayBands: [...after].filter(seed => !before.has(seed)),
      removedReplayBands: [...before].filter(seed => !after.has(seed))};
    if (from !== to) {
      const a = details[method], b = details[reference];
      result.cappedDifference = student(a.recovery.perBand.map((x, i) =>
        x.time - b.recovery.perBand[i].time), tCritical);
      result.firstDifference = student(a.firstExact.perBand.map((x, i) =>
        x.time - b.firstExact.perBand[i].time), tCritical);
      result.uninterruptedDifference = student(a.stability.perBand.map((x, i) =>
        Number(x.uninterrupted) - Number(b.stability.perBand[i].uninterrupted)), tCritical);
    }
    return result;
  };
  const comparisons = ["short", "long"].map(reference => compare("confirmed", reference));
  const result = {from, to, methods: details, replayCases, comparisons};
  if (includeTwo) result.twoComparisons = ["short", "confirmed", "long"].map(reference => compare("two", reference));
  if (methods.includes("middle")) result.middleComparisons = ["two", "long"].map(reference => compare("middle", reference));
  return result;
}

function run(frozenPath, outputPath, mode) {
  const threshold = readThreshold(frozenPath);
  const includeTwo = mode === "--two" || mode === "--3072";
  const includeMiddle = mode === "--3072";
  const methods = includeTwo ? ["short", "two", "confirmed", "long"] : ["short", "confirmed", "long"];
  if (includeMiddle) methods.push("middle");
  const first = includeMiddle ? 1409 : includeTwo ? 1345 : 1281;
  const last = first + 63;
  const runs = [];
  for (let seed = first; seed <= last; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed, tapeLength);
    assert(!initial.includes(0));
    const entries = bands.map(({from, to}) => {
      const law = from === null ? autonomous : weak;
      const {band, interventions} = makeBand(law, t => t < width ? from : to, own, rolls);
      const replay = band.slice();
      const replayAt = (t, _bit) => replay[t];
      assert(band.every((y, t) => y === replayAt(t, 0) && y === replayAt(t, 1)));
      const arms = [arm(band, own, threshold, includeTwo, includeMiddle),
        arm(replay, other, threshold, includeTwo, includeMiddle)];
      assert.deepEqual(band, replay);
      for (const method of methods) {
        assert.deepEqual(arms[0][method].map(b => b.baseline), arms[1][method].map(b => b.baseline));
      }
      return {tape: pack(band), sha256: sha256(band), interventions, arms};
    });
    runs.push({seed, initial, entries});
  }
  checkPrefixes(runs);
  const results = bands.map((_, i) => summarizeCondition(runs, i, methods, includeTwo));
  const anyReplay = Object.fromEntries(methods.map(method => [method, wilson(runs.filter(({entries}) =>
    entries.some(e => e.arms[1][method].some(b => b.retain))).length, runs.length)]));
  const summary = {results, anyReplay};
  const result = {protocolCommit: includeMiddle ? middleProtocol : includeTwo ? twoChoiceProtocol : protocolCommit,
    frozenSha256, node: process.version, threshold, units, bands, short, width,
    stride, horizon, ticks, primingTicks, summary, runs};
  writeFileSync(outputPath, JSON.stringify(result) + "\n");
  console.table(results.filter(r => r.from !== r.to).flatMap(({from, to, methods: stats}) =>
    methods.map(method => ({from, to, method, first: stats[method].firstExact.count,
      recovered: stats[method].recovery.recovered, capped: stats[method].recovery.cappedMean,
      stable: stats[method].stability.uninterrupted, replay: stats[method].replayBands}))));
  console.log({anyReplay});
}

if (process.argv.length === 4 || (process.argv.length === 5 && ["--two", "--3072"].includes(process.argv[4]))) {
  run(process.argv[2], process.argv[3], process.argv[4]);
} else {
  console.error("Usage: node experiments/e5_three_choices.js FROZEN.json OUTPUT.json [--two|--3072]");
  process.exitCode = 2;
}
