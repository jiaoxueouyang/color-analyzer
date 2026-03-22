from typing import Tuple, List


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return '#{:02X}{:02X}{:02X}'.format(*rgb)


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hsl(rgb: Tuple[int, int, int]) -> Tuple[int, int, int]:
    r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
    max_val = max(r, g, b)
    min_val = min(r, g, b)
    delta = max_val - min_val

    if delta == 0:
        h = 0
    elif max_val == r:
        h = 60 * (((g - b) / delta) % 6)
    elif max_val == g:
        h = 60 * ((b - r) / delta + 2)
    else:
        h = 60 * ((r - g) / delta + 4)

    h = int(h)
    if h < 0:
        h += 360

    l = (max_val + min_val) / 2

    if delta == 0:
        s = 0
    else:
        s = delta / (1 - abs(2 * l - 1))

    s = int(round(s * 100))
    l = int(round(l * 100))

    return (h, s, l)


def hsl_to_rgb(hsl: Tuple[int, int, int]) -> Tuple[int, int, int]:
    h, s, l = hsl[0] / 360.0, hsl[1] / 100.0, hsl[2] / 100.0

    if s == 0:
        gray = int(round(l * 255))
        return (gray, gray, gray)

    def hue_to_rgb(p, q, t):
        if t < 0:
            t += 1
        if t > 1:
            t -= 1
        if t < 1/6:
            return p + (q - p) * 6 * t
        if t < 1/2:
            return q
        if t < 2/3:
            return p + (q - p) * (2/3 - t) * 6
        return p

    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q

    r = int(round(hue_to_rgb(p, q, h + 1/3) * 255))
    g = int(round(hue_to_rgb(p, q, h) * 255))
    b = int(round(hue_to_rgb(p, q, h - 1/3) * 255))

    return (r, g, b)


def rgb_to_hsv(rgb: Tuple[int, int, int]) -> Tuple[int, int, int]:
    r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
    max_val = max(r, g, b)
    min_val = min(r, g, b)
    delta = max_val - min_val

    if delta == 0:
        h = 0
    elif max_val == r:
        h = 60 * (((g - b) / delta) % 6)
    elif max_val == g:
        h = 60 * ((b - r) / delta + 2)
    else:
        h = 60 * ((r - g) / delta + 4)

    h = int(h)
    if h < 0:
        h += 360

    s = 0 if max_val == 0 else int(round(delta / max_val * 100))
    v = int(round(max_val * 100))

    return (h, s, v)


def hsv_to_rgb(hsv: Tuple[int, int, int]) -> Tuple[int, int, int]:
    h, s, v = hsv[0] / 60.0, hsv[1] / 100.0, hsv[2] / 100.0

    s = max(0, min(1, s))
    v = max(0, min(1, v))

    if s == 0:
        gray = int(round(v * 255))
        return (gray, gray, gray)

    i = int(h)
    f = h - i
    p = v * (1 - s)
    q = v * (1 - s * f)
    t = v * (1 - s * (1 - f))

    if i % 6 == 0:
        r, g, b = v, t, p
    elif i % 6 == 1:
        r, g, b = q, v, p
    elif i % 6 == 2:
        r, g, b = p, v, t
    elif i % 6 == 3:
        r, g, b = p, q, v
    elif i % 6 == 4:
        r, g, b = t, p, v
    else:
        r, g, b = v, p, q

    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))
