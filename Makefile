PYTHON ?= python

.PHONY: all release baseline regression test check-live strict-portal clean

all: release

baseline:
	$(PYTHON) tools/baseline.py

regression:
	$(PYTHON) -m unittest discover -s tests/regression -v

release:
	$(PYTHON) build_all.py

test:
	$(PYTHON) -m unittest discover -s tests/regression -v
	$(PYTHON) -m unittest discover -s tests -p "test_*.py" -v

check-live:
	$(PYTHON) package_release.py --check-live
	$(PYTHON) tools/link_check.py --live

strict-portal:
	$(PYTHON) build_final_portal.py --strict

clean:
	$(PYTHON) -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in [pathlib.Path('release')] + list(pathlib.Path('.').rglob('__pycache__'))]"
