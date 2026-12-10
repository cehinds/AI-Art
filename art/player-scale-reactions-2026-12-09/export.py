"""Export unapproved reaction candidates without changing canvas registration."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, __version__ as pillow_version


SOURCE_DIRECTORY = Path(__file__).resolve().parent
ART_REPOSITORY = SOURCE_DIRECTORY.parents[1]
RUNTIME_DIRECTORY = Path("common/assets-display/alternative/player-reactions")
CLASSES = ("reaver", "rogue", "starseer", "herald")
REACTIONS = ("hurt", "defeated")
SOURCE_SIZE = (1254, 1254)
LOGICAL_SIZE = (512, 512)
MOBILE_SIZE = (256, 256)


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def encode(image):
    output = io.BytesIO()
    image.save(output, format="WEBP", lossless=True, quality=100, method=6, exact=True)
    return output.getvalue()


def preserve_write(path, expected, check):
    if path.exists():
        if path.read_bytes() != expected:
            raise ValueError(f"Existing output differs; preserved without overwriting: {path}")
        return
    if check:
        raise ValueError(f"Missing export: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as destination:
        destination.write(expected)


def export_candidate(class_id, reaction, check):
    identity = f"{class_id}-{reaction}"
    source_path = SOURCE_DIRECTORY / f"{identity}-candidate.png"
    source_content = source_path.read_bytes()
    with Image.open(io.BytesIO(source_content)) as source:
        if source.size != SOURCE_SIZE or source.mode != "RGBA":
            raise ValueError(f"Expected RGBA {SOURCE_SIZE}, got {source.mode} {source.size}: {source_path}")
        source.load()
        alpha = source.getchannel("A")
        if alpha.getextrema() != (0, 255):
            raise ValueError(f"Candidate lacks real transparent and opaque pixels: {source_path}")
        result = {
            "classId": class_id,
            "reaction": reaction,
            "status": "unapproved-candidate",
            "source": source_path.relative_to(ART_REPOSITORY).as_posix(),
            "sourceSha256": sha256(source_content),
            "nativeDimensions": list(SOURCE_SIZE),
            "logicalDimensions": list(LOGICAL_SIZE),
            "root": None,
            "anatomicalCalibration": "pending independent landmarks and actual-game review",
            "alphaBoundsDiagnosticOnly": list(alpha.getbbox()),
            "exports": [],
        }
        for suffix, size in (("", SOURCE_SIZE), ("-256", MOBILE_SIZE)):
            image = source if size == SOURCE_SIZE else source.resize(size, Image.Resampling.LANCZOS)
            output_content = encode(image)
            relative_path = RUNTIME_DIRECTORY / f"{identity}{suffix}.webp"
            preserve_write(ART_REPOSITORY / relative_path, output_content, check)
            with Image.open(io.BytesIO(output_content)) as decoded:
                if decoded.size != size or decoded.getchannel("A").getextrema() != (0, 255):
                    raise ValueError(f"Invalid encoded canvas or alpha: {relative_path}")
            result["exports"].append({
                "file": relative_path.as_posix(),
                "runtimeId": relative_path.relative_to("common").as_posix(),
                "sha256": sha256(output_content),
                "bytes": len(output_content),
                "nativeDimensions": list(size),
                "logicalDimensions": list(LOGICAL_SIZE),
                "nativeToLogicalScale": LOGICAL_SIZE[0] / size[0],
                "automaticTierSelection": False,
            })
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify existing bytes without writes")
    arguments = parser.parse_args()
    manifest = {
        "status": "unapproved-candidates-not-released-or-pinned",
        "generatedLocalDate": "2026-12-09",
        "generator": "OpenAI built-in image_gen",
        "pillowVersion": pillow_version,
        "encoding": "lossless WebP, method 6, quality 100, exact RGBA",
        "canvasPolicy": "Preserve entire authored square; uniform resampling only; no alpha fitting",
        "entries": [export_candidate(class_id, reaction, arguments.check)
                    for class_id in CLASSES for reaction in REACTIONS],
    }
    manifest_content = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    preserve_write(SOURCE_DIRECTORY / "exports.json", manifest_content, arguments.check)
    print(f"{'CHECKED' if arguments.check else 'EXPORTED'} 8 masters, 16 runtime candidates; no approval or publication")


if __name__ == "__main__":
    main()
