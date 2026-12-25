# Axilentra benchmarks

This directory contains the [Airspeed Velocity (ASV)](https://asv.readthedocs.io/)
configuration in [`asv.conf.json`](asv.conf.json) and the
[`benchmarks/`](benchmarks/) package where benchmarks will live.

Axilentra is pre-alpha. There are no numerical benchmarks or baseline
results yet. Running ASV against this checkout does not produce meaningful
performance measurements.

When adding the first benchmark, follow the
[benchmarking conventions](../docs/BENCHMARKING_CONVENTIONS.md). Add a command
that runs the actual benchmark from a fresh checkout and document its
requirements.
