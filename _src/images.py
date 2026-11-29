"""Image tool for the portfolio: writes optimized JPEGs into portfolio-media/.

Needs Pillow (python3 -m pip install pillow). macOS only for PDF pages (uses tools/pdfpages.swift)
and HEIC photos (uses sips). Sources are looked up in the ID copy folder; override with LW_ID_COPY.

usage (from the repo root):
  python3 _src/images.py heroes [h_wedge h_axio ...]   re-crop the project card images (all if none named)
  python3 _src/images.py crop KEY X0 Y0 X1 Y1   trim portfolio-media/KEY.jpg in place (fractions 0-1, e.g. to cut slide titles)
  python3 _src/images.py sheet KEY COLS SOURCE... [--width 2400] [--rotate 90] [--gap 64] [--photos] [--aspect 3:4] [--match]   combine scanned pages into one sheet
        (cropped to the drawings, even rows); --photos makes a board of whole photos instead (moodboards);
        --aspect center-crops every photo to that shape first, so the board is an even grid; a single source can
        set its own shape as SOURCE@1:1 (e.g. a row of square photos above rows of 3:4 ones) and its own clockwise
        turn as SOURCE@r270 (sideways scans), or both as SOURCE@r90,1:1; SOURCE@degreen removes a green light leak
  python3 _src/images.py cut KEY PROJECT/file.dxf   a laser-cut DXF as portfolio-media/KEY.svg (sheet outline + part)
  python3 _src/images.py label KEY   a render with part labels in the site's font (Manrope, ink, leader lines),
        from _src/labels/KEY.json: source, output width, text size, the x where label text starts (right side) or
        ends (left side), and per label its text, side, line height y and the point "at" on the part (optional "x" moves
        that label's text), all in output pixels; a label without "at" is a plain caption centred on its x, y; an
        optional "box" crops the source first (fractions, as in add --box)
  python3 _src/images.py add KEY SOURCE [--width 1800] [--rotate 90] [--flip] [--box X0 Y0 X1 Y1] [--paper] [--ink 3] [--gray] [--bg #RRGGBB] [--tidy] [--lift N]
        SOURCE: a path, "PROJECT/file name.jpg" (searched inside that ID copy project folder),
                "PDF:PROJECT/deck.pdf:PAGE", "PDFIMG:PROJECT/deck.pdf:OBJ" (an image embedded in a PDF, at its
                own resolution; find OBJ with python3 _src/pdfimg.py deck.pdf OUTDIR), or a .HEIC file.
                --rotate turns it clockwise; --flip mirrors it left to right (e.g. to face the same way as its sketch).
                Transparent sources are flattened onto the site's panel colour.
  then: python3 _src/build.py

Card images are full frames showing one product (the whole photo unless a crop is given below).
A card has two sizes: resting (a band of the image, 384px tall on desktop) and clicked (the whole
image, at its own aspect ratio); hover only undims it. Which band shows while resting is set per project in
content.py (HERO_FOCUS, CSS object-position y); build.py reads each image's aspect ratio itself.
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(REPO, "portfolio-media")
ID_COPY = os.environ.get("LW_ID_COPY", os.path.expanduser("~/Downloads/Claude/ID copy"))
CACHE = os.path.join(tempfile.gettempdir(), "lw-images-cache")
HERO_W = 2400

# key: (source, crop). crop None = the whole photo; otherwise
# (center x, center y, crop width as a fraction of the source width (>1 pads with the backdrop color), aspect ratio w/h)
HEROES = {
    "h_wedge":  ("WEDGE/DSC07293-4.jpg", None),   # the uncropped close-up with napkins
    "h_axio":   ("AXIO/untitled.14.png", None),
    "h_anar":   ("ANAR KARI/Pomegranate.png", None),
    "h_andon":  ("ANDON/DSC07550.jpg", None),   # lit at dusk by the window
    "h_moai":   ("MOAI/untitled.82.png", (0.49, 0.43, 0.75, 1.5)),   # interface face (power, light slider, cooling); the crop starts just above the unit, so with focus 4% a thin band of background shows over it at every card size
    "h_fern":   ("Fern/DSC07676.png", (0.42, 0.56, 0.85, 1.5)),   # painting from the open kit (DSC07706 is soft)
    "h_bubble": ("PDFIMG:Bubble/Bubble.pdf:1063", (0.68, 0.25, 0.8, 1.5)),   # the nightstand render, in on the clock (whole dial fits the resting strip)
}
# fixes applied to a card's source before it is cropped
HERO_FIX = {
    # the clock was composited onto the glossy nightstand with a painted shadow and no reflection: its shadow is
    # recomputed for the room's light (tools/reshadow.py), then its reflection is added (see reflect())
    "h_bubble": dict(plate="Bubble/kids-mid-century-nightstand-18-xl.jpg",   # the nightstand photo without the clock (Wooden Bazar, Kolerg)
      shadow=dict(
        mask="PDFIMG:Bubble/Bubble.pdf:8", at=(0.6223, 773.6, 137.0),
        camera=(0.51, 624.0),                      # sin of the camera's angle down (the lamp base's ellipse), image row of the clock's floor point
        sphere=(1369.4, 0.0, 142.0, 211.4),        # the clock as a sphere: x, depth, height of its centre, radius (px)
        light=(0.78, (26.0, 32.0, 40.0), 0.5),     # ambient share; window lobe elevation, azimuth left of the camera, spread (deg); bounce from below
        cast=dict(light=(30.0, 100.0, 4.0), share=0.3, opacity=0.5),   # plus the lamp's own key light (from the left, compact) at half opacity
        strength=0.55,
        tighten=(0.28, 1.6),                       # shading lighter than 28% falls off faster: a tighter, less soft shadow
        rim=dict(depth=3),                         # the render's bright line on the dome's right edge taken out
        gradient=((1.0, 0.0), 0.6, 1.4),           # the main shadow 0.6x on the clock's left, 1.4x on its right
        core=dict(footprint=(1370, 624, 156), amount=0.21, falloff=20,   # dark core: a mask around the base's circular footprint,
                  toward=((0.707, -0.707), 0.3, 1.5),           # gathered at its bottom-right (30% of it at the far side),
                  on_object=(0.2, 30)),                         # and on the clock's own underside, fading up 30 px
        table_poly=[(230, 0), (2000, 0), (2000, 510), (1444, 851), (230, 469)],   # the top's front and right edges
        lamp=dict(box=(1490, 0, 1870, 530), axis_x=1619, axis_z=438, radius=98, disc_h=12, pole_bottom=440,
                  disc=(1635.9, 402.6, 214.1, 108.9, 14))),   # its base's outline (ellipse fit to the rim) and rim height
      reflect=dict(
        mask="PDFIMG:Bubble/Bubble.pdf:8", at=(0.6223, 773.6, 137.0),   # the clock render placed in the scene: scale, x, y
        base=(1263, 1488),                                              # columns where the clock's base meets the table
        surface=[(900, 500), (2000, 500), (2000, 510), (1444, 851), (900, 677)],   # the table top (front and right edges)
        strength=0.3, fade=110, blur=(0.8, 5.0),
        shaded=1.0)),                     # the reflection dims with the shadow, by the same factor as the table
}


def find_in_project(project, name):
    base = os.path.join(ID_COPY, project)
    for root, _, files in os.walk(base):
        if name in files:
            return os.path.join(root, name)
    sys.exit(f"not found in {base}: {name}")


def pdf_page(rel, page, width=5200):
    tool = os.path.join(CACHE, "pdfpages")
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(tool):
        subprocess.run(["swiftc", "-O", os.path.join(HERE, "tools", "pdfpages.swift"), "-o", tool], check=True)
    prefix = os.path.join(CACHE, rel.replace("/", "_").replace(" ", "_"))
    out = f"{prefix}_{int(page):02d}.jpg"
    if not os.path.exists(out):
        subprocess.run([tool, os.path.join(ID_COPY, rel), prefix, str(int(page)), str(width)], check=True, capture_output=True)
    return out


def resolve(src):
    if src.startswith("PDF:"):
        _, rel, page = src.split(":")
        return pdf_page(rel, page)
    if src.startswith("PDFIMG:"):   # an image embedded in a PDF, at its own resolution (see pdfimg.py)
        _, rel, obj = src.split(":")
        os.makedirs(CACHE, exist_ok=True)
        out = os.path.join(CACHE, rel.replace("/", "_").replace(" ", "_") + f"_obj{obj}.png")
        if not os.path.exists(out):
            sys.path.insert(0, HERE)
            import pdfimg
            pdfimg.extract(os.path.join(ID_COPY, rel), obj).save(out)
        return out
    if os.path.isabs(src) or os.path.exists(src):
        path = src
    else:
        project, name = src.split("/", 1)
        path = find_in_project(project, name)
    if path.lower().endswith(".heic"):
        os.makedirs(CACHE, exist_ok=True)
        jpg = os.path.join(CACHE, os.path.basename(path)[:-5] + ".jpg")
        if not os.path.exists(jpg):
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "95", path, "--out", jpg], check=True, capture_output=True)
        path = jpg
    return path


def flat(im, bg=(236, 231, 224)):
    """RGB on the site's panel colour wherever the source is transparent (cut-out renders, UI screens)."""
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        base = Image.new("RGB", im.size, bg); base.paste(im, mask=im.split()[3])
        return base
    return im.convert("RGB")


