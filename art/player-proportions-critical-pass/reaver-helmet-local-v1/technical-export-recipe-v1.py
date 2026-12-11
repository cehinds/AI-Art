"""Technical four-file export of immutable approved local R rasters; no source drawing."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
from PIL import Image, features, WebPImagePlugin
import PIL


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def checked_bytes(record):
    raw = Path(record['path']).read_bytes()
    assert digest(raw) == record['sha256'], record['path']
    return raw


def rgba_image(record):
    checked_bytes(record)
    image = Image.open(record['path'])
    image.load()
    assert image.mode == 'RGBA' and image.size == tuple(record['nativeSize'])
    return image


def verify_existing_ownership(row, fixed_h):
    r = rgba_image(row['R'])
    u = rgba_image(row['U'])
    checked_bytes(row['M'])
    mask = Image.open(row['M']['path'])
    mask.load()
    assert mask.mode == 'L' and mask.size == (768, 512)
    m = mask.tobytes()
    assert set(m) == {0, 255} and m.count(255) == row['selectedPixels']
    rb, ub, hb = r.tobytes(), u.tobytes(), fixed_h.tobytes()
    hx, hy = row['HsampleOffset']
    outside = inside = 0
    for index, admitted in enumerate(m):
        actual = rb[index * 4:index * 4 + 4]
        if admitted:
            x, y = index % 768, index // 768
            source = ((y + hy) * 1536 + x + hx) * 4
            inside += actual != hb[source:source + 4]
        else:
            outside += actual != ub[index * 4:index * 4 + 4]
    assert outside == inside == 0
    icc = r.info['icc_profile']
    assert len(icc) == 456 and digest(icc) == row['iccSHA256'] and icc == u.info['icc_profile']
    return r, {'outsideMDifferentAllRGBA': outside, 'insideMNotExactFrozenH': inside,
               'maskSelectedPixels': m.count(255), 'maskDecodedSHA256': digest(m),
               'sourceRGBAsha256': digest(rb), 'ICCBytes': len(icc), 'ICCSHA256': digest(icc),
               'hiddenRGBIncluded': True, 'operation': 'Read-only comparison; no new assembly or mask rasterization.'}


def encode_and_check(image, path, icc, options):
    with path.open('xb') as stream:
        image.save(stream, format='WEBP', icc_profile=icc, **options)
    decoded = Image.open(path)
    decoded.load()
    assert decoded.format == 'WEBP' and decoded.mode == 'RGBA' and decoded.size == image.size
    assert decoded.tobytes() == image.tobytes(), 'All-RGBA roundtrip failed, output retained: ' + str(path)
    assert decoded.info.get('icc_profile') == icc, 'ICC roundtrip failed, output retained: ' + str(path)
    return {'sha256': digest(path.read_bytes()), 'nativeSize': list(decoded.size),
            'decodedRGBAsha256': digest(decoded.tobytes()), 'allRGBAExact': True,
            'ICCBytes': len(icc), 'ICCSHA256': digest(icc)}


def run(recipe_path, recipe_bytes, recipe):
    root = Path(recipe['artRoot'])
    assert root.resolve() == root and root.is_dir()
    for record in recipe['environment']['binaryFiles']:
        checked_bytes(record)
    assert PIL.__version__ == recipe['environment']['PillowVersion']
    assert features.version('webp') == recipe['environment']['libwebpVersion']
    assert digest(Path(__file__).read_bytes()) == recipe['exporterSHA256']
    def git(*args):
        output = subprocess.run(['git', '--no-optional-locks', '-C', str(root), *args], capture_output=True)
        assert output.returncode == 0, output.stderr.decode(errors='replace')
        return output.stdout.decode('utf-8').strip()
    assert git('rev-parse', 'HEAD') == recipe['baseCommit']
    assert git('branch', '--show-current') == recipe['branch']
    assert not git('status', '--porcelain=v1', '--untracked-files=all')
    assert not git('diff', '--cached', '--name-only')
    allowed = set(recipe['outputAllowlist'])
    assert len(allowed) == len(recipe['outputAllowlist'])
    assert len(recipe['frames']) == 2
    assert len({row['runtimeId'] for row in recipe['frames']}) == 2
    assert len({row['liteRuntimeId'] for row in recipe['frames']}) == 2
    for row in recipe['frames']:
        assert row['fullPhysical'] in allowed and row['litePhysical'] in allowed
        assert row['fullPhysical'] == 'common/' + row['runtimeId']
        assert row['litePhysical'] == 'common/' + row['liteRuntimeId']
    for relative in allowed:
        path = root / relative
        assert path.resolve().is_relative_to(root.resolve())
        if relative != 'CREDITS.md':
            assert not os.path.lexists(path), 'Existing output: ' + str(path)
    credits = (root / 'CREDITS.md').read_bytes()
    assert digest(credits) == recipe['creditsBeforeSHA256']
    def output(relative, raw):
        assert relative in allowed
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
        return path
    def json_output(relative, value):
        return output(relative, (json.dumps(value, indent=2) + '\n').encode('utf-8'))
    fixed_h = rgba_image(recipe['fixedH'])
    assert fixed_h.size == (1536, 1024)
    originals = []
    for row in recipe['frames']:
        image, proof = verify_existing_ownership(row, fixed_h)
        originals.append((row, image, proof))
    for record in recipe['copyInputs']:
        output(record['relativeOutput'], checked_bytes(record))
    output(recipe['provenancePrefix'] + '/technical-export-recipe-v1.py', Path(__file__).read_bytes())
    output(recipe['provenancePrefix'] + '/RECIPE-v1.json', recipe_bytes)
    output(recipe['provenancePrefix'] + '/README.md', recipe['provenanceREADME'].encode('utf-8'))
    json_output(recipe['provenancePrefix'] + '/INPUT-OWNERSHIP-LEDGER-v1.json',
                {'fixedH': recipe['fixedH'], 'frames': recipe['frames'],
                 'copyInputs': recipe['copyInputs'], 'externalRejectedDrafts': recipe['externalRejectedDrafts'],
                 'status': 'Local source-layer review only; no two-frame/gameplay/default acceptance.'})
    json_output(recipe['provenancePrefix'] + '/ENCODER-ENVIRONMENT-v1.json', recipe['environment'])
    full_entries, lite_entries, proofs = [], [], []
    for row, image, ownership in originals:
        icc = image.info['icc_profile']
        full_path = root / row['fullPhysical']
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full = encode_and_check(image, full_path, icc, recipe['webpOptions'])
        # Exactly the whole registered canvas at half size; no bounds/crop/pose fitting.
        derived = image.convert('RGBa').resize((384, 256), Image.Resampling.LANCZOS).convert('RGBA')
        derived_sha = digest(derived.tobytes())
        lite_path = root / row['litePhysical']
        lite = encode_and_check(derived, lite_path, icc, recipe['webpOptions'])
        assert lite['decodedRGBAsha256'] == derived_sha
        full_entries.append({'runtimeId': row['runtimeId'], 'sha256': full['sha256'],
                             'nativeSize': [768, 512], 'logicalSize': [768, 512],
                             'source': row['RmasterRelative'], 'sourceSha256': row['R']['sha256'],
                             'sourceNativeSize': [768, 512]})
        lite_entries.append({'runtimeId': row['runtimeId'], 'fullSha256': full['sha256'],
                             'liteRuntimeId': row['liteRuntimeId'], 'liteSha256': lite['sha256'],
                             'fullNativeSize': [768, 512], 'liteNativeSize': [384, 256],
                             'logicalSize': [768, 512], 'resampledRgbaSha256': derived_sha})
        proofs.append({'frame': row['id'], 'ownershipReadOnlyProof': ownership, 'full': full,
                       'lite': lite, 'liteDerivedRGBAsha256': derived_sha,
                       'liteQualification': 'Equals only derived half-size premultiplied/LANCZOS raster; not original-body RGBA equality.',
                       'registration': {'native': [768, 512], 'logical': [768, 512],
                                        'referenceRoot': [384, 464], 'referenceScale': 0.67,
                                        'gameCalibrationChanged': False}})
    status = 'Unpublished local review exports; no gameplay/default/release acceptance.'
    json_output(recipe['fullManifest'], {'status': status, 'entries': full_entries})
    json_output(recipe['liteManifest'], {'status': status, 'method': recipe['liteMethod'], 'entries': lite_entries})
    appendix = recipe['creditsAppendUTF8'].encode('utf-8')
    with (root / 'CREDITS.md').open('ab') as stream:
        stream.write(appendix)
    assert (root / 'CREDITS.md').read_bytes() == credits + appendix
    for record in recipe['copyInputs']:
        assert (root / record['relativeOutput']).read_bytes() == checked_bytes(record)
    proof = {'status': 'All four local exports PASS technical checks; independent/source/gameplay acceptance separate.',
             'recipeSHA256': digest(recipe_bytes), 'exporterSHA256': recipe['exporterSHA256'],
             'frames': proofs, 'creditsOriginalPrefixExact': True,
             'creditsBeforeSHA256': digest(credits), 'creditsAfterSHA256': digest(credits + appendix),
             'newGenerationTransformsMaskEditsOrAlphaOver': False,
             'artPinGameJSONDefaultsPublicationChanged': False,
             'EV2Qualification': 'Fuller dome/visor P2 retained; two-frame continuity and actual Evade remain unaccepted.'}
    json_output(recipe['provenancePrefix'] + '/EXPORT-ROUNDTRIP-OWNERSHIP-PROOF-v1.json', proof)
    print(json.dumps({'status': proof['status'], 'full': full_entries, 'lite': lite_entries}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--recipe', required=True)
    parser.add_argument('--recipe-sha256', required=True)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    assert args.execute, 'Encoding is separately root-gated; no output without --execute.'
    recipe_path = Path(args.recipe)
    recipe_bytes = recipe_path.read_bytes()
    assert digest(recipe_bytes) == args.recipe_sha256
    recipe = json.loads(recipe_bytes)
    try:
        run(recipe_path, recipe_bytes, recipe)
    except Exception as error:
        failure = Path(recipe['failureReceipt'])
        with failure.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump({'status': 'HOLD; raw outputs retained; no retry/fallback/cleanup',
                       'error': repr(error), 'recipeSHA256': digest(recipe_bytes)}, stream, indent=2)
        raise


if __name__ == '__main__':
    main()
