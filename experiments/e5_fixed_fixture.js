"use strict";

const assert = require("node:assert/strict");
const {mkdirSync, writeFileSync} = require("node:fs");
const {join} = require("node:path");
const {stimulus, pack, warmup} = require("./e5_delay_confirmation");
const {laws, makeBand} = require("./e5_lag_robustness");
const {catalogue, decide} = require("./e5_catalogue_abstention");
const {trainOnly} = require("./e5_lag_selection");
const {retain} = require("./e5_calibrate_abstention");

assert.equal(process.argv.length, 3, "Usage: node experiments/e5_fixed_fixture.js OUTPUT_DIRECTORY");
const out = process.argv[2];
const length = 4096, evaluation = 256, seed = 1473, delay = 6;
const {own, rolls} = stimulus(seed, length + evaluation);
const {band} = makeBand(laws.find(law => law.name === "weak"), delay, own, rolls);
mkdirSync(out, {recursive: true});
const array = (name, bits) => {
  const rows = Buffer.from(pack(bits), "base64").toString("hex").match(/.{1,32}/g);
  return "static const uint8_t " + name + "[] = {\n" +
    rows.map(row => "    " + row.match(/../g).map(hex => "0x" + hex).join(", ") + ",").join("\n") + "\n};\n";
};
writeFileSync(join(out, "e5_fixture.h"), array("emissions", own) + array("responses", band));

const baseline = [128, 128], tables = catalogue.map(() => [128, 128, 128, 128]);
const sums = Array(9).fill(0);
const reference = Buffer.alloc(length * 70 + 2 + evaluation * 8);
let offset = 0, previous = 0;
const emitSums = values => {
  for (const value of values) {
    reference.writeUInt32LE(value, offset);
    offset += 4;
  }
};
const update = (p, target) => (7 * p + target + 4) >> 3;
for (let t = 0; t < length; ++t) {
  const target = 255 * band[t];
  sums[0] += (baseline[previous] - target) ** 2;
  baseline[previous] = update(baseline[previous], target);
  for (const lag of catalogue) {
    const key = 2 * previous + own[t + warmup - lag];
    sums[lag + 1] += (tables[lag][key] - target) ** 2;
    tables[lag][key] = update(tables[lag][key], target);
  }
  for (const value of baseline.concat(tables.flat())) reference[offset++] = value;
  emitSums(sums);
  previous = band[t];
}
const fitted = trainOnly(band, own, catalogue, length);
assert.deepEqual([baseline, tables, sums], [fitted.baseline, fitted.tables, [fitted.baselineError, ...fitted.errors]]);
const lag = catalogue[fitted.selected];
const kept = retain(decide(fitted, length * 255 ** 2), {gain: 25, margin: 30});
reference[offset++] = lag;
reference[offset++] = Number(kept);
const testSums = [0, 0];
for (let t = length; t < length + evaluation; ++t) {
  const target = 255 * band[t];
  testSums[0] += (baseline[previous] - target) ** 2;
  testSums[1] += (tables[lag][2 * previous + own[t + warmup - lag]] - target) ** 2;
  emitSums(testSums);
  previous = band[t];
}
assert.equal(offset, reference.length);
writeFileSync(join(out, "js.bin"), reference);
const sliced = [];
for (let t = 16; t <= length; t += 16) {
  sliced.push(reference.subarray((t - 1) * 70, t * 70));
}
sliced.push(reference.subarray(length * 70));
writeFileSync(join(out, "js-sliced.bin"), Buffer.concat(sliced));
console.log({seed, delay, lag, kept, testSums});
