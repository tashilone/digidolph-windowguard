# WindowGuard

A thread-safe, single-process rolling quota for Python workers. A saturated
route can recover without a background sweeper or a successful probe.
No network access, provider SDK, keys or runtime dependencies.

## Install from source

Use CPython 3.11 or newer. Extract the archive into a new directory and
copy windowguard.py next to your application. From the extracted folder run

    python -m unittest -v
    python example.py
    python bench.py

The example admits jobs 0 and 1 and defers job 2. The benchmark reports
median checks per second over seven 100,000-call batches with a fixed
clock. It measures local overhead only.

## Integrate

    from windowguard import Window
    quota = Window(40, 60)
    delay = quota.reserve()

Create one instance per shared quota, outside the job loop. Only dispatch
on zero. For a positive result, reschedule after that many seconds and
reserve again. Another thread may win the next permit. If the service
requests a 30-second cooldown, call quota.defer(30). A shorter pause never
overrides a longer one. Failed dispatches still count. Use a finite,
nondecreasing clock in seconds. Memory is O(limit), amortized time O(1).

State resets on restart. Multiple processes do not share limits. This does
not enforce billing, provider selection, data classification or fair queuing.
There is no automatic fallback. Do not use this as a spending control.

## Offline wheel installation

Use a fresh virtual environment and the supplied wheel from the same release.

    python -m pip install --no-index --no-deps ./digidolph_windowguard-0.1.0rc1-py3-none-any.whl

To rebuild offline from the source folder, use CPython 3.14.8 with
setuptools 80.10.2 already installed. Run this in a disposable copy.

    python -c "from setuptools import build_meta as b; b.build_sdist('dist'); b.build_wheel('dist')"

The wheel is pure Python. No network calls or model accounts are required.
See LICENSE for MIT terms.