QUALITY = {"h_andon": 90, "h_bubble": 90}   # JPEG quality per image (default 80): smoother gradients for these two cards


def save(im, key):
    path = os.path.join(OUT, key + ".jpg")
    im.save(path, quality=QUALITY.get(key, 80), optimize=True, progressive=True)
    print(f"{key}.jpg  {im.width}x{im.height}  {os.path.getsize(path) // 1024} KB")


def crop(im, cx, cy, wf, ar):
    cw = im.width * wf
    ch = cw / ar
    if wf > 1:
        bg = im.getpixel((4, 4))
        canvas = Image.new("RGB", (round(cw), round(max(ch, im.height))), bg)
        canvas.paste(im, (round(cw / 2 - cx * im.width), round((canvas.height - im.height) / 2)))
        y0 = (canvas.height - ch) / 2
        return canvas.crop((0, round(y0), round(cw), round(y0 + ch)))
    if ch > im.height:
        ch = im.height
        cw = ch * ar
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y0 = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))


def reflect(im, mask, at, base, surface, strength, fade, blur, light=None, shaded=0.0, alpha=None):
    """A reflection on a glossy surface for an object composited onto it, made like the scene's own (Bubble's
    nightstand: the books are mirrored there, softly, fading downward). The object's outline comes from the alpha of
    the render that was placed in the scene (`mask`, at scale and offset `at`). Each column is mirrored about the
    object's bottom edge, which is where it meets the surface across the `base` columns; beyond them (the ring that
    overhangs, the far side of the dome) the mirror line stays at the base's end height. The reflection starts at
    `strength` opacity, fades over `fade` px, blurs from blur[0] to blur[1] px with distance, and stays on the
    `surface` polygon and off the object itself. With `light`, the light left on the surface after the object's
    shadow (from reshadow), the reflection dims where the shadow is: the part of the object it shows near the
    contact is in that shadow too; `shaded` is how much (1 = by the same factor as the surface)."""
    import numpy as np
    from PIL import ImageDraw, ImageFilter
    from scipy import ndimage
    a = np.asarray(im.convert("RGB"), float) / 255
    H, W = a.shape[:2]
    if alpha is not None:                                    # the object's coverage, already split from its shadow
        O = alpha
    else:
        M = placed_alpha(mask, at, (W, H))
        O = np.clip((M - 0.94) / 0.06, 0, 1)                 # the object itself (its render's own shadow stays under 0.94)
    rows = np.arange(H)[:, None]
    bottom = np.where(O > 0.5, rows, -1).max(0).astype(float)            # lowest object pixel in each column
    cols = np.arange(W)
    line = bottom.copy()
    line[cols < base[0]] = bottom[base[0]]
    line[cols > base[1]] = bottom[base[1]]
    line = ndimage.uniform_filter1d(line, 9)
    src_y = 2 * line[None, :] - rows                                    # where each pixel below the line mirrors from
    below = rows > line[None, :]
    coords = [np.clip(src_y, 0, H - 1), np.broadcast_to(cols, (H, W))]
    Om = np.where(below, ndimage.map_coordinates(O, coords, order=1), 0)
    Rm = np.stack([np.where(below, ndimage.map_coordinates(a[..., c] * O, coords, order=1), 0) for c in range(3)], -1)
    d = np.clip(rows - line[None, :], 0, None)
    def blurred(sig):
        return [ndimage.gaussian_filter(Om, sig), np.stack([ndimage.gaussian_filter(Rm[..., c], sig) for c in range(3)], -1)]
    (o1, r1), (o2, r2) = blurred(blur[0]), blurred(blur[1])
    t = np.clip(d / fade, 0, 1)
    Ob = o1 * (1 - t) + o2 * t
    Rb = r1 * (1 - t[..., None]) + r2 * t[..., None]
    k = strength * np.exp(-d / fade)
    keep = Image.new("L", (W, H), 0)
    ImageDraw.Draw(keep).polygon([tuple(p) for p in surface], fill=255)
    keep = np.asarray(keep.filter(ImageFilter.GaussianBlur(1)), float) / 255 * (1 - np.clip(O * 2, 0, 1))
    w = (k * keep)[..., None]
    if light is not None:
        Rb = Rb * (1 - shaded * (1 - light))[..., None]
    out = a * (1 - w * Ob[..., None]) + w * Rb
    return Image.fromarray((np.clip(out, 0, 1) * 255).round().astype("uint8"))


