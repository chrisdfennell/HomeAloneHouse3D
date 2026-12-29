"""Copies the pieces named in data/props.json from the finished prop pack: ph_<x> as it is, kit_<x> = the pack's own <x>.
  python tools/pack.py <folder of the pack>"""
import json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for n in sorted({p['name'] for p in json.load(open(os.path.join(ROOT, 'data', 'props.json')))['props']} | {f'ph_fir_sapling_medium_{i}' for i in (1, 2, 3)} | {'kit_cabinet_sink'}):
    if n[:3] == 'ph_' or n[:4] == 'kit_' and n[:8] != 'kit_own_':
        src = os.path.join(sys.argv[1], 'glb', n.removeprefix('kit_') + '.glb')
        dst = os.path.join(ROOT, 'assets', 'props', n + '.glb')
        if not os.path.exists(src):
            print('missing', n)
        elif not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            shutil.copy2(src, dst)
            raw = open(src, 'rb').read()                       # its pictures lie next to it
            info = json.loads(raw[20:20 + int.from_bytes(raw[12:16], 'little')])
            for im in info.get('images', []):
                if 'uri' in im:
                    to = os.path.join(ROOT, 'assets', 'props', im['uri'])
                    os.makedirs(os.path.dirname(to), exist_ok=True)
                    shutil.copy2(os.path.join(sys.argv[1], 'glb', im['uri']), to)

# Fast compression for all of them: the best one takes the engine half an hour for this many, and nobody sees the difference on a chair.
for d, _, files in os.walk(os.path.join(ROOT, 'assets', 'props')):
    for f in files:
        if f.lower().endswith(('.jpg', '.png')):
            note = os.path.join(d, f + '.import')
            if os.path.exists(note) and 'compress/high_quality=false' in open(note).read():
                continue
            normal = '_nor' in f
            open(note, 'w', newline='\n').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\n'
                f'compress/normal_map={1 if normal else 2}\nmipmaps/generate=true\nprocess/size_limit=2048\ndetect_3d/compress_to=0\n')
