"""Lossless fixed-window extraction of the approved local defense-strip trial."""
from pathlib import Path
import hashlib
import json

from PIL import Image, __version__ as pillow_version

FOLDER = Path(__file__).parent
ART = FOLDER.parents[2]
RAW_PATH = FOLDER / 'reaver-defense-strip-raw.png'
REVIEW = json.loads((FOLDER / 'reaver-defense-strip-review.json').read_text())
RAW = Image.open(RAW_PATH).convert('RGBA')
CUTS = [0, 512, 1008, 1536, 2048]
NAMES = ['diagnostic-ready', 'impact-v', 'impact-g', 'impact-h']
DESTINATION = ART / 'common/assets-display/alternative/player-proportion-candidates'
EXPORT_NAME = 'reaver-defense-strip-exports-v1.json'
MOBILE_NAME = 'reaver-defense-strip-mobile-exports-v1.json'
ANNOTATION_NAME = 'reaver-defense-strip-annotations-v1.json'
RELATIVE_FOLDER = FOLDER.relative_to(ART).as_posix()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_new(image, path, **options):
    assert not path.exists(), f'Preserve existing file: {path}'
    image.save(path, **options)


def write_new(name, value):
    path = FOLDER / name
    assert not path.exists(), f'Preserve existing file: {path}'
    path.write_text(json.dumps(value, indent=2) + '\n')


assert RAW.size == (2048, 768)
assert digest(RAW_PATH) == REVIEW['sourceSha256']
DESTINATION.mkdir(parents=True, exist_ok=True)
exports = []
mobiles = []
annotations = []
ownership = []
reconstructed = Image.new('RGBA', RAW.size)
for index, name in enumerate(NAMES):
    left, right = CUTS[index:index + 2]
    observation_left = index * 512 - 32
    source_rectangle = [left, 0, right, 768]
    target_x = left - observation_left + 96
    owned = RAW.crop(source_rectangle)
    padded = Image.new('RGBA', (768, 768))
    padded.paste(owned, (target_x, 0))
    padded_name = f'reaver-defense-strip-v1-{name}-padded.png'
    save_new(padded, FOLDER / padded_name)
    decoded = padded
    ownership_row = {
        'phaseIndex': index,
        'phase': name,
        'ownedSourceRectangle': source_rectangle,
        'commonObservationWindow': [observation_left, 0, observation_left + 576, 768],
        'commonObservationSize': [576, 768],
        'paddingLeftTopRightBottom': [96, 0, 96, 0],
        'ownedPixelsDestinationX': target_x,
        'paddedPng': padded_name,
        'paddedPngSha256': digest(FOLDER / padded_name),
        'sourceRgbaSha256': hashlib.sha256(owned.tobytes()).hexdigest(),
    }
    if index:
        runtime_id = f'assets-display/alternative/player-proportion-candidates/reaver-defense-strip-v1-{name}.webp'
        lite_id = runtime_id.removesuffix('.webp') + '-256.webp'
        full_path = ART / 'common' / runtime_id
        lite_path = ART / 'common' / lite_id
        save_new(padded, full_path, format='WEBP', lossless=True, exact=True, method=6)
        decoded = Image.open(full_path).convert('RGBA')
        assert decoded.tobytes() == padded.tobytes()
        lite = padded.convert('RGBa').resize((256, 256), Image.Resampling.LANCZOS).convert('RGBA')
        save_new(lite, lite_path, format='WEBP', lossless=True, exact=True, method=6)
        assert Image.open(lite_path).convert('RGBA').tobytes() == lite.tobytes()
        exported = {
            'classId': 'reaver', 'source': RAW_PATH.name,
            'sourceSha256': digest(RAW_PATH), 'sourceCellIndex': index,
            'sourceNativeSize': list(RAW.size), 'nativeSize': [768, 768],
            'logicalSize': [512, 512], 'runtimeId': runtime_id,
            'sha256': digest(full_path), 'rootNative': [384, 654],
            'rootLogical': [256, 436], 'scale': 0.96,
            'sourceExtraction': ownership_row,
            'pixelEquality': 'Decoded WebP is byte-exact to padded source ownership, including RGB under alpha0.',
        }
        exports.append(exported)
        mobiles.append({
            'runtimeId': runtime_id, 'fullSha256': digest(full_path),
            'fullNativeSize': [768, 768], 'liteRuntimeId': lite_id,
            'liteSha256': digest(lite_path), 'liteNativeSize': [256, 256],
            'logicalSize': [512, 512], 'uniformResampleScale': 1 / 3,
            'resampledRgbaSha256': hashlib.sha256(lite.tobytes()).hexdigest(),
        })
        measurements = REVIEW['measurements'][index]
        head_cell = measurements['headPointCellNative']
        head = {
            'point': [head_cell[0] + 128, head_cell[1]], 'nativeSize': [768, 768],
            'uncertaintyNativePx': 3,
            'confidence': 'moderate visible shell; H pitch/partial arm occlusion is explicit review flag',
        }
        annotations.append({
            'classId': 'reaver', 'reaction': name, 'status': 'unapproved-shared-strip-actual-trial',
            'source': RAW_PATH.name, 'sourceAbsolutePath': str(RAW_PATH),
            'sourceSha256': digest(RAW_PATH), 'rawSourceDimensions': list(RAW.size),
            'sourceCellIndex': index, 'sourceExtraction': ownership_row,
            'sourceCellDimensions': [576, 768], 'nativeDimensions': [768, 768],
            'logicalDimensions': [512, 512], 'runtimeId': runtime_id,
            'exportManifest': EXPORT_NAME,
            'scale': 0.96, 'rootSourceNative': [index * 512 + 256, 654],
            'rootNative': [384, 654], 'rootLogical': [256, 436],
            'rootMeaning': 'One common source ground row654 and original slot center, not a literal soleX; no perpose bottom alignment or posedheight fit.',
            'rootUncertaintySourceNativePx': [8, 3],
            'head': head, 'headYLogical': head['point'][1] * 512 / 768,
            'supportBoundarySourceNativeY': measurements['supportBoundaryCellNativeY'],
            'supportRelativeWorldY': measurements['supportRelativeWorldY'],
            'authoredLiftProvenance': 'Grounded braced poses share rawsource ground654; visible sole depth655..657 is retained, not independently pinned. Intentional joint bend lowers head.',
            'replacesPath': f'assets-display/alternative/reaver-greatsword-pilot-{name}.webp',
            'groupTriggers': ['fully-defended', 'counter-guard'],
            'features': measurements['featureMeasurements'],
            'weaponReachReview': REVIEW['weapon'][index - 1],
            'reviewReason': REVIEW['sourceAnatomyDecision'],
            'reviewFlags': ['G bootwidth +14percent', 'H shellheight -17percent underpitch/occlusion',
                            'oblique lowerleg width not anatomyproof', 'G source-defined headXlean',
                            'H projectedblade longer thanV/G; perspective review required'],
            'defaultSelection': False, 'artPinUnchanged': True,
        })
    recovered = decoded.crop((target_x, 0, target_x + right - left, 768))
    assert recovered.tobytes() == owned.tobytes()
    reconstructed.paste(recovered, (left, 0))
    ownership.append(ownership_row)