def placed_alpha(mask, at, size):
    """The alpha of a render as it was placed in a scene (scale and offset `at`), at the scene's size."""
    import numpy as np
    W, H = size
    s, tx, ty = at
    r = Image.open(resolve(mask))
    al = r.split()[3].resize((round(r.width * s), round(r.height * s)), Image.LANCZOS)
    M = np.zeros((H, W))
    x0, y0 = round(tx), round(ty)
    M[y0:y0 + al.height, x0:x0 + al.width] = np.asarray(al, float)[:H - y0, :W - x0] / 255
    return M


def fixed(key, c):
    """A card's source with its HERO_FIX applied (Bubble: the clock repasted on the clean nightstand photo, its
    shadow computed for the room, then its reflection)."""
    fix, lit, cov = HERO_FIX.get(key, {}), None, None
    if "shadow" in fix:
        sys.path.insert(0, os.path.join(HERE, "tools"))
        from reshadow import reshadow, place_render
        sh = dict(fix["shadow"])
        mask, at = sh.pop("mask"), sh.pop("at")
        if "plate" in fix:   # the clean photo the scene was made from, with the clock render laid on again
            c = flat(Image.open(resolve(fix["plate"])))
            clock, cov = place_render(Image.open(resolve(mask)), at, c.size)
            c, lit = reshadow(c, cov, return_light=True, clock=(clock, cov), **sh)
        else:
            c, lit = reshadow(c, placed_alpha(mask, at, c.size), return_light=True, **sh)
    if "reflect" in fix:
        c = reflect(c, light=lit, alpha=cov, **fix["reflect"])
    return c


