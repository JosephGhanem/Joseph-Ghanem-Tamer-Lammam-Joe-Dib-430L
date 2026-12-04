ROOT := ../..
PYTHON ?= $(ROOT)/.venv/bin/python
PYB := $(dir $(PYTHON))pyb

.PHONY: install build test clean package
install:
	$(PYTHON) -m pip install -r $(ROOT)/requirements.lock.txt -r $(ROOT)/scripts/sprint2/requirements-tools.txt
build:
	$(PYB) build
test:
	cd $(ROOT) && $(abspath $(PYTHON)) -m scripts.run_tests tests/test_sprint2.py -k $(SERVICE)
clean:
	$(PYB) clean
package:
	$(PYB) package
