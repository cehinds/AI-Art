"""Add uniform premultiplied-alpha mobile twins; preserve every master/full export."""
import argparse,hashlib,io,json
from pathlib import Path
from PIL import Image, __version__ as pillow_version
parser=argparse.ArgumentParser();parser.add_argument('--bundle',type=Path,required=True);parser.add_argument('--manifest',required=True);args=parser.parse_args()
folder=Path(__file__).resolve().parent;repo=folder.parents[1]
if Path(args.manifest).name!=args.manifest:raise RuntimeError('Manifest must remain in authoring folder')
bundle_bytes=args.bundle.read_bytes();bundle=json.loads(bundle_bytes);results=[]
for annotation in bundle['entries']:
 manifest=json.loads((folder/annotation.get('exportManifest','exports.json')).read_text())
 full=next(entry for entry in manifest['entries'] if entry['sourceSha256']==annotation['sourceSha256'] and (not annotation.get('runtimeId') or entry['runtimeId']==annotation['runtimeId']))
 full_path=repo/'common'/full['runtimeId'];full_bytes=full_path.read_bytes()
 if hashlib.sha256(full_bytes).hexdigest()!=full['sha256']:raise RuntimeError('Full export SHA changed')
 image=Image.open(io.BytesIO(full_bytes)).convert('RGBA')
 if image.width!=image.height:raise RuntimeError('Expected already padded square full export')
 mobile=image.convert('RGBa').resize((256,256),Image.Resampling.LANCZOS).convert('RGBA')
 encoded=io.BytesIO();mobile.save(encoded,format='WEBP',lossless=True,quality=100,method=6,exact=True);data=encoded.getvalue()
 assert Image.open(io.BytesIO(data)).convert('RGBA').tobytes()==mobile.tobytes()
 runtime=full['runtimeId'].removesuffix('.webp')+'-256.webp';target=repo/'common'/runtime
 if target.exists() and target.read_bytes()!=data:raise RuntimeError('Refusing to replace differing mobile twin')
 if not target.exists():target.write_bytes(data)
 assert full_path.read_bytes()==full_bytes
 results.append({'runtimeId':full['runtimeId'],'fullSha256':full['sha256'],'fullNativeSize':list(image.size),'liteRuntimeId':runtime,'liteSha256':hashlib.sha256(data).hexdigest(),'liteNativeSize':[256,256],'logicalSize':[512,512],'uniformResampleScale':256/image.width,'liteNativeToLogicalScale':2,'resampledRgbaSha256':hashlib.sha256(mobile.tobytes()).hexdigest()})
out={'status':'unapproved-authoring-only-no-pin-change','sourceBundle':str(args.bundle.resolve()),'sourceBundleSha256':hashlib.sha256(bundle_bytes).hexdigest(),'pillowVersion':pillow_version,'method':'Entire padded square full RGBA converted to premultiplied RGBa; uniform256square LANCZOS resize; converted back to straight RGBA; lossless exact WebP. No crop, body-bounds fit, or nonuniform resampling. Original masters and full WebP bytes preserved.','entries':results}
text=(json.dumps(out,indent=2)+'\n').encode('utf-8');target=folder/args.manifest
if target.exists() and target.read_bytes()!=text:raise RuntimeError('Refusing differing mobile manifest')
if not target.exists():target.write_bytes(text)
print(f'Verified/exported {len(results)} uniform256 mobile twins; full bytes preserved')
