CC ?= cc
CFLAGS ?= -O2 -Wall -Wextra -Werror -pedantic
CPPFLAGS ?=
CORE = core/eve.c
HDR = core/eve.h
PYTHON ?= python3
.PHONY: all test test-storage test-storage-v2 sanitize demo runner campaign basins verify-pass01 pass01b verify-pass01b pass02 verify-pass02 pass02b verify-pass02b pass03 verify-pass03 pass04 verify-pass04 pass05 verify-pass05 pass06 verify-pass06 pass08 verify-pass08 clean
all: build/test_eve build/eve_demo
build:
	mkdir -p build
build/test_eve: $(CORE) $(HDR) tests/test_eve.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) tests/test_eve.c -o $@
build/eve_demo: $(CORE) $(HDR) platforms/native/demo.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) platforms/native/demo.c -o $@
test: build/test_eve
	./build/test_eve
build/test_storage: platforms/gbc/storage.c platforms/gbc/storage.h tests/test_storage.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Iplatforms/gbc platforms/gbc/storage.c tests/test_storage.c -o $@
test-storage: build/test_storage
	./build/test_storage
build/test_storage_v2: platforms/gbc/storage.c platforms/gbc/storage.h tests/test_storage_v2.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -DEVE_STORAGE_VERSION=2u -DEVE_STORAGE_PAYLOAD_LEN=148u -Iplatforms/gbc platforms/gbc/storage.c tests/test_storage_v2.c -o $@
test-storage-v2: build/test_storage_v2
	./build/test_storage_v2
sanitize: | build
	$(CC) $(CPPFLAGS) -std=c99 -Wall -Wextra -Werror -pedantic -g -fsanitize=address,undefined -Icore $(CORE) tests/test_eve.c -o build/test_sanitize
	./build/test_sanitize
demo: build/eve_demo
	./build/eve_demo
build/eve_runner: $(CORE) $(HDR) platforms/native/runner.c platforms/native/variants.c platforms/native/variants.h | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) platforms/native/runner.c platforms/native/variants.c -o $@
runner: build/eve_runner
campaign: runner
	$(PYTHON) experiments/e0_campaign.py --runner ./build/eve_runner --out build/pass01
build/eve_basins: $(CORE) $(HDR) platforms/native/basins.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) platforms/native/basins.c -o $@
basins: build/eve_basins
	./build/eve_basins uniform > build/uniform_basins.csv
	./build/eve_basins impulse > build/impulse_basins.csv
verify-pass01: campaign basins
	cmp build/pass01/summary.csv docs/reports/data/pass01/summary.csv
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass01/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass01/traces.bin.gz", "rb").read())'
	cmp build/uniform_basins.csv docs/reports/data/basins/uniform_basins.csv
	cmp build/impulse_basins.csv docs/reports/data/basins/impulse_basins.csv
build/eve_pass01b: $(CORE) $(HDR) platforms/native/pass01b_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) platforms/native/pass01b_runner.c -o $@
pass01b: build/eve_pass01b
	$(PYTHON) experiments/e0_pass01b.py --runner ./build/eve_pass01b --out build/pass01b
verify-pass01b: pass01b
	cmp build/pass01b/summary.csv docs/reports/data/pass01b/summary.csv
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass01b/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass01b/traces.bin.gz", "rb").read())'
build/eve_pass02: $(HDR) platforms/native/pass02_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass02_runner.c -o $@
pass02: build/eve_pass02
	$(PYTHON) experiments/e1_pass02.py --runner ./build/eve_pass02 --out build/pass02
verify-pass02: pass02
	cmp build/pass02/summary.csv docs/reports/data/pass02/summary.csv
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass02/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass02/traces.bin.gz", "rb").read())'
build/eve_pass02b: $(HDR) platforms/native/pass02b_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass02b_runner.c -o $@
pass02b: build/eve_pass02b
	$(PYTHON) experiments/e1_pass02b.py --runner ./build/eve_pass02b --out build/pass02b
verify-pass02b: pass02b
	cmp build/pass02b/summary.csv docs/reports/data/pass02b/summary.csv
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass02b/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass02b/traces.bin.gz", "rb").read())'
build/eve_pass03: $(HDR) platforms/native/pass03_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass03_runner.c -o $@
pass03: build/eve_pass03
	$(PYTHON) experiments/e2_pass03.py --runner ./build/eve_pass03 --out build/pass03
verify-pass03: pass03
	cmp build/pass03/summary.csv docs/reports/data/pass03/summary.csv
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass03/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass03/traces.bin.gz", "rb").read())'
build/eve_pass04: $(HDR) platforms/native/pass04_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass04_runner.c -o $@
pass04: build/eve_pass04
	$(PYTHON) experiments/e3_pass04.py --runner ./build/eve_pass04 --out build/pass04
verify-pass04: pass04
	cmp build/pass04/summary.csv docs/reports/data/pass04/summary.csv
	cmp build/pass04/pairs.csv docs/reports/data/pass04/pairs.csv
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass04/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass04/traces.bin.gz", "rb").read())'
build/eve_pass05: $(HDR) platforms/native/pass05_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass05_runner.c -o $@
pass05: build/eve_pass05
	$(PYTHON) experiments/e4_pass05.py --runner ./build/eve_pass05 --out build/pass05
verify-pass05: pass05
	cmp build/pass05/summary.csv docs/reports/data/pass05/summary.csv
	cmp build/pass05/analysis.json docs/reports/data/pass05/analysis.json
	$(PYTHON) -c 'import gzip, sys; sys.exit(gzip.open("build/pass05/traces.bin.gz", "rb").read() != gzip.open("docs/reports/data/pass05/traces.bin.gz", "rb").read())'
build/eve_pass06: $(HDR) platforms/native/pass06_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass06_runner.c -o $@
pass06: build/eve_pass06
	$(PYTHON) experiments/e5_pass06.py --runner ./build/eve_pass06 --out build/pass06
verify-pass06: pass06
	cmp build/pass06/summary.csv docs/reports/data/pass06/summary.csv
	cmp build/pass06/analysis.json docs/reports/data/pass06/analysis.json
build/eve_pass08: $(HDR) platforms/native/pass08_runner.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore platforms/native/pass08_runner.c -o $@
pass08: build/eve_pass08
	$(PYTHON) experiments/e5_pass08.py --runner ./build/eve_pass08 --out build/pass08
verify-pass08: pass08
	cmp build/pass08/a1_summary.csv docs/reports/data/pass08/a1_summary.csv
	cmp build/pass08/a2_summary.csv docs/reports/data/pass08/a2_summary.csv
	cmp build/pass08/analysis.json docs/reports/data/pass08/analysis.json
clean:
	rm -rf build

include platforms/gbc/gbc.mk
