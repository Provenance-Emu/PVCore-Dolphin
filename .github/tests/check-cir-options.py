"""Exercise the Swift flag catalog without importing the app or the binary core."""
from pathlib import Path
import json
import re
import subprocess

root = Path(__file__).resolve().parents[2]
swift = (root / "PVDolphinCore/Core/PVDolphinCoreOptions.swift").read_text()
catalog = swift[swift.index("struct CIRFlag {"):swift.index("static let cirFlagOptions:")]
keys = [
    "CIRQuantizedStores", "CIRQuantizedLoads", "CIRLoadCompareFusion",
    "CIRNarrowLoadFusion", "CIRCompareReturnFusion", "CIRUnsignedLoadFusion",
    "CIRIndexedReturnFusion", "CIROrderedLoadFusion", "CIRSignedRegisterFusion",
    "CIRRegisterBursts", "CIRSkipCacheHints", "CIRPsqAddressFusion",
]
# The manifest job has no submodules. Also check the source defaults in a full checkout.
settings = root / "dolphin-ios/Source/Core/Core/Config/MainSettings.cpp"
if settings.exists():
    defaults = settings.read_text()
    if not re.search(r'"Core", "CachedInterpreterPrefetch"\},\s*false\}', defaults):
        raise ValueError("Expected host prefetch to remain opt-in")
    for key in keys + ["RelaxedIdleDetection"]:
        if not re.search(r'"Core", "' + key + r'"\},\s*true\}', defaults):
            raise ValueError(f"Missing or disabled iCube key {key}")

subprocess.run(["swift", "-"], text=True, check=True, input=f"""
enum Options {{
{catalog}
}}
let flags = Options.cirFlags
// Titles are persisted by the host. Keys are passed to Dolphin through a dictionary.
precondition(Set(flags.map(\\.title)).count == flags.count)
let defaults = Dictionary(uniqueKeysWithValues: flags.map {{ ($0.key, $0.defaultValue) }})
precondition(defaults["CachedInterpreterPrefetch"] == false)
for key in {json.dumps(keys)} {{
    precondition(defaults[key] == true, "Missing or disabled option \\(key)")
}}
""")
