# Included after the native targets, so the default build remains native.
LCC ?= $(if $(GBDK_HOME),$(GBDK_HOME)/bin/lcc,lcc)
GBC_SRC := platforms/gbc
GBC_DIR := build/gbc
PARITY_DIR := build/gbc-parity
GBC_FLAGS := -msm83:gb -debug -Wf--std-c99 -Icore
GBC_OBJECTS := $(GBC_DIR)/eve.o $(GBC_DIR)/main.o $(GBC_DIR)/parity.o

.PHONY: gbc gbc-reference gbc-compare gbc-e2 gbc-e5 gbc-e6 gbc-p08 gbc-p09 gbc-p10
gbc: $(GBC_DIR)/eve.gbc
	test "$$(wc -c < $<)" -eq 32768

gbc-e2: $(GBC_DIR)/eve_e2.gbc
	test "$$(wc -c < $<)" -eq 32768

gbc-e5: $(GBC_DIR)/eve_e5.gbc
	test "$$(wc -c < $<)" -eq 32768

gbc-e6: $(GBC_DIR)/eve_e6.gbc
	test "$$(wc -c < $<)" -eq 32768

gbc-p08: $(GBC_DIR)/eve_p08.gbc
	test "$$(wc -c < $<)" -eq 32768

gbc-p09: $(GBC_DIR)/eve_p09.gbc
	test "$$(wc -c < $<)" -eq 32768

gbc-p10: $(GBC_DIR)/eve_p10.gbc
	test "$$(wc -c < $<)" -eq 32768

$(GBC_DIR)/eve_e2.gbc: $(GBC_SRC)/e2_main.c $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE2_GBC -o $@ $<

$(GBC_DIR)/eve_e5.gbc: $(GBC_SRC)/e5_main.c $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE5_GBC -o $@ $<

$(GBC_DIR)/eve_e6.gbc: $(GBC_SRC)/e6_main.c $(GBC_SRC)/storage.c $(GBC_SRC)/storage.h $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0x1B -Wm-ya1 -Wf--std-c99 -I$(GBC_SRC) -o $@ $(GBC_SRC)/e6_main.c $(GBC_SRC)/storage.c

$(GBC_DIR)/eve_p08.gbc: $(GBC_SRC)/p08_main.c $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DP08_GBC -o $@ $<

$(GBC_DIR)/eve_p09.gbc: $(GBC_SRC)/p09_main.c $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DP09_GBC -o $@ $<

$(GBC_DIR)/eve_p10.gbc: $(GBC_SRC)/p10_main.c $(GBC_SRC)/storage.c $(GBC_SRC)/storage.h $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0x1B -Wm-ya1 -Wf--std-c99 -DEVE_STORAGE_VERSION=2u -DEVE_STORAGE_PAYLOAD_LEN=148u -I$(GBC_SRC) -o $@ $(GBC_SRC)/p10_main.c $(GBC_SRC)/storage.c

$(GBC_DIR) $(PARITY_DIR):
	mkdir -p $@

$(GBC_DIR)/eve.o: core/eve.c core/eve.h $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" $(GBC_FLAGS) -c -o $@ $<

$(GBC_DIR)/%.o: $(GBC_SRC)/%.c $(GBC_SRC)/parity.h core/eve.h $(GBC_SRC)/gbc.mk | $(GBC_DIR)
	"$(LCC)" $(GBC_FLAGS) -c -o $@ $<

$(GBC_DIR)/eve.gbc: $(GBC_OBJECTS)
	"$(LCC)" -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -o $@ $^

gbc-reference: $(PARITY_DIR)/native.bin

$(PARITY_DIR)/reference: $(GBC_SRC)/parity_native.c $(GBC_SRC)/parity.c core/eve.c $(GBC_SRC)/parity.h core/eve.h | $(PARITY_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(filter %.c,$^) -o $@

$(PARITY_DIR)/native.bin: $(PARITY_DIR)/reference
	$< $@

gbc-compare: gbc-reference
	$(PYTHON) -c "import filecmp, sys; sys.exit(0 if filecmp.cmp(sys.argv[1], sys.argv[2], shallow=False) else 'Emulator states differ from native states')" $(PARITY_DIR)/native.bin $(PARITY_DIR)/emulator.bin
