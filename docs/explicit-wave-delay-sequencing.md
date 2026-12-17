# Explicit wave-delay sequencing

## Finding

On the default branch, `WaveManager.Update()` advanced to the next command when
any of three conditions held: the inter-group timer elapsed, the next command
was marked simultaneous, or remaining enemy health crossed the next command's
threshold. An explicit `Delay` only increased the inter-group timer. Therefore
a low-health threshold (or simultaneous flag) could bypass a currently running
explicit delay.

This affects authored wave command streams as well as any future endless data.

## Change

- `WaveSpawnManager` now tracks explicit delay duration independently.
- The timer advances alongside the existing queue timer.
- `WaveManager.Update()` returns while the explicit delay is active, before
  evaluating simultaneous and health-threshold advancement.
- Existing queue timing remains in place; no enemy counts, spacing, thresholds,
  rewards, or authored wave records are changed.

## Validation

Run `python3 scripts/test_wave_delay_barrier.py` from the repository root.
This is a source-structure regression check only. Unity compilation and
in-game timing/play-mode verification are still required.
