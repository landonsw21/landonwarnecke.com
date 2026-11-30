"""Clean up a flat-lay photo: even out the light across the table, cut each object out along its real edge, paint
out the loose threads, specks and scuffs lying on the table, and set the objects back on it with their real shadows,
fading into one clean table colour further out.

    python3 _src/tools/flatlay.py SRC OUT [--rotate DEG] [--bg R,G,B] [--keep X0,Y0,X1,Y1 ...] [--mask MASK.png]
    python3 _src/tools/flatlay.py SRC OUT --match-left     (light only: right side brought to the left side's light)
    python3 _src/tools/flatlay.py SRC OUT --even-backdrop [--level 244]  (light only: a white backdrop made even)

SRC is a path or an images.py source ("Fern/IMG_9372.HEIC"); --rotate turns it first (degrees clockwise, like
images.py add). The objects are found roughly by colour (anything warmer, in b*, or more colourful than the neutral
table, or very dark), then cut out exactly with OpenCV's GrabCut. --keep boxes (fractions of the turned photo) are
always kept as object, for parts the table's own colour (Fern's white bottle beside the Altoids tin). --mask saves the
cut-out, to check it. Needs opencv-python-headless (4.11 works with this Anaconda's numpy 1.26; 5.x needs numpy 2).
Used for Fern's canvas sketch models.
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
from skimage.morphology import disk, binary_opening, binary_closing, remove_small_objects
import cv2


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


def clean(im, bg=(238, 237, 234), keep=(), warm=6.0, rel_warm=3.5, sure=5.0, colourful=14.0, dark=15.0, thread=16, depth=6, edge=5, rounds=4, spot=11, hug=30, feather=8.0, reach=120, shade=(0.72, 1.0), lift=0.5, knee=0.56, ceiling=0.84, highlights=0.5, pull=40):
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
    # the table's shading near the objects (their soft shadows), without threads and specks: the evened table blurred
    # from table pixels only, faded out to the clean colour away from the objects
    flat_small = np.clip(small * (target / light), 0, 1)
    rel = (flat_small / target).mean(-1, keepdims=True)
    rel = _blur_known(rel, (~ndi.binary_dilation(obj | kept, disk(1))).astype(np.float32), 3)[..., 0]
    rel = np.clip(rel, *shade)
    dist = ndi.distance_transform_edt(~(obj | kept))
    fade = np.clip(1 - dist / (reach / s), 0, 1) ** 1.5
    shadow = ndi.gaussian_filter(1 - (1 - rel) * fade, 1.5)
    clean_table = target[None, None, :] * _up(shadow, (W, H))[..., None]
    # Table and objects are toned apart and joined along each object's real edge:
    # 1. The table is evened fully (`full`) right up to the objects, so they sit in no darker halo, and is never lighter
    #    than the clean table colour (a strip lit brighter than the light around it would glow).
    # 2. Each object is cut out by GrabCut, which weighs colour and edges together at full size: its solid middle
    #    (`depth` quarter px in from the rough mask) is surely object, anything `edge` quarter px outside surely
    #    table, and the band between is decided by GrabCut. Earlier tries without it failed: a cut by colour alone
    #    traced the phone photo's coarse colour grid as blocky pixels; by brightness alone it missed the canvas's edge.
    # 3. On the table, loose threads, specks and scuffs (anything thin and lighter or darker than the table around
    #    it, found with top-hat filters `spot` px wide) are painted out from the table around them (OpenCV inpaint),
    #    so the real shadows keep their crisp edges.
    # 4. The objects take only part of the correction (`lift`), with broad lit areas pulled in (`highlights`) and a
    #    soft shoulder from `knee` up to `ceiling`, so the canvas reads cream, not white.
    # 5. The table with its real shadows is kept out to `hug` quarter px from each object, then fades into the clean
    #    table.
    allobj = obj | kept
    full = np.clip(rgb * _up(target / light, (W, H)), 0, 1)
    top = target[None, None, :] - 0.05                                  # eases into the clean colour, so the table's
    capped = np.where(full > top, top + 0.05 * np.tanh((full - top) / 0.05), full)   # grain doesn't flicker at a cap
    full8 = (capped * 255 + 0.5).astype(np.uint8)
    core = _up(ndi.binary_erosion(obj, disk(depth)).astype(np.float32), (W, H)) > 0.5
    near = _up(ndi.binary_dilation(allobj, disk(edge)).astype(np.float32), (W, H)) > 0.5
    rough = _up(obj.astype(np.float32), (W, H)) > 0.5
    special = _up(ndi.binary_dilation(other | kept, disk(1)).astype(np.float32), (W, H)) > 0.5
    warmish = (rgb2lab(np.clip(rgb, 0, 1))[..., 2] - _up(tint, (W, H))) > rel_warm
    warmish = ndi.binary_closing(warmish, iterations=4)
    sure_warm = _up(((lab[..., 2] - tint) > sure).astype(np.float32), (W, H)) > 0.5
    cut = np.zeros((H, W), bool)
    comps, n = ndi.label(near)
    bgr = cv2.cvtColor((full * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
    for i, sl in enumerate(ndi.find_objects(comps), 1):
        y0, y1 = max(0, sl[0].start - 16), min(H, sl[0].stop + 16)
        x0, x1 = max(0, sl[1].start - 16), min(W, sl[1].stop + 16)
        here = comps[y0:y1, x0:x1] == i
        gc = np.full(here.shape, cv2.GC_BGD, np.uint8)
        gc[here] = cv2.GC_PR_BGD
        gc[here & rough[y0:y1, x0:x1] & warmish[y0:y1, x0:x1]] = cv2.GC_PR_FGD   # neutral parts of the rough mask
        # are mostly shadow it took in, so they start as probably table
        gc[here & ((core & sure_warm)[y0:y1, x0:x1] | special[y0:y1, x0:x1])] = cv2.GC_FGD   # surely canvas only where
        # clearly warm: a shadow beside the canvas can catch enough warm bounce to pass the rough mask's test
        if not (gc == cv2.GC_FGD).any():
            continue
        bm, fm = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(np.ascontiguousarray(bgr[y0:y1, x0:x1]), gc, None, bm, fm, rounds, cv2.GC_INIT_WITH_MASK)
        cut[y0:y1, x0:x1] |= (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
    cut = binary_opening(cut, disk(4)) | special                       # loose threads and fibres off an edge go first,
    cut = ndi.binary_fill_holes(cut)                                    # so a thread looping onto the canvas can't
    # enclose a patch of shadow that filling holes would then take in
    cut = ndi.gaussian_filter(cut.astype(np.float32), 2.5) > 0.5        # no stair-steps or wobble
    self_cut = cut
    # 3. threads and specks on the table, painted out
    gray = cv2.GaussianBlur(cv2.cvtColor(full8, cv2.COLOR_RGB2GRAY), (0, 0), 1.2)   # photo noise isn't a thread
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (spot, spot))
    light_spot = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, k) > 9
    dark_spot = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, k) > 9
    spots = remove_small_objects((light_spot | dark_spot) & ~ndi.binary_dilation(cut, iterations=3), 40)
    spots = ndi.binary_dilation(spots, iterations=2)
    table8 = cv2.inpaint(full8, spots.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA)
    table8 = cv2.bilateralFilter(table8, 9, 12, 6)                      # the evening amplified the photo's grain;
    table = table8.astype(np.float32) / 255                             # this smooths it and keeps shadow edges
    # 4. the objects' own tone
    x = rgb * _up((target / light) ** lift, (W, H))
    luma = x.mean(-1)
    lsmall = np.asarray(Image.fromarray(luma, "F").resize((W // s, H // s), Image.BOX))[..., None]
    base = _up(_blur_known(lsmall, allobj.astype(np.float32), pull)[..., 0], (W, H))
    x = x * ((luma - np.maximum(luma - base, 0) * (1 - highlights)) / np.maximum(luma, 1e-4))[..., None]
    x = np.where(x > knee, knee + (ceiling - knee) * np.tanh((x - knee) / (ceiling - knee)), x)
    # 5. together
    m = _up(ndi.gaussian_filter(ndi.binary_dilation(allobj, disk(hug)).astype(np.float32), feather), (W, H))[..., None]
    ground = table * m + clean_table * (1 - m)
    matte = ndi.gaussian_filter(cut.astype(np.float32), 0.8)[..., None]
    out = x * matte + ground * (1 - matte)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)), Image.fromarray((self_cut * 255).astype(np.uint8))


def _lin(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def _srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def match_left(im, ref=0.06, warm=7.0, knee=0.80, ceiling=0.92, depth=6, edge=5, rounds=4, reach=220, dim=0.94,
                top=97, cap=208 / 255, spill=4, vertical=0.5):
    """Light only, for a photo already retouched by hand: the paper background is brought to the light at the photo's
    left edge, and each object and its shadow are masked and kept.
    - Each object is cut out with OpenCV's GrabCut, seeded from a rough mask by warmth or colour.
    - Its shadow is the paper within `reach` px of it that is darker than the paper's own light there (by `dim`).
    - The paper's light is measured from bare paper only, objects and shadows both left out and bridged over (shadow
      left in would pull the reading down beside each object and over-brighten it).
    - Paper and shadows take the paper's correction: each point is brought to the left edge's light at its height, moved
      halfway (`vertical`) toward one level, so the right side matches the left, the top-to-bottom falloff is halved,
      and every shadow keeps its shape and its depth.
    - The objects reflect the light more evenly than the paper, so each model instead gets one exposure of its own: its
      typical tone set to the canvas's on the left side, as far as its brightest folds stay clearly under the paper.
      Its folds, shading and gradients stay as photographed.
    - All in linear light; a gentle roll-off above `knee` keeps lit folds from clipping and barely touches the paper.
    Fern's sketch models: Landon's retouched IMG_9372.png, lit about twice as bright on the left as on the right.
    Returns the image and a preview of the masks (objects white, shadows grey)."""
    im = im.convert("RGB")
    W, H = im.size
    s = 4
    rgb = np.asarray(im).astype(np.float32) / 255
    small = np.asarray(im.resize((W // s, H // s), Image.BOX)).astype(np.float32) / 255
    lin_small = _lin(small)
    lab = rgb2lab(small)
    obj = (lab[..., 2] > warm) | (np.hypot(lab[..., 1], lab[..., 2]) > 14) | (lab[..., 0] < 20)
    obj = remove_small_objects(ndi.binary_fill_holes(ndi.binary_closing(binary_opening(obj, disk(2)), iterations=3)), 300)
    # 1. each object, cut out
    core = _up(ndi.binary_erosion(obj, disk(depth)).astype(np.float32), (W, H)) > 0.5
    near = _up(ndi.binary_dilation(obj, disk(edge)).astype(np.float32), (W, H)) > 0.5
    rough = _up(obj.astype(np.float32), (W, H)) > 0.5
    bgr = cv2.cvtColor((rgb * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
    cut = np.zeros((H, W), bool)
    comps, n = ndi.label(near)
    for i, sl in enumerate(ndi.find_objects(comps), 1):
        y0, y1 = max(0, sl[0].start - 16), min(H, sl[0].stop + 16)
        x0, x1 = max(0, sl[1].start - 16), min(W, sl[1].stop + 16)
        here = comps[y0:y1, x0:x1] == i
        gc = np.full(here.shape, cv2.GC_BGD, np.uint8)
        gc[here] = cv2.GC_PR_BGD
        gc[here & rough[y0:y1, x0:x1]] = cv2.GC_PR_FGD
        gc[here & core[y0:y1, x0:x1]] = cv2.GC_FGD
        if not (gc == cv2.GC_FGD).any():
            continue
        bm, fm = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(np.ascontiguousarray(bgr[y0:y1, x0:x1]), gc, None, bm, fm, rounds, cv2.GC_INIT_WITH_MASK)
        cut[y0:y1, x0:x1] |= (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
    cut = ndi.binary_fill_holes(binary_opening(cut, disk(3)))
    cut = ndi.gaussian_filter(cut.astype(np.float32), 2.0) > 0.5
    cut_small = np.asarray(Image.fromarray(cut.astype(np.uint8) * 255).resize((W // s, H // s), Image.BOX)) > 64
    # 2. each object's shadow, and 3. the bare paper's light
    luma = lin_small.mean(-1, keepdims=True)
    dist = ndi.distance_transform_edt(~cut_small)
    paper = (dist > reach / s).astype(np.float32)                       # far from everything: surely bare paper
    shadow = np.zeros(cut_small.shape, bool)
    for _ in range(3):
        light1 = np.maximum(_blur_known(luma, paper, 40)[..., 0], 1e-3)
        shadow = (luma[..., 0] < dim * light1) & (dist <= reach / s) & ~cut_small
        shadow = ndi.binary_closing(binary_opening(shadow, disk(1)), iterations=2)
        holes = ndi.binary_fill_holes(shadow | cut_small) & ~(shadow | cut_small)
        shadow |= holes & ~remove_small_objects(holes, 1500)            # only small pockets: the lit gap between two
        # rows of objects is enclosed too, but it is paper
        paper = (~ndi.binary_dilation(shadow | cut_small, disk(3))).astype(np.float32)
    light = np.maximum(_blur_known(lin_small, paper, 40), 1e-3)
    # the paper's target: the left edge's light, row by row, moved `vertical` of the way to one level (the left edge's
    # average). 0 keeps the left edge's own top-to-bottom falloff (darker at the top); 1 makes the paper fully even,
    # which read flat; Fern's sketch models use half
    strip = light[:, :max(1, round(light.shape[1] * ref))]
    rows = ndi.gaussian_filter1d(strip.mean(1, keepdims=True), 10, axis=0)
    level = strip.reshape(-1, 3).mean(0)[None, None, :]
    left = rows ** (1 - vertical) * level ** vertical
    ratio = left / light
    # 4. each model gets one exposure of its own, as if balanced by hand, so its folds, shading and gradients stay as
    #    photographed (brightening by position and then pulling highlights back flattened lit folds): its typical tone
    #    (median) is set to the canvas's on the left side of the photo, as far as its brightest folds (`top`
    #    percentile) stay at or below `cap`, clearly under the paper
    lin_full = _lin(rgb)
    luma_src = _srgb(lin_full).mean(-1)
    lbl, n = ndi.label(cut)
    inner_full = ndi.binary_erosion(cut, iterations=8)
    xs_full = np.arange(W)[None, :]
    ref_med = np.median(luma_src[inner_full & (xs_full < W / 3)])
    model_gain = np.ones(n + 1, np.float32)
    for i in range(1, n + 1):
        px = luma_src[(lbl == i) & inner_full]
        if px.size < 500:
            continue
        g = _lin(ref_med) / max(_lin(np.median(px)), 1e-4)
        g_cap = _lin(cap) / max(_lin(np.percentile(px, top)), 1e-4)
        model_gain[i] = min(g, g_cap)
    # each model's gain carried a little past its edge (so its own edge pixels get it), joined by the matte
    near_lbl = ndi.grey_dilation(lbl, size=(15, 15))
    obj_gain = model_gain[near_lbl][..., None]
    # the model's exposure reaches `spill` px past the cut, so canvas edge pixels it missed don't take the paper's much
    # stronger correction on the dark side (they showed as light rims); the shadow right at an edge just reads deeper
    m = ndi.gaussian_filter(ndi.binary_dilation(cut, iterations=spill).astype(np.float32), 1.5)[..., None]
    gain = _up(ratio, (W, H)) * (1 - m) + obj_gain * m
    out = _srgb(lin_full * gain)
    out = np.where(out > knee, knee + (ceiling - knee) * np.tanh((out - knee) / (ceiling - knee)), out)
    print("model exposures (x linear):", ' '.join(f"{g:.2f}" for g in model_gain[1:]), f" left canvas median {ref_med * 255:.0f}")
    preview = np.where(cut, 255, np.where(_up(shadow.astype(np.float32), (W, H)) > 0.5, 128, 0)).astype(np.uint8)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8)), Image.fromarray(preview)


def even_backdrop(im, box=None, light=0.84, sat=0.08, top=1.35, level=None):
    """Light only, for a studio shot on a white backdrop: the backdrop is made even, its lens-darkened corners
    (vignetting) brought to its brightest level, or the whole backdrop to `level` (Fern's held shot: 244/255). The backdrop's light is measured from its bare white areas (light, nearly grey: the
    hand and bag are left out and bridged over), and the whole photo is brightened by that smooth field in linear light,
    so the subject, sitting where the field is already flat, barely changes. `box` crops first (fractions)."""
    im = im.convert("RGB")
    if box:
        W0, H0 = im.size
        im = im.crop((round(box[0] * W0), round(box[1] * H0), round(box[2] * W0), round(box[3] * H0)))
    W, H = im.size
    s = 8
    small = np.asarray(im.resize((W // s, H // s), Image.BOX)).astype(np.float32) / 255
    mx, mn = small.max(-1), small.min(-1)
    bare = ((mx > light) & ((mx - mn) < sat)).astype(np.float32)
    bare = ndi.binary_erosion(bare > 0, iterations=3).astype(np.float32)
    lin = _lin(small).mean(-1, keepdims=True)
    field = np.maximum(_blur_known(lin, bare, 30)[..., 0], 1e-3)
    ref = np.percentile(field[bare > 0], 90) if level is None else _lin(np.float32(level))
    gain = np.clip(ref / field, 0.7, top)          # `level` (sRGB 0-1) sets the backdrop's even brightness
    out = _srgb(_lin(np.asarray(im).astype(np.float32) / 255) * _up(gain, (W, H))[..., None])
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8))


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
    if "--even-backdrop" in rest:
        lv = rest[rest.index("--level") + 1] if "--level" in rest else None
        res = even_backdrop(im, level=float(lv) / 255 if lv else None)
        res.save(out)
        print(out, res.size)
        sys.exit()
    if "--match-left" in rest:
        res, mask = match_left(im)
        res.save(out)
        if mask_out:
            mask.save(mask_out)
        print(out, res.size)
        sys.exit()
    res, mask = clean(im, bg, keep)
    res.save(out)
    if mask_out:
        mask.save(mask_out)
    print(out, res.size)