assert reconstructed.tobytes() == RAW.tobytes()
assert sum((row['ownedSourceRectangle'][2] - row['ownedSourceRectangle'][0]) * 768
           for row in ownership) == RAW.width * RAW.height
common = {
    'status': 'local-unapproved-authoring-only-no-publication',
    'pillowVersion': pillow_version,
    'sourceSha256': digest(RAW_PATH),
    'method': 'Fixed576x768 windows centered on original512slots; fixed ownershipcuts0/512/1008/1536/2048; common96left/right padding to768square. No resample, anatomy/bbox fit, perpose bottom alignment or alpha cleanup.',
    'recipeCorrection': 'Nominal512 direct crops would clip G cape and assign its leftsliver toV. Fixed ownership cuts in empty gaps recover all sourcepixels exactly without changing character coordinates or commonroot.',
}
write_new(EXPORT_NAME, {**common, 'entries': exports, 'allFourOwnershipRecords': ownership})
write_new(MOBILE_NAME, {**common,
    'method': 'Padded full RGBA converted to premultiplied RGBa, uniform256square LANCZOS, back to straightRGBA; exact lossless WebP. Original/full pixels unchanged.',
    'entries': mobiles})
write_new(ANNOTATION_NAME, {**common, 'entries': annotations})
write_new('reaver-defense-strip-pixel-invariants.json', {
    **common, 'allSourcePixelsOwnedExactlyOnce': True,
    'sourcePixelCount': RAW.width * RAW.height,
    'reconstructionSources': 'DiagnosticReady paddedPNG plus decoded three runtime fullWebPs',
    'reconstructedRgbaSha256': hashlib.sha256(reconstructed.tobytes()).hexdigest(),
    'originalRgbaSha256': hashlib.sha256(RAW.tobytes()).hexdigest(),
    'fullStripRgbaReconstructionExact': True,
    'allRuntimeFullRgbaExact': True, 'allMobilePremultipliedRgbaExact': True,
    'allFourOwnershipRecords': ownership,
    'selection': 'Ready diagnostic only; only V/G/H exported, all unselected by defaults.',
})
print(json.dumps({'fullExports': [row['runtimeId'] for row in exports],
                  'reconstructionExact': True}, indent=2))
