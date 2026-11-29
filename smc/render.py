"""L7 - Rendering.  The ONLY layer where floats appear.  Renders are views of
exact constructions, never evidence; each SVG says so."""
from __future__ import annotations

BANNER = "L7 render: float view of exact receipt. Not evidence."


def _svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="Georgia, serif">\n<title>{title}</title>\n'
            f'<rect width="100%" height="100%" fill="#fbf8f1"/>\n{body}\n'
            f'<text x="{w/2}" y="{h-12}" text-anchor="middle" font-size="11" fill="#8a8172">{BANNER}</text>\n</svg>\n')


def pentagram_svg():
    from .geometry import pentagram
    g = pentagram.build()
    W, H, R, cx, cy = 420, 440, 170, 210, 205
    # rotate so P0 points up: (x, y) -> (-y, x) then flip y for screen
    tf = lambda p: (cx - R * p.approx()[1], cy - R * p.approx()[0])
    P = [tf(p) for p in g["P"]]
    inner = [tf(p) for p in g["inner"]]
    star = " ".join(f"{P[(2 * k) % 5][0]:.3f},{P[(2 * k) % 5][1]:.3f}" for k in range(5))
    pent = " ".join(f"{x:.3f},{y:.3f}" for x, y in P)
    inn = " ".join(f"{x:.3f},{y:.3f}" for x, y in inner)
    X, Y = tf(g["X"]), tf(g["Y"])
    body = (f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#c9bfa8" stroke-width="1"/>\n'
            f'<polygon points="{pent}" fill="none" stroke="#7a6a4f" stroke-width="1.5"/>\n'
            f'<polygon points="{star}" fill="none" stroke="#2f4858" stroke-width="2"/>\n'
            f'<polygon points="{inn}" fill="#e7d9b8" stroke="#2f4858" stroke-width="1"/>\n'
            f'<line x1="{P[0][0]:.3f}" y1="{P[0][1]:.3f}" x2="{X[0]:.3f}" y2="{X[1]:.3f}" stroke="#b5452c" stroke-width="4"/>\n'
            f'<line x1="{X[0]:.3f}" y1="{X[1]:.3f}" x2="{Y[0]:.3f}" y2="{Y[1]:.3f}" stroke="#d99a2b" stroke-width="4"/>\n'
            + "".join(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="3.5" fill="#2f4858"/>\n' for x, y in P)
            + f'<text x="{cx}" y="24" text-anchor="middle" font-size="15" fill="#2f4858">'
              f'diagonal : side = |P0X| : |XY| = φ  (exact, Q(√5)(√(10+2√5)))</text>')
    return _svg(W, H, body, "SGC.PENTAGRAM.PHI")


def vesica_svg():
    from .geometry import vesica
    g = vesica.build()
    W, H, S = 540, 360, 130
    ox, oy = W / 2 - S / 2, 195
    tf = lambda p: (ox + S * p.approx()[0], oy - S * p.approx()[1])
    C1, C2, I1, I2 = (tf(g[k]) for k in ("C1", "C2", "I1", "I2"))
    body = (f'<circle cx="{C1[0]}" cy="{C1[1]}" r="{S}" fill="none" stroke="#2f4858" stroke-width="2"/>\n'
            f'<circle cx="{C2[0]}" cy="{C2[1]}" r="{S}" fill="none" stroke="#2f4858" stroke-width="2"/>\n'
            f'<polygon points="{C1[0]},{C1[1]} {I1[0]:.3f},{I1[1]:.3f} {C2[0]},{C2[1]} {I2[0]:.3f},{I2[1]:.3f}" '
            f'fill="#e7d9b8" fill-opacity="0.6" stroke="#b5452c" stroke-width="1.5"/>\n'
            f'<line x1="{I1[0]:.3f}" y1="{I1[1]:.3f}" x2="{I2[0]:.3f}" y2="{I2[1]:.3f}" stroke="#d99a2b" stroke-width="3"/>\n'
            + "".join(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="3.5" fill="#2f4858"/>\n' for x, y in (C1, C2, I1, I2))
            + f'<text x="{W/2}" y="22" text-anchor="middle" font-size="15" fill="#2f4858">'
              f'height : width = √3 ; two equilateral triangles (exact, Q(√3))</text>')
    return _svg(W, H, body, "SGC.VESICA")


RENDERS = {"pentagram.svg": pentagram_svg, "vesica.svg": vesica_svg}
