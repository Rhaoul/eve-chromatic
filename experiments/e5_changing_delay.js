"use strict";

const assert = require("node:assert/strict");
const {writeFileSync} = require("node:fs");
const {laws} = require("./e5_lag_robustness");
const {tapeLength, testStart, testLength} = require("./e5_weak_copy_duration");
const {units, collect} = require("./e5_calibrate_abstention");
const {student, wilson, readThreshold, frozenSha256} = require("./e5_large_frozen_test");

const protocolCommit = "baa7f8af70b09f22520a2925d96375fc17028dfa";
const first = 1025, last = 1152, tCritical = 1.97882;
const split = testStart + testLength / 2;
const halfDenominator = (testLength / 2) * 255 ** 2;
const weak = laws.find(law => law.name === "weak");
const autonomous = laws.find(law => law.name === "autonomous");
const conditions = [1, 6].map(delay => ({law: weak, delay, from: delay, to: delay, change: null, split}));
for (const change of [testStart / 2, testStart, split]) {
  for (const [from, to] of [[1, 6], [6, 1]]) {
    conditions.push({law: weak, delay: to, from, to, change, split,
      delayAt: tick => tick < change ? from : to});
  }
}
conditions.push({law: autonomous, delay: null, from: null, to: null, change: null, split});
const activeAt = (condition, tick) => condition.delayAt ? condition.delayAt(tick) : condition.delay;
const accepted = arm => arm.calibratedRetained;
const exact = (arm, delay) => Number(accepted(arm) && arm.training.lag === delay);
const gainOf = (arm, index) => {
  const {baseline, selected} = arm.halves[index];
  return accepted(arm) ? (baseline - selected) / halfDenominator : 0;
};

function summarizeHalf(runs, condition, index, half) {
  const delay = activeAt(condition, half ? split : testStart);
  const pairs = runs.map(({entries}) => entries[index].arms);
  const retained = pairs.filter(([r]) => accepted(r)).length;
  const correct = delay === null ? null : pairs.reduce((sum, [r]) => sum + exact(r, delay), 0);
  const reactiveGain = student(pairs.map(([r]) => gainOf(r, half)), tCritical);
  const replayGain = student(pairs.map(([, j]) => gainOf(j, half)), tCritical);
  const contrast = student(pairs.map(([r, j]) => gainOf(r, half) - gainOf(j, half)), tCritical);
  const result = {delay, retained, correct, wrong: correct === null ? null : retained - correct,
    abstained: runs.length - retained, reactiveGain, replayGain, contrast};
  if (condition.change !== null) {
    const controlIndex = conditions.findIndex(c => c.change === null && c.delay === delay);
    const fixedArms = runs.map(({entries}) => entries[controlIndex].arms[0]);
    result.againstFixed = {
      correct: student(pairs.map(([r], i) => exact(r, delay) - exact(fixedArms[i], delay)), tCritical),
      reactiveGain: student(pairs.map(([r], i) => gainOf(r, half) - gainOf(fixedArms[i], half)), tCritical),
    };
  }
  return result;
}

function summaryFor(runs, condition, index) {
  const {law, from, to, change} = condition;
  const pairs = runs.map(({entries}) => entries[index].arms);
  const falseReplays = runs.flatMap(({seed, entries}) => {
    const replay = entries[index].arms[1];
    return accepted(replay) ? [{seed, lag: replay.training.lag, gain: replay.gain, margin: replay.margin,
      evaluationGain: [gainOf(replay, 0), gainOf(replay, 1)]}] : [];
  });
  const retained = pairs.filter(([r]) => accepted(r));
  const chosenFrom = from === null ? null : retained.filter(([r]) => r.training.lag === from).length;
  const chosenTo = to === null ? null : retained.filter(([r]) => r.training.lag === to).length;
  const chosenOther = retained.filter(([r]) => r.training.lag !== from && r.training.lag !== to).length;
  const halves = [0, 1].map(half => summarizeHalf(runs, condition, index, half));
  const criteria = law === autonomous ? {noReplay: falseReplays.length === 0, noReactive: retained.length === 0}
    : {halfCorrect: halves[1].correct >= runs.length / 2, positiveGain: halves[1].reactiveGain.mean > 0,
      noReplay: falseReplays.length === 0};
  return {law: law.name, from, to, change, chosenFrom, chosenTo, chosenOther, halves, falseReplays,
    criteria, pass: Object.values(criteria).every(Boolean)};
}

function checkPrefixes(runs) {
  for (const {entries} of runs) {
    for (const [i, {from, change}] of conditions.entries()) {
      if (change === null) continue;
      const fixed = conditions.findIndex(c => c.delay === from && c.change === null);
      const bytes = change / 8;
      assert(Number.isInteger(bytes));
      const prefix = j => Buffer.from(entries[j].tape, "base64").subarray(0, bytes);
      assert.deepEqual(prefix(i), prefix(fixed));
    }
  }
}

function run(frozenPath, outputPath) {
  const threshold = readThreshold(frozenPath);
  const runs = collect(first, last, tapeLength, threshold, conditions);
  checkPrefixes(runs);
  const results = conditions.map((condition, i) => summaryFor(runs, condition, i));
  const replaySeeds = new Set(results.flatMap(row => row.falseReplays).map(x => x.seed));
  const summary = {results, anyReplay: wilson(replaySeeds.size, runs.length),
    pass: results.every(row => row.pass)};
  const bands = conditions.map(({law, from, to, change}) => ({law: law.name, from, to, change}));
  const result = {protocolCommit, frozenSha256, node: process.version, threshold, units, bands,
    testStart, split, testLength, halfDenominator, summary, runs};
  writeFileSync(outputPath, JSON.stringify(result) + "\n");
  console.table(results.map(({from, to, change, halves, falseReplays, pass}) => ({
    from, to, change, firstCorrect: halves[0].correct, lastCorrect: halves[1].correct,
    lastWrong: halves[1].wrong, lastGain: halves[1].reactiveGain.mean, replay: falseReplays.length, pass,
  })));
  console.log({anyReplay: summary.anyReplay, pass: summary.pass});
}

if (process.argv.length === 4) {
  run(process.argv[2], process.argv[3]);
} else {
  console.error("Usage: node experiments/e5_changing_delay.js FROZEN.json OUTPUT.json");
  process.exitCode = 2;
}
