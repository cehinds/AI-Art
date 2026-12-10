"""Deterministic candidate-only lossless export; never replaces differing files."""
from pathlib import Path
from io import BytesIO
import hashlib
import json
from PIL import Image

folder = Path(__file__).resolve().parent
repo = folder.parents[1]
source = folder / "reaver-strike-opening-proportion-v2-candidate.png"
runtime = "assets-display/alternative/player-proportion-candidates/reaver-strike-opening-proportion-v2.webp"
target = repo / "common" / runtime
image = Image.open(source).convert("RGBA")
encoded = BytesIO()
image.save(encoded, format="WEBP", lossless=True, quality=100, method=6, exact=True)
output = encoded.getvalue()
assert Image.open(BytesIO(output)).convert("RGBA").tobytes() == image.tobytes()
if target.exists() and target.read_bytes() != output:
    raise RuntimeError("Refusing to replace differing existing export")
target.parent.mkdir(parents=True, exist_ok=True)
if not target.exists():
    target.write_bytes(output)
manifest = {
    "status": "unapproved-authoring-only-no-pin-change",
    "method": "Full native RGBA canvas preserved losslessly; no crop, bounds fitting, resampling, or nonuniform stretch. Logical512 square only at runtime.",
    "entries": [{"source": source.name, "sourceSha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "nativeSize": list(image.size), "logicalSize": [512, 512], "nativeToLogicalScale": 512 / image.height,
        "runtimeId": runtime, "sha256": hashlib.sha256(output).hexdigest()}],
}
manifest_path = folder / "exports.json"
text = json.dumps(manifest, indent=2) + "\n"
if manifest_path.exists() and manifest_path.read_text() != text:
    raise RuntimeError("Refusing to replace differing existing export manifest")
if not manifest_path.exists():
    manifest_path.write_text(text)
print("Verified candidate export, manifest, and pixel equality")
