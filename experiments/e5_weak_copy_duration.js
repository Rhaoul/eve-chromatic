"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {warmup, train, denominator, stimulus, pack, summarize} = require("./e5_delay_confirmation");
const {trainOnly, evaluate, archiveFit} = require("./e5_lag_selection");
const {laws, makeBand} = require("./e5_lag_robustness");
const {catalogue, decide} = require("./e5_catalogue_abstention");

const protocolCommit = "a2e091f265f63b9496d68e5d87e8c8f68010961d";
const lengths = [train, 1024, 4096];
const testStart = lengths.at(-1), testLength = denominator / 255 ** 2;
const tapeLength = testStart + testLength;
const weak = laws.find(law => law.name === "weak");
const autonomous = laws.find(law => law.name === "autonomous");
const conditions = [...catalogue.map(delay => ({law: weak, delay})), {law: autonomous, delay: null}];

function measure(band, emit, length) {
  const fitted = trainOnly(band, emit, catalogue, length);
  const trainingDenominator = length * 255 ** 2;
  const decision = decide(fitted, trainingDenominator);
  const changedBand = band.map((bit, t) => t < length ? bit : 1 - bit);
  const changedEmit = emit.map((bit, t) => t < warmup + length ? bit : 1 - bit);
  const changed = trainOnly(changedBand, changedEmit, catalogue, length);
  assert.deepEqual(changed, fitted);
  assert.deepEqual(decide(changed, trainingDenominator), decision);
  const {baseline, selected} = evaluate(band, emit, fitted, fitted.selected, catalogue, testStart);
  return {training: archiveFit(fitted, catalogue), decision, baseline, selected,
    gated: decision.retain ? selected : baseline};
}

function choices(items, delay) {
  const histogram = catalogue.map(lag => items.filter(a => a.training.lag === lag).length);
  const retained = items.filter(a => a.decision.retain);
  const correct = delay === null ? null : histogram[delay];
  const retainedCorrect = delay === null ? null : retained.filter(a => a.training.lag === delay).length;
  return {histogram, correct, retained: retained.length, retainedCorrect,
    retainedWrong: delay === null ? null : retained.length - retainedCorrect,
    rejectedCorrect: delay === null ? null : correct - retainedCorrect,
    failGain: items.filter(a => !a.decision.gainPass).length,
    failMargin: items.filter(a => !a.decision.marginPass).length,
    ties: items.filter(a => a.training.tied).length};
}

const gain = (arm, variant) => (arm.baseline - arm[variant]) / denominator;
const mean = xs => xs.reduce((sum, x) => sum + x, 0) / xs.length;
const isCorrect = (arm, delay) => Number(arm.training.lag === delay);
const retainedCorrect = (arm, delay) => Number(arm.decision.retain) * isCorrect(arm, delay);

function perCondition(runs, conditionIndex, lengthIndex) {
  const {law, delay} = conditions[conditionIndex];
  const pairs = runs.map(run => run.entries[conditionIndex].lengths[lengthIndex]);
  const [r, j] = [0, 1].map(i => pairs.map(pair => pair[i]));
  const performance = variant => ({
    reactive: summarize(r.map(a => gain(a, variant))), replay: summarize(j.map(a => gain(a, variant))),
    contrast: summarize(pairs.map(([a, b]) => gain(a, variant) - gain(b, variant))),
  });
  return {law: law.name, delay, reactiveChoices: choices(r, delay), replayChoices: choices(j, null),
    selected: performance("selected"), gated: performance("gated")};
}

