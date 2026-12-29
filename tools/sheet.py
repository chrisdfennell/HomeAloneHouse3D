"""Contact sheet of pictures in shots/.   python tools/sheet.py out.png view_a,view_b 3"""
import sys
from PIL import Image
out, names, cols = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3])
w, h = 800, 450
s = Image.new('RGB', (w * cols, h * ((len(names) + cols - 1) // cols)))
for k, n in enumerate(names):
    s.paste(Image.open(f'shots/{n}.png').convert('RGB').resize((w, h), Image.LANCZOS), (k % cols * w, k // cols * h))
s.save(out)
