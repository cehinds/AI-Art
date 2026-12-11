"""One exact approved curved-policy membership audit; no R assembly in this phase."""
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sha = lambda raw: hashlib.sha256(raw).hexdigest()
policy_path = BASE / "reaver-helmet-EV1-surface-seam-ownership-prep-v2" / "CURVED-EV1-OWNERSHIP-POLICY-v3.json"
review_path = BASE / "REAVER-HELMET-EV1-CURVED-OWNERSHIP-POLICY-V3-INDEPENDENT-REVIEW-v1.json"
POLICY_SHA = "0c3a09f5d1737c265b5eb2234692bc867a9fa66097975fe9b358b4129f306d55"
REVIEW_SHA = "6c373e2e2934157a82768bcddad75dfb2519b7cf948c64975fd596c73667b15f"
assert sha(policy_path.read_bytes()) == POLICY_SHA
assert sha(review_path.read_bytes()) == REVIEW_SHA
policy = json.loads(policy_path.read_text(encoding="utf-8"))
images = {}
for name, source in policy["inputs"].items():
    assert sha(Path(source["path"]).read_bytes()) == source["encodedSHA256"]
    images[name] = Image.open(source["path"]).convert("RGBA")
    assert sha(images[name].tobytes()) == source["decodedRGBAsha256"]
u,h = images["originalU"],images["fixedH"]
assert u.size == (768,512) and h.size == (1536,1024)
profile = u.info["icc_profile"]
assert len(profile) == 456 and sha(profile) == "12afb4d9953adee0607d347daee5b78b18d6b3cab2d572b88970703f5edb37bc"
vertices = policy["knownHelmetPolicy"]["priorIndependentUpperPolygon"]
scaled = [(int(2*x),int(2*y)) for x,y in vertices]
assert all(2*x == sx and 2*y == sy for (x,y),(sx,sy) in zip(vertices,scaled))


def polygon(x,y):
    px,py = 2*x,2*y
    inside = False
    for (ax,ay),(bx,by) in zip(scaled,scaled[1:]+scaled[:1]):
        cross = (bx-ax)*(py-ay)-(by-ay)*(px-ax)
        if cross == 0 and min(ax,bx)<=px<=max(ax,bx) and min(ay,by)<=py<=max(ay,by):
            return True
        if (ay>py)!=(by>py) and ((cross>0)==(by>ay)):
            inside = not inside
    return inside


def rectangle(x,y,bounds):
    return bounds[0]<=x<bounds[2] and bounds[1]<=y<bounds[3]


line = policy["curvedInterfacePixelCentrePolyline"]
levels = {}
for x in range(319,373):
    for (ax,ay),(bx,by) in zip(line,line[1:]):
        if ax<=x<=bx:
            levels[x] = Fraction(str(ay))+(Fraction(x)-ax)*(Fraction(str(by))-Fraction(str(ay)))/(bx-ax)
            break
assert levels[340] == levels[348] == Fraction(453,2)
assert levels[361] == Fraction(461,2) and levels[372] == 235
foreground = policy["protectedForeground"]
body_rects = (foreground["collarCoreRectanglesLTRBExclusive"]
              +foreground["clothCoreRectanglesLTRBExclusive"]
              +foreground["pauldronCoreRectanglesLTRBExclusive"])
front_box = policy["coordinateRules"]["unknownFrontJunctionLTRBExclusive"]
forced = {tuple(point) for point in foreground["forcedOriginalPoints"]}
air_box = policy["airPolicy"]["windowLTRBExclusive"]


def classify(x,y,ua,ha):
    level = levels.get(x)
    unknown_strip = level is not None and level<=y<level+2
    protected = (unknown_strip or rectangle(x,y,front_box) or (x,y) in forced
                 or any(rectangle(x,y,rect) for rect in body_rects))
    upper = 181<=y<=222 and 314<=x<=378 and polygon(x,y)
    curved = level is not None and y>=222 and y<level
    helmet = ua>0 and (upper or curved)
    air = rectangle(x,y,air_box) and ua==0 and ha>0
    return (helmet or air) and not protected,helmet,air,protected,unknown_strip


