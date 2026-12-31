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
    "CIRPollCounters", "CIRMatrixLoads",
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

# Shader and diagnostic settings live outside the CIR dictionary.
bridge = (root / "PVDolphinCore/Core/PVDolphinCore.mm").read_text()
for name, symbol, section, key in [
    ("efbPrewarm", "GFX_EFB_PREWARM", "Graphics", "EFBPrewarm"),
    ("frameHitchTiming", "MAIN_FRAME_HITCH_TIMING", "Main", "FrameHitchTiming"),
]:
    option = swift.split(f"static var {name}Option: CoreOption =", 1)[1].split("}()", 1)[0]
    if "requiresRestart: true" not in option or "defaultValue: true" not in option:
        raise ValueError(f"Expected a default-on option requiring restart for {name}")
    if f"self.{name} = PVDolphinCoreOptions.{name}" not in swift or f"Config::SetBase(Config::{symbol}, self.{name})" not in bridge:
        raise ValueError(f"Missing option forwarding for {name}")
    if settings.exists():
        source = settings.with_name(section + "Settings.cpp").read_text()
        if not re.search(symbol + r'\s*\{\{[^}]*"' + key + r'"\},\s*true\}', source):
            raise ValueError(f"Expected a default-on core setting for {name}")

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