def heroes(keys):
    for key in keys or HEROES:
        src, box = HEROES[key]
        c = flat(Image.open(resolve(src)))
        c = fixed(key, c)
        if box:
            c = crop(c, *box)
        if c.width > HERO_W:
            c = c.resize((HERO_W, round(c.height * HERO_W / c.width)), Image.LANCZOS)
        save(c, key)


def paper_white(im):
    """A sheet drawn or laid out on tinted paper, with the paper made white: every channel divided by the paper's
    colour (the median of the outer 1% border), so lines keep their weight relative to the page."""
    import numpy as np
    a = np.asarray(im, float)
    b = max(2, round(min(im.size) * 0.01))
    edge = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    return Image.fromarray(np.clip(a / np.median(edge, 0) * 255, 0, 255).astype("uint8"))


def boxed(im, box):
    """Crop by fractions x0 y0 x1 y1; values past 0-1 pad with the image's corner colour (to set a drawing on a
    page of a given shape without cutting it)."""
    x0, y0, x1, y1 = (round(f * n) for f, n in zip(box, (im.width, im.height, im.width, im.height)))
    if x0 >= 0 and y0 >= 0 and x1 <= im.width and y1 <= im.height:
        return im.crop((x0, y0, x1, y1))
    out = Image.new("RGB", (x1 - x0, y1 - y0), im.getpixel((0, 0)))
    out.paste(im, (-x0, -y0))
    return out


def tidy(im, fade=80):
    """A cut-out render cleaned before it is set on a colour: specks of dust in its alpha (blobs under 200 px, apart
    from the object and its shadow) are dropped, and alpha the frame cuts off (a shadow running out of the bottom of
    Bubble's clock render) fades to nothing over the last `fade` px, so it doesn't stop in a straight line."""
    import numpy as np
    from scipy import ndimage
    if im.mode != "RGBA":
        return im
    a = np.asarray(im).copy()
    al = a[..., 3].astype(float)
    lab, n = ndimage.label(al > 0)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        al[np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z < 200])] = 0
    h, w = al.shape
    ramp = lambda m: np.clip(np.arange(m) / fade, 0, 1)
    al *= np.minimum.outer(np.minimum(ramp(h), ramp(h)[::-1]), np.minimum(ramp(w), ramp(w)[::-1]))
    a[..., 3] = al.round().astype("uint8")
    return Image.fromarray(a)


