"""Власні ілюстрації речей епохи у стилі друкованого каталогу 1970–80-х (вектор, без чужих прав). Кожна в полі 400×300.
   goods.G["guitar"] → SVG-фрагмент. Червоного в речах НЕМАЄ: червоний лише в «руки», яка обводить."""
INK, PAPER, P2, AMB, TEAL, GRY, WH = "#1E1A17", "#FBF6EA", "#EADFC6", "#E39A2D", "#2F7C80", "#B9AF9C", "#FFFFFF"
DEFS = f'''<defs><pattern id="ht" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="3" cy="3" r="1.45" fill="{INK}"/></pattern>
<pattern id="ht2" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="2.5" cy="2.5" r=".85" fill="{INK}"/></pattern>
<pattern id="htg" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="5" cy="5" r="2.1" fill="{INK}"/></pattern><pattern id="htd" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="5" cy="5" r="3.6" fill="{INK}"/></pattern><pattern id="gr" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.7" fill="{GRY}"/></pattern></defs>'''
s5 = f'stroke="{INK}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"'
s3 = f'stroke="{INK}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"'
s2 = f'stroke="{INK}" stroke-width="1.7" stroke-linecap="round"'
R = lambda x, y, w, h, f="none", r=0, s=s5, e="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {s} {e}/>'
C = lambda x, y, r, f="none", s=s5, e="": f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {s} {e}/>'
P = lambda d, f="none", s=s5, e="": f'<path d="{d}" fill="{f}" {s} {e}/>'
Ln = lambda x, y, a, b, s=s3: f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" {s}/>'
G = {}
# --- електрогітара (пропорції справжні: мензура 648 мм, корпус 320×420 мм; 1 одиниця = 1 мм)
def spline(T, closed=True, k=.5):
    n = len(T); g = (lambda i: T[i % n]) if closed else (lambda i: T[max(0, min(n - 1, i))]); d = f"M{T[0][0]},{T[0][1]}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f" C{p1[0] + (p2[0] - p0[0]) * k / 3:.1f},{p1[1] + (p2[1] - p0[1]) * k / 3:.1f} {p2[0] - (p3[0] - p1[0]) * k / 3:.1f},{p2[1] - (p3[1] - p1[1]) * k / 3:.1f} {p2[0]},{p2[1]}"
    return d + ("Z" if closed else "")
