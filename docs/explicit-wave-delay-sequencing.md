# Explicit wave-delay sequencing

## Finding

On the default branch, `WaveSpawnManager.DelaySpawn` only extended the ordinary
spawn-queue timer. `WaveManager.Update` could still advance to the next command
when that command had `simultaneous = true` or when remaining enemy health was
below its `spawnAt` threshold. An authored Delay therefore was not a hard
sequencing barrier.

## Change

- Added an independent timer for explicit Delay commands.
- Advanced that timer from `WaveSpawnManager.Update`.
- Exposed `IsExplicitDelayActive` and checked it in `WaveManager.Update`
  before simultaneous and health-threshold advancement.
- Kept the existing queue-timer extension and clamped negative durations to zero.
- Avoided adding a null character to `CharactersManager` when enemy construction
  fails during a queued spawn.

No wave records, enemy IDs, spawn counts, spacing, rewards, or balance values
were changed.

## Validation

Run `python3 scripts/test_wave_delay_barrier.py` for source-structure checks.
These checks do not establish C# compilation, Unity serialization/import
compatibility, or correct timing in play mode. Those still require the project
to be opened and tested in a licensed Unity environment.
