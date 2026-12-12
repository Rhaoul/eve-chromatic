"use strict";

const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {writeFileSync} = require("node:fs");
const {delays, warmup, train, denominator, stimulus, pack, summarize} =
  require("./e5_delay_confirmation");
const {trainOnly, evaluate, archiveFit} = require("./e5_lag_selection");
const {laws, makeBand} = require("./e5_lag_robustness");

const protocolCommit = "e57e496c4b9261a5a1740a28427ad0d6c472c76a";
const catalogue = [0, 1, 2, 3, 4, 5, 6, 7];
const conditions = laws.flatMap(law => (law.gate ? catalogue : [null]).map(delay => ({law, delay})));

function decide(fit, trainingDenominator = denominator) {
  const [best, second] = [...fit.errors].sort((a, b) => a - b);
  const gain = fit.baselineError - best;
  const margin = second - best;
  const gainPass = gain * 50 >= trainingDenominator;
  const marginPass = margin * 100 >= trainingDenominator;
  return Object.freeze({retain: gainPass && marginPass, gain, margin, gainPass, marginPass});
}

function measure(tape, emit) {
  const alteredTape = tape.map((bit, t) => t < train ? bit : 1 - bit);
  const alteredEmit = emit.map((bit, i) => i < warmup + train ? bit : 1 - bit);
  const narrow = trainOnly(tape, emit, delays);
  const wide = trainOnly(tape, emit, catalogue);
  const decision = decide(wide);
  assert.deepEqual(trainOnly(alteredTape, alteredEmit, delays), narrow);
  const alteredWide = trainOnly(alteredTape, alteredEmit, catalogue);
  assert.deepEqual(alteredWide, wide);
  assert.deepEqual(decide(alteredWide), decision);
  assert.equal(narrow.baselineError, wide.baselineError);
  assert.deepEqual(narrow.baseline, wide.baseline);
  const a = evaluate(tape, emit, narrow, narrow.selected, delays);
  const b = evaluate(tape, emit, wide, wide.selected, catalogue);
  assert.equal(a.baseline, b.baseline);
  return {
    current: {training: archiveFit(narrow, delays), error: a.selected},
    expanded: {training: archiveFit(wide, catalogue), error: b.selected},
    gated: {decision, error: decision.retain ? b.selected : b.baseline},
    baseline: b.baseline,
  };
}

function lagFor(arm, variant) {
  if (variant === "gated") return arm.gated.decision.retain ? arm.expanded.training.lag : null;
  return arm[variant].training.lag;
}

function measureChoices(arms, variant, delay) {
  const chosen = arms.map(arm => lagFor(arm, variant));
  const histogram = catalogue.map(lag => chosen.filter(x => x === lag).length);
  const abstained = chosen.filter(x => x === null).length;
  const ties = arms.filter(arm => (variant === "gated" ? arm.expanded : arm[variant]).training.tied).length;
  return {histogram, ties, abstained, retained: chosen.length - abstained,
    correct: delay === null ? null : histogram[delay],
    wrong: delay === null ? null : chosen.length - abstained - histogram[delay]};
}

function metrics(entries, delay, variant) {
  const r = entries.map(({arms}) => arms[0]);
  const j = entries.map(({arms}) => arms[1]);
  const gain = arm => (arm.baseline - arm[variant].error) / denominator;
  return {reactive: summarize(r.map(gain)), replay: summarize(j.map(gain)),
    contrast: summarize(entries.map(({arms}) => gain(arms[0]) - gain(arms[1]))),
    reactiveChoices: measureChoices(r, variant, delay), replayChoices: measureChoices(j, variant, null)};
}

function abstentionCounts(arms) {
  const failGain = arms.filter(a => !a.gated.decision.gainPass).length;
  const failMargin = arms.filter(a => !a.gated.decision.marginPass).length;
  const failBoth = arms.filter(a => !a.gated.decision.gainPass && !a.gated.decision.marginPass).length;
  return {failGain, failMargin, failBoth};
}

function summarizeCondition({law, delay}, entries) {
  const current = metrics(entries, delay, "current");
  const expanded = metrics(entries, delay, "expanded");
  const gated = metrics(entries, delay, "gated");
  const gainDiff = (arm, first, second) => (arm[second].error - arm[first].error) / denominator;
  const contrastDiff = (first, second) => summarize(entries.map(({arms: [r, j]}) =>
    gainDiff(r, first, second) - gainDiff(j, first, second)));
  const criteria = {replayRetention: gated.replayChoices.retained <= 6};
  if (delay === null) {
    const {mean, ci95} = gated.contrast;
    criteria.autonomousRetention = gated.reactiveChoices.retained <= 6;
    criteria.autonomousContrast = Math.abs(mean) <= 0.01 && ci95[0] <= 0 && ci95[1] >= 0;
  } else if (law.name !== "weak") {
    criteria.expandedCorrect = expanded.reactiveChoices.correct >= 58;
    criteria.gatedCorrect = gated.reactiveChoices.correct >= 58;
    criteria.gatedReactiveGain = gated.reactive.mean >= 0.03;
    criteria.gatedReplayGain = Math.abs(gated.replay.mean) <= 0.01;
    criteria.gatedContrast = gated.contrast.ci95[0] > 0;
  }
  return {law: law.name, delay, current, expanded, gated, criteria,
    expandedVsCurrent: contrastDiff("expanded", "current"),
    gatedVsExpanded: contrastDiff("gated", "expanded"),
    reasons: [0, 1].map(i => abstentionCounts(entries.map(e => e.arms[i]))),
    interventions: entries.reduce((sum, e) => sum + e.interventions, 0)};
}

function run() {
  const runs = [];
  for (let seed = 257; seed <= 320; ++seed) {
    const {initial, own, other, rolls} = stimulus(seed);
    assert(!initial.includes(0));
    assert(own.some((bit, i) => bit !== other[i]));
    const entries = conditions.map(({law, delay}) => {
      const {band, interventions} = makeBand(law, delay, own, rolls);
      const replay = band.slice();
      const replayAt = (t, _bit) => replay[t];
      assert(band.every((y, t) => y === replayAt(t, 0) && y === replayAt(t, 1)));
      const arms = [measure(band, own), measure(replay, other)];
      assert.deepEqual(band, replay);
      assert.equal(arms[0].baseline, arms[1].baseline);
      assert.equal(arms[0].current.training.baselineError, arms[1].current.training.baselineError);
      return {tape: pack(band), sha256: createHash("sha256").update(band).digest("hex"), interventions, arms};
    });
    runs.push({seed, initial, entries});
  }
  const summary = conditions.map((condition, i) => summarizeCondition(condition, runs.map(r => r.entries[i])));
  const controls = {pairs: runs.length * conditions.length, arms: 2 * runs.length * conditions.length};
  return {protocolCommit, node: process.version, currentCatalogue: delays, catalogue, denominator,
    controls, summary, runs};
}

module.exports = {catalogue, decide};

if (require.main === module) {
  if (process.argv.length !== 3) {
    console.error("Usage: node experiments/e5_catalogue_abstention.js OUTPUT.json");
    process.exitCode = 2;
  } else {
    const result = run();
    writeFileSync(process.argv[2], JSON.stringify(result) + "\n");
    console.table(result.summary.map(({law, delay, current, expanded, gated, criteria}) => ({
      law, delay, current: current.reactiveChoices.correct, expanded: expanded.reactiveChoices.correct,
      gated: gated.reactiveChoices.correct, replayRetained: gated.replayChoices.retained,
      failures: Object.keys(criteria).filter(k => !criteria[k]).join(", "),
    })));
  }
}
