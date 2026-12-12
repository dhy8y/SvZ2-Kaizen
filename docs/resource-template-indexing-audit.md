# Resource template indexing audit

## Verified source state (2026-12-12)

The current `CollectableManager` constructor builds `mResourceSchemas` from the valid records in `ResourceSchema.txt`, then fills `mResourceTemplates` with a separate sequential counter (`i++`). The resource enum is not sequentially aligned with the authored resource records:

| Enum | Numeric index | Authored resource record |
|---|---:|---|
| presentA | 0 | absent |
| presentB | 1 | absent |
| presentC | 2 | absent |
| presentD | 3 | absent |
| copperCoin | 4 | present |
| silverCoin | 5 | present |
| goldCoin | 6 | present |
| pachinkoBall | 7 | absent |
| soul | 8 | present |
| leadership | 9 | present |
| Count | 10 | sentinel, not a resource |

The current five records are authored in the order copper, silver, gold, leadership, soul. Sequential initialization therefore places those templates at indices 0 through 4, not at their enum indices 4, 5, 6, 9 and 8.

The old present-opening code that indexes `mResourceTemplates[(int)present.type]` is currently commented out, as are the present content tables and present banking calls. Thus this is a latent index-contract defect, not evidence that present opening currently executes. Re-enabling that code without correcting the mapping would select the wrong template or a null slot.

## Safe correction to make before restoring present support

Populate the array at `(int)resourceSchema.type`, after validating that the enum value is within the array bounds. Do not synthesize present or Pachinko records: their prefabs, drop policy, content weights, and persistence semantics are not established by the current data.

The array should remain sized for the enum's defined value range (including gaps), rather than merely the number of loaded records. A future regression test should assert that the constructor writes by enum index and that absent enum entries remain null.

## Related confirmed data facts

- `ECollectableType.Count` is 10.
- `ResourceSchema.txt` currently defines five records: copperCoin, silverCoin, goldCoin, leadership, and soul.
- `pachinkoBall` has an enum value and is banked separately by `GiveResource` / `BankAllResources`; it has no `ResourceSchema` record.
- Present resource enum values exist, but present opening, loot selection, and banking logic are commented out.
- This audit does not claim that all Pachinko rewards are broken; the separate wave-spoils banking path exists.

No runtime behavior or balance values were changed in this audit.
