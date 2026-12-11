"""One all-channel replacement from the audited curved mask; no source drawing."""
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sha = lambda raw: hashlib.sha256(raw).hexdigest()
audit_path = HERE / "FIRST-CURVED-MEMBERSHIP-AUDIT-v2.json"
audit = json.loads(audit_path.read_text(encoding="utf-8"))
policy_path = BASE / "reaver-helmet-EV1-surface-seam-ownership-prep-v2" / "CURVED-EV1-OWNERSHIP-POLICY-v3.json"
assert sha(policy_path.read_bytes()) == audit["policySHA256"]
policy = json.loads(policy_path.read_text(encoding="utf-8"))
mask_path = Path(audit["binaryMask"])
assert sha(mask_path.read_bytes()) == audit["binaryMaskSHA256"]
mask_image = Image.open(mask_path)
assert mask_image.mode == "L" and mask_image.size == (768,512)
mask = mask_image.tobytes()
assert sha(mask) == audit["decodedMaskSHA256"] and set(mask) == {0,255}
sources = {}
for name, source in policy["inputs"].items():
    assert sha(Path(source["path"]).read_bytes()) == source["encodedSHA256"]
    sources[name] = Image.open(source["path"]).convert("RGBA")
u,h = sources["originalU"],sources["fixedH"]
uraw,hraw = u.tobytes(),h.tobytes()
result = bytearray(uraw)
for index,admitted in enumerate(mask):
    if admitted:
        x,y = index%768,index//768
        source_index = ((y+256)*1536+x)*4
        result[index*4:index*4+4] = hraw[source_index:source_index+4]
output = HERE / "EV1-CURVED-POLICY-PREVIEW-v2-native768x512.png"
assert not output.exists()
icc = u.info["icc_profile"]
assert sha(icc) == audit["profileSHA256"] and len(icc) == 456
Image.frombytes("RGBA",(768,512),bytes(result)).save(output,icc_profile=icc)
r = Image.open(output)
assert r.mode == "RGBA" and r.size == (768,512)
assert r.tobytes() == bytes(result) and r.info["icc_profile"] == icc
outside_before,outside_after = bytearray(),bytearray()
changed = outside_differences = inside_differences = max_delta = 0
for index,admitted in enumerate(mask):
    actual,original = result[index*4:index*4+4],uraw[index*4:index*4+4]
    changed += actual != original
    if admitted:
        x,y = index%768,index//768
        source_index = ((y+256)*1536+x)*4
        inside_differences += actual != hraw[source_index:source_index+4]
    else:
        outside_before.extend(original)
        outside_after.extend(actual)
        outside_differences += actual != original
        max_delta = max(max_delta,max(abs(a-b) for a,b in zip(actual,original)))
assert outside_differences == inside_differences == max_delta == 0
fg = policy["protectedForeground"]
rectangles = (fg["collarCoreRectanglesLTRBExclusive"]+fg["clothCoreRectanglesLTRBExclusive"]
              +fg["pauldronCoreRectanglesLTRBExclusive"])
rectangle_checks = []
for rect in rectangles:
    before,after = u.crop(tuple(rect)).tobytes(),r.crop(tuple(rect)).tobytes()
    assert before == after
    rectangle_checks.append(dict(rect=rect,beforeRGBAsha256=sha(before),afterRGBAsha256=sha(after),exact=True))
protected_centres = set()
for x in range(319,373):
    level = Fraction(audit["lineExactRationalAtIntegerX"][str(x)])
    for y in range(220,240):
        if level<=y<level+2:
            protected_centres.add((x,y))
front = policy["coordinateRules"]["unknownFrontJunctionLTRBExclusive"]
protected_centres.update((x,y) for x in range(front[0],front[2]) for y in range(front[1],front[3]))
protected_centres.update(tuple(xy) for xy in fg["forcedOriginalPoints"])
for xy in protected_centres:
    assert mask[xy[1]*768+xy[0]] == 0
    assert r.getpixel(xy) == u.getpixel(xy)
probe_checks = []
for probe in policy["probes"]:
    x,y = probe["runtimeXY"]
    expected = h.getpixel((x,y+256)) if mask[y*768+x] else u.getpixel((x,y))
    assert r.getpixel((x,y)) == expected
    probe_checks.append(dict(xy=[x,y],classification=probe["classification"],R_RGBA=r.getpixel((x,y)),exactPolicyValue=True))
proof = dict(status="ONE CURVED EV1 PREVIEW; byte-policy PASS, visual/source/anatomy acceptance pending",
             policySHA256=audit["policySHA256"],independentPolicyReviewSHA256=audit["independentReviewSHA256"],
             auditSHA256=sha(audit_path.read_bytes()),output=str(output),outputSHA256=sha(output.read_bytes()),
             decodedRGBAsha256=sha(r.tobytes()),nativeSize=[768,512],root=[384,464],EVCalibration=0.67,
             maskSelected=audit["selectedPixels"],changedPixels=changed,
             outsideMDifferentRGBA=outside_differences,outsideMMaxChannelDelta=max_delta,
             insideMNotExactH=inside_differences,outsideMBytes=len(outside_before),
             outsideMBeforeRGBAsha256=sha(outside_before),outsideMAfterRGBAsha256=sha(outside_after),
             knownBodyCollarRectangleChecks=rectangle_checks,unknownProtectedCentresExact=len(protected_centres),
             all27ProbeChecks=probe_checks,originalICCBytes=len(icc),originalICCSHA256=sha(icc),
             hiddenRGBIncluded=True,noColorTransformAlphaOverFitResampling=True,
             omittedUpperCoverage=audit["counts"],fullCPreservationOrAnatomyClaim=False,
             sourceInputsAfterExact=all(sha(Path(v["path"]).read_bytes())==v["encodedSHA256"] for v in policy["inputs"].values()),
             noExtraEditsEV2AssemblyExportsArtGWritesGenerationCensus=True)
assert proof["sourceInputsAfterExact"]
with (HERE / "EXACT-CURVED-PREVIEW-RGBA-PROFILE-PROOF-v2.json").open("x",encoding="utf-8",newline="\n") as stream:
    json.dump(proof,stream,indent=2)
    stream.write("\n")
print(json.dumps({key:proof[key] for key in ["outputSHA256","decodedRGBAsha256","changedPixels",
      "outsideMDifferentRGBA","outsideMMaxChannelDelta","insideMNotExactH","unknownProtectedCentresExact",
      "originalICCSHA256","sourceInputsAfterExact"]},indent=2))
