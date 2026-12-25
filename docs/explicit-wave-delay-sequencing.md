# Explicit wave-delay sequencing

## Finding

WaveManager.Update dispatches Delay through WaveSpawnManager.DelaySpawn(duration). Previously this extended only the ordinary queue timer. The next command could nevertheless advance when spawnAt health thresholds were satisfied or simultaneous was set, because those conditions bypassed the queue-timer readiness check. This matters for tutorial waves that intentionally pause to let the player learn.

## Change

- WaveSpawnManager tracks explicit delay duration with a separate timer.
- The timer advances alongside the normal queue timer.
- WaveManager.Update returns while the explicit delay is active, before evaluating health thresholds or simultaneous advancement.
- The original queue timer is still extended by the same non-negative duration.
- Zero and negative durations do not create a blocking delay.

## Scope and validation

No wave records, enemy counts, spawn spacing, reward values, or difficulty multipliers are changed. The shared executor means this applies to all wave modes using it.

Run python3 scripts/test_wave_delay_barrier.py for source-level regression checks. These do not prove Unity compilation or runtime behavior; Unity 2017.4.40f1 play-mode testing remains required.
