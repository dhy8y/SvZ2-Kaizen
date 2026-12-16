# Wave Delay command execution audit

## Correction to the previous audit

The earlier compatibility note described `WaveCommandSchema.Type.Delay` as unfinished. Source inspection of `WaveManager.Update()` and `WaveSpawnManager.DelaySpawn()` shows that Delay is already dispatched and duration-driven. The enum comment is stale.

## Actual defect

Before this change, `WaveManager.Update()` could advance to the next command through the `isEnemyHealthSufficientlyDepleted` branch while an explicit Delay was still counting down. This is possible because the health-threshold condition is an alternative to `IsNextGroupReady`.

That made an authored Delay unreliable whenever remaining enemy health was already below the next command's `spawnAt` threshold (including the no-enemy case).

## Change

- Added an independent explicit-delay timer to `WaveSpawnManager`.
- The timer advances alongside the existing queue timer.
- `DelaySpawn(duration)` continues extending the existing queue timer and also starts the explicit barrier.
- `WaveManager.Update()` returns while the explicit barrier is active, before evaluating health thresholds or consuming another command.

This preserves existing queue/max-delay behavior and makes explicit Delay duration a hard sequencing barrier.

## Validation

- Added `scripts/test_wave_delay_barrier.py` with source-level regression assertions.
- Source inspection confirms the explicit timer is updated and started, and the WaveManager barrier occurs before the health-threshold calculation.
- Unity compilation, play-mode behavior, and timing under timeScale changes have not been tested in this environment.

## Scope

No wave data, enemy IDs, authored campaign commands, rewards, or difficulty values were changed. The ten authored Kaizen waves remain untouched.
