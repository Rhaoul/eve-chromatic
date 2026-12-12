"use strict";

const {writeFileSync} = require("node:fs");
const {denominator} = require("./e5_delay_confirmation");
const {catalogue} = require("./e5_catalogue_abstention");
const {laws} = require("./e5_lag_robustness");
const {tapeLength, testStart, testLength} = require("./e5_weak_copy_duration");
const {units, collect, counts, retain} = require("./e5_calibrate_abstention");
const {student, wilson, summarizeRule, readThreshold, frozenSha256, gainOf, isExact} =
  require("./e5_large_frozen_test");

const protocolCommit = "fd9e37f85af4183e13a1fb7ef2bc2d07dce94784";
const first = 897, last = 1024;
const tCritical = 1.97882; // Two-sided 95% Student interval, 127 df.
const copy = laws.find(law => law.name === "weak");
const autonomous = laws.find(law => law.name === "autonomous");
const weakLaws = [copy, {...copy, name: "weakInvert", transform: x => 1 - x},
  {...copy, name: "weakXor", transform: (x, previous) => x ^ previous}];
const conditions = weakLaws.flatMap(law => catalogue.map(delay => ({law, delay})));
conditions.push({law: autonomous, delay: null});
const mean = xs => xs.reduce((sum, item) => sum + item, 0) / xs.length;

function forLaw(runs, index, threshold) {
  const size = catalogue.length;
  const lawRuns = runs.map(run => ({seed: run.seed, entries: run.entries.slice(index * size, (index + 1) * size)}));
  const summary = summarizeRule(lawRuns, threshold, tCritical);
  const perDelay = catalogue.map(delay => {
    const subset = lawRuns.map(({entries}) => ({entries: [entries[delay]]}));
    return {delay, raw: subset.filter(({entries: [e]}) => e.arms[0].training.lag === delay).length,
      ...counts(subset, threshold)};
  });
  const rawCorrect = perDelay.reduce((sum, row) => sum + row.raw, 0);
  const halfRetainedCorrect = summary.correct >= runs.length * catalogue.length / 2;
  const positiveGain = summary.reactiveGain.mean > 0;
  const noReplay = summary.replay === 0;
  const criteria = {halfRetainedCorrect, positiveGain, noReplay};
  return {law: weakLaws[index].name, rawCorrect, ...summary, perDelay, criteria,
    pass: Object.values(criteria).every(Boolean)};
}

function againstCopy(runs, index, threshold) {
  const size = catalogue.length;
  const diff = score => student(runs.map(({entries}) => mean(catalogue.map(delay =>
    score(entries[index * size + delay]) - score(entries[delay])))), tCritical);
  return {law: weakLaws[index].name,
    rawCorrectDifference: diff(({delay, arms: [r]}) => Number(r.training.lag === delay)),
    retainedCorrectDifference: diff(e => isExact(e, threshold)),
    reactiveGainDifference: diff(({arms: [r]}) => gainOf(r, threshold)),
    contrastDifference: diff(({arms: [r, j]}) => gainOf(r, threshold) - gainOf(j, threshold)),
    replayRetentionDifference: diff(({arms: [, j]}) => Number(retain(j, threshold)))};
}

function run(frozenPath, outputPath) {
  const threshold = readThreshold(frozenPath);
  const runs = collect(first, last, tapeLength, threshold, conditions);
  const results = weakLaws.map((_, i) => forLaw(runs, i, threshold));
  const paired = [1, 2].map(i => againstCopy(runs, i, threshold));
  const autonomousRetentions = [];
  for (const {seed, entries} of runs) {
    const {arms} = entries.at(-1);
    arms.forEach((arm, i) => {
      if (retain(arm, threshold)) autonomousRetentions.push({seed, arm: i ? "replay" : "reactive",
        lag: arm.training.lag, gain: arm.gain, margin: arm.margin, testGain: gainOf(arm, threshold)});
    });
  }
  const anyReplay = new Set(results.flatMap(row => row.falseRetentions).map(x => x.seed));
  for (const row of autonomousRetentions) if (row.arm === "replay") anyReplay.add(row.seed);
  const summary = {results, paired, autonomousRetentions, anyReplay: wilson(anyReplay.size, runs.length),
    pass: results.every(row => row.pass) && autonomousRetentions.length === 0};
  const bands = conditions.map(({law, delay}) => ({law: law.name, delay}));
  const result = {protocolCommit, frozenSha256, node: process.version, catalogue, units, threshold,
    bands, testStart, testLength, denominator, summary, runs};
  writeFileSync(outputPath, JSON.stringify(result) + "\n");
  console.table(results.map(({law, rawCorrect, correct, wrong, replay, reactiveGain, pass}) => ({
    law, rawCorrect, correct, wrong, replay, gain: reactiveGain.mean, pass,
  })));
  console.log({anyReplay: summary.anyReplay, autonomousRetentions, pass: summary.pass});
}

if (process.argv.length === 4) {
  run(process.argv[2], process.argv[3]);
} else {
  console.error("Usage: node experiments/e5_weak_law_transfer.js FROZEN.json OUTPUT.json");
  process.exitCode = 2;
}
