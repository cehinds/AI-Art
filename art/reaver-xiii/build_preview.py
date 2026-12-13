"""Rebuild the offline Reaver armor comparison with Blender and Python 3."""
import argparse
import base64
import gzip
import hashlib
import json
import math
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "preview"
ARMORS = ("light", "heavy")


def load_text(name):
    return (SOURCE / name).read_text(encoding="utf-8")


def blender(executable, scene, script):
    subprocess.run([
        executable, "--factory-startup", "--disable-autoexec", "-b", str(scene),
        "--python-exit-code", "1", "-P", str(ROOT / script)
    ], check=True)


def verify(meta, data, armor):
    clips = {clip["id"]: clip for clip in meta["clips"]}
    if len(clips) != 34 or len(meta["clips"]) != 34 or meta["edition"] != 13:
        raise ValueError(f"{armor}: unexpected animation library")
    arrays = {name: (offset, count, dtype) for name, offset, count, dtype in meta["arrays"]}
    for name, (offset, count, dtype) in arrays.items():
        if offset < 0 or count <= 0 or offset + int(dtype[1:]) * count > len(data):
            raise ValueError(f"{armor}: invalid {name} buffer")
    joint_start, joint_count, fmt = arrays["joints"]
    if fmt != "f4" or joint_count != 63 * sum(c["length"] for c in clips.values()):
        raise ValueError(f"{armor}: incorrect joint count")

    def joints(frame):
        return struct.unpack_from("<63f", data, joint_start + frame * 252)

    for name, clip in clips.items():
        if clip["fps"] != 60 or not all(0 <= i < clip["length"] for i in clip["hits"]):
            raise ValueError(f"{armor}: invalid timing in {name}")
        if "entry" not in clip:
            continue
        anchor = joints(clips[clip["entry"]]["offset"])
        frames = [clip["offset"]]
        if name != "defeated":
            frames.append(clip["offset"] + clip["length"] - 1)
        for frame in frames:
            pose = joints(frame)
            for i in range(0, 63, 3):
                if not math.dist(anchor[i:i+3], pose[i:i+3]) < .001:
                    raise ValueError(f"{armor}: {name} joint {i//3} exceeds 1 mm at frame {frame}")
    return {key: len(clip["hits"]) for key, clip in clips.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default="blender", help="Blender 5.2 executable")
    parser.add_argument("--audit", action="store_true", help="Check the armature at half frames too")
    parser.add_argument("--cached", action="store_true", help="Reuse the last exports for viewer-only edits")
    options = parser.parse_args()
    data = []
    signatures = []
    for index, armor in enumerate(ARMORS):
        scene = ROOT / armor / "Reaver-XIII.blend"
        cache = scene.parent / "cache"
        if options.audit:
            blender(options.blender, scene, "checks/audit.py")
        if not options.cached:
            blender(options.blender, scene, "preview/export.py")
        meta = json.loads((cache / "fast.json").read_text(encoding="utf-8"))
        payload = (cache / "fast.gz").read_bytes()
        signatures.append(verify(meta, gzip.decompress(payload), armor))
        encoded = base64.b64encode(payload).decode("ascii")
        metadata = json.dumps(meta, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
        data.append(f'<script type="application/octet-stream" id="pack{index}">{encoded}</script>')
        data.append(f'<script type="application/json" id="meta{index}">{metadata}</script>')
        print(armor, hashlib.sha256(scene.read_bytes()).hexdigest())
    if signatures[0] != signatures[1]:
        raise ValueError("Clip IDs or cue counts differ between variants")
    modules = ("math", "bridge", "impact", "effects", "renderer", "software")
    renderer = "\n".join(load_text(name + ".js") for name in modules)
    actor = load_text("actor.js").replace("/* embed renderer */", renderer)
    template = load_text("template.html").replace("@@PLAYER@@", actor + "\n" + load_text("player.js"))
    page = template.replace("@@DATA@@", "\n".join(data))
    target = ROOT / "Compare.html"
    target.write_bytes(page.encode("utf-8"))
    print(f"Verified 34 paired clips. Open {target}")


if __name__ == "__main__":
    main()
