"""Clean up a flat-lay photo: even out the light across the table, then replace the table with one clean colour,
keeping the soft shadows right around the objects and dropping scuffs, specks and loose threads lying on it.

    python3 _src/tools/flatlay.py SRC OUT [--rotate DEG] [--bg R,G,B] [--keep X0,Y0,X1,Y1 ...] [--mask MASK.png]

SRC is a path or an images.py source ("Fern/IMG_9372.HEIC"); --rotate turns it first (degrees clockwise, like
images.py add). The objects are found by colour: anything warmer (b* in Lab) or more colourful than the neutral
table, or very dark; thin things (loose threads) are opened away. --keep boxes (fractions of the turned photo) keep
the original pixels where an object is the table's own colour (Fern's white bottle beside the Altoids tin).
--mask saves the object mask, to check what was kept. Used for Fern's canvas sketch models.
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
from skimage.morphology import disk, binary_opening, binary_closing, remove_small_objects


def _blur_known(v, known, sigma):
    """Gaussian blur of v from only the pixels where `known` is set (normalized convolution)."""
    w = ndi.gaussian_filter(known, sigma)
    out = np.stack([ndi.gaussian_filter(v[..., c] * known, sigma) for c in range(v.shape[2])], -1)
    return out / np.maximum(w, 1e-6)[..., None]


def _up(v, size):
    """A quarter-size float map back to full size."""
    W, H = size
    if v.ndim == 2:
        return np.asarray(Image.fromarray(v.astype(np.float32), "F").resize((W, H), Image.BILINEAR))
    return np.stack([_up(v[..., c], size) for c in range(v.shape[2])], -1)


def clean(im, bg=(238, 237, 234), keep=(), warm=6.0, rel_warm=3.5, colourful=14.0, dark=28.0, thread=16, edge=4, depth=8, reach=120, shade=(0.72, 1.0), lift=0.7, knee=0.8):
    im = im.convert("RGB")
    W, H = im.size
    rgb = np.asarray(im).astype(np.float32) / 255
    s = 4   # find the objects and the light on a quarter-size copy
    small = np.asarray(im.resize((W // s, H // s), Image.BOX)).astype(np.float32) / 255
    lab = rgb2lab(small)
    # canvas and loose cream threads are warm: threads are thinner than `thread` px, so they're opened away; dark and
    # colourful parts (an elastic loop, a ribbon, a tin) are kept down to a much thinner width. Warmth is measured
    # against the table's own tint nearby (the shaded side of a table picks up the canvas's warm bounce), found from a
    # first pass that uses the plain threshold
    other = remove_small_objects(binary_opening((np.hypot(lab[..., 1], lab[..., 2]) > colourful) | (lab[..., 0] < dark), disk(1)), 12)
    tint = np.zeros(lab.shape[:2], np.float32)
    for _ in range(2):
        obj = remove_small_objects(binary_opening(lab[..., 2] - tint > warm, disk(max(1, round(thread / s)))), 300) | other
        obj = ndi.binary_fill_holes(binary_closing(obj, disk(3)))
        far = (~ndi.binary_dilation(obj, disk(6))).astype(np.float32)
        tint = _blur_known(lab[..., 2:3], far, 25)[..., 0]
        warm = rel_warm
    kept = np.zeros_like(obj)
    for x0, y0, x1, y1 in keep:
        kept[round(y0 * H / s):round(y1 * H / s), round(x0 * W / s):round(x1 * W / s)] = True
    # the light: the table's own colour, carried across under the objects
    table = (~ndi.binary_dilation(obj | kept, disk(10))).astype(np.float32)
    light = np.maximum(_blur_known(small, table, 50), 0.05)
    target = np.array(bg, np.float32) / 255
    # the objects take only part of the correction (`lift`), so the shaded side brightens without blowing out, and a
    # soft shoulder above `knee` keeps the canvas's lightest folds from clipping to white
    gain = _up((target / light) ** lift, (W, H))
    x = rgb * gain
    even = np.where(x > knee, knee + (1 - knee) * np.tanh((x - knee) / (1 - knee)), x)
    # the table's shading near the objects (their soft shadows), without threads and specks: a median of the evened
    # table, faded out to the clean colour away from the objects
    flat_small = np.clip(small * (target / light), 0, 1)
    rel = (flat_small / target).mean(-1)
    rel = ndi.median_filter(rel, size=7)
    rel = np.clip(rel, *shade)
    dist = ndi.distance_transform_edt(~(obj | kept))
    fade = np.clip(1 - dist / (reach / s), 0, 1) ** 1.5
    shadow = 1 - (1 - rel) * fade
    shadow = ndi.gaussian_filter(shadow, 1.5)
    clean_table = target[None, None, :] * _up(shadow, (W, H))[..., None]
    # the cut: solid inside the objects; within `depth` quarter px of their edges each full-size pixel is kept by how much warmer than the
    # table it is, so the canvas's own edge decides it, not the quarter-size mask (whose edge takes in table pixels)
    # (the opening that drops thread clumps also rounds the canvas's corners a little; the edge band gives them back)
    core = _up(ndi.binary_erosion(obj, disk(depth)).astype(np.float32), (W, H)) > 0.5
    near = _up(ndi.binary_dilation(obj, disk(edge)).astype(np.float32), (W, H)) > 0.5
    rel_b = rgb2lab(rgb)[..., 2] - _up(tint, (W, H))
    m = np.where(core, 1.0, np.where(near, np.clip((rel_b - 2.0) / 4.0, 0, 1), 0.0)).astype(np.float32)
    m = ndi.gaussian_filter(m, 0.7)
    solid = np.maximum(ndi.gaussian_filter(ndi.binary_dilation(other, disk(1)).astype(np.float32), 0.8),
                       ndi.gaussian_filter(kept.astype(np.float32), 3))   # kept boxes fade in softly, so their edges don't show
    m = np.maximum(m, _up(solid, (W, H)))[..., None]
    out = even * m + clean_table * (1 - m)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)), Image.fromarray(((obj | kept) * 255).astype(np.uint8))


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    src, out, rest = args[0], args[1], args[2:]
    rotate, bg, keep, mask_out = 0.0, (238, 237, 234), [], None
    it = iter(rest)
    for a in it:
        if a == "--rotate":
            rotate = float(next(it))
        elif a == "--bg":
            bg = tuple(int(v) for v in next(it).split(","))
        elif a == "--keep":
            keep.append(tuple(float(v) for v in next(it).split(",")))
        elif a == "--mask":
            mask_out = next(it)
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import images
    im = images.flat(Image.open(images.resolve(src)))
    if rotate:
        im = im.rotate(-rotate, expand=True)
    res, mask = clean(im, bg, keep)
    res.save(out)
    if mask_out:
        mask.save(mask_out)
    print(out, res.size)