def add(key, src, width=1800, rotate=0, flip=False, box=None, paper=False, ink=0, gray=False, bg=None, clean=False, lift=0):
    # bg: the colour behind a cut-out render (default the site's panel colour; Bubble's clock and timer sit on the
    # project's light blue, the colour their shadows were rendered against); clean: tidy() the cut-out first
    im = Image.open(resolve(src))
    im = flat(tidy(im) if clean else im, tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5)) if bg else (236, 231, 224))
    if paper:
        im = paper_white(im)
    if lift:   # anything at or above this level goes white (a page laid out from panels of different paper greys)
        im = im.point(lambda v: min(255, round(v * 255 / lift)))
    if flip:
        im = ImageOps.mirror(im)
    if rotate:
        # quarter turns are exact; any other angle (e.g. 2.2 to level a tilted photo) is resampled, and the corners it
        # opens up are left for --box to crop away
        im = im.rotate(-rotate, expand=True, resample=Image.BICUBIC)
    if box:   # crop the source before resizing, so the kept area gets the full width
        im = boxed(im, box)
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if gray:   # black and white, as Landon shows foam sketch models next to colour photos (Anar Kari's ideation)
        im = im.convert("L").convert("RGB")
    if ink:   # thicken hairline drawings (min filter of `ink` output pixels) so they don't fade when shown small
        from PIL import ImageFilter
        im = im.filter(ImageFilter.MinFilter(ink))
    save(im, key)


def trim(key, x0, y0, x1, y1):
    path = os.path.join(OUT, key + ".jpg")
    im = Image.open(path).convert("RGB")
    save(im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height))), key)


