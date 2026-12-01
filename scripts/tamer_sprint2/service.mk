ROOT := ../..
PYTHON ?= $(abspath $(ROOT)/.venv/bin/python)
PYB := $(dir $(PYTHON))pyb

.PHONY: install build test clean package
install:
	$(PYTHON) -m pip install -r $(ROOT)/requirements.lock.txt -r $(ROOT)/scripts/tamer_sprint2/tools.txt
build:
	$(PYB) build
test:
	cd $(ROOT) && $(PYTHON) -m scripts.run_tests tests/test_tamer_services.py -k '$(SELECTOR)'
clean:
	rm -rf target
package:
	$(PYB) package
