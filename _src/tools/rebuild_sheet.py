"""Rebuild Landon's combined ideation sheet at a higher resolution from the original scans, keeping his arrangement.
Each scan is placed with the similarity transform found by match_scans.py (scan -> composite), scaled up to the
output size, tone-matched to the composite, and shown only where the composite has drawing (so anything he cropped
out stays out). Where two scans overlap, each pixel comes from the one that matches the composite best there.
python3 rebuild_sheet.py COMPOSITE.png scans.json OUT.png OUT_WIDTH"""
import sys, json
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
from skimage.transform import warp, AffineTransform

Image.MAX_IMAGE_PIXELS = None
comp_path, js, out_path, out_w = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
comp = np.asarray(Image.open(comp_path).convert("L"), float) / 255.0
ch, cw = comp.shape
k = out_w / cw
oh, ow = round(ch * k), out_w
res = json.load(open(js))

# where the composite has drawing (dilated a little so line edges and soft pencil are kept), at output size
ink = comp < 0.93
ink = ndimage.binary_dilation(ink, iterations=3)
ink_out = np.asarray(Image.fromarray((ink * 255).astype("uint8")).resize((ow, oh), Image.NEAREST)) > 127

best_err = np.full((oh, ow), np.inf)
out = np.asarray(Image.fromarray((comp * 255).astype("uint8")).resize((ow, oh), Image.BICUBIC), float) / 255.0
covered = np.zeros((oh, ow), bool)
comp_up = out.copy()
for path, r in res.items():
    M = np.array(r["params"])                       # scan (x, y) -> composite (x, y)
    im = ImageOps.exif_transpose(Image.open(path)).convert("L")
    a = np.asarray(im, float) / 255.0
    # paper to white: divide by the scan's paper tone (bright median)
    paper = np.percentile(a, 90)
    a = np.clip(a / (paper * 0.9), 0, 1)        # white point a little under the paper, so paper grain goes pure white
    T = AffineTransform(matrix=np.diag([k, k, 1.0]) @ M)       # scan -> output
    w = warp(a, T.inverse, output_shape=(oh, ow), order=3, cval=1.0, preserve_range=True)
    foot = warp(np.ones_like(a), T.inverse, output_shape=(oh, ow), order=0, cval=0.0) > 0.5
    # tone-match to the composite on its drawn pixels: comp ~ g * w + o
    sel = foot & ink_out
    if sel.sum() > 1000:
        dark = sel & (comp_up < 0.6)               # match ink darkness only; white stays white: (1 - comp) ~ g (1 - w)
        x, y = 1 - w[dark], 1 - comp_up[dark]
        g = float((x * y).sum() / max((x * x).sum(), 1e-6))
        w = np.clip(1 - g * (1 - w), 0, 1)
    # local agreement with the composite decides overlaps
    err = ndimage.uniform_filter(np.abs(ndimage.gaussian_filter(w, 1.5) - comp_up), 9)
    take = foot & (err < best_err)
    out[take] = w[take]
    best_err[take] = err[take]
    covered |= foot
    print(path.split("/")[-1], "placed, mean err", round(float(err[foot & ink_out].mean()), 4), flush=True)

out[~ink_out] = 1.0                                  # outside the composite's drawing: paper
Image.fromarray((out * 255).round().astype("uint8")).convert("RGB").save(out_path)
print("saved", out_path, ow, oh, "uncovered drawn px", int((ink_out & ~covered).sum()))
