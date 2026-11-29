"""Replace a composited object's painted shadow with one computed for the scene's light (Bubble's nightstand card).

The clock was pasted onto the nightstand render with a hand-made shadow: a flat dark band in front of the base and a
hard-edged band to the right. Here that shadow is divided out against a clean tabletop (filled in smoothly from the
table around it), and a new one is multiplied in. The new shadow comes from a simple 3D model of the scene:

- the camera: orthographic, looking down at the angle the lamp's round base gives (its ellipse is 0.51 as tall as
  wide), so a table point (X, Z) and height H land at image (X, v0 - s*Z - c*H);
- the clock: a sphere sunk into the table (its outline in the image is a circle to 0.35 px; its centre height comes
  from the curve of the base's front edge, and the circle where it meets the table matches the base's width);
- the light: soft ambient from above (and half as much bounced up from the table) plus a broad window lobe from the
  front-left, low, in the share the nightstand's faces show (the drawer front, facing front-left, is as bright as
  the top; the side facing front-right is about half);
- receivers: the tabletop, the top of the lamp's base and the front of its pole, each with its own normal.
For every receiver pixel, the share of its light the sphere blocks is summed over a few thousand directions, and the
pixel is darkened by `strength` times that share (the rest is light the clock and room bounce back in).
The shadow's dark core is then deepened with a mask around the clock's footprint, the circle where its base
meets the table (`core`: its centre in the image and radius on the table, how much it darkens at the circle's edge,
and the distance on the table over which that fades), off the object.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve


def directions(n=6000):
    i = np.arange(n) + 0.5
    hz = 1 - 2 * i / n
    r = np.sqrt(1 - hz ** 2)
    phi = i * np.pi * (3 - np.sqrt(5))
    return np.stack([r * np.cos(phi), r * np.sin(phi), hz], 1)


def radiance(D, ambient, window, bounce):
    el, az, spread = np.radians(window[0]), np.radians(window[1]), window[2]
    ell = np.array([-np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])
    up = D[:, 2] > 0
    amb = np.where(up, 1.0, bounce)
    win = np.where(up, np.exp(-(np.degrees(np.arccos(np.clip(D @ ell, -1, 1))) / spread) ** 2), 0)
    cu = np.where(up, D[:, 2], 0)   # scaled so an open tabletop gets `ambient` of its light from the ambient
    return amb * ambient / (amb * cu).sum() + win * (1 - ambient) / (win * cu).sum()


def blocked(P, normals, sphere, D, L):
    """Share of each point's light (weighted by its normal) that the sphere blocks."""
    c, R = np.array(sphere[:3], float), sphere[3]
    out = np.zeros(len(P))
    for a in range(0, len(P), 3000):
        p, n = P[a:a + 3000], normals[a:a + 3000]
        toC = c - p
        dist = np.linalg.norm(toC, axis=1)
        cosA = np.sqrt(np.clip(1 - (R / dist) ** 2, 0, 1))
        w = np.clip(n @ D.T, 0, None) * L[None, :]
        hit = ((toC / dist[:, None]) @ D.T) >= cosA[:, None]
        out[a:a + 3000] = (w * hit).sum(1) / np.maximum(w.sum(1), 1e-9)
        out[a:a + 3000][dist <= R] = 1
    return out


def clean_plate(a, table, obj, zone, top, keep):
    """The tabletop with the old shadow divided out: the blurred table is filled in over `zone` px around the object
    (Laplace, from the table around it; neighbours off the table are left out), and the scene's ratio to that fill,
    median-smoothed so the table's grain stays, is removed wherever it darkens."""
    H, W = table.shape
    U = table & (ndimage.distance_transform_edt(~obj) <= zone) & (np.arange(H)[:, None] >= top)
    U |= table & obj
    blur = np.stack([ndimage.gaussian_filter(a[..., ch], 2) for ch in range(3)], -1)
    ys, xs = np.where(U)
    idx = -np.ones((H, W), int)
    idx[ys, xs] = np.arange(len(ys))
    rows, cols, diag, b = [], [], np.zeros(len(ys)), np.zeros((len(ys), 3))
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ny, nx = np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, W - 1)
        ok = table[ny, nx] & (ys + dy >= 0) & (ys + dy < H) & (xs + dx >= 0) & (xs + dx < W)
        diag += ok
        unk = ok & U[ny, nx]
        rows.append(np.arange(len(ys))[unk]); cols.append(idx[ny, nx][unk])
        kn = ok & ~U[ny, nx]
        b[kn] += blur[ny[kn], nx[kn]]
    r = np.concatenate(rows + [np.arange(len(ys))]); cc = np.concatenate(cols + [np.arange(len(ys))])
    v = np.concatenate([-np.ones(sum(len(x) for x in rows)), diag])
    A = sparse.csr_matrix((v, (r, cc)), shape=(len(ys), len(ys)))
    fill = blur.copy()
    for ch in range(3):
        fill[ys, xs, ch] = spsolve(A, b[:, ch])
    F = np.ones_like(a)
    F[U] = blur[U] / np.maximum(fill[U], 1)
    F = np.minimum(np.stack([ndimage.median_filter(F[..., ch], 5) for ch in range(3)], -1), 1)
    F[keep] = 1                         # the object and its antialiased edge are not lightened
    return a / F


