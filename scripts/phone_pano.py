#!/usr/bin/env python3
"""Turn a phone panorama (cylindrical) into a 2:1 equirectangular JPG."""
import argparse
import numpy as np
from PIL import Image


def convert(img, hfov_deg, out_width=4096):
    src = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = src.shape
    hfov = np.radians(hfov_deg)
    focal = w / hfov  # cylinder radius in pixels
    out_h = out_width // 2
    lon = ((np.arange(out_width) + 0.5) / out_width - 0.5) * 2 * np.pi
    lat = (0.5 - (np.arange(out_h) + 0.5) / out_h) * np.pi
    x = (lon / hfov + 0.5) * w - 0.5
    y = h / 2 - focal * np.tan(lat) - 0.5
    valid_x = (np.abs(lon) <= hfov / 2)[None, :]
    valid_y = ((y >= -0.5) & (y <= h - 0.5))[:, None]
    x = np.clip(x, 0, w - 1)
    y = np.clip(y, 0, h - 1)
    x0, y0 = x.astype(int), y.astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    wx = (x - x0)[None, :, None]
    wy = (y - y0)[:, None, None]
    top = src[y0][:, x0] * (1 - wx) + src[y0][:, x1] * wx
    bottom = src[y1][:, x0] * (1 - wx) + src[y1][:, x1] * wx
    out = top * (1 - wy) + bottom * wy
    out *= (valid_x & valid_y)[:, :, None]
    return Image.fromarray(out.round().astype(np.uint8))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--degrees", type=float, required=True,
                   help="horizontal angle you swept, 1-360")
    p.add_argument("--width", type=int, default=4096)
    a = p.parse_args()
    if not 0 < a.degrees <= 360:
        p.error("--degrees must be between 0 and 360")
    convert(Image.open(a.input), a.degrees, a.width).save(a.output, quality=92)


if __name__ == "__main__":
    main()
