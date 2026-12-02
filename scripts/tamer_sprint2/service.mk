ROOT := ../..
PYTHON ?= $(abspath $(ROOT)/.venv/bin/python)
TEST_FILES ?= tests/test_tamer_services.py
PYB := $(dir $(PYTHON))pyb

.PHONY: install build test clean package
install:
	$(PYTHON) -m pip install -r $(ROOT)/requirements.lock.txt -r $(ROOT)/scripts/tamer_sprint2/tools.txt
build:
	$(PYB) build
test:
	cd $(ROOT) && $(PYTHON) -m scripts.run_tests $(TEST_FILES) -k '$(SELECTOR)'
clean:
	rm -rf target
package:
	$(PYB) package