BODY = [(-29, 4), (-40, 30), (-60, 20), (-68, -22), (-82, -66), (-108, -84), (-134, -58), (-138, -4), (-124, 54), (-126, 104), (-150, 164), (-166, 232), (-148, 304), (-92, 344), (-20, 352), (64, 348), (130, 322), (162, 262), (160, 194), (134, 128), (112, 80), (114, 34), (124, -8), (114, -42), (90, -50), (68, -26), (52, 14), (38, 30), (29, 4)]
GUARD = [(-29, 24), (-52, 40), (-74, 18), (-84, -20), (-100, -46), (-116, -34), (-116, 8), (-100, 58), (-90, 108), (-78, 166), (-50, 188), (0, 184), (44, 192), (66, 226), (84, 274), (112, 290), (134, 266), (132, 214), (110, 156), (92, 104), (90, 56), (100, 14), (100, -14), (84, -16), (66, 14), (46, 38), (29, 24)]
def guitar_art(color=AMB, burst=True):
    k9, k6, k4 = (f'stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' for w in (10, 6, 3.4)); b = ""
    b += P("M-22,-440 C-26,-462 -48,-470 -46,-496 C-42,-540 -28,-600 -6,-634 C8,-656 40,-660 52,-642 C62,-624 44,-606 38,-590 C30,-566 40,-520 34,-492 C30,-468 24,-462 22,-440 Z", "#DDA965", k9)
    for i in range(6): b += P(f"M{-58 + i * 7.4},{-486 - i * 28} h20", "none", k6) + f'<ellipse cx="{-66 + i * 7.4}" cy="{-486 - i * 28}" rx="10" ry="7.5" fill="{WH}" {k4}/>' + C(-20 + i * 7.6, -488 - i * 27, 5.4, "#CFC8BA", k4)
    b += P(spline(BODY), color, k9)
    if burst: b += f'<clipPath id="gb"><path d="{spline(BODY)}"/></clipPath><g clip-path="url(#gb)"><path d="{spline(BODY)}" fill="none" stroke="url(#htg)" stroke-width="112"/><path d="{spline(BODY)}" fill="none" stroke="url(#htd)" stroke-width="70"/><path d="{spline(BODY)}" fill="none" stroke="#3a2412" stroke-width="34" opacity=".82"/></g>' + P(spline(BODY), "none", k9)
    b += P(spline(GUARD), WH, k6) + "".join(C(x, y, 3, GRY, 'stroke="none"') for x, y in ((-100, -30), (-96, 60), (-70, 162), (110, 278), (84, 2), (100, 150)))
    b += P("M-29,62 L-22,-440 L22,-440 L29,62 Z", "#B07A3E", f'stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"')
    F = [205 - 648 * 2 ** (-n / 12) for n in range(1, 22)]
    b += "".join(f'<line x1="{-23.5 - i * .27:.1f}" y1="{y:.1f}" x2="{23.5 + i * .27:.1f}" y2="{y:.1f}" stroke="#EFE6D2" stroke-width="4.4"/>' for i, y in enumerate(F) if y < 58) + f'<rect x="-23" y="-447" width="46" height="9" fill="{WH}" {k4}/>'
    for n in (3, 5, 7, 9, 15, 17, 19): b += C(0, (F[n - 1] + F[n - 2]) / 2, 5, INK, 'stroke="none"')
    b += C(-11, (F[11] + F[10]) / 2, 5, INK, 'stroke="none"') + C(11, (F[11] + F[10]) / 2, 5, INK, 'stroke="none"')
    for y, a in ((84, 0), (124, 0), (166, -10)): b += f'<g transform="rotate({a} 0 {y})">' + R(-42, y - 9.5, 84, 19, PAPER, 9, k6) + "".join(C(-28.5 + i * 11.4, y, 3.3, INK, 'stroke="none"') for i in range(6)) + "</g>"
    b += R(-40, 198, 80, 40, "#CFC8BA", 5, k6) + "".join(Ln(-32 + i * 12.8, 200, -32 + i * 12.8, 224, k4) for i in range(6))
    b += "".join(C(x, y, 14, PAPER, k6) + C(x, y, 6, GRY, 'stroke="none"') for x, y in ((74, 172), (96, 212), (112, 254))) + P("M66,138 L92,126", "none", f'stroke="{INK}" stroke-width="8" stroke-linecap="round"') + C(66, 138, 5, PAPER, k4)
    b += "".join(f'<path d="M{-28.5 + i * 11.4:.1f},214 L{-17.5 + i * 7:.1f},-443 L{-20 + i * 7.6:.1f},{-488 - i * 27}" fill="none" stroke="{INK}" stroke-width="{2.6 - i * .22:.1f}"/>' for i in range(6))
    return b + P("M34,232 C86,244 104,190 96,96", "none", f'stroke="{INK}" stroke-width="9" stroke-linecap="round"') + P("M34,232 C86,244 104,190 96,96", "none", f'stroke="#CFC8BA" stroke-width="3.6" stroke-linecap="round"') + P("M112,322 L146,300", "none", f'stroke="{INK}" stroke-width="9" stroke-linecap="round"')
G["guitar"] = f'<g transform="translate(142 190) rotate(60) scale(.418)">{guitar_art()}</g>'
# --- магнітола
def _boom():
    b = P("M70,84 V46 q0,-12 12,-12 H318 q12,0 12,12 V84", "none", f'stroke="{INK}" stroke-width="11" stroke-linejoin="round"') + P("M70,84 V46 q0,-12 12,-12 H318 q12,0 12,12 V84", "none", f'stroke="{GRY}" stroke-width="4"')
    b += Ln(338, 78, 384, 8, s3) + C(384, 8, 3, INK, 'stroke="none"')
    b += R(22, 78, 356, 178, "#CFC8BA", 10) + R(22, 78, 356, 54, INK, 10) + R(40, 90, 214, 28, PAPER, 3, s2)
    b += "".join(Ln(48 + i * 8.2, 94 if i % 4 else 92, 48 + i * 8.2, 101 if i % 4 else 107, s2) for i in range(25)) + f'<rect x="131" y="91" width="3.4" height="26" fill="{AMB}"/>'
    b += "".join(R(268 + i * 25, 92, 18, 24, "#8f8779", 2, s2) for i in range(4))
    for x in (90, 310): b += C(x, 194, 53, "#5b544a") + C(x, 194, 53, "url(#ht)", 'stroke="none"') + C(x, 194, 38, GRY, s3) + C(x, 194, 17, INK, s3) + C(x - 5, 189, 5, GRY, 'stroke="none"')
    b += R(154, 146, 92, 60, INK, 5) + R(162, 153, 76, 40, PAPER, 3, s2) + C(184, 173, 9.5, INK, s2) + C(216, 173, 9.5, INK, s2) + C(184, 173, 3.5, PAPER, 'stroke="none"') + C(216, 173, 3.5, PAPER, 'stroke="none"') + R(192, 168, 16, 10, TEAL, 1, s2)
    b += "".join(R(155 + i * 15.4, 214, 13, 17, WH if i != 1 else AMB, 2, s2) for i in range(6))
    b += R(50, 256, 34, 8, INK, 2, 'stroke="none"') + R(316, 256, 34, 8, INK, 2, 'stroke="none"')
    return b
