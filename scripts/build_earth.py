#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reproject the Natural Earth II shaded-relief raster into the atlas's Natural Earth projection -> content/map/earth*.webp

    python scripts/build_earth.py <path to NE2_50M_SR_W.tif>

Run once (or when VIEWS in build.py change). Source = https://naciscdn.org/naturalearth/50m/raster/NE2_50M_SR_W.zip (public domain,
10800x5400 equirectangular; 175 MB unpacked, so it is NOT kept in this folder). Writes:
    content/map/earth.webp        the whole sheet, 4096 px wide
    content/map/earth_<view>.webp one sharper crop per zoom view (source-native resolution x2), padded around the view box
    content/map/earth.json        {"base": [file, x, y, w, h], "tiles": [[file, x, y, w, h], …]} in map units (read by build.py)
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(B.ROOT, 'content', 'map')


def inv_rows(y):
    """projected y (radians-like) -> latitude phi, Newton on the Natural Earth polynomial."""
    phi = y.copy()
    for _ in range(12):
        p2 = phi * phi; p4 = p2 * p2
        f = phi * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))) - y
        df = 1.007226 + p2 * (0.015085 * 3 + p4 * (-0.044475 * 7 + 0.028874 * 9 * p2 - 0.005916 * 11 * p4))
        phi = phi - f / df
    return phi


def render(src, x0, y0, w, h, out_w):
    """Sample the equirectangular source for the map-unit box (x0, y0, w, h) at out_w pixels wide (bilinear)."""
    Hs, Ws = src.shape[:2]
    out_h = max(1, round(out_w * h / w))
    xs = (x0 + (np.arange(out_w) + .5) * w / out_w) / B.S + B.XMIN              # projected x per column
    ys = B.YMAX - (y0 + (np.arange(out_h) + .5) * h / out_h) / B.S              # projected y per row
    phi = inv_rows(ys)
    p2 = phi * phi; p4 = p2 * p2
    kx = 0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))
    rows = np.clip((90 - np.degrees(phi)) / 180 * Hs - .5, 0, Hs - 1)
    out = np.empty((out_h, out_w, 3), np.uint8)
    for a in range(0, out_h, 256):
        b = min(out_h, a + 256)
        lon = np.degrees(xs[None, :] / kx[a:b, None])
        cols = np.clip((np.clip(lon, -180, 180) + 180) / 360 * Ws - .5, 0, Ws - 1)
        r = np.broadcast_to(rows[a:b, None], cols.shape)
        r0 = np.floor(r).astype(np.int32); c0 = np.floor(cols).astype(np.int32)
        r1 = np.minimum(r0 + 1, Hs - 1); c1 = np.minimum(c0 + 1, Ws - 1)
        fr = (r - r0)[..., None].astype(np.float32); fc = (cols - c0)[..., None].astype(np.float32)
        top = src[r0, c0] * (1 - fc) + src[r0, c1] * fc
        bot = src[r1, c0] * (1 - fc) + src[r1, c1] * fc
        out[a:b] = np.clip(top * (1 - fr) + bot * fr + .5, 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def main():
    src = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
    os.makedirs(OUT, exist_ok=True)
    W, H = B.W, B.H
    meta = {'base': ['earth.webp', 0, 0, W, round(H, 1)], 'tiles': []}
    render(src, 0, 0, W, H, 4096).save(os.path.join(OUT, 'earth.webp'), 'WEBP', quality=80, method=6)
    native = src.shape[1] / W                                   # source pixels per map unit at the equator
    for name, (x, y, w, h) in B.VIEWS.items():
        if name == 'world': continue
        px, py = w * .6, h * .6                                 # pad so panning around a view stays sharp
        x0, y0 = max(0, x - px), max(0, y - py); x1, y1 = min(W, x + w + px), min(H, y + h + py)
        ow = int(min(4096, (x1 - x0) * native * 2))
        fn = f'earth_{name}.webp'
        render(src, x0, y0, x1 - x0, y1 - y0, ow).save(os.path.join(OUT, fn), 'WEBP', quality=82, method=6)
        meta['tiles'].append([fn, round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)])
    json.dump(meta, open(os.path.join(OUT, 'earth.json'), 'w'), indent=1)
    for fn in sorted(os.listdir(OUT)): print(f'  {fn:18s} {os.path.getsize(os.path.join(OUT, fn)) / 1024:7.0f} KB')


if __name__ == '__main__':
    main()
