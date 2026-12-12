"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {readFileSync, writeFileSync} = require("node:fs");
const {warmup, denominator, stimulus, pack, summarize} = require("./e5_delay_confirmation");
const {trainOnly, evaluate, archiveFit} = require("./e5_lag_selection");
const {makeBand} = require("./e5_lag_robustness");
const {catalogue, decide} = require("./e5_catalogue_abstention");
const {conditions, tapeLength, testStart, testLength} = require("./e5_weak_copy_duration");

const protocolCommit = "fc893b73efb6d40d172da42e774d316eb78ea57c";
const grid = [0, 2, 4, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 200];
const fixed = {gain: 200, margin: 100};
const units = 10000, trainDenominator = testStart * 255 ** 2;
const sha256 = value => createHash("sha256").update(value).digest("hex");
const json = value => JSON.stringify(value) + "\n";

function retain(arm, threshold, trainingDenominator = trainDenominator) {
  return threshold !== null && arm.gain * units >= threshold.gain * trainingDenominator &&
    arm.margin * units >= threshold.margin * trainingDenominator;
}

function measure(band, emit, length, threshold, split) {
  const fitted = trainOnly(band, emit, catalogue, testStart);
  const training = archiveFit(fitted, catalogue);
  const {gain, margin} = decide(fitted, trainDenominator);
  const arm = {training, gain, margin};
  if (length === tapeLength) {
    const alternateBand = band.map((bit, t) => t < testStart ? bit : 1 - bit);
    const alternateEmit = emit.map((bit, t) => t < warmup + testStart ? bit : 1 - bit);
    const alternate = trainOnly(alternateBand, alternateEmit, catalogue, testStart);
    assert.deepEqual(alternate, fitted);
    const alternateDecision = decide(alternate, trainDenominator);
    assert.equal(retain(alternateDecision, fixed), retain(arm, fixed));
    assert.equal(retain(alternateDecision, threshold), retain(arm, threshold));
    const sums = evaluate(band, emit, fitted, fitted.selected, catalogue, testStart);
    Object.assign(arm, {baseline: sums.baseline, selected: sums.selected,
      fixedRetained: retain(arm, fixed), calibratedRetained: retain(arm, threshold)});
    if (split !== undefined) {
      assert(split > testStart && split < band.length);
      const before = evaluate(band.subarray(0, split), emit, fitted, fitted.selected, catalogue, testStart);
      const after = evaluate(band, emit, fitted, fitted.selected, catalogue, split);
      assert.equal(before.baseline + after.baseline, sums.baseline);
      assert.equal(before.selected + after.selected, sums.selected);
      arm.halves = [before, after].map(({baseline, selected}) => ({baseline, selected}));
    }
  }
  return arm;
}

function collect(first, last, length, threshold, bandConditions = conditions) {
  const runs = [];
  for (let seed = first; seed <= last; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed, length);
    assert(!initial.includes(0));
    assert(own.some((bit, i) => bit !== other[i]));
    const entries = bandConditions.map(({law, delay, delayAt, split}) => {
      const {band, interventions} = makeBand(law, delayAt ?? delay, own, rolls);
      const replay = band.slice();
      const replayAt = (t, _bit) => replay[t];
      assert(band.every((y, t) => y === replayAt(t, 0) && y === replayAt(t, 1)));
      const arms = [measure(band, own, length, threshold, split), measure(replay, other, length, threshold, split)];
      assert.deepEqual(band, replay);
      assert.equal(arms[0].training.baselineError, arms[1].training.baselineError);
      if (length === tapeLength) assert.equal(arms[0].baseline, arms[1].baseline);
      if (split !== undefined) {
        assert.deepEqual(arms[0].halves.map(x => x.baseline), arms[1].halves.map(x => x.baseline));
      }
      return {delay, tape: pack(band), sha256: sha256(band), interventions, arms};
    });
    runs.push({seed, initial, entries});
  }
  return runs;
}

function counts(runs, threshold) {
  const totals = {correct: 0, wrong: 0, replay: 0, autonomous: 0};
  for (const {entries} of runs) {
    for (const {delay, arms: [r, j]} of entries) {
      if (retain(j, threshold)) ++totals.replay;
      if (!retain(r, threshold)) continue;
      if (delay === null) ++totals.autonomous;
      else if (r.training.lag === delay) ++totals.correct;
      else ++totals.wrong;
    }
  }
  return totals;
}

function rankThresholds(a, b) {
  return b.correct - a.correct || a.wrong - b.wrong ||
    b.threshold.margin - a.threshold.margin || b.threshold.gain - a.threshold.gain;
}