G["boombox"] = _boom()
# --- плівкова камера
def _cam():
    b = P("M48,104 q0,-14 14,-14 H142 L160,52 q3,-7 11,-7 H229 q8,0 11,7 L258,90 H338 q14,0 14,14 V246 q0,12 -12,12 H60 q-12,0 -12,-12 Z", "#CFC8BA")
    b += R(48, 122, 304, 92, "#3a342d", 0) + "".join(f'<circle cx="{58 + (i % 26) * 11.4 + (i // 26 % 2) * 5}" cy="{131 + (i // 26) * 11}" r="1.6" fill="#6a6155"/>' for i in range(26 * 8))
    b += R(72, 70, 48, 20, "#8f8779", 4, s3) + "".join(Ln(77 + i * 5.3, 72, 77 + i * 5.3, 88, s2) for i in range(8)) + R(282, 72, 40, 18, "#8f8779", 4, s3) + C(266, 82, 7, WH, s3) + R(182, 34, 36, 11, INK, 2, s2)
    b += C(200, 176, 82, INK) + C(200, 176, 70, "#4b443b", s3) + "".join(f'<line x1="200" y1="98" x2="200" y2="107" stroke="{GRY}" stroke-width="2.4" transform="rotate({i * 12} 200 176)"/>' for i in range(30))
    b += C(200, 176, 54, INK, s3) + C(200, 176, 42, TEAL, s3) + C(200, 176, 42, "url(#ht)", 'stroke="none"', 'opacity=".45"') + C(200, 176, 24, "#16343a", s2) + P("M172,160 a32,32 0 0 1 26,-18", "none", f'stroke="{WH}" stroke-width="7" stroke-linecap="round"') + C(214, 192, 5, WH, 'stroke="none"', 'opacity=".8"')
    b += P("M48,112 C20,108 10,140 16,190", "none", f'stroke="{INK}" stroke-width="7" stroke-linecap="round"') + P("M352,112 C382,108 390,140 384,190", "none", f'stroke="{INK}" stroke-width="7" stroke-linecap="round"')
    return b
G["camera"] = _cam()
# --- комп'ютер 8 біт
def _pc():
    b = R(92, 14, 216, 168, "#DCD3C0", 12) + R(110, 30, 180, 128, INK, 14) + R(120, 39, 160, 110, "#123b35", 12, s2)
    for i, t in enumerate(("10 PRINT \"HELLO\"", "20 FOR I=1 TO 10", "30 GOTO 10", "RUN", "Ok", "_")): b += f'<text x="132" y="{60 + i * 16}" font-family="Dot" font-size="13" fill="#8fe0a8">{t}</text>'
    b += R(270, 164, 22, 8, AMB, 2, s2) + R(158, 182, 84, 12, "#B9AF9C", 0, s3)
    b += R(40, 194, 320, 36, "#DCD3C0", 5) + R(222, 201, 58, 22, "#3a342d", 2, s2) + R(288, 201, 58, 22, "#3a342d", 2, s2) + Ln(228, 212, 274, 212, f'stroke="{PAPER}" stroke-width="2"') + Ln(294, 212, 340, 212, f'stroke="{PAPER}" stroke-width="2"') + C(58, 212, 5, TEAL, s2) + "".join(Ln(78 + i * 8, 203, 78 + i * 8, 221, s2) for i in range(14))
    b += P("M44,238 H356 L380,286 H20 Z", "#DCD3C0")
    for r in range(4):
        n, y, w = 15, 245 + r * 9.6, 300 + r * 14
        x0 = 200 - w / 2
        b += "".join(f'<rect x="{x0 + i * w / n + 1.4:.1f}" y="{y}" width="{w / n - 2.8:.1f}" height="7" rx="1.4" fill="{(AMB if (r, i) in ((0, 0), (0, 1)) else WH) if not (r == 3 and 3 < i < 10) else WH}" stroke="{INK}" stroke-width="1.2"/>' for i in range(n) if not (r == 3 and 3 < i < 10)) + (f'<rect x="{x0 + 4 * w / n + 1.4:.1f}" y="{y}" width="{6 * w / n - 2.8:.1f}" height="7" rx="1.4" fill="{WH}" stroke="{INK}" stroke-width="1.2"/>' if r == 3 else "")
    return b
