CC ?= cc
CFLAGS ?= -O2 -Wall -Wextra -Werror -pedantic
CPPFLAGS ?=
CORE = core/eve.c
HDR = core/eve.h
.PHONY: all test sanitize demo clean
all: build/test_eve build/eve_demo
build:
	mkdir -p build
build/test_eve: $(CORE) $(HDR) tests/test_eve.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) tests/test_eve.c -o $@
build/eve_demo: $(CORE) $(HDR) platforms/native/demo.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 -Icore $(CORE) platforms/native/demo.c -o $@
test: build/test_eve
	./build/test_eve
sanitize: | build
	$(CC) $(CPPFLAGS) -std=c99 -Wall -Wextra -Werror -pedantic -g -fsanitize=address,undefined -Icore $(CORE) tests/test_eve.c -o build/test_sanitize
	./build/test_sanitize
demo: build/eve_demo
	./build/eve_demo
clean:
	rm -rf build
