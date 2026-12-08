"""Cut a photo out along its object silhouette (reference look: real objects are die-cut, not framed).

usage: python -m cinecode.cutout in.jpg out.png [model]   (models: u2net, isnet-general-use)
Needs `pip install rembg onnxruntime` (model weights download once into ~/.rembg).
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def cutout(src, dst, model="u2net"):
    from rembg import new_session, remove
    o = remove(Image.open(src).convert("RGB"), session=new_session(model))
    a = np.asarray(o.getchannel("A")) > 128
    a = ndimage.binary_opening(a, iterations=4)
    lab, n = ndimage.label(a)  # keep the main object only, drop crumbs and stray shadows
    a = lab == (np.argmax(ndimage.sum(a, lab, range(1, n + 1))) + 1)
    a = ndimage.binary_fill_holes(a)
    alpha = Image.fromarray((ndimage.gaussian_filter(a.astype(float), 1.0) * 255).astype(np.uint8))
    o.putalpha(alpha)
    o.crop(alpha.getbbox()).save(dst)
    return dst


if __name__ == "__main__":
    cutout(*sys.argv[1:4])