G["pc"] = _pc()
# --- іграшковий робот зі сплаву
def _robo():
    b = P("M168,24 L150,4 M232,24 L250,4", "none", f'stroke="{INK}" stroke-width="8" stroke-linecap="round"') + R(164, 20, 72, 54, TEAL, 10) + R(174, 38, 52, 17, AMB, 4, s3) + R(182, 58, 36, 10, WH, 2, s2) + Ln(200, 58, 200, 68, s2)
    b += P("M124,84 H276 L262,166 H138 Z", INK) + P("M140,96 L196,112 L196,132 L146,122 Z", AMB, s3) + P("M260,96 L204,112 L204,132 L254,122 Z", AMB, s3) + R(182, 142, 36, 14, WH, 3, s3)
    for m in (1, -1):
        t = f'<g transform="translate(200 0) scale({m} 1)">'
        t += C(100, 106, 25, GRY) + R(84, 126, 34, 34, INK, 4) + R(78, 160, 46, 52, TEAL, 6) + R(78, 160, 46, 52, "url(#ht)", 6, 'stroke="none"', 'opacity=".25"') + R(82, 212, 38, 24, GRY, 8) + "".join(Ln(91 + i * 9, 214, 91 + i * 9, 230, s2) for i in range(3))
        t += R(12, 178, 38, 40, GRY, 3) + P("M8,216 H56 L62,278 H4 Z", TEAL) + P("M8,216 H56 L62,278 H4 Z", "url(#ht)", 'stroke="none"', 'opacity=".25"') + R(2, 272, 68, 20, INK, 4)
        b += t + "</g>"
    return b + R(146, 164, 108, 20, AMB, 4)
G["robot"] = _robo()
# --- система: програвач + блоки + колонки
def _compo():
    b = ""
    for x in (8, 292): b += R(x, 62, 100, 226, "#7a5a36", 4) + R(x + 9, 71, 82, 208, "#2b2621", 3, s3) + C(x + 50, 222, 38, "#4b443b", s3) + C(x + 50, 222, 27, "#5f574b", s2) + C(x + 50, 222, 11, GRY, s2) + C(x + 50, 142, 21, "#4b443b", s3) + C(x + 50, 142, 9, GRY, s2) + C(x + 50, 97, 11, "#4b443b", s3) + C(x + 50, 97, 4, GRY, s2)
    b += R(120, 60, 160, 42, "#DCD3C0", 4) + f'<ellipse cx="184" cy="62" rx="54" ry="15" fill="{INK}"/><ellipse cx="184" cy="60" rx="54" ry="14" fill="#3a342d" stroke="{INK}" stroke-width="2.4"/><ellipse cx="184" cy="60" rx="17" ry="4.6" fill="{AMB}" stroke="{INK}" stroke-width="1.6"/>' + P("M262,44 C258,56 240,56 222,58", "none", f'stroke="{INK}" stroke-width="4.6" stroke-linecap="round"') + C(263, 44, 6.5, GRY, s3) + C(136, 90, 4, AMB, s2)
    b += R(120, 106, 160, 54, "#CFC8BA", 3) + R(130, 114, 58, 36, PAPER, 2, s3) + R(194, 114, 58, 36, PAPER, 2, s3)
    for x, a in ((159, -28), (223, 18)): b += f'<path d="M{x - 20},{140} a24,24 0 0 1 40,0" fill="none" {s2}/><line x1="{x}" y1="146" x2="{x}" y2="122" {s3} transform="rotate({a} {x} 146)"/>'
    b += C(267, 124, 6, WH, s2) + C(267, 142, 6, WH, s2) + R(120, 164, 160, 54, "#CFC8BA", 3) + R(130, 172, 104, 17, "#123b35", 2, s2) + "".join(Ln(136 + i * 6.6, 175, 136 + i * 6.6, 181, 'stroke="#8fe0a8" stroke-width="1.4"') for i in range(15)) + C(258, 191, 17, WH, s3) + Ln(258, 191, 266, 179, s3) + "".join(C(140 + i * 18, 204, 5, WH, s2) for i in range(6))
    b += R(120, 222, 160, 66, "#CFC8BA", 3) + R(130, 230, 72, 48, INK, 3, s3) + C(152, 254, 10, PAPER, s2) + C(180, 254, 10, PAPER, s2) + "".join(R(212 + i * 11.5, 262, 9.5, 14, WH if i != 1 else AMB, 1, s2) for i in range(5)) + R(212, 232, 56, 20, PAPER, 1, s2) + "".join(Ln(217 + i * 6, 236, 217 + i * 6, 247 - (i % 3) * 2, s2) for i in range(8))
    return b