function calibrate(outputPath, frozenPath) {
  const runs = collect(385, 448, testStart, null);
  const tested = grid.flatMap(gain => grid.map(margin => {
    const threshold = {gain, margin};
    return {threshold, ...counts(runs, threshold)};
  }));
  const admissible = tested.filter(row => row.replay === 0 && row.autonomous === 0);
  admissible.sort(rankThresholds);
  const chosen = admissible[0] ?? null;
  const data = json({protocolCommit, node: process.version, catalogue, units, grid, trainDenominator,
    admissible: admissible.length, chosen, fixed: counts(runs, fixed), tested, runs});
  writeFileSync(outputPath, data);
  const frozen = {protocolCommit, calibrationSha256: sha256(data), chosen};
  writeFileSync(frozenPath, json(frozen));
  console.log(frozen, "admissible:", admissible.length, "of", tested.length,
    "fixed:", counts(runs, fixed));
}

const mean = xs => xs.reduce((sum, item) => sum + item, 0) / xs.length;
const gainOf = (arm, retained) => retained ? (arm.baseline - arm.selected) / denominator : 0;
const exact = (entry, key) => Number(entry.arms[0][key] && entry.arms[0].training.lag === entry.delay);

function test(frozenPath, outputPath) {
  const frozenBytes = readFileSync(frozenPath);
  const frozen = JSON.parse(frozenBytes);
  assert.equal(frozen.protocolCommit, protocolCommit);
  const calibrated = frozen.chosen?.threshold ?? null;
  const runs = collect(449, 512, tapeLength, calibrated);
  const keys = ["fixedRetained", "calibratedRetained"];
  const totals = threshold => ({
    ...counts(runs, threshold),
    autonomousReplay: runs.filter(({entries}) => retain(entries.at(-1).arms[1], threshold)).length,
    reactiveGain: mean(runs.map(({entries}) => mean(entries.slice(0, -1).map(
      ({arms: [r]}) => gainOf(r, retain(r, threshold)))))),
    replayGain: mean(runs.map(({entries}) => mean(entries.slice(0, -1).map(
      ({arms: [, j]}) => gainOf(j, retain(j, threshold)))))),
  });
  const fixedTotals = totals(fixed), calibratedTotals = totals(calibrated);
  const correctIncrease = summarize(runs.map(({entries}) => mean(entries.slice(0, -1).map(
    entry => exact(entry, keys[1]) - exact(entry, keys[0])))));
  const gainIncrease = summarize(runs.map(({entries}) => mean(entries.slice(0, -1).map(
    ({arms: [r]}) => gainOf(r, r[keys[1]]) - gainOf(r, r[keys[0]])))));
  const contrastIncrease = summarize(runs.map(({entries}) => mean(entries.slice(0, -1).map(
    ({arms: [r, j]}) => gainOf(r, r[keys[1]]) - gainOf(r, r[keys[0]]) -
      gainOf(j, j[keys[1]]) + gainOf(j, j[keys[0]])))));
  const newFalseRetentions = [];
  for (const {seed, entries} of runs) {
    entries.forEach(({delay, arms}) => arms.forEach((arm, i) => {
      if ((i === 1 || delay === null) && arm[keys[1]] && !arm[keys[0]]) {
        newFalseRetentions.push({seed, delay, arm: i === 1 ? "replay" : "autonomous"});
      }
    }));
  }
  const perDelay = catalogue.map(delay => {
    const rows = runs.map(run => run.entries[delay]);
    return {delay, raw: rows.filter(({arms: [r]}) => r.training.lag === delay).length,
      fixedCorrect: rows.filter(row => exact(row, keys[0])).length,
      calibratedCorrect: rows.filter(row => exact(row, keys[1])).length,
      calibratedWrong: rows.filter(({arms: [r]}) => r[keys[1]] && r.training.lag !== delay).length,
      fixedReplay: rows.filter(({arms: [,j]}) => j[keys[0]]).length,
      calibratedReplay: rows.filter(({arms: [,j]}) => j[keys[1]]).length};
  });
  const criteria = {halfRetainedCorrect: calibratedTotals.correct >= 256,
    correctIncrease: correctIncrease.ci95[0] > 0, positiveGain: calibratedTotals.reactiveGain > 0,
    noNewFalseRetentions: newFalseRetentions.length === 0};
  const summary = {rawCorrect: perDelay.reduce((sum, d) => sum + d.raw, 0), fixedTotals,
    calibratedTotals, correctIncrease, gainIncrease, contrastIncrease, newFalseRetentions, perDelay,
    criteria, pass: Object.values(criteria).every(Boolean)};
  writeFileSync(outputPath, json({protocolCommit, node: process.version, catalogue, trainDenominator,
    denominator, units, testStart, testLength, frozenSha256: sha256(frozenBytes), frozen, summary, runs}));
  console.log(summary);
}

module.exports = {grid, fixed, units, retain, collect, counts, rankThresholds};

if (require.main === module) {
  const [mode, firstPath, secondPath] = process.argv.slice(2);
  if (process.argv.length === 5 && mode === "calibrate") {
    calibrate(firstPath, secondPath);
  } else if (process.argv.length === 5 && mode === "test") {
    test(firstPath, secondPath);
  } else {
    console.error("Usage: e5_calibrate_abstention.js calibrate CALIBRATION.json FROZEN.json");
    console.error("   or: e5_calibrate_abstention.js test FROZEN.json TEST.json");
    process.exitCode = 2;
  }
}