def drawn(im, side=0.02, top=0.01, footer=0.05, pad=0.02):
    """The part of a scanned page that holds drawings. The scanner's edge lines (`side`, `top`) and the
    name + date line along the bottom (`footer`) are painted out, and marks smaller than a few pen
    strokes (pencil specks) don't count toward the crop."""
    page = im.copy()
    sw, th, fh = round(im.width * side), round(im.height * top), round(im.height * footer)
    for box in ((0, 0, im.width, th), (0, im.height - fh, im.width, im.height), (0, 0, sw, im.height), (im.width - sw, 0, im.width, im.height)):
        page.paste((255, 255, 255), box)
    s = 16   # look at the page in 16 px cells; a row or column needs ink in 3+ cells to count
    ink = page.convert("L").point(lambda v: 255 if v < 200 else 0).resize((im.width // s, im.height // s), Image.BOX)
    px, w, h = ink.load(), im.width // s, im.height // s
    rows = [y for y in range(h) if sum(px[x, y] > 60 for x in range(w)) >= 3]
    cols = [x for x in range(w) if sum(px[x, y] > 60 for y in range(h)) >= 3]
    p = round(pad * max(im.width, im.height))
    return page.crop((max(0, cols[0] * s - p), max(0, rows[0] * s - p), min(im.width, (cols[-1] + 1) * s + p), min(im.height, (rows[-1] + 1) * s + p)))


def degreen(im):
    """Remove a green cast (a light leak) from a warm photo: in Lab, any pixel greener than the photo's usual
    red-green value (its median, less a small margin) is brought back to it; lightness is untouched."""
    import numpy as np
    from skimage.color import rgb2lab, lab2rgb
    lab = rgb2lab(np.asarray(im.convert("RGB"), float) / 255)
    floor = np.median(lab[..., 1]) - 1.0
    lab[..., 1] = np.maximum(lab[..., 1], floor)
    return Image.fromarray((np.clip(lab2rgb(lab), 0, 1) * 255 + 0.5).astype("uint8"))


def match_tone(pages):
    """Grade photos toward one look (needs numpy + scikit-image). In Lab: each page's lightness is mapped through its
    5th/50th/95th percentiles onto the group's medians (its own gradients stay); then its color is matched level by
    level: in 8 bands of lightness, the page's mean a/b moves to the group's median for that band, so shadows,
    midtones and the lit paper each line up (a single shift would turn one page's shadows gray)."""
    import numpy as np
    from skimage.color import rgb2lab, lab2rgb
    labs = [rgb2lab(np.asarray(p, float) / 255) for p in pages]
    qs = [np.percentile(lab[..., 0][::4, ::4], [5, 50, 95]) for lab in labs]
    tq = np.median(qs, axis=0)
    for lab, q in zip(labs, qs):
        lab[..., 0] = np.interp(lab[..., 0], [0, *q, 100], [0, *tq, 100])
    lo, hi = np.percentile(np.concatenate([lab[..., 0][::8, ::8].ravel() for lab in labs]), [2, 99.5])
    edges = np.linspace(lo, hi, 9)
    mids = (edges[:-1] + edges[1:]) / 2
    curves = []
    for lab in labs:
        L, A, B = (lab[..., c][::4, ::4].ravel() for c in range(3))
        ca, cb = [], []
        for e0, e1 in zip(edges[:-1], edges[1:]):
            m = (L >= e0) & (L < e1)
            ca.append(A[m].mean() if m.sum() > 50 else np.nan); cb.append(B[m].mean() if m.sum() > 50 else np.nan)
        curves.append((np.array(ca), np.array(cb)))
    ta = np.nanmedian([c[0] for c in curves], axis=0); tb = np.nanmedian([c[1] for c in curves], axis=0)
    out = []
    for lab, (ca, cb) in zip(labs, curves):
        da, db = ta - ca, tb - cb
        ok = ~np.isnan(da) & ~np.isnan(db)
        L = lab[..., 0]
        lab[..., 1] += np.interp(L, mids[ok], da[ok])
        lab[..., 2] += np.interp(L, mids[ok], db[ok])
        out.append(Image.fromarray((np.clip(lab2rgb(lab), 0, 1) * 255 + 0.5).astype("uint8")))
    return out


def sheet(key, cols, sources, width=2400, rotate=0, gap=64, margin=40, photos=False, aspect=None, match=False):
    """Combine scanned drawing pages into one sheet: each page cropped to its drawings, then set in rows
    of `cols` that fill the width with even gaps (each row's height follows its pages' shapes).
    photos=True: a board of photos instead (kept whole, tight gaps in the site's panel colour)."""
    pages = []
    if photos:
        gap, margin = 16, 0
    for src in sources:
        shape, turn, fix = aspect, rotate, False
        tail = src.rsplit("@", 1)[1] if "@" in src else ""
        bare, lift = False, 0   # "@bare": only a hairline edge to paint out, no name line (keeps drawings that run
        # to the bottom); "@lift230": anything at or above that grey goes white (a page laid out from panels of different greys)
        if tail and all(t.startswith(("r", "lift")) or ":" in t or t in ("degreen", "bare") for t in tail.split(",")):
            src = src.rsplit("@", 1)[0]
            for t in tail.split(","):
                if t == "bare":
                    bare = True
                elif t.startswith("lift"):
                    lift = int(t[4:])
                elif t == "degreen":
                    fix = True
                elif t.startswith("r"):
                    turn = int(t[1:])
                else:
                    w, h = t.split(":")
                    shape = float(w) / float(h)
        im = flat(Image.open(resolve(src)))
        if fix:
            im = degreen(im)
        if lift:
            im = im.point(lambda v: min(255, round(v * 255 / lift)))
        if turn:
            im = im.rotate(-turn, expand=True)
        if shape:
            im = crop(im, 0.5, 0.5, 1, shape)
        pages.append(im if photos else drawn(im, 0.01, 0.01, 0.005) if bare else drawn(im))
    if match:
        pages = match_tone(pages)
    rows = [pages[i:i + cols] for i in range(0, len(pages), cols)]
    inner = width - 2 * margin
    heights = [(inner - gap * (len(r) - 1)) / sum(p.width / p.height for p in r) for r in rows]
    out = Image.new("RGB", (width, round(2 * margin + sum(heights) + gap * (len(rows) - 1))), (236, 231, 224) if photos else "white")
    y = margin
    for r, h in zip(rows, heights):
        x = margin
        for p in r:
            w = round(h * p.width / p.height)
            out.paste(p.resize((w, round(h)), Image.LANCZOS), (round(x), round(y)))
            x += w + gap
        y += h + gap
    save(out, key)


FONT = os.path.join(HERE, "tools", "fonts", "Manrope[wght].ttf")
INK = (42, 31, 30)
MUTED = (106, 95, 88)


def composed(spec, k):
    """Several drawings set on one canvas (Bubble's CMF spec: the front and side views side by side). Each source is
    cropped by `box`, scaled to `w` and placed at `x`, `y` (output px); `lift` turns paper grain lighter than that
    level pure white so the pasted rectangles leave no seams; drawings combine by darkest pixel. `ink` thickens lines.
    A source with `over` is laid on top instead (UI screens, whose light fills must not mix with the canvas), and
    `round` keeps only the circle inscribed in its box (Bubble's menu, exported as a grey disc on white)."""
    from PIL import ImageChops, ImageDraw, ImageFilter
    W, H = spec["canvas"]
    bg = tuple(spec.get("bg", (255, 255, 255)))
    im = Image.new("RGB", (W * k, H * k), bg)
    for s in spec["sources"]:
        p = flat(Image.open(resolve(s["src"])), bg)
        if s.get("paper"):
            p = paper_white(p)
        if s.get("box"):
            p = boxed(p, s["box"])
        w = s["w"] * k
        p = p.resize((w, round(p.height * w / p.width)), Image.LANCZOS)
        if s.get("lift"):
            p = p.point(lambda v, l=s["lift"]: min(255, round(v * 255 / l)))
        x, y = s["x"] * k, s["y"] * k
        if s.get("round"):   # drawn 4x and scaled down for a smooth edge, inset a pixel so no white fringe shows
            m = Image.new("L", (p.width * 4, p.height * 4), 0)
            ImageDraw.Draw(m).ellipse([6 * k, 6 * k, m.width - 6 * k, m.height - 6 * k], fill=255)
            im.paste(p, (x, y), m.resize(p.size, Image.LANCZOS))
        elif s.get("over"):
            im.paste(p, (x, y))
        else:
            im.paste(ImageChops.darker(im.crop((x, y, x + p.width, y + p.height)), p), (x, y))
    if spec.get("ink"):
        im = im.filter(ImageFilter.MinFilter(spec["ink"] * k + 1 - spec["ink"] * k % 2))
    return im


def label(key):
    """A render with labelled parts: each label is text in Manrope Medium with a leader line that runs level from
    the text, then at 45 degrees to a dot on the part (drawn at 2x, then scaled down for smooth lines).
    A label with `lines` is a spec callout instead (Bubble's CMF): a colour chip and two lines of text on one side of a
    rule (`place` above or below it, so the rule always faces the drawing), and a straight leader from the rule's end
    nearest the part to a dot on it; `x` is where the text starts (`align` left) or ends (`align` right)."""
    import json
    from PIL import ImageDraw, ImageFont
    spec = json.load(open(os.path.join(HERE, "labels", key + ".json")))
    w, k = spec["width"], 2
    if "sources" in spec:
        im = composed(spec, k)
    else:
        im = flat(Image.open(resolve(spec["source"])))
        if spec.get("box"):
            im = boxed(im, spec["box"])
        im = im.resize((w * k, round(im.height * w * k / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT, spec["size"] * k)
    font.set_variation_by_axes([500])
    lw, r, gap = 3 * k, 8 * k, 22 * k
    for lab in spec["labels"]:
        if "lines" in lab:
            ax, ay, x, y = lab["at"][0] * k, lab["at"][1] * k, lab["x"] * k, lab["y"] * k
            lh = round(spec["size"] * 1.3 * k)
            tw = max(d.textlength(t, font=font) for t in lab["lines"])
            x0 = x if lab.get("align", "left") == "left" else x - tw
            x1 = x0 + tw
            above = lab.get("place", "above") == "above"
            top = y - gap - lh * len(lab["lines"]) if above else y + gap
            for i, t in enumerate(lab["lines"]):
                d.text((x0, top + i * lh), t, font=font, fill=INK if i == 0 else MUTED, anchor="la")
            cw, cg = 18 * k, 26 * k                       # the chip runs from the rule to the far edge of the text
            cx = x0 - cg - cw if lab.get("align", "left") == "left" else x1 + cg
            cy0, cy1 = (top, y) if above else (y, top + lh * len(lab["lines"]) - (lh - spec["size"] * k))
            d.rectangle([cx, cy0, cx + cw, cy1], fill=tuple(int(lab["chip"][i:i + 2], 16) for i in (1, 3, 5)))
            end = x0 if abs(ax - x0) < abs(ax - x1) else x1
            d.line([(x0, y), (x1, y)], fill=INK, width=lw)
            d.line([(end, y), (ax, ay)], fill=INK, width=lw)
            d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=INK)
            continue
        if "at" not in lab:   # a caption: text centred on (x, y), no leader line
            d.text((lab["x"] * k, lab["y"] * k), lab["text"], font=font, fill=INK, anchor="mm")
            continue
        ax, ay = lab["at"][0] * k, lab["at"][1] * k
        y = lab["y"] * k
        right = lab["side"] == "right"
        tx = lab.get("x", spec["text_x"]["right" if right else "left"]) * k
        # 45-degree run from the dot to the label's height, then level to the text
        ex = ax + abs(ay - y) if right else ax - abs(ay - y)
        end = tx - gap if right else tx + gap
        d.line([(ax, ay), (ex, y), (end, y)], fill=INK, width=lw, joint="curve")
        d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=INK)
        d.text((tx, y), lab["text"], font=font, fill=INK, anchor="lm" if right else "rm")
    save(im.resize((w, round(im.height / k)), Image.LANCZOS), key)


def cut(key, dxf):
    """A laser-cut DXF (SPLINE + LINE entities, inches) as an SVG drawing in pomegranate: the sheet outline and the part."""
    path = dxf if os.path.isabs(dxf) or os.path.exists(dxf) else find_in_project(*dxf.split("/", 1))
    lines = open(path, encoding="latin-1").read().splitlines()
    pairs = [(c.strip(), v.strip()) for c, v in zip(lines[0::2], lines[1::2])]
    sec, ents = None, []
    for i, (c, v) in enumerate(pairs):
        if c == "0" and v == "SECTION":
            sec = pairs[i + 1][1]
        elif sec == "ENTITIES":
            if c == "0":
                ents.append((v, {}))
            elif ents:
                ents[-1][1].setdefault(c, []).append(v)

    def point(t, knots, ctrl, p):   # de Boor
        k = p
        while k < len(ctrl) - 1 and not (knots[k] <= t < knots[k + 1]):
            k += 1
        d = [ctrl[j + k - p] for j in range(p + 1)]
        for r in range(1, p + 1):
            for j in range(p, r - 1, -1):
                den = knots[j + 1 + k - r] - knots[j + k - p]
                a = 0 if den == 0 else (t - knots[j + k - p]) / den
                d[j] = ((1 - a) * d[j - 1][0] + a * d[j][0], (1 - a) * d[j - 1][1] + a * d[j][1])
        return d[p]

    segs = []
    for kind, g in ents:
        if kind == "SPLINE":
            knots, p = [float(x) for x in g["40"]], int(g["71"][0])
            ctrl = list(zip(map(float, g["10"]), map(float, g["20"])))
            lo, hi = knots[p], knots[len(ctrl)]
            segs.append([point(lo + (hi - lo) * s / 80, knots, ctrl, p) for s in range(81)])
        elif kind == "LINE":
            segs.append([(float(g["10"][0]), float(g["20"][0])), (float(g["11"][0]), float(g["21"][0]))])
    xs, ys = [x for s in segs for x, _ in s], [y for s in segs for _, y in s]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    edge = lambda s: any(min(abs(x - x0), abs(x - x1), abs(y - y0), abs(y - y1)) < 1e-3 for x, y in s)
    m, u = 0.6, 100   # margin in inches, svg units per inch
    w, h = (x1 - x0 + 2 * m) * u, (y1 - y0 + 2 * m) * u
    d = lambda group: " ".join("M" + " L".join(f"{(x - x0 + m) * u:.1f},{(y1 - y + m) * u:.1f}" for x, y in s) for s in group)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">'
           f'<rect width="100%" height="100%" fill="#ECE7E0"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">'
           f'<path stroke="#8E2F3A" stroke-width="3" d="{d([s for s in segs if edge(s)])}"/>'
           f'<path stroke="#8E2F3A" stroke-width="4" d="{d([s for s in segs if not edge(s)])}"/></g></svg>')
    open(os.path.join(OUT, key + ".svg"), "w").write(svg)
    print(f"{key}.svg  sheet {x1 - x0:.2f} x {y1 - y0:.2f} in  {len(svg) // 1024} KB")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] not in ("heroes", "add", "crop", "sheet", "cut", "label"):
        sys.exit(__doc__)
    if args[0] == "heroes":
        heroes(args[1:])
    elif args[0] == "crop":
        if len(args) != 6:
            sys.exit(__doc__)
        trim(args[1], *map(float, args[2:]))
    elif args[0] == "label":
        if len(args) != 2:
            sys.exit(__doc__)
        label(args[1])
    elif args[0] == "cut":
        if len(args) != 3:
            sys.exit(__doc__)
        cut(args[1], args[2])
    elif args[0] == "sheet":
        opts, pos, it = {"--width": 2400, "--rotate": 0, "--gap": 64}, [], iter(args[1:])
        photos, aspect, match = "--photos" in args, None, "--match" in args
        for a in it:
            if a in opts:
                opts[a] = int(next(it))
            elif a == "--aspect":
                w, h = next(it).split(":")
                aspect = float(w) / float(h)
            elif a not in ("--photos", "--match"):
                pos.append(a)
        if len(pos) < 3:
            sys.exit(__doc__)
        sheet(pos[0], int(pos[1]), pos[2:], opts["--width"], opts["--rotate"], gap=opts["--gap"], margin=min(40, opts["--gap"]), photos=photos, aspect=aspect, match=match)
    else:
        opts = {"--width": 1800, "--rotate": 0, "--ink": 0, "--lift": 0}
        pos, box, bg = [], None, None
        it = iter(args[1:])
        for a in it:
            if a in opts:
                opts[a] = float(next(it)) if a == "--rotate" else int(next(it))
            elif a == "--box":
                box = [float(next(it)) for _ in range(4)]
            elif a == "--bg":
                bg = next(it)
            elif a not in ("--flip", "--paper", "--gray", "--tidy"):
                pos.append(a)
        if len(pos) != 2:
            sys.exit(__doc__)
        add(pos[0], pos[1], opts["--width"], opts["--rotate"], flip="--flip" in args, box=box, paper="--paper" in args, ink=opts["--ink"], gray="--gray" in args, bg=bg, clean="--tidy" in args, lift=opts["--lift"])
