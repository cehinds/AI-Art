"""Export only explicitly annotated unapproved masters; preserve original pixels/aspect."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from PIL import Image, __version__ as pillow_version

parser = argparse.ArgumentParser()
parser.add_argument("--annotations", type=Path, required=True)
parser.add_argument("--manifest", required=True)
parser.add_argument("--preview", required=True)
args = parser.parse_args()
folder = Path(__file__).resolve().parent
repo = folder.parents[1]
for name in (args.manifest, args.preview):
    if Path(name).name != name:
        raise RuntimeError("Manifest and preview must be filenames in this authoring folder")
annotation_bytes = args.annotations.read_bytes()
annotations = json.loads(annotation_bytes)
entries = annotations.get("entries", [annotations])
exports = []
previews = []
fixed_cells = False

def preserve(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise RuntimeError(f"Refusing to replace differing file: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)

for annotation in entries:
    source = Path(annotation.get("sourceAbsolutePath", folder / Path(annotation["source"]).name)).resolve()
    source.relative_to(folder)
    source_bytes = source.read_bytes()
    source_sha = hashlib.sha256(source_bytes).hexdigest()
    if source_sha != annotation["sourceSha256"]:
        raise RuntimeError("Annotated source SHA changed")
    image = Image.open(io.BytesIO(source_bytes)).convert("RGBA")
    raw_dimensions = list(image.size)
    fixed_crop = None
    if annotation.get("rawSourceDimensions") and annotation.get("sourceCrop"):
        if raw_dimensions != annotation["rawSourceDimensions"]:
            raise RuntimeError("Annotated raw strip dimensions changed")
        fixed_crop = annotation["sourceCrop"]
        if not (0 <= fixed_crop[0] < fixed_crop[2] <= image.width and fixed_crop[1] == 0 and fixed_crop[3] == image.height):
            raise RuntimeError("Only the explicit fixed full-row cell crop is allowed")
        image = image.crop(tuple(fixed_crop))
        if list(image.size) != annotation["sourceCellDimensions"]:
            raise RuntimeError("Fixed cell dimensions changed")
        fixed_cells = True
    elif list(image.size) != annotation.get("sourceNativeDimensions", annotation["nativeDimensions"]):
        raise RuntimeError("Annotated source dimensions changed")
    side = max(image.size)
    left, top = (side - image.width) // 2, (side - image.height) // 2
    padding = [left, top, side-image.width-left, side-image.height-top]
    if annotation.get("sourceNativeDimensions") and annotation["nativeDimensions"] != [side, side]:
        raise RuntimeError("Annotated padded dimensions changed")
    if annotation.get("padding", {}).get("canvas", [side, side]) != [side, side]:
        raise RuntimeError("Annotated padding canvas differs")
    if annotation.get("padding", {}).get("offset", [left, top]) != [left, top]:
        raise RuntimeError("Annotated padding offset differs")
    declared = annotation.get("aspectPolicy", {})
    if declared.get("paddingLeftTopRightBottom", padding) != padding:
        raise RuntimeError("Declared padding differs from transparent center padding")
    if declared.get("paddingLeftTop", padding[:2]) != padding[:2]:
        raise RuntimeError("Declared padding origin differs")
    padded = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    padded.paste(image, (left, top))
    buffer = io.BytesIO()
    padded.save(buffer, format="WEBP", lossless=True, quality=100, method=6, exact=True)
    output = buffer.getvalue()
    decoded = Image.open(io.BytesIO(output)).convert("RGBA")
    assert decoded.tobytes() == padded.tobytes()
    assert decoded.crop((left, top, left+image.width, top+image.height)).tobytes() == image.tobytes()
    runtime = annotation.get("runtimeId") or "assets-display/alternative/player-proportion-candidates/" + source.stem.removesuffix("-candidate") + ".webp"
    if not runtime.startswith("assets-display/alternative/player-proportion-candidates/") or ".." in runtime:
        raise RuntimeError("Runtime export must remain in the candidate-only directory")
    preserve(repo / "common" / runtime, output)
    exports.append({"classId": annotation["classId"], "source": source.name,
        "sourceSha256": source_sha, "sourceNativeSize": list(image.size), "nativeSize": [side, side],
        "logicalSize": [512, 512], "paddingLeftTopRightBottom": padding,
        "nativeToLogicalScale": 512/side, "runtimeId": runtime,
        "sha256": hashlib.sha256(output).hexdigest(),
        "rootNative": annotation["rootNative"], "rootLogical": annotation["rootLogical"],
        "pixelEquality": "Decoded padded canvas exact; unpadded crop byte-identical to source RGBA."})
    if fixed_crop is not None:
        exports[-1].update({"rawSourceNativeSize": raw_dimensions, "sourceCrop": fixed_crop,
            "sourceCellIndex": annotation["sourceCellIndex"], "pixelEquality": "Decoded padded canvas exact; unpadded fixed full-row crop byte-identical to raw source RGBA cell."})
    previews.append({**annotation, "sourceOriginalPath": annotation["source"], "source": source.name,
        "exportManifest": args.manifest,
        "annotationSourceAbsolutePath": str(args.annotations.resolve()),
        "annotationSourceSha256": hashlib.sha256(annotation_bytes).hexdigest()})
manifest = {"status": "unapproved-authoring-only-no-pin-change", "pillowVersion": pillow_version,
    "method": "Explicit equal fixed full-row cells plus common transparent square padding; original raw strip retained. No per-pose bbox fit, resample, or stretch. Logical512 conversion uniform." if fixed_cells else "Transparent center square padding to maximum native dimension only. No resample, crop, stretch, or alpha-bound normalization. Logical512 conversion uniform.", "entries": exports}
preview = previews[0] if len(previews)==1 else {"status": "unapproved-combined-source-proportion-preview", "entries": previews}
preserve(folder / args.manifest, (json.dumps(manifest, indent=2)+"\n").encode("utf-8"))
preserve(folder / args.preview, (json.dumps(preview, indent=2)+"\n").encode("utf-8"))
print(f"Verified/exported {len(exports)} explicit candidates; source pixels and padding preserved")
