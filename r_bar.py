import math

BAR_WIDTH = 21.0
BAR_HEIGHT = 12.0
BAR_SHIFT_X = 2.0
BAR_OVERLAP_Y = 3.0


def add_r_bar(dwg, offset_x=0.0, offset_y=0.0, *, width=BAR_WIDTH, height=BAR_HEIGHT, border=0.8, inner_half_thickness=1.5):
    """Draw the diagonal yellow/white R marker bar onto an svgwrite.Drawing."""
    t_in = inner_half_thickness
    t_out = t_in + border

    lo, hi = 0.1, math.pi / 3
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        c, s = math.cos(mid), math.sin(mid)
        s_tip = (width / 2.0) / c
        h_est = 2.0 * ((s_tip - t_out) * s + t_out * c)
        if h_est < height:
            lo = mid
        else:
            hi = mid

    theta = 0.5 * (lo + hi)
    ux, uy = math.cos(theta), math.sin(theta)
    nx, ny = -uy, ux
    s_tip = (width / 2.0) / ux
    cx = offset_x + width / 2.0
    cy = offset_y + height / 2.0

    def pt(s_coord, n_coord):
        return (cx + s_coord * ux + n_coord * nx, cy + s_coord * uy + n_coord * ny)

    s_sh_out = s_tip - t_out
    outer_pts = [
        pt(-s_tip, 0.0),
        pt(-s_sh_out, -t_out),
        pt(s_sh_out, -t_out),
        pt(s_tip, 0.0),
        pt(s_sh_out, t_out),
        pt(-s_sh_out, t_out),
    ]

    s_tip_in = s_tip - border * math.sqrt(2.0)
    s_sh_in = s_tip_in - t_in
    inner_pts = [
        pt(-s_tip_in, 0.0),
        pt(-s_sh_in, -t_in),
        pt(s_sh_in, -t_in),
        pt(s_tip_in, 0.0),
        pt(s_sh_in, t_in),
        pt(-s_sh_in, t_in),
    ]

    s1 = s_tip_in * 0.22
    s2 = s_tip_in * 0.54

    def band_rect(sa, sb, t):
        return [pt(sa, -t), pt(sb, -t), pt(sb, t), pt(sa, t)]

    group = dwg.g()
    group.add(dwg.polygon(points=outer_pts, fill="black"))
    group.add(dwg.polygon(points=inner_pts, fill="rgb(96.078431%, 85.882353%, 0%)"))
    group.add(dwg.polygon(points=band_rect(-s2, -s1, t_in), fill="white"))
    group.add(dwg.polygon(points=band_rect(s1, s2, t_in), fill="white"))
    for s_cut in (-s2, -s1, s1, s2):
        group.add(dwg.line(
            start=pt(s_cut, -t_in),
            end=pt(s_cut, t_in),
            stroke="black",
            stroke_width=border / 2,
        ))
    dwg.add(group)
