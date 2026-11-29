"""Locate each original sketch scan inside Landon's combined ideation sheet (SIFT + RANSAC similarity).
python3 match_scans.py COMPOSITE.png OUT.json SCAN..."""
import sys, json
import numpy as np
from PIL import Image, ImageOps
from skimage.feature import SIFT, match_descriptors
from skimage.measure import ransac
from skimage.transform import SimilarityTransform

Image.MAX_IMAGE_PIXELS = None
comp_path, out_path, scans = sys.argv[1], sys.argv[2], sys.argv[3:]
comp = np.asarray(Image.open(comp_path).convert("L"), float) / 255.0
sift = SIFT(upsampling=1)
sift.detect_and_extract(comp)
ck, cd = sift.keypoints, sift.descriptors          # (row, col)
print("composite keypoints", len(ck), flush=True)
res = {}
for p in scans:
    im = ImageOps.exif_transpose(Image.open(p)).convert("L")
    W, H = im.size
    f = 1000 / max(W, H)
    small = np.asarray(im.resize((round(W * f), round(H * f)), Image.LANCZOS), float) / 255.0
    s2 = SIFT(upsampling=1)
    try:
        s2.detect_and_extract(small)
    except Exception as e:
        print(p, "no features", e); continue
    m = match_descriptors(s2.descriptors, cd, max_ratio=0.75, cross_check=True)
    if len(m) < 8:
        print(p.split("/")[-1], "matches", len(m)); continue
    src = s2.keypoints[m[:, 0]][:, ::-1] / f       # full-res scan (x, y)
    dst = ck[m[:, 1]][:, ::-1]                      # composite (x, y)
    model, inl = ransac((src, dst), SimilarityTransform, min_samples=3, residual_threshold=2.5, max_trials=4000)
    n = int(inl.sum()) if inl is not None else 0
    if model is None:
        print(p.split("/")[-1], "no model"); continue
    print(f"{p.split('/')[-1]:28s} matches {len(m):4d} inliers {n:4d} scale {model.scale:.4f} rot {np.degrees(model.rotation):6.2f} t {model.translation.round(1)}", flush=True)
    if n >= 15:
        res[p] = dict(params=model.params.tolist(), inliers=n, size=[W, H])
json.dump(res, open(out_path, "w"), indent=1)
