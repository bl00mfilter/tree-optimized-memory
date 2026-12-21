SHELL=/bin/bash
.PHONY: build datasets test benchmark-before benchmark-after benchmark-compare benchmark-report benchmark-all verify
.NOTPARALLEL:
build:
	@for v in original optimized; do make -C $$v clean && CFLAGS='-O2 -g' make -C $$v -j2 || exit 1; done
	gcc -O2 benchmarks/scripts/measure.c -o benchmarks/scripts/measure
datasets:
	python3 benchmarks/generate_dataset.py
test: build
	python3 tests/differential_tests.py
benchmark-before: build datasets
	sha256sum original/tree >benchmarks/before/SHA256
	python3 benchmarks/run_benchmarks.py before
	python3 benchmarks/profile.py before
	bash benchmarks/scripts/diagnose.sh original before
	python3 benchmarks/plot_results.py before
benchmark-after: build datasets
	sha256sum optimized/tree >benchmarks/after/SHA256
	python3 benchmarks/run_benchmarks.py after
	python3 benchmarks/profile.py after
	bash benchmarks/scripts/diagnose.sh optimized after
	bash tests/sanitized.sh
benchmark-compare: build datasets
	python3 benchmarks/run_benchmarks.py comparison
	python3 benchmarks/scripts/control.py
	python3 tests/large.py
benchmark-report:
	python3 benchmarks/scripts/diagrams.py
	python3 benchmarks/plot_results.py
verify:
	bash tests/verify.sh
benchmark-all: environment test verify benchmark-before benchmark-after benchmark-compare benchmark-report
environment:
	bash benchmarks/scripts/setup.sh
.PHONY: environment