def place_render(rgba, at, size):
    """The clock render placed in the scene (scale and offset `at`), split from the studio shadow in its alpha.
    Returns the clock's colour premultiplied by its coverage, and its coverage (0-1). The render's alpha is coverage
    plus a light shadow layer around it; near the clock that layer's alpha and colour are read from the pixels
    around (normalized blur over shadow-only pixels) and taken out, so the clock's edges stay clean on a new table."""
    W, H = size
    s, tx, ty = at
    r = rgba.convert("RGBA")
    a = np.asarray(r, float) / 255
    for th in (0, 0.5):   # dust specks in the render's alpha go: small islands, and small solid bits apart from the clock
        lab, n = ndimage.label(a[..., 3] > th)
        if n > 1:
            sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
            a[np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z < 500])] = 0
    pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)           # resize premultiplied, so edges don't fringe
    w, h = round(r.width * s), round(r.height * s)
    pm = np.stack([np.asarray(Image.fromarray(pm[..., i].astype("float32"), "F").resize((w, h), Image.LANCZOS), float)
                   for i in range(4)], -1)
    P, A = np.zeros((H, W, 3)), np.zeros((H, W))
    x0, y0 = round(tx), round(ty)
    hh, ww = min(h, H - y0), min(w, W - x0)
    P[y0:y0 + hh, x0:x0 + ww] = pm[:hh, :ww, :3]
    A[y0:y0 + hh, x0:x0 + ww] = np.clip(pm[:hh, :ww, 3], 0, 1)
    bg = (A < 0.88) & (A > 0.002)                                             # shadow layer only
    g = lambda x: ndimage.gaussian_filter(x, (4, 4) + (0,) * (x.ndim - 2))   # within each colour channel
    wb = g(bg.astype(float))
    sa = np.clip(g(A * bg) / np.maximum(wb, 1e-6), 0, 0.97)                   # the shadow layer's alpha, carried under the clock
    sc = g(P * bg[..., None]) / np.maximum(g(A * bg), 1e-6)[..., None]        # its straight colour
    cov = np.where(A >= 0.995, 1.0, np.clip((A - sa) / (1 - sa), 0, 1))
    cov[wb < 1e-4] = (A >= 0.5)[wb < 1e-4]
    clock = np.clip(P - ((1 - cov) * sa)[..., None] * sc, 0, None)
    return clock * 255, cov


