#!/usr/bin/env python3
# Entry: "The Penguin on the Night Shift at the Tiny Lighthouse" — a procedural PNG of a penguin lighthouse keeper with hard hat tending a glowing golden beacon over a starlit night sea.
"""One Image: The Penguin on the Night Shift at the Tiny Lighthouse.
Draws a procedural PNG of penguin night-shift keeper at a lighthouse."""

import os, zlib, struct, math, hashlib as _h

W = 1024
H = 1024
OUTPUT = "/output/entry.png"

# Proportional lighthouse dimensions (scale with image height)
LH_TOWER_H = int(H * 37 // 100)


def er(a, b, t):
    return a + (b - a) * t


def cl(v):
    return max(0, min(255, int(round(v))))


def png_from_pixels(pxls):
    rows = bytearray()
    for r in range(H):
        rows.append(0)
        for c in range(W):
            rr, gg, bb = pxls[r][c]
            rows += struct.pack("BBB", cl(rr), cl(gg), cl(bb))
    comp = zlib.compress(bytes(rows))
    ihdr_d = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    ihdr_c = cl(zlib.crc32(b"IHDR" + ihdr_d) & 0xFFFFFFFF) if False else zlib.crc32(b"IHDR" + ihdr_d) & 0xFFFFFFFF
    ihdr = struct.pack(">I", 13) + b"IHDR" + ihdr_d + struct.pack(">I", ihdr_c)
    idat_c = zlib.crc32(b"IDAT" + comp) & 0xFFFFFFFF
    idat = struct.pack(">I", len(comp)) + b"IDAT" + comp + struct.pack(">I", idat_c)
    iend = struct.pack(">I", 0) + b"IEND" + struct.pack(">I", zlib.crc32(b"IEND") & 0xFFFFFFFF)
    sig = b"\x89PNG\r\n\x1a\n"
    return sig + ihdr + idat + iend


def gen():
    img = [[(0, 0, 0)] * W for _ in range(H)]

    # -- night sky gradient --
    for y in range(H):
        t = y / H
        r2 = cl(er(6, 18, t))
        g3 = cl(er(10, 32, t))
        b4 = cl(er(35, 85, t))
        for x in range(W):
            img[y][x] = (r2, g3, b4)

    # -- stars --
    sp = set()
    for i in range(200):
        hv = int(_h.md5(("star" + str(i)).encode()).hexdigest(), 16)
        sx = hv % W
        sy = ((hv >> 8) % (H * 4 // 5))
        if 0 <= sy < H:
            sp.add((sx, sy))

    for (sx, sy2) in sorted(sp):
        seed2 = "b" + str(sx) + str(sy2)
        br = 180 + (int(_h.md5(seed2.encode()).hexdigest(), 16) % 75)
        rg = min(br + 30, 255)
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                nx = sx + dx
                ny2 = sy2 + dy
                if 0 <= nx < W and 0 <= ny2 < H:
                    img[ny2][nx] = (br, br, rg)

    # -- crescent moon --
    mx2 = 740
    my2 = 110
    for y in range(max(16, H // 3 - 50), min(H, H // 2 + 30)):
        for x in range(max(0, mx2 - 50), min(W, mx2 + 50)):
            d = math.sqrt((x - mx2) ** 2 + (y - my2) ** 2)
            di = math.sqrt((x - (mx2 + 12)) ** 2 + (y - my2) ** 2)
            if 20 <= d <= 32 and di > 20:
                img[y][x] = (248, 250, 245)

    # -- ocean --
    ot = H // 2 + 8
    for y in range(ot, H):
        to = (y - ot) / (H - ot)
        rr = cl(er(10, 4, to))
        gg = cl(er(28, 8, to))
        bb = cl(er(65, 22, to))
        for x in range(W):
            wav = math.sin(x * 0.02 + y * 0.06) * 3
            img[y][x] = (rr, cl(gg + wav), bb)

    # -- rocky shore / peninsula on left --
    for x in range(min(500, W)):
        base = ot - 40 + math.sin(x * 0.032) * 28 + math.cos(x * 0.067) * 14
        peak = ot - 70 if abs(x - 110) < 55 else base
        cy2 = min(int(base), int(peak))
        for y in range(cy2, H):
            dep = max(0, (y - cy2) / 90.0)
            nv = ((x * 37 + y * 71) % 35)
            rr5 = cl(er(30, 80, min(dep, 1)) + (nv % 10) - 5)
            gg5 = cl(er(32, 75, min(dep, 1)) + (nv % 10) - 5)
            bb5 = cl(er(35, 68, min(dep, 1)) + (nv % 9) - 4)
            if y == int(cy2):
                rr5 += 15
                gg5 += 22
                bb5 += 28
            img[y][x] = (rr5, gg5, bb5)

    # -- light beam fan rightward + upward into sky --
    lhc_y = ot - LH_TOWER_H
    lh_cx = int(W * 0.48)
    for i in range(100):
        deg = -15 + (i / 100) * 90
        ang = math.radians(deg)
        slen = max(0, 380 - abs(i - 50))
        if slen <= 0:
            continue
        for d in range(int(slen)):
            bx2 = lh_cx + int(math.cos(ang) * d)
            by2 = lhc_y + int(math.sin(ang) * d * 0.35)
            spread = d * 0.38
            falloff = max(0, (1 - d / slen)) * 0.92
            ny2b = int(by2)
            if not (0 <= ny2b < H):
                continue
            for dy_off in range(-int(spread), int(spread) + 1):
                test_y = ny2b + dy_off
                if not (0 <= test_y < H):
                    continue
                ff = falloff * max(0, 1 - abs(dy_off) / max(1, spread))
                nx_b = int(lh_cx + math.cos(ang) * d)
                for dx_off in range(-3, 4):
                    test_x = nx_b + dx_off
                    if not (0 <= test_x < W):
                        continue
                    img[test_y][test_x] = (
                        cl(img[test_y][test_x][0] + ff * 255),
                        cl(img[test_y][test_x][1] + ff * 240),
                        cl(img[test_y][test_x][2] + ff * 85)
                    )

    # -- warm light scatter upward from lantern --> sky glow
    for dy in range(-1, 150):
        for dx in range(-100, 101):
            cx3 = lh_cx + dx
            cy3 = lhc_y - dy * 2.2
            dist_u = math.sqrt(dx ** 2 + (dy / 0.8) ** 2)
            if dist_u > 140:
                continue
            glow_u = max(0, (1 - dist_u / 140)) ** 3
            ny_g = int(cy3)
            if not (0 <= ny_g < H):
                continue
            gx_start = max(0, int(lh_cx + dx - glow_u * 45))
            gx_end = min(W, int(lh_cx + dx + glow_u * 45))
            for ix in range(gx_start, gx_end):
                gx_dist = abs(ix - (lh_cx + dx)) / max(1, glow_u * 45)
                ff2 = glow_u * max(0, 1 - gx_dist)
                img[ny_g][ix] = (
                    cl(img[ny_g][ix][0] + ff2 * 220),
                    cl(img[ny_g][ix][1] + ff2 * 200),
                    cl(img[ny_g][ix][2] + ff2 * 60)
                )

    # -- lighthouse body (tapered tower) --
    lh_top = ot - LH_TOWER_H
    for y in range(lh_top, ot):
        prog = (ot - y) / LH_TOWER_H if LH_TOWER_H else 1.0
        hw2 = max(4, int(75 * (0.65 + 0.35 * prog)))
        for x in range(lh_cx - max(hw2, 1), lh_cx + max(hw2, 1)):
            if not (0 <= x < W):
                continue
            f3 = abs(x - lh_cx) / max(1, hw2)
            sr3 = cl(er(242, 210, f3))
            sg3 = cl(er(238, 205, f3))
            sb3 = cl(er(230, 195, f3))
            from_t = ot - y
            if (from_t % 48) > 26:
                sr3 = cl(sr3 * 0.72 + 150)
                sg3 = cl(sg3 * 0.72 + 28)
                sb3 = cl(sb3 * 0.72 + 12)
            img[y][x] = (sr3, sg3, sb3)

    # -- lantern room roof --
    for y in range(lh_top - 30, lh_top):
        prog2 = (lh_top - y) / 30.0
        hw3 = max(6, int(60 * (1 - prog2)))
        for x in range(lh_cx - hw3, lh_cx + hw3):
            if not (0 <= x < W):
                continue
            f4 = abs(x - lh_cx) / max(1, hw3)
            img[y][x] = (cl(er(42, 55, f4)), cl(er(32, 48, f4)), cl(er(50, 68, f4)))

    # -- lantern room glass with glow --
    lt2 = lh_top - 26
    for y in range(lt2, lh_top + 1):
        prog3 = (lh_top - y) / 2.0 if 2 else 1
        hw4 = max(5, int(40 * prog3))
        for x in range(lh_cx - hw4, lh_cx + hw4):
            if not (0 <= x < W):
                continue
            f5 = abs(x - lh_cx) / max(1, hw4)
            fr_b = lh_top - y
            if 2 < fr_b < 24:
                cg = math.exp(-((x - lh_cx) ** 2) / 200.0)
                rr6 = cl(er(70, er(cg * 185 + 30, 250, f5), 0.9))
                gg6 = cl(er(cg * 140 + 25, er(cg * 170 + 25, 200, f5), 0.85))
                bb6 = cl(er(30, cg * 40, 0.2))
                img[y][x] = (rr6, gg6, cl(er(30, cg * 40, 0.8) + 40))

    # -- penguin body --
    py2 = ot - 5
    px2 = lh_cx + 12
    ph = 75
    for y in range(py2 - ph, py2 + 1):
        progress_p = max(0, min(1, (py2 - y) / float(ph)))
        wp = int(20 * math.sqrt(max(0, 1.0 - ((y - py2 + ph / 2.0) / (ph / 2.0)) ** 2)) if progress_p < 1 else 4)
        for x in range(px2 - max(1, wp), px2 + max(1, wp)):
            if not (0 <= x < W):
                continue
            cd = abs(x - px2) / max(1, wp)
            if progress_p > 0.65:
                if cd < 0.35 and y < py2:
                    img[y][x] = (248, 245, 240)
                elif cd < 0.25 + progress_p * 0.15:
                    img[y][x] = (10, 10, 15)
                else:
                    img[y][x] = (8, 8, 12)
            else:
                if cd > 0.35:
                    img[y][x] = (10, 10, 14)
                else:
                    img[y][x] = (250, 248, 242)

    # -- eyes --
    ey2 = py2 - int(ph * 0.76)
    for e_off in [-6, 6]:
        ex2 = px2 + e_off
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 9:
                    ny3 = ey2 + dy
                    nx3 = ex2 + dx
                    if not (0 <= ny3 < H) or not (0 <= nx3 < W):
                        continue
                    elif dx * dx + dy * dy <= 4:
                        img[ny3][nx3] = (12, 8, 25)
                    else:
                        img[ny3][nx3] = (255, 255, 255)
    # -- eye glints
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            ng2x = px2 - 6 + dx
            ng2y = ey2 - 1 + dy
            if 0 <= ng2y < H and 0 <= ng2x < W:
                img[ng2y][ng2x] = (255, 255, 255)

    # -- tiny yellow hard hat on penguin's head (funny!) --
    hd_x = px2
    hd_y = ey2 - 30
    for dy in range(-13, 0):
        row_w = max(2, int(28 * math.sqrt(max(0, 1.0 - ((hd_y + dy - (hd_y - 6)) / 13.0) ** 2))))
        for dx in range(-row_w, row_w + 1):
            nhx = hd_x + dx
            nhy = hd_y + dy
            on_brim = dy >= -2
            if 0 <= nhy < H and 0 <= nhx < W:
                if on_brim:
                    img[nhy][nhx] = (85, 70, 30)
                elif dy >= -12:
                    img[nhy][nhx] = (245, 210, 60)
                else:
                    img[nhy][nhx] = (252, 222, 75)

    # -- beak --
    bk_y = ey2 + 7
    for dy in range(0, 10):
        bw2 = max(1, int(cl(3.5 - dy * 0.5)))
        for dx in range(-bw2, bw2 + 1):
            nbx = px2 + dx
            nby = bk_y + dy
            if 0 <= nby < H and 0 <= nbx < W:
                img[nby][nbx] = (255, 148, 32)

    # -- scarf (warm detail!) --
    scy = py2 - int(ph * 0.65)
    for dy in range(-2, 5):
        for dx in range(-18, 19):
            nsx = px2 + dx
            nsy = scy + dy
            if 0 <= nsy < H and not (0 <= nsx < W):
                continue
            d3 = abs(dx) / 18.0
            img[nsy][nsx] = (cl(er(225, 55, d3)), cl(er(35, 14, d3)), cl(er(25, 8, d3)))

    # -- feet --
    for f_off in [-9, 9]:
        for dx in range(-7, 8):
            ny4 = py2 - 2
            nx4 = px2 + f_off + dx
            if not (0 <= ny4 < H or not (0 <= nx4 < W)):
                pass
            img[ny4][nx4] = (255, 148, 32)

    # -- "Night Shift" clipboard (funny visual gag!) --
    cl2x = px2 + 5
    cl2y = py2 - int(ph * 0.3)
    for dy in range(-7, 16):
        cw3 = max(1, 8 - abs(dy))
        for dx in range(-cw3, cw3 + 1):
            nbx2 = cl2x + dx
            nby2 = cl2y + dy
            if not (0 <= nby2 < H or not (0 <= nbx2 < W)):
                continue
            img[nby2][nbx2] = (58, 42, 28)

    # clipboard metal clip
    for dx in range(-3, 4):
        nc2x = cl2x + dx
        nc2y = cl2y - 8
        if 0 <= nc2y < H and 0 <= nc2x < W:
            img[nc2y][nc2x] = (195, 185, 165)

    # clipboard lines on paper
    for dy in range(-4, 12):
        nlx = cl2x - 3
        nly = cl2y + dy + 2
        if 0 <= nly < H and 0 <= nlx + 6 < W:
            img[nly][nlx] = (200, 195, 185)

    # -- steaming cocoa mug on cliff edge (warm detail!) --
    mg_x = lh_cx + 110
    mg_y = ot - 4
    for dy in range(-6, 7):
        mw2 = max(1, int(10 * math.sqrt(max(0, 1.0 - ((dy / 8.0) ** 2)))))
        for dx in range(-mw2, mw2 + 1):
            nmx = mg_x + dx
            nmy = mg_y + dy
            if not (0 <= nmy < H or not (0 <= nmx < W)):
                continue
            dist_mc = math.sqrt((dx / mw2) ** 2 + (dy / 8.0) ** 2) if mw2 else abs(dx)
            if dy < -5:
                # handle bottom rim
                img[nmy][nmx] = (90, 50, 30)
            elif dist_mc <= 1:
                if dy > 2:
                    img[nmy][nmx] = (60, 25, 8)
                else:
                    img[nmy][nmx] = (145, 75, 40)
            else:
                img[nmy][nmx] = (130, 65, 35)

    # steam puffs above mug
    for sp in range(5):
        st_base_x = mg_x - 2 + sp * 1
        st_base_y = mg_y - 8
        sy_st = st_base_y - sp * 4
        for dy_s in range(-3, 4):
            for dx_s in range(-5, 6):
                nsx2 = st_base_x + dx_s - 2
                nsy2 = sy_st + dy_s
                if not (0 <= nsy2 < H or not (0 <= nsx2 < W)):
                    continue
                d_steam = math.sqrt((dx_s / 5.0) ** 2 + ((nsy2 - st_base_y) / (4 + sp)) ** 2)
                alfa = max(0, (1 - d_steam) * 0.35)
                img[nsy2][nsx2] = (
                    cl(img[nsy2][nsx2][0] + alfa * 240),
                    cl(img[nsy2][nsx2][1] + alfa * 238),
                    cl(img[nsy2][nsx2][2] + alfa * 235)
                )

    # -- warm glow around lantern area --
    for y in range(lt2 - 35, lh_top + 70):
        for x in range(max(0, lh_cx - 130), min(W, lh_cx + 130)):
            dist_g = math.sqrt((x - lh_cx) ** 2 + (y - lhc_y) ** 2)
            if dist_g < 85:
                gi = max(0, 1 - dist_g / 85.0)
                gi_s = gi * gi * 1.5
                img[y][x] = (
                    cl(img[y][x][0] + gi_s * 55),
                    cl(img[y][x][1] + gi_s * 42),
                    cl(img[y][x][2] + gi_s * 14)
                )

    # -- sleepy boats on ocean --
    boats = [
        (int(W * 0.65), ot + 30, 0.7),
        (int(W * 0.82), ot + 52, 0.5),
        (int(W * 0.55), ot + 75, 0.9),
        (int(W * 0.91), ot + 95, 0.5),
        (int(W * 0.38), ot + 58, 0.6),
    ]

    for bx2, by3, sc in boats:
        hw5 = int(7 * sc)
        for dy in range(15):
            if dy < 5:
                cw_hull = max(1, int(hw5 * math.cos((dy / 5.0) * math.pi / 2)))
            else:
                cw_hull = max(1, hw5 - dy + 3)
            for dx in range(-cw_hull, cw_hull):
                nbx3 = bx2 + dx
                nby3 = by3 + dy
                if not (0 <= nby3 < H and 0 <= nbx3 < W):
                    continue
                img[nby3][nbx3] = (cl(42 + dy * 3), cl(28 + dy * 2), cl(20 + dy))

        # mast
        for dy in range(-18, 0):
            nbx4 = bx2
            nby4 = by3 + dy
            if 0 <= nby4 < H and 0 <= nbx4 < W:
                img[nby4][nbx4] = (75, 60, 48)

        # cabin light
        for dy in range(-4, 0):
            for dx in range(-3, 4):
                ncx2 = bx2 + dx
                ncy2 = by3 + dy
                if not (0 <= ncy2 < H and 0 <= ncx2 < W):
                    continue
                img[ncy2][ncx2] = (
                    cl(img[ncy2][ncx2][0] + 45),
                    cl(img[ncy2][ncx2][1] + 38),
                    cl(img[ncy2][ncx2][2] + 12)
                )

    # -- light reflection on water --
    for y in range(ot, min(H, ot + 80)):
        hc_dist = (y - ot) / 80.0
        for x in range(lh_cx - 50, lh_cx + 50):
            if not (0 <= x < W):
                continue
            fc = max(0, 1 - abs(x - lh_cx) / 50.0)
            gf = fc * fc * max(0, 1 - hc_dist * 2.5) * 0.5
            img[y][x] = (
                cl(img[y][x][0] + gf * 255),
                cl(img[y][x][1] + gf * 210),
                cl(img[y][x][2] + gf * 70)
            )

    # -- foreground wave foam line --
    for x in range(W):
        wl = ot - int(30 - math.sin(x * 0.04) * 5)
        if 0 <= wl < H and wl >= ot - 35:
            dy2 = int(wl) - ot + 35
            ny5 = ot + dy2 - 35 + 1
            for fy in range(4):
                nfa = cl((1 - fy / 4.0) * max(0, min(1, 2 + math.sin(x * 0.12) * 1.5)))
                ny6 = wl + fy
                if 0 <= ny6 < H:
                    img[ny6][x] = (
                        cl(img[ny6][x][0] + nfa * 70),
                        cl(img[ny6][x][1] + nfa * 85),
                        cl(img[ny6][x][2] + nfa * 75)
                    )

    # -- vignette --
    for y in range(H):
        cy = abs(y - H // 2) / (H // 2)
        for x in range(W):
            cx = abs(x - W // 2) / (W // 2)
            v3 = max(cx, cy) ** 3 * 0.45
            img[y][x] = (
                cl(img[y][x][0] * (1 - v3)),
                cl(img[y][x][1] * (1 - v3)),
                cl(img[y][x][2] * (1 - v3))
            )

    # -- write output --
    out_dir = os.path.dirname(OUTPUT)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    data_png = png_from_pixels(img)
    with open(OUTPUT, "wb") as f2:
        f2.write(data_png)
    print("Wrote", OUTPUT, len(data_png), "bytes")


if __name__ == "__main__":
    gen()
