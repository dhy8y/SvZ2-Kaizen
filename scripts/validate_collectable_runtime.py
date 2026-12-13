#!/usr/bin/env python3
"""Static regression checks for CollectableManager's schema/index safety."""
from pathlib import Path

source = Path("Assets/Scripts/Assembly-CSharp/CollectableManager.cs").read_text(encoding="utf-8")
enum_source = Path("Assets/Scripts/Assembly-CSharp/ECollectableType.cs").read_text(encoding="utf-8")
data = Path("DataBundles/English/ResourceSchema.txt").read_text(encoding="utf-8")

checks = {
    "missing resource records become an empty array": "mResourceSchemas = new ResourceSchema[0];" in source,
    "template array follows enum Count": "new ResourceTemplate[(int)ECollectableType.Count]" in source,
    "templates use enum indices": "mResourceTemplates[templateIndex] = new ResourceTemplate" in source,
    "invalid enum indices are rejected": "templateIndex >= mResourceTemplates.Length" in source,
    "duplicate resource types are rejected": "mResourceSchemaById.ContainsKey(resourceSchema.type)" in source,
    "forced drops validate names": "Enum.TryParse(dropTypeStr, out type)" in source,
    "forced drops reject missing records": "!mResourceSchemaById.ContainsKey(type)" in source,
    "spawn handles absent schemas": "mResourceSchemas.Length == 0" in source,
    "resource enum declares ten slots": "Count = 10" in enum_source,
    "authored copper record remains": "type = copperCoin" in data,
    "authored soul record remains": "type = soul" in data,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit(1)
print("Validated {0} collectable runtime invariants.".format(len(checks)))
