"""Turn the iiyama product photo into a device frame: transparent background,
transparent screen, no brand logo on the chin. Prints the screen's insets."""
import sys
from collections import deque

import numpy as np
from PIL import Image

src, out, preview = sys.argv[1:4]
a = np.asarray(Image.open(src).convert("RGB")).astype(float)
H, W, _ = a.shape
L = a.mean(axis=2)

# 1. The logo on the chin: covered with the chin's own texture, copied
#    from just left of it on the same rows (the chin shades top to bottom).
y0, y1, x0, x1 = 1116, 1147, 756, 844
shift = 110
a[y0:y1, x0:x1] = a[y0:y1, x0 - shift:x1 - shift]
# The buttons' labels and the power light, on the chin's right: the same,
# from the plain chin between the logo and them.
y0, y1, x0, x1 = 1124, 1154, 1184, 1434
shift = 290
a[y0:y1, x0:x1] = a[y0:y1, x0 - shift:x1 - shift]

# 2. The white background: flood-filled from the image's edges.
bg = np.zeros((H, W), bool)
light = L >= 225
q = deque()
for x in range(W):
    for y in (0, H - 1):
        if light[y, x] and not bg[y, x]:
            bg[y, x] = True; q.append((y, x))
for y in range(H):
    for x in (0, W - 1):
        if light[y, x] and not bg[y, x]:
            bg[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v, u = y + dy, x + dx
        if 0 <= v < H and 0 <= u < W and light[v, u] and not bg[v, u]:
            bg[v, u] = True; q.append((v, u))

alpha = np.where(bg, 0.0, 1.0)
# Anti-aliased rim: object pixels touching the background are part white;
# their coverage is read from their lightness against the dark body.
rim = np.zeros_like(bg)
for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    rim |= np.roll(bg, (dy, dx), axis=(0, 1))
rim &= ~bg
body = 45.0
cov = np.clip((255 - L) / (255 - body), 0, 1)
alpha[rim] = cov[rim]
# Un-mix the white from the rim's colour.
with np.errstate(divide="ignore", invalid="ignore"):
    unmixed = (a - (1 - alpha[..., None]) * 255) / alpha[..., None]
a = np.where(rim[..., None] & (alpha[..., None] > 0), np.clip(unmixed, 0, 255), a)

# The power button's nub, peeking under the chin: its row made like the
# chin's edge beside it.
a[1161:1163, 1400:1430] = a[1161:1163, 1360:1390]
alpha[1161:1163, 1400:1430] = alpha[1161:1163, 1360:1390]

# 3. The screen's picture: cleared, with the coloured fringe at its edge.
sx0, sx1, sy0, sy1 = 41, 1558, 248, 1102  # half-open
alpha[sy0:sy1, sx0:sx1] = 0
# The blue left in the border's inner edge: made grey, like the border.
ring = (slice(sy0 - 3, sy1 + 3), slice(sx0 - 3, sx1 + 3))
a[ring] = a[ring].mean(axis=2, keepdims=True)

# 4. Cropped to the monitor.
ys, xs = np.where(alpha > 0)
cx0, cx1, cy0, cy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
rgba = np.dstack([a, alpha * 255]).round().astype(np.uint8)[cy0:cy1, cx0:cx1]
img = Image.fromarray(rgba, "RGBA")
img.save(out, lossless=False, quality=92, alpha_quality=100, method=6)
w, h = img.size
print("frame", w, h)

# The screen element runs 1.5 px under the frame all round.
pad = 1.5
top = (sy0 - cy0 - pad) / h * 100
bottom = (cy1 - sy1 - pad) / h * 100
left = (sx0 - cx0 - pad) / w * 100
right = (cx1 - sx1 - pad) / w * 100
print(f"screen top {top:.2f}% right {right:.2f}% bottom {bottom:.2f}% left {left:.2f}%")
print("screen px", (sx1 - sx0 + 2 * pad), (sy1 - sy0 + 2 * pad))

# Preview on a mid grey and on off-white, to check the edges.
for name, colour in (("grey", (128, 128, 128, 255)), ("light", (242, 242, 242, 255))):
    bgimg = Image.new("RGBA", img.size, colour)
    bgimg.alpha_composite(img)
    bgimg.convert("RGB").save(preview.replace(".png", f"-{name}.png"))