G["compo"] = _compo()
# --- плеєр з навушниками
def _walk():
    b = P("M104,150 C96,26 304,26 296,150", "none", f'stroke="{INK}" stroke-width="9"') + P("M104,150 C96,26 304,26 296,150", "none", f'stroke="{GRY}" stroke-width="3"')
    for x in (104, 296): b += f'<ellipse cx="{x}" cy="166" rx="25" ry="31" fill="{AMB}" {s5}/><ellipse cx="{x}" cy="166" rx="25" ry="31" fill="url(#ht2)"/><ellipse cx="{x}" cy="166" rx="9" ry="13" fill="{INK}"/>'
    b += P("M104,197 C104,250 134,268 152,262 M296,197 C296,238 268,246 254,232", "none", f'stroke="{INK}" stroke-width="3.4"')
    b += R(146, 100, 108, 176, TEAL, 9) + R(146, 100, 108, 30, "#CFC8BA", 9) + R(158, 142, 84, 98, "#1d4f52", 6, s3) + R(166, 152, 68, 46, PAPER, 4, s3) + C(184, 175, 9, INK, s2) + C(216, 175, 9, INK, s2) + C(184, 175, 3.4, PAPER, 'stroke="none"') + C(216, 175, 3.4, PAPER, 'stroke="none"') + R(170, 207, 60, 24, "#CFC8BA", 2, s2) + "".join(R(154 + i * 23, 250, 19, 15, WH if i != 3 else AMB, 2, s2) for i in range(4))
    return b
G["walkman"] = _walk()
# --- колонка 598
def _spk():
    b = R(104, 6, 192, 288, "#7a5a36", 4) + R(116, 18, 168, 264, "#2b2621", 3, s3)
    b += C(200, 206, 66, "#CFC8BA", s3) + C(200, 206, 58, INK, s3) + C(200, 206, 50, "#4b443b", s2) + C(200, 206, 21, "#6a6155", s3) + C(193, 199, 6, GRY, 'stroke="none"')
    b += C(166, 94, 35, "#CFC8BA", s3) + C(166, 94, 28, INK, s2) + C(166, 94, 17, "#6a6155", s2) + C(241, 72, 21, "#CFC8BA", s3) + C(241, 72, 11, AMB, s2) + R(222, 108, 42, 22, GRY, 2, s2) + C(233, 119, 5, INK, s2) + C(253, 119, 5, INK, s2)
    return b + "".join(C(200 + 62 * __import__("math").cos(a), 206 + 62 * __import__("math").sin(a), 2.2, INK, 'stroke="none"') for a in [i * .785 + .39 for i in range(8)])