function compare(runs, lengthIndex) {
  const weakConditions = conditions.slice(0, -1);
  const differences = score => summarize(runs.map(run => mean(weakConditions.map(({delay}, i) =>
    score(run.entries[i].lengths[lengthIndex], delay) - score(run.entries[i].lengths[0], delay)))));
  const newBySeed = [];
  for (const {seed, entries} of runs) {
    entries.forEach((entry, i) => entry.lengths[lengthIndex].forEach((arm, j) => {
      if ((j === 1 || conditions[i].delay === null) && arm.decision.retain &&
          !entry.lengths[0][j].decision.retain) newBySeed.push({seed, condition: i, arm: j});
    }));
  }
  return {
    correctIncrease: differences(([r], delay) => isCorrect(r, delay)),
    gatedCorrectIncrease: differences(([r], delay) => retainedCorrect(r, delay)),
    selectedReactiveGainChange: differences(([r]) => gain(r, "selected")),
    gatedReactiveGainChange: differences(([r]) => gain(r, "gated")),
    selectedContrastChange: differences(([r, j]) => gain(r, "selected") - gain(j, "selected")),
    gatedContrastChange: differences(([r, j]) => gain(r, "gated") - gain(j, "gated")),
    newFalseRetentions: newBySeed,
  };
}

function run() {
  const runs = [];
  for (let seed = 321; seed <= 384; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed, tapeLength);
    assert(!initial.includes(0));
    const entries = conditions.map(({law, delay}) => {
      const {band, interventions} = makeBand(law, delay, own, rolls);
      const replay = band.slice();
      const replayAt = (t, _bit) => replay[t];
      assert(band.every((y, t) => y === replayAt(t, 0) && y === replayAt(t, 1)));
      const trained = lengths.map(length => {
        const arms = [measure(band, own, length), measure(replay, other, length)];
        assert.equal(arms[0].baseline, arms[1].baseline);
        assert.equal(arms[0].training.baselineError, arms[1].training.baselineError);
        return arms;
      });
      assert.deepEqual(band, replay);
      return {tape: pack(band), sha256: createHash("sha256").update(band).digest("hex"),
        interventions, lengths: trained};
    });
    runs.push({seed, initial, entries});
  }
  const summary = lengths.map((length, i) => {
    const conditionsSummary = conditions.map((_, j) => perCondition(runs, j, i));
    const weakSummary = conditionsSummary.slice(0, -1);
    const total = (arm, key) => weakSummary.reduce((n, row) => n + row[arm][key], 0);
    return {length, conditions: conditionsSummary, totals: {
      correct: total("reactiveChoices", "correct"),
      retainedCorrect: total("reactiveChoices", "retainedCorrect"),
      retainedWrong: total("reactiveChoices", "retainedWrong"),
      replayRetained: total("replayChoices", "retained"),
      autonomousReactiveRetained: conditionsSummary.at(-1).reactiveChoices.retained,
      autonomousReplayRetained: conditionsSummary.at(-1).replayChoices.retained,
      selectedGain: mean(weakSummary.map(row => row.selected.reactive.mean)),
      gatedGain: mean(weakSummary.map(row => row.gated.reactive.mean)),
      selectedReplayGain: mean(weakSummary.map(row => row.selected.replay.mean)),
      gatedReplayGain: mean(weakSummary.map(row => row.gated.replay.mean)),
    }, against256: i === 0 ? null : compare(runs, i)};
  });
  const main = summary.at(-1);
  const criteria = {
    halfRetainedCorrect: main.totals.retainedCorrect >= 256,
    retainedCorrectIncrease: main.against256.gatedCorrectIncrease.ci95[0] > 0,
    positiveGatedGain: main.totals.gatedGain > 0,
    noNewReplayRetentions: main.against256.newFalseRetentions.every(row => row.arm === 0),
  };
  return {protocolCommit, node: process.version, catalogue, lengths, testStart, testLength, denominator,
    criteria, pass: Object.values(criteria).every(Boolean), summary, runs};
}

module.exports = {conditions, tapeLength, testStart, testLength};

if (require.main === module) {
  if (process.argv.length !== 3) {
    console.error("Usage: node experiments/e5_weak_copy_duration.js OUTPUT.json");
    process.exitCode = 2;
  } else {
    const result = run();
    writeFileSync(process.argv[2], JSON.stringify(result) + "\n");
    console.table(result.summary.map(({length, totals}) => ({length, ...totals})));
    console.log(result.criteria, result.summary.at(-1).against256);
  }
}
