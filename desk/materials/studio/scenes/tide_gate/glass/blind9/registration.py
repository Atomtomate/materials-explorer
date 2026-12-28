"""Fixed Model 9 camera rays. All masks are independent of rendered colours."""
import numpy as np

from ..probes.rays import Camera, N, R, r, direction, dot, polar
from ..probes.beam import refract


FULL = (1280, 720)
OFFSET = (60, 0)
W, H = 448, 432
# Same T5 surface centres and bare-sensor aperture as signal/globe/trace.py.
POINTS = {"near": (-.174, .121, 0.), "far": (-.224, .121, 0.)}
DIRECTIONS = ("east", "ne", "north", "nw", "west", "sw", "south", "se")
RADIUS = np.array([.149, .124, .146, .124] * 2)


def dilation(mask, radius=1):
    """Square structuring element with false padding at the border."""
    padded = np.pad(mask, radius)
    windows = np.lib.stride_tricks.sliding_window_view(padded, (1 + 2 * radius,) * 2)
    return np.any(windows, axis=(-2, -1))


def spans(mask):
    for y, row in enumerate(mask):
        ends = np.flatnonzero(np.diff(np.r_[False, row, False]))
        for x0, x1 in ends.reshape(-1, 2):
            yield y, int(x0), int(x1)


def decode(areas):
    for k, runs in areas.items():
        mask = np.zeros((H, W), bool)
        for y, x0, x1 in runs:
            mask[y, x0:x1] = True
        yield k, mask


def nominal(size=FULL, width=W, height=H, offset=OFFSET):
    """Snell through both front surfaces. The field masks also require mesh registration."""
    cam = Camera(width, 0, [0, 0], 36, size, offset)
    scale = size[0] / 1024
    local = cam.pixels()[:height]
    depth = -dot(local, cam.eye)
    b2 = dot(cam.eye, cam.eye) - depth**2
    entry = cam.eye + local * (depth - np.sqrt(np.maximum(0, R*R - b2)))[..., None]
    theta, az = polar(entry)
    arc = (b2 < R*R) & (theta >= 50) & (theta < 72)
    inside = (b2 < .312**2)
    d, p = local[inside], entry[inside]
    glass = refract(d, p / R, 1 / N)
    step = np.sqrt(R**2 - b2[inside] / N**2) - np.sqrt(r**2 - b2[inside] / N**2)
    q = p + glass * step[:, None]
    cavity = refract(glass, q / r, N)

    def plane(y):
        return q + cavity * ((y - q[:, 1]) / cavity[:, 1])[:, None]

    def image(a, outside=False):
        result = np.full((height, width), outside, dtype=a.dtype)
        result[inside] = a
        return result

    # Compare T5's fixed radii on the bare projection of the refracted ivory hit.
    radius = 8.64 * (size[0] * 32 / 36) / (576 * 140 / 36)
    ivory = cam.project(plane(.121))
    result = {k: image(np.linalg.norm(ivory - cam.project(np.array(pt)), axis=1) <= radius)
              for k, pt in POINTS.items()}
    y, x = np.indices((height, width))
    # Work in the same full 1024 sensor coordinates as T5's harbour observations.
    x, y = (x + .5 + offset[0]) / scale, (y + .5 + offset[1]) / scale
    sensor_r = np.hypot(x - 228.775, y - 187.93)
    result["core"] = sensor_r < 5.25
    result["gaps"] = (x >= 236) & (sensor_r >= 20) & (sensor_r <= 40)
    result["left"] = arc & (az >= 108) & (az <= 180)
    result["right"] = arc & (az >= 0) & (az <= 72)
    result["canopy"] = (x >= 243) & (x < 274) & (y >= 117) & (y < 135)
    result["ledge"] = (x >= 202) & (x < 219) & (y >= 226) & (y < 241)
    result["control"] = (x >= 356) & (x < 390) & (y >= 34) & (y < 63)
    assert b2[result["control"]].min() > .47**2
    for mood, key in [("day", (38, 37)), ("dawn", (22.5, 8.2)), ("night", (119, 29))]:
        u, v = (cam.project(cam.reflected(direction(*key))) + offset) / scale
        result[mood + "Mirror"] = np.hypot(x - u, y - v) < 6
    # T5's new belt is at V = -2 mm with an unchanged 57 mm front valley radius.
    u, _, z = plane(-.002).T
    h = np.hypot(u, z)
    a = np.arctan2(z, u)
    arm = np.rint(a * 4 / np.pi).astype(int)
    delta = abs(a - arm * np.pi / 4)
    tip = RADIUS[arm % 8]
    dx, dz = tip - .057*np.cos(np.pi / 8), .057*np.sin(np.pi / 8)
    distance = (dz * (h*np.cos(delta) - tip) + dx*h*np.sin(delta)) / np.hypot(dx, dz)
    result["arms"] = image((distance < -.004) & (h > .022))
    result["belt"] = image(distance < 0)
    result["tips"] = image((h >= .80 * tip) & (distance < 0))
    result["blueBeyond"] = image((delta > .105) & (delta < .235)
                                 & (h > .86 * tip) & (h < 1.10 * tip))
    edge = (h > .059) & (h < .81 * tip)
    result["inner"] = image(edge & (distance < -.003) & (distance > -.008))
    result["outer"] = image(edge & (distance > .003) & (distance < .008))
    k = image(arm % 8, -1)
    return cam, result, k, theta, inside, local
