"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {readFileSync, writeFileSync} = require("node:fs");
const {denominator, summarize} = require("./e5_delay_confirmation");
const {catalogue} = require("./e5_catalogue_abstention");
const {tapeLength, testStart, testLength} = require("./e5_weak_copy_duration");
const {grid, fixed, units, retain, collect, counts, rankThresholds} = require("./e5_calibrate_abstention");

const protocolCommit = "3672aef673957c9a037927b8e40c8dbfc7818636";
const safety = 5;
const previous = {gain: 15, margin: 20};
const sha256 = value => createHash("sha256").update(value).digest("hex");
const json = value => JSON.stringify(value) + "\n";
const clean = row => row.replay === 0 && row.autonomous === 0;
const mean = xs => xs.reduce((sum, item) => sum + item, 0) / xs.length;
const gainOf = (arm, threshold) => retain(arm, threshold) ? (arm.baseline - arm.selected) / denominator : 0;

function calibrate(outputPath, frozenPath) {
  const runs = collect(513, 576, testStart, null);
  const tested = grid.flatMap(gain => grid.map(margin => {
    const threshold = {gain, margin};
    const relaxed = {gain: gain - safety, margin: margin - safety};
    const {replay, autonomous} = counts(runs, relaxed);
    return {threshold, ...counts(runs, threshold), relaxed: {replay, autonomous}};
  }));
  const ordinaryRows = tested.filter(clean).sort(rankThresholds);
  const safetyRows = tested.filter(row => clean(row.relaxed)).sort(rankThresholds);
  const ordinary = ordinaryRows[0] ?? null;
  const conservative = safetyRows[0] ?? null;
  const admissible = {ordinary: ordinaryRows.length, conservative: safetyRows.length, total: tested.length};
  const data = json({protocolCommit, node: process.version, catalogue, units, grid, safety,
    admissible, ordinary, conservative, tested, runs});
  writeFileSync(outputPath, data);
  const frozen = {protocolCommit, calibrationSha256: sha256(data), units, safety, admissible, ordinary, conservative};
  writeFileSync(frozenPath, json(frozen));
  console.log(frozen);
}

function falseRetentions(runs, threshold) {
  const found = [];
  for (const {seed, entries} of runs) {
    entries.forEach(({delay, arms}) => arms.forEach((arm, i) => {
      if ((i === 1 || delay === null) && retain(arm, threshold)) {
        found.push({seed, delay, arm: i === 1 ? "replay" : "autonomous", lag: arm.training.lag,
          gain: arm.gain, margin: arm.margin, testGain: gainOf(arm, threshold)});
      }
    }));
  }
  return found;
}

function metrics(runs, threshold) {
  const paired = runs.map(({entries}) => entries.slice(0, -1).map(({arms}) =>
    arms.map(a => gainOf(a, threshold))));
  return {...counts(runs, threshold), autonomousReplay: runs.filter(({entries}) =>
    retain(entries.at(-1).arms[1], threshold)).length,
    reactiveGain: summarize(paired.map(row => mean(row.map(pair => pair[0])))),
    replayGain: summarize(paired.map(row => mean(row.map(pair => pair[1])))),
    contrast: summarize(paired.map(row => mean(row.map(([r, j]) => r - j)))),
    falseRetentions: falseRetentions(runs, threshold)};
}

function compare(runs, first, second) {
  const paired = f => summarize(runs.map(({entries}) => mean(entries.slice(0, -1).map(entry =>
    f(entry, first) - f(entry, second)))));
  const isExact = ({delay, arms: [r]}, threshold) => Number(r.training.lag === delay && retain(r, threshold));
  const key = e => [e.seed, e.delay, e.arm].join("/");
  const before = new Set(falseRetentions(runs, second).map(key));
  const after = new Set(falseRetentions(runs, first).map(key));
  return {correctDifference: paired(isExact), reactiveGainDifference: paired(({arms: [r]}, t) => gainOf(r, t)),
    contrastDifference: paired(({arms: [r, j]}, t) => gainOf(r, t) - gainOf(j, t)),
    newFalseRetentions: falseRetentions(runs, first).filter(e => !before.has(key(e))),
    removedFalseRetentions: falseRetentions(runs, second).filter(e => !after.has(key(e)))};
}

function confirm(frozenPath, outputPath) {
  const frozenBytes = readFileSync(frozenPath);
  const frozen = JSON.parse(frozenBytes);
  assert.equal(frozen.protocolCommit, protocolCommit);
  assert.equal(frozen.safety, safety);
  const rules = {fixed, previous, ordinary: frozen.ordinary?.threshold ?? null,
    conservative: frozen.conservative?.threshold ?? null};
  const runs = collect(577, 640, tapeLength, rules.conservative);
  for (const {entries} of runs) {
    for (const {arms} of entries) {
      for (const arm of arms) {
        arm.retained = Object.fromEntries(Object.entries(rules).map(([name, t]) => [name, retain(arm, t)]));
        assert.equal(arm.retained.fixed, arm.fixedRetained);
        assert.equal(arm.retained.conservative, arm.calibratedRetained);
      }
    }
  }
  const results = Object.fromEntries(Object.entries(rules).map(([name, t]) => [name, metrics(runs, t)]));
  const againstFixed = compare(runs, rules.conservative, rules.fixed);
  const againstOrdinary = compare(runs, rules.conservative, rules.ordinary);
  const againstPrevious = compare(runs, rules.conservative, rules.previous);
  const rawCorrect = runs.reduce((n, {entries}) => n + entries.filter(({delay, arms: [r]}) =>
    r.training.lag === delay).length, 0);
  const criteria = {halfRetainedCorrect: results.conservative.correct >= 256,
    correctIncrease: againstFixed.correctDifference.ci95[0] > 0,
    positiveGain: results.conservative.reactiveGain.mean > 0,
    noNewFalseRetentions: againstFixed.newFalseRetentions.length === 0};
  const perDelay = catalogue.map(delay => ({
    delay, ...Object.fromEntries(Object.entries(rules).map(([name, threshold]) => [name,
      counts(runs.map(r => ({entries: [r.entries[delay]]})), threshold)])),
  }));
  const summary = {rawCorrect, results, againstFixed, againstOrdinary, againstPrevious,
    perDelay, criteria, pass: Object.values(criteria).every(Boolean)};
  writeFileSync(outputPath, json({protocolCommit, node: process.version, catalogue, units, safety,
    testStart, testLength, denominator, frozenSha256: sha256(frozenBytes), frozen, rules, summary, runs}));
  console.log(summary);
}

const [mode, firstPath, secondPath] = process.argv.slice(2);
if (process.argv.length === 5 && mode === "calibrate") {
  calibrate(firstPath, secondPath);
} else if (process.argv.length === 5 && mode === "test") {
  confirm(firstPath, secondPath);
} else {
  console.error("Usage: e5_replay_safety.js calibrate CALIBRATION.json FROZEN.json");
  console.error("   or: e5_replay_safety.js test FROZEN.json TEST.json");
  process.exitCode = 2;
}
