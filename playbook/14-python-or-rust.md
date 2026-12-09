# 14. Python or Rust for PC-side code

**Used by:** `emulator` (stage 6), `dashboard` (stage 4), and any batch job in stages 7–10 · **Decided by:** the role that owns the code, with the loop-lead · **Approved by:** the user

## Goal

Everything the loop runs on the PC (ingest, QA, the bit-exact emulator, the fast surrogate, batch scoring, field replay) is written in **Python by default**. Rust is used for one component only when a measured check shows Python is too slow for the loop *and* the cheaper Python fixes have failed. This chapter is that check. It runs once per component, and again when its "Revisit if" condition fires.

Speed is not a goal in itself. A slow emulator costs waiting time; a wrong emulator costs every number in stages 7–10 (R14). A rewrite is a new chance to be wrong, so it has to pay for itself.

## When to run the check

- When the emulator-engineer finishes the bit-exact emulator and the first surrogate (stage 6), with a measured run on the real tuning store.
- When a repeated job becomes slow in practice: a search batch, the parity test, re-verifying all past field sessions (L3), or a full re-import.
- Not at design time on a guess. No component starts in Rust without passing the check on a measured Python version, except a throwaway spike labelled as such.

## The check

Go to Rust for a component only if **all of C1–C5 hold** and **none of N1–N4 applies**. Write each answer down with its number.

### C1. The job is measured to be too slow for the loop