def reshadow(im, obj_alpha, camera, sphere, light, strength, table_poly, lamp, core=None, zone=150, zone_top=520, step=2,
             return_light=False, tighten=None, gradient=None, edge=None, clock=None, rim=None, cast=None):
    """`clock` = (premultiplied colour, coverage) from place_render: `im` is then the clean photo, nothing painted is
    lifted out, and the clock is laid on last. With return_light, also returns the light left at each pixel
    (1 = unshaded), for the reflection to dim by."""
    a = np.asarray(im.convert("RGB"), float)
    H, W = a.shape[:2]
    s, v0 = camera
    c = np.sqrt(1 - s * s)
    obj = obj_alpha >= 0.97
    solid = obj_alpha >= 0.94          # the object; below that the render's alpha is its own studio shadow
    R_, G_, B_ = a[..., 0], a[..., 1], a[..., 2]
    poly = Image.new("L", (W, H), 0)
    ImageDraw.Draw(poly).polygon([tuple(p) for p in table_poly], fill=255)
    poly = np.asarray(poly) > 127
    if "disc" in lamp:   # the lamp by its shape: its base (the measured ellipse, raised by the rim's height) and pole
        dcx, dcy, da, db, rimh = lamp["disc"]
        yy_, xx_ = np.mgrid[0:H, 0:W]
        lampm = np.zeros((H, W), bool)
        for up in range(0, int(rimh) + 1, 2):
            lampm |= ((xx_ - dcx) / da) ** 2 + ((yy_ - (dcy - up)) / db) ** 2 <= 1
        lampm |= (np.abs(xx_ - lamp["axis_x"]) <= lamp["radius"]) & (yy_ <= lamp["pole_bottom"])
        lampm = ndimage.binary_dilation(lampm, iterations=1)
        # the table: the top's outline less the lamp and the clock; the bright wall and books are left out by brightness
        # alone, so the lamp's pink-tinted reflection and its dark contact line take the shadow like the rest
        table = poly & ~lampm & ~obj & (np.minimum(np.minimum(R_, G_), B_) < 165)
    else:
        pink = (R_ - G_ > 30) & (R_ > 120) & ~solid
        lx0, ly0, lx1, ly1 = lamp["box"]
        inbox = np.zeros_like(pink); inbox[ly0:ly1, lx0:lx1] = True
        lampm = ndimage.binary_closing(pink & inbox, iterations=2)
        sage = (G_ >= B_ + 6) & (np.maximum(np.maximum(R_, G_), B_) < 190) & (G_ >= R_ - 8)
        table = poly & ~lampm & ~obj & (sage | (obj_alpha >= 0.5))   # right at the base its own edge pixels count too
        table = ndimage.binary_opening(table, iterations=1)
    if clock is None:
        a = clean_plate(a, ndimage.binary_erosion(poly, iterations=2) & ~lampm, obj, zone, zone_top, obj)

    D = directions()
    L = radiance(D, *light)
    dist = ndimage.distance_transform_edt(~obj)
    def table_grid(st, sel_px, Lr=None, k=None):   # the tabletop on a grid of `st` px, then spread back to every pixel
        ys, xs = np.mgrid[0:H:st, 0:W:st]
        g = np.ones(ys.shape)
        sel = sel_px[::st, ::st]
        P = np.stack([xs[sel], (v0 - ys[sel]) / s, np.zeros(sel.sum())], 1).astype(float)
        g[sel] = 1 - (strength if k is None else k) * blocked(P, np.tile([0, 0, 1.0], (len(P), 1)), sphere, D, L if Lr is None else Lr)
        return ndimage.zoom(g, st, order=1)[:H, :W]
    grow = ndimage.binary_dilation(poly, iterations=12)
    Ft = np.where(dist < 380, table_grid(step, grow & (dist < 400)), table_grid(8, grow))   # fine near the clock

    # the lamp: its pole (a cylinder) and the top of its base, which the clock stands between the window and
    ax, az_, pr, dh = lamp["axis_x"], lamp["axis_z"], lamp["radius"], lamp["disc_h"]
    off = np.clip((np.arange(W) - ax) / pr, -1, 1)
    foot = lamp["pole_bottom"] - s * pr + s * pr * np.sqrt(1 - off ** 2)   # where the pole meets the base, as an ellipse
    pole_px = lampm & (np.abs(np.arange(W)[None, :] - ax) < pr - 1) & (np.arange(H)[:, None] < foot[None, :])
    Fl = np.ones((H, W))
    py, px = np.where(pole_px)
    if len(py):
        dz = np.sqrt(np.clip(pr ** 2 - (px - ax) ** 2, 0, None))
        Z = az_ - dz
        P = np.stack([px, Z, (v0 - s * Z - py) / c], 1).astype(float)
        nrm = np.stack([(px - ax) / pr, (Z - az_) / pr, np.zeros(len(px))], 1)
        Fl[py, px] = 1 - strength * blocked(P, nrm, sphere, D, L)
    dy, dx = np.where(lampm & ~pole_px)
    if len(dy):
        P = np.stack([dx, (v0 - dy - c * dh) / s, np.full(len(dx), float(dh))], 1).astype(float)
        Fl[dy, dx] = 1 - strength * blocked(P, np.tile([0, 0, 1.0], (len(P), 1)), sphere, D, L)
    lw_ = ndimage.gaussian_filter(lampm.astype(float), 1.5)   # smoothed within the lamp only, so its outline gets no fringe
    Fl = np.where(lampm, 1 + ndimage.gaussian_filter((Fl - 1) * lampm, 1.5) / np.maximum(lw_, 1e-6), 1)

    if tighten:   # (level, power): darkening lighter than `level` falls off faster, so the shadow's long soft tail clears sooner
        lv, pw = tighten
        for G in (Ft, Fl):
            Dk = 1 - G
            G[:] = 1 - np.where(Dk < lv, lv * (np.clip(Dk, 0, None) / lv) ** pw, Dk)
    soft = lambda m: ndimage.gaussian_filter(m.astype(float), 1.2)
    wt, wl = soft(table), soft(lampm)
    ws = wt + wl                                # where the table meets the lamp, each pixel takes both, weighted
    F = 1 + ((Ft - 1) * wt + (Fl - 1) * wl) / np.maximum(ws, 1e-3) * np.clip(ws * 2, 0, 1)
    out = a * F[..., None]
    wdir = np.ones((H, W))
    if gradient and core:   # ((x, z) on the table, weight on the far side, weight on the near side): the main shadow
        (gx, gz), g0, g1 = gradient                       # grows from one side of the clock's footprint to the other
        (fx, fy, _), yy, xx = core["footprint"], *np.mgrid[0:H, 0:W]
        rr = np.hypot(xx - fx, (fy - yy) / s)
        u = ((xx - fx) * gx + (fy - yy) / s * gz) / np.maximum(rr, 1) / np.hypot(gx, gz)
        F = 1 - (1 - F) * (g0 + (g1 - g0) * (1 + u) / 2)
        out = a * F[..., None]
    if edge:   # (lo, hi): darkening between lo and hi is remapped along a smoothstep, so the main shadow ends in a
        lo, hi = edge     # defined outline instead of a long fade; darker parts stay as they are
        Dk = 1 - F
        t = np.clip((Dk - lo) / (hi - lo), 0, 1)
        F = 1 - np.where(Dk < hi, hi * t * t * (3 - 2 * t), Dk)
        out = a * F[..., None]
    if cast:   # a second, crisper shadow from another light (Bubble: the key light the lamp's own shadow shows), on the
        # tabletop only and with only that light's share blocked, laid over the first at `opacity`
        Lc = radiance(D, 0.0, cast["light"], 0.0)
        kc = strength * cast["share"] * cast["opacity"]
        Fc = np.where(dist < 380, table_grid(step, grow & (dist < 400), Lc, kc), table_grid(8, grow, Lc, kc))
        F = F * (1 + (Fc - 1) * ndimage.gaussian_filter(table.astype(float), 1.2))
        out = a * F[..., None]
    if core:
        (fx, fy, fr), yy, xx = core["footprint"], *np.mgrid[0:H, 0:W]
        r = np.hypot(xx - fx, (fy - yy) / s)                        # distance on the table from the footprint's centre
        if core.get("toward"):   # (direction on the table, weakest share, power): the core gathers on that side
            (tx, tz), wmin, pw = core["toward"]
            u = ((xx - fx) * tx + (fy - yy) / s * tz) / np.maximum(r, 1) / np.hypot(tx, tz)
            wdir = wmin + (1 - wmin) * ((1 + u) / 2) ** pw
        cf = 1 - core["amount"] * wdir * np.exp(-np.clip(r - fr, 0, None) / core["falloff"])
        out *= cf[..., None]
        F = F * cf
    orig = clock[0] if clock is not None else np.asarray(im.convert("RGB"), float)
    o = np.clip((obj_alpha - 0.94) / 0.06, 0, 1)[..., None]
    if core and core.get("on_object"):   # (amount, falloff px): the clock's own lower surface darkens toward the table
        amt, fo = core["on_object"]
        rows = np.arange(H)[:, None]
        bottom = np.where(obj_alpha >= 0.97, rows, -1).max(0).astype(float)          # its lowest pixel in each column
        h = np.where(bottom[None, :] >= 0, bottom[None, :] - rows, np.inf)
        orig = orig * (1 - amt * wdir * np.exp(-np.clip(h, 0, None) / fo))[..., None]
    if clock is not None and rim:   # the render's bright rim along the dome's right edge (away from the window) is
        cov_ = clock[1]             # replaced by the dome's own colour from just inside it: the line goes, the body stays
        dep = rim["depth"]
        inside = cov_ > 0.5
        dist = np.where(inside, ndimage.distance_transform_edt(inside) - 1, 0)        # 0 on the outermost pixel
        gy_, gx_ = np.gradient(ndimage.gaussian_filter(cov_, 3))
        gn = np.maximum(np.hypot(gx_, gy_), 1e-9)
        nx, ny = gx_ / gn, gy_ / gn                                                   # pointing into the clock
        st = orig / np.maximum(cov_, 1e-3)[..., None]
        sel = (cov_ > 0.02) & (dist <= dep)
        yy_, xx_ = np.mgrid[0:H, 0:W]
        step_in = dep + 1.5 - dist
        sy, sx = yy_ + ny * step_in, xx_ + nx * step_in
        smp = np.stack([ndimage.map_coordinates(st[..., k], [sy[sel], sx[sel]], order=1) for k in range(3)], -1)
        facing = np.clip((-nx[sel] - 0.5) / 0.3, 0, 1)                                # edges that clearly face right
        teal = np.clip(((smp[:, 2] - smp[:, 0]) - 25) / 20, 0, 1)                     # on the teal dome only
        w = (facing * teal)[:, None]
        orig = orig.copy()
        orig[sel] = (st[sel] * (1 - w) + smp * w) * cov_[sel][:, None]                # only these pixels are written back
    out = orig + out * (1 - clock[1])[..., None] if clock is not None else out * (1 - o) + orig * o
    result = Image.fromarray(np.clip(out, 0, 255).round().astype("uint8"))
    return (result, F) if return_light else result
