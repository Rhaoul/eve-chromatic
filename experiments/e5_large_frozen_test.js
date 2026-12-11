"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {readFileSync, writeFileSync} = require("node:fs");
const {denominator} = require("./e5_delay_confirmation");
const {catalogue} = require("./e5_catalogue_abstention");
const {tapeLength, testStart, testLength} = require("./e5_weak_copy_duration");
const {fixed, units, retain, collect, counts} = require("./e5_calibrate_abstention");

const protocolCommit = "adc091cccbac5f75b2c527450fcbedfac312b6d2";
const frozenSha256 = "fc7e705b60bd04b5bc91abdb9fbac1026aea81afa0631d1a0d3667d2f6ee7eaf";
const first = 641, last = 896;
const tCritical = 1.96931; // Two-sided 95% Student interval, 255 df.
const zCritical = 1.959963984540054;

const mean = xs => xs.reduce((sum, item) => sum + item, 0) / xs.length;
const gainOf = (arm, threshold) => retain(arm, threshold) ? (arm.baseline - arm.selected) / denominator : 0;
const isExact = ({delay, arms: [r]}, threshold) => Number(r.training.lag === delay && retain(r, threshold));

function student(values, critical = tCritical) {
  assert(values.length > 1);
  const avg = mean(values);
  const sd = Math.sqrt(values.reduce((sum, v) => sum + (v - avg) ** 2, 0) / (values.length - 1));
  const radius = critical * sd / Math.sqrt(values.length);
  return {mean: avg, sd, ci95: [avg - radius, avg + radius]};
}

function wilson(successes, n) {
  const proportion = successes / n;
  const z2 = zCritical ** 2;
  const divisor = 1 + z2 / n;
  const center = (proportion + z2 / (2 * n)) / divisor;
  const radius = zCritical * Math.sqrt((proportion * (1 - proportion) + z2 / (4 * n)) / n) / divisor;
  return {successes, n, proportion, ci95: [Math.max(0, center - radius), Math.min(1, center + radius)]};
}

function summarizeRule(runs, threshold, critical = tCritical) {
  const falseRetentions = [];
  for (const {seed, entries} of runs) {
    for (const {delay, arms: [r, j]} of entries) {
      if (retain(j, threshold)) falseRetentions.push({seed, delay, arm: "replay", lag: j.training.lag,
        gain: j.gain, margin: j.margin, testGain: gainOf(j, threshold)});
      if (delay === null && retain(r, threshold)) falseRetentions.push({seed, delay, arm: "autonomous",
        lag: r.training.lag, gain: r.gain, margin: r.margin, testGain: gainOf(r, threshold)});
    }
  }
  const replayCases = falseRetentions.filter(x => x.arm === "replay");
  const causalEntries = entries => entries.filter(({delay}) => delay !== null);
  return {...counts(runs, threshold),
    weakReplay: replayCases.filter(x => x.delay !== null).length,
    autonomousReplay: replayCases.filter(x => x.delay === null).length,
    seedsWithReplay: wilson(new Set(replayCases.map(x => x.seed)).size, runs.length),
    correctRate: student(runs.map(({entries}) => mean(causalEntries(entries).map(e => isExact(e, threshold)))), critical),
    reactiveGain: student(runs.map(({entries}) => mean(causalEntries(entries).map(
      ({arms: [r]}) => gainOf(r, threshold)))), critical),
    replayGain: student(runs.map(({entries}) => mean(causalEntries(entries).map(
      ({arms: [, j]}) => gainOf(j, threshold)))), critical),
    contrast: student(runs.map(({entries}) => mean(causalEntries(entries).map(
      ({arms: [r, j]}) => gainOf(r, threshold) - gainOf(j, threshold)))), critical),
    falseRetentions};
}

function readThreshold(frozenPath) {
  const frozenBytes = readFileSync(frozenPath);
  assert.equal(createHash("sha256").update(frozenBytes).digest("hex"), frozenSha256);
  const threshold = JSON.parse(frozenBytes).ordinary.threshold;
  assert.deepEqual(threshold, {gain: 25, margin: 30});
  return threshold;
}

function run(frozenPath, outputPath) {
  const threshold = readThreshold(frozenPath);
  const runs = collect(first, last, tapeLength, threshold);
  const frozen = summarizeRule(runs, threshold), historical = summarizeRule(runs, fixed);
  const correctIncrease = student(runs.map(({entries}) => mean(entries.slice(0, -1).map(
    e => isExact(e, threshold) - isExact(e, fixed)))));
  const keys = new Set(historical.falseRetentions.map(x => [x.seed, x.delay, x.arm].join("/")));
  const newFalseRetentions = frozen.falseRetentions.filter(x => !keys.has([x.seed, x.delay, x.arm].join("/")));
  const perDelay = catalogue.map(delay => {
    const subset = runs.map(run => ({entries: [run.entries[delay]]}));
    return {delay, raw: subset.filter(({entries: [e]}) => e.arms[0].training.lag === delay).length,
      fixed: counts(subset, fixed), frozen: counts(subset, threshold)};
  });
  const rawCorrect = perDelay.reduce((sum, row) => sum + row.raw, 0);
  const criteria = {halfRetainedCorrect: frozen.correct >= runs.length * catalogue.length / 2,
    correctIncrease: correctIncrease.ci95[0] > 0, positiveGain: frozen.reactiveGain.mean > 0,
    noNewFalseRetentions: newFalseRetentions.length === 0};
  const summary = {rawCorrect, historical, frozen, correctIncrease, perDelay, newFalseRetentions,
    criteria, pass: Object.values(criteria).every(Boolean)};
  const result = {protocolCommit, frozenSha256, node: process.version, catalogue, units, threshold, fixed,
    testStart, testLength, denominator, summary, runs};
  writeFileSync(outputPath, JSON.stringify(result) + "\n");
  console.log(JSON.stringify(summary, null, 2));
}

module.exports = {student, wilson, summarizeRule, readThreshold, frozenSha256, gainOf, isExact};

if (require.main === module) {
  if (process.argv.length === 4) {
    run(process.argv[2], process.argv[3]);
  } else {
    console.error("Usage: node experiments/e5_large_frozen_test.js FROZEN.json OUTPUT.json");
    process.exitCode = 2;
  }
}