Profile the Python version on a representative workload: the whole tuning store, the planned batch size, the real parity-test count. Project the wall time of the job that repeats. The job fails C1 only if, after C3, the projection is **over 30 minutes per run**, or the job no longer fits its slot in the loop (for example a batch the researcher plans overnight that won't finish in 8 hours). The project can change these limits; record the change as a decision.

### C2. The time is concentrated in one kernel

One function (or one tight group) takes **at least 70 %** of the runtime in the profile. By Amdahl's law the whole job can speed up by at most `1 / (1 − p)`: at 70 % that is 3.3×, at 95 % it is 20×. If the time is spread out, rewriting one part won't help, and rewriting everything is not on the table.

The kernel must also fit behind a **coarse interface**: one call per recording or per batch, with arrays in and alarms out. A kernel called once per sample from Python loses most of the gain to the crossing cost.

### C3. The cheaper Python fixes have been tried

In this order, stopping as soon as C1 no longer fails:

1. **Vectorise with NumPy**: per-sample conversions, thresholds, window statistics, anything without state that carries from one sample to the next.
2. **Numba `@njit`** for loops that can't be vectorised: state machines, timers, IIR filters, run lengths. For tight single-threaded loops it often lands in the same range as Rust.
3. **Parallelise** across recordings or configurations with `multiprocessing` / `concurrent.futures` (the work is usually independent per recording).
4. **Cache** the precomputed target-format inputs, so each batch doesn't redo the conversion.

### C4. A spike shows at least 5× on the whole job

Write a throwaway Rust spike of the hot kernel only, built in **release mode** (`--release`; a debug build can be no faster than Python). Measure the whole job, not just the kernel, against the best Python version from C3. Below 5× end to end, stay in Python: the gain doesn't pay for a second language, a second toolchain and a second build.

### C5. Exactness and ownership

- The Rust version passes **the same tests** as the code it replaces: vendor examples byte for byte, the round trip, golden recordings, and the parity test on at least 1,000 random cases (R14, R15).
- The user agrees that the project carries Rust code and approves installing the toolchain (`rustup`, `maturin`). Claude doesn't install it.

### Never Rust (do this instead)

- **N1. The target's logic is already C or C++** (fixed-point firmware, int8 kernels, a vendor library): compile that same code for the PC and call it from Python (`ctypes` / `cffi`). Porting it to Rust is re-implementing the idea instead of running the artifact (R14).
- **N2. The target's logic runs in another runtime** (a cloud rule engine, a vendor tool): run that runtime on the recordings.
- **N3. The dashboard UI, notebooks, plots and statistics** (leave-one-group-out, Poisson bounds, reports): stay in Python, where the libraries are. Only a measured hot kernel under them may move.
- **N4. One-off analyses** that run a few times: the rewrite never pays back.

### Points in favour (tie-breakers, never enough alone)

- **Integer-heavy fixed-point semantics.** Rust has fixed-width integers with explicit `wrapping_*`, `saturating_*` and `checked_*` operations, and overflow panics in debug builds. In Python, integers never overflow, and NumPy integer arrays wrap silently, so every width has to be masked by hand. Rust makes a wrong width loud instead of silent.
- **Many independent configurations on many cores.** Rust threads share memory with no GIL and no process copies. (The free-threaded Python build is officially supported since 3.14 but is still opt-in, and many libraries don't support it yet.)
- **Recordings too big for memory** that must be streamed through a stateful kernel.

## How to build it when the check passes

- **Rust is a kernel, Python stays the program.** Build the kernel as a Python extension with PyO3 and maturin in the owner's paths (for example `emulator/rust/`). Orchestration, the run API, reports, the dashboard and tests stay in Python and call one function per recording or batch.
- **Release builds only** for any run that produces a score.
- **Keep the Python version as the reference** until the Rust version has passed every test in C5:
  - a Rust **surrogate** is parity-tested against the Python bit-exact emulator, like any surrogate (R15);
  - a Rust **bit-exact emulator** replaces the Python one only after it reproduces the vendor examples byte for byte and equals the Python emulator on every tuning recording and every past field session.
- **Run reports name the build.** Every run report and export prints which emulator implementation and version produced it, next to the artifact hash (R17), so a mismatch can be traced to a build.

## Record it

Write the result as a decision in `docs/DECISIONS.md`, whichever way it goes:

```
D<n>  Host language for <component>: Python | Rust (PyO3 kernel)
Why:          C1 projected <t> per run (limit <limit>); C2 kernel <p> %; C3 tried <fixes>, best <t>;
              C4 spike <x>× end to end; C5 tests <results>; N1–N4 <none / which>
What it caught: <e.g. a width bug found because Rust overflow panicked>
Limits:       <what stays in Python>
Revisit if:   the tuning store or batch size grows 10×, or the job misses its slot again
```

The user approves the decision before any non-spike Rust code is written. Claims in it carry evidence tags (R34): profile and spike numbers are measured on the PC, not `[VERIFIED-HW]`.

## Pitfalls

- **Rewriting before measuring.** A team (illustrative) ported the PumpGuard emulator to Rust in week one. The batch was slow because the surrogate re-converted the raw samples to float16 on every configuration; caching that (C3.4) gave 20× in Python, and the Rust port had found two new rounding disagreements in the meantime.
- **The per-sample bridge.** A Rust `step(sample)` called from a Python loop ran slower than Numba. One call per recording fixed it.
- **The debug build.** A spike measured "no faster than Python" because it was built without `--release`.

## Background

The thresholds above are starting points, chosen from these observations:

- Published loop benchmarks put Numba and single-threaded Rust close to each other, both well ahead of plain Python; Rust tends to pull ahead in parallel runs and when the Python boundary is crossed rarely. Hence C3 before C4, and the coarse interface in C2.
- Crossing the Python–Rust boundary inside a loop multiplies overhead; release vs debug builds differ by an order of magnitude.
- Python 3.14 made the free-threaded build officially supported (PEP 779), but optional.

Sources: [PEP 779](https://peps.python.org/pep-0779/), [Python 3.14.0 release](https://www.python.org/downloads/release/python-3140/), [Rust `Saturating`](https://doc.rust-lang.org/std/num/struct.Saturating.html), [Rust RFC 560: integer overflow](https://rust-lang.github.io/rfcs/0560-integer-overflow.html), [Moving a Python hot function to Rust](https://betterstack.com/community/guides/scaling-python/fast-anything-rust-hot-functions/), [Numba vs Rust vs CUDA](https://dev.to/copyleftdev/when-i-took-numba-to-the-dojo-a-battle-royale-against-rust-and-cuda-1b78), [The easiest way to speed up Python with Rust](https://pythonspeed.com/articles/easiest-rust-python).

## Rules

R14, R15, R17, R34.