G["speaker"] = _spk()
# --- мотоцикл (збоку, носом управо)
def _moto():
    import math
    b = ""
    for x in (84, 312):
        b += C(x, 214, 62, INK) + C(x, 214, 47, PAPER, s3) + "".join(f'<line x1="{x}" y1="214" x2="{x + 46 * math.cos(i * math.pi / 9):.1f}" y2="{214 + 46 * math.sin(i * math.pi / 9):.1f}" stroke="{INK}" stroke-width="1.3"/>' for i in range(18)) + C(x, 214, 20 if x > 200 else 15, "#CFC8BA", s3) + C(x, 214, 6, INK, 'stroke="none"')
    b += P("M84,214 L150,196 L206,214", "none", f'stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"')                                   # маятник
    b += P("M260,92 L312,214", "none", f'stroke="{INK}" stroke-width="15" stroke-linecap="round"') + P("M262,98 L312,214", "none", f'stroke="#CFC8BA" stroke-width="7" stroke-linecap="round"')   # вилка
    b += P("M150,120 L146,192 L212,232 L246,132", "none", f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"')                                                   # рама
    b += R(158, 184, 82, 44, "#8f8779", 10) + C(184, 206, 16, "#CFC8BA", s3) + C(222, 208, 11, "#CFC8BA", s3)                                                            # картер
    b += f'<g transform="rotate(10 208 158)">' + R(180, 128, 56, 58, "#CFC8BA", 4) + "".join(Ln(176, 134 + i * 7.6, 240, 134 + i * 7.6, s3) for i in range(7)) + R(184, 116, 48, 15, "#8f8779", 4, s3) + "</g>"
    b += R(150, 144, 26, 22, INK, 4, s3)
    b += P("M236,146 C262,160 246,222 214,238 L70,246 C60,247 58,236 68,234 L190,224", "none", f'stroke="{INK}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"') + P("M236,146 C262,160 246,222 214,238 L74,245", "none", f'stroke="#E8E0CE" stroke-width="6" stroke-linecap="round"')   # вихлоп
    b += P("M146,112 C152,80 176,66 210,68 C240,70 258,80 264,100 C254,118 226,124 196,124 C176,124 158,122 146,112 Z", TEAL) + P("M160,104 C176,92 226,88 252,98", "none", f'stroke="{PAPER}" stroke-width="7" stroke-linecap="round"') + C(214, 70, 8, GRY, s3)   # бак
    b += P("M40,112 C44,98 60,96 76,100 C100,106 126,98 150,102 C156,112 152,124 142,126 C110,130 78,126 46,124 Z", INK)                                              # сидіння
    b += P("M30,132 C40,120 56,122 66,126 L58,140 C48,138 40,138 32,142 Z", AMB, s3) + P("M96,126 L148,124 L142,166 L112,162 Z", TEAL) + P("M100,130 L84,206", "none", f'stroke="{INK}" stroke-width="9" stroke-linecap="round"') + P("M99,136 L88,190", "none", f'stroke="#CFC8BA" stroke-width="4" stroke-dasharray="3 4"')
    b += P("M256,92 C252,72 236,58 214,52", "none", f'stroke="{INK}" stroke-width="6.5" stroke-linecap="round"') + P("M226,56 L206,48", "none", f'stroke="{INK}" stroke-width="11" stroke-linecap="round"')
    b += C(286, 96, 23, "#CFC8BA") + P("M296,75 a23,23 0 0 1 0,42 Z", WH, s3) + C(262, 74, 11, INK, s3) + C(262, 74, 6, WH, s2) + P("M256,76 L244,38", "none", s3) + f'<ellipse cx="241" cy="34" rx="13" ry="8.5" fill="{GRY}" {s3} transform="rotate(-18 241 34)"/>'
    b += P("M262,166 C280,146 340,146 366,184", "none", f'stroke="{INK}" stroke-width="13" stroke-linecap="round"') + P("M262,166 C280,146 340,146 366,184", "none", f'stroke="#CFC8BA" stroke-width="6" stroke-linecap="round"')
    b += P("M22,168 C40,142 100,140 128,166", "none", f'stroke="{INK}" stroke-width="13" stroke-linecap="round"') + P("M22,168 C40,142 100,140 128,166", "none", f'stroke="#CFC8BA" stroke-width="6" stroke-linecap="round"')
    return b
G["moto"] = _moto()
# --- електронний годинник
def _watch():
    b = P("M154,4 H246 L252,78 H148 Z", "#3a342d") + P("M148,222 H252 L246,296 H154 Z", "#3a342d") + "".join(Ln(157, y, 243, y, f'stroke="#6a6155" stroke-width="3"') for y in (18, 34, 50, 246, 262, 278))
    b += P("M130,78 H270 L286,102 V198 L270,222 H130 L114,198 V102 Z", "#CFC8BA") + R(134, 98, 132, 104, INK, 8, s3) + R(144, 112, 112, 62, "#C9CDB1", 4, s3)
    b += f'<text x="200" y="167" font-family="Oswald" font-weight="600" font-size="36" text-anchor="middle" fill="{INK}" letter-spacing="1">10:08</text><text x="152" y="128" font-family="Oswald" font-weight="600" font-size="12" fill="{INK}" letter-spacing="1">SU  12-25</text><text x="200" y="192" font-family="Oswald" font-size="11" text-anchor="middle" fill="{AMB}">ALARM CHRONOGRAPH</text>'
    return b + "".join(R(x, y, 10, 20, GRY, 3, s3) for x in (106, 284) for y in (112, 168))
G["watch"] = _watch()
# --- касета
def _tape():
    b = R(40, 56, 320, 196, "#3a342d", 12) + R(62, 72, 276, 118, PAPER, 6, s3) + R(62, 72, 276, 26, AMB, 6, s3) + "".join(Ln(76, y, 324, y, s2) for y in (112, 126))
    b += R(122, 136, 156, 42, INK, 21, s3) + C(146, 157, 15, WH, s3) + C(254, 157, 15, WH, s3) + R(172, 143, 56, 28, "#6a6155", 2, s2) + "".join(f'<line x1="{x}" y1="143" x2="{x}" y2="149" stroke="{INK}" stroke-width="3" transform="rotate({i * 60} {x} 157)"/>' for x in (146, 254) for i in range(6))
    return b + f'<text x="78" y="91" font-family="Oswald" font-weight="700" font-size="17" fill="{INK}">A  60</text>' + P("M96,252 L108,206 H292 L304,252 Z", "#4b443b", s3) + "".join(C(x, 236, 5, PAPER, s2) for x in (134, 176, 224, 266))
G["tape"] = _tape()
# --- кишенькова LCD-гра
def _lcd():
    b = R(36, 62, 328, 178, TEAL, 26) + R(46, 72, 308, 158, "#CFC8BA", 20, s3) + R(116, 88, 168, 116, INK, 8, s3) + R(126, 98, 148, 96, "#C9CDB1", 3, s2)
    b += f'<text x="134" y="116" font-family="Oswald" font-weight="700" font-size="15" fill="{INK}">0128</text>' + P("M126,176 H274", "none", s3) + P("M150,176 V150 H176 V176 M224,176 V138 H250 V176", "none", s2)
    b += C(200, 140, 7, INK, s2) + P("M200,147 V163 M200,163 L190,175 M200,163 L211,175 M200,151 L186,146 M200,151 L214,158", "none", f'stroke="{INK}" stroke-width="5" stroke-linecap="round"') + "".join(R(x, y, 9, 9, INK, 1, 'stroke="none"') for x, y in ((160, 124), (236, 118), (182, 112)))
    for x in (80, 320): b += C(x, 176, 23, AMB, s5) + C(x, 172, 15, "#F0BE6A", 'stroke="none"')
    return b + "".join(R(64, 92 + i * 17, 32, 10, INK, 5, 'stroke="none"') for i in range(3)) + "".join(R(304, 92 + i * 17, 32, 10, INK, 5, 'stroke="none"') for i in range(3)) + f'<text x="200" y="223" font-family="Oswald" font-weight="600" font-size="13" text-anchor="middle" fill="{INK}" letter-spacing="3">GAME &amp; CLOCK</text>'
G["lcd"] = _lcd()
def svg(name, x=0, y=0, k=1.0, extra=""): return f'<g transform="translate({x} {y}) scale({k})" {extra}>{G[name]}</g>'
if __name__ == "__main__":
    from web import shot, close
    N = list(G); W, H = 4 * 430, ((len(N) + 3) // 4) * 340
    shot(f'<svg width="1500" height="760" viewBox="0 0 1500 760" style="background:{PAPER}">{DEFS}<g transform="translate(560 400) rotate(66) scale(1.02)">{guitar_art()}</g></svg>', 1500, 760, "../brand/_work/guitar.png")
    shot(f'<svg width="{W}" height="{H}" style="background:{PAPER}">{DEFS}' + "".join(svg(n, 15 + i % 4 * 430, 20 + i // 4 * 340) for i, n in enumerate(N)) + "</svg>", W, H, "../brand/_work/goods.png"); close()
