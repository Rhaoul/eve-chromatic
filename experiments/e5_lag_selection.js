"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {delays, warmup, ticks, train, denominator, stimulus, responseTape, pack, summarize} =
  require("./e5_delay_confirmation");

const protocolCommit = "24c309f72a9495aba5cec0fe81e99bc46a65ea11";
const squaredError = (prediction, target) => (prediction - target) ** 2;
const update = (prediction, target) => (7 * prediction + target + 4) >> 3;
const key = (previous, bit) => 2 * previous + bit;

function fit(responses, emissions, candidates, previous = 0) {
  assert.equal(emissions.length, warmup + responses.length);
  const baseline = [128, 128];
  const tables = candidates.map(() => [128, 128, 128, 128]);
  const errors = candidates.map(() => 0);
  let baselineError = 0;
  for (let t = 0; t < responses.length; ++t) {
    const target = 255 * responses[t];
    baselineError += squaredError(baseline[previous], target);
    baseline[previous] = update(baseline[previous], target);
    for (let i = 0; i < candidates.length; ++i) {
      const cell = key(previous, emissions[warmup + t - candidates[i]]);
      errors[i] += squaredError(tables[i][cell], target);
      tables[i][cell] = update(tables[i][cell], target);
    }
    previous = responses[t];
  }
  const best = Math.min(...errors);
  const selected = errors.indexOf(best);
  return Object.freeze({selected, tied: errors.filter(e => e === best).length > 1, baselineError,
    errors: Object.freeze(errors), baseline: Object.freeze(baseline),
    tables: Object.freeze(tables.map(table => Object.freeze(table)))});
}

function trainOnly(tape, emit, candidates = delays, length = train) {
  assert(length <= tape.length && warmup + length <= emit.length);
  return fit(tape.slice(0, length), emit.slice(0, warmup + length), candidates);
}

function trainWindow(tape, emit, candidates, start, end) {
  assert(start >= 0 && start < end && end <= tape.length && warmup + end <= emit.length);
  return fit(tape.subarray(start, end), emit.subarray(start, warmup + end), candidates,
    start === 0 ? 0 : tape[start - 1]);
}

function evaluate(tape, emit, model, provided, candidates = delays, start = train) {
  const {selected, baseline, tables} = model;
  const sums = {baseline: 0, selected: 0, provided: 0};
  for (let t = start; t < tape.length; ++t) {
    const previous = tape[t - 1];
    const target = 255 * tape[t];
    const prediction = index => tables[index][key(previous, emit[t + warmup - candidates[index]])];
    sums.baseline += squaredError(baseline[previous], target);
    sums.selected += squaredError(prediction(selected), target);
    sums.provided += squaredError(prediction(provided), target);
  }
  const bound = (tape.length - start) * 255 ** 2;
  assert(Object.values(sums).every(n => Number.isInteger(n) && n >= 0 && n <= bound));
  return sums;
}

function archiveFit(model, candidates = delays) {
  return {lag: candidates[model.selected], tied: model.tied,
    baselineError: model.baselineError, errors: model.errors,
    baseline: model.baseline, tables: model.tables};
}

function trial(tape, replay, own, other, provided) {
  const arms = [[tape, own], [replay, other]];
  const fitted = arms.map(([band, emit]) => trainOnly(band, emit));
  for (const [i, [band, emit]] of arms.entries()) {
    const changedBand = band.map((bit, t) => t >= train ? 1 - bit : bit);
    const changedEmit = emit.map((bit, t) => t >= warmup + train ? 1 - bit : bit);
    assert.deepEqual(trainOnly(changedBand, changedEmit), fitted[i]);
  }
  return arms.map(([band, emit], i) => ({
    training: archiveFit(fitted[i]),
    evaluation: evaluate(band, emit, fitted[i], provided),
  }));
}

function summarizeDelay(entries, delay) {
  const gains = (arm, model) => (arm.evaluation.baseline - arm.evaluation[model]) / denominator;
  const selectR = entries.map(({arms}) => gains(arms[0], "selected"));
  const selectJ = entries.map(({arms}) => gains(arms[1], "selected"));
  const providedR = entries.map(({arms}) => gains(arms[0], "provided"));
  const providedJ = entries.map(({arms}) => gains(arms[1], "provided"));
  const counts = i => delays.map(lag => entries.filter(({arms}) => arms[i].training.lag === lag).length);
  const reactiveChoices = counts(0);
  return {
    delay, correct: reactiveChoices[delays.indexOf(delay)], reactiveChoices, replayChoices: counts(1),
    ties: [0, 1].map(i => entries.filter(({arms}) => arms[i].training.tied).length),
    reactive: summarize(selectR), replay: summarize(selectJ),
    contrast: summarize(selectR.map((gain, i) => gain - selectJ[i])),
    providedReactive: summarize(providedR), providedReplay: summarize(providedJ),
    lossVsProvided: summarize(providedR.map((gain, i) => gain - selectR[i])),
  };
}

function run() {
  const runs = [];
  const controls = {seedProblems: [], baselineMismatches: [], leakageChecks: 0, frozenEvaluations: 0};
  for (let seed = 129; seed <= 192; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed);
    if (initial.includes(0) || own.every((bit, i) => bit === other[i])) controls.seedProblems.push(seed);
    const entries = delays.map((delay, provided) => {
      const tape = responseTape(own, rolls, delay);
      const replay = tape.slice();
      assert.deepEqual(tape, replay);
      const arms = trial(tape, replay, own, other, provided);
      if (arms[0].training.baselineError !== arms[1].training.baselineError ||
          arms[0].evaluation.baseline !== arms[1].evaluation.baseline)
        controls.baselineMismatches.push([seed, delay]);
      controls.leakageChecks += arms.length;
      controls.frozenEvaluations += arms.length;
      assert.deepEqual(tape, replay);
      return {delay, tape: pack(tape), sha256: createHash("sha256").update(tape).digest("hex"), arms};
    });
    runs.push({seed, initial, entries});
  }
  const summary = delays.map((delay, i) => summarizeDelay(runs.map(r => r.entries[i]), delay));
  const main = summary[delays.indexOf(3)];
  const criteria = {
    recovery: main.correct >= 58,
    reactiveMean: main.reactive.mean >= 0.03,
    replayMean: Math.abs(main.replay.mean) <= 0.01,
    contrastLower: main.contrast.ci95[0] > 0,
    controls: controls.seedProblems.length === 0 && controls.baselineMismatches.length === 0,
  };
  return {protocolCommit, node: process.version, delays, denominator, controls,
    criteria, pass: Object.values(criteria).every(Boolean), summary, runs};
}

module.exports = {trainOnly, trainWindow, evaluate, archiveFit};

if (require.main === module) {
  if (process.argv.length !== 3) {
    console.error("Usage: node experiments/e5_lag_selection.js OUTPUT.json");
    process.exitCode = 2;
  } else {
    const result = run();
    writeFileSync(process.argv[2], JSON.stringify(result) + "\n");
    const {controls, criteria, pass, summary} = result;
    console.log(JSON.stringify({controls, criteria, pass, summary}, null, 2));
    process.exitCode = pass ? 0 : 1;
  }
}