uraw,hraw = u.tobytes(),h.tobytes()
mask = bytearray(768*512)
counts = dict(selectedHelmet=0,selectedAir=0,protectedOverlap=0,
              protectedCandidateExcluded=0,helmetCopiedAsTransparentH=0,
              unchanged=0,upperHPositive=0,upperHSelected=0,
              upperHOmittedByProtection=0,upperHOmittedOther=0)
for y in range(512):
    for x in range(768):
        index = y*768+x
        ua,ha = uraw[index*4+3],hraw[((y+256)*1536+x)*4+3]
        admitted,helmet,air,protected,strip = classify(x,y,ua,ha)
        mask[index] = 255 if admitted else 0
        counts["protectedCandidateExcluded"] += protected and (helmet or air)
        if admitted:
            counts["selectedHelmet" if helmet else "selectedAir"] += 1
            counts["protectedOverlap"] += protected
            counts["helmetCopiedAsTransparentH"] += helmet and ha==0
        else:
            counts["unchanged"] += 1
        if y<=229 and ha>0:
            counts["upperHPositive"] += 1
            if admitted:
                counts["upperHSelected"] += 1
            else:
                counts["upperHOmittedByProtection" if protected else "upperHOmittedOther"] += 1
probe_audit = []
for probe in policy["probes"]:
    x,y = probe["runtimeXY"]
    actual = mask[y*768+x] != 0
    expected = probe["classification"] in ("knownOriginalHelmet","verifiedOriginalAlpha0Air")
    assert actual == expected,(probe,actual)
    probe_audit.append(dict(xy=[x,y],classification=probe["classification"],selected=actual,expected=expected))
assert counts["protectedOverlap"] == 0
selected = counts["selectedHelmet"]+counts["selectedAir"]
assert selected+counts["unchanged"] == 768*512
prior_path = BASE / "reaver-helmet-EV1-conservative-preview-v1" / "EV1-conservative-binary-M-v1.png"
assert sha(prior_path.read_bytes()) == "1d143584894e53f62f22d7f0c6479c7f9d74cf9ca266e47dc88ac716ed9bce4d"
prior = Image.open(prior_path).tobytes()
delta = dict(added=sum(a==0 and b!=0 for a,b in zip(prior,mask)),
             removed=sum(a!=0 and b==0 for a,b in zip(prior,mask)))
mask_path = HERE / "EV1-curved-policy-binary-M-v2.png"
assert not mask_path.exists()
Image.frombytes("L",(768,512),bytes(mask)).save(mask_path)
audit = dict(status="CURVED MASK AUDIT PASS before ONE R; visual/source acceptance pending",
             rootWindowRelease="Root scheduling override after temporal Star capture completed; formal Star final closure not inferred",
             policySHA256=POLICY_SHA,independentReviewSHA256=REVIEW_SHA,
             polygonIntegerCentresBoundaryIncluded=True,halfVerticesExactDoubled=scaled,
             lineExactRationalAtIntegerX={str(x):str(level) for x,level in levels.items()},
             ABOVE="y<L exact",UNKNOWN="L<=y<L+2 exact half-open; other declared protection has precedence",
             counts=counts,selectedPixels=selected,probeAudit=probe_audit,priorMaskDelta=delta,
             binaryMask=str(mask_path),binaryMaskSHA256=sha(mask_path.read_bytes()),
             decodedMaskSHA256=sha(bytes(mask)),maskValues=[0,255],
             profileSHA256=sha(profile),profileBytes=len(profile),
             sourceInputsAfterExact=all(sha(Path(v["path"]).read_bytes())==v["encodedSHA256"] for v in policy["inputs"].values()),
             newRExists=False,noPolicyRefinement=True)
assert audit["sourceInputsAfterExact"]
with (HERE / "FIRST-CURVED-MEMBERSHIP-AUDIT-v2.json").open("x",encoding="utf-8",newline="\n") as stream:
    json.dump(audit,stream,indent=2)
    stream.write("\n")
print(json.dumps(dict(counts=counts,selectedPixels=selected,probeChecks=len(probe_audit),
                     priorMaskDelta=delta,binaryMaskSHA256=audit["binaryMaskSHA256"],sourceInputsExact=True),indent=2))
