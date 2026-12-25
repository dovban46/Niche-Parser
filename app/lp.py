"""Гітара типу LP у стилі друкованого каталогу (одиниця = 1 мм, мензура 628 мм). Це малюнок, а не фото моделі: у відео підпис 「イメージ」.
   art(color, burst, cut=False) → SVG-фрагмент; центр грифа x=0, поріжок y=-423, бридж y=205."""
from goods import INK, PAPER, P2, AMB, TEAL, GRY, WH, spline, C, P, R, Ln
L = [(-28, -46), (-62, -63), (-102, -52), (-128, -12), (-132, 38), (-117, 90), (-116, 132), (-132, 178), (-156, 230), (-166, 288), (-150, 344), (-102, 386), (-40, 399)]
Rr = [(40, 399), (102, 386), (150, 344), (166, 288), (156, 230), (132, 178), (116, 132), (117, 92), (127, 48), (131, 12), (125, -16), (111, -27), (94, -14), (74, 16), (52, 38), (29, 46)]
BODY = L + Rr
GUARD = "M34,40 C52,40 66,30 78,16 C90,2 98,10 98,28 L96,120 C94,150 84,176 66,186 C58,190 50,186 50,176 L50,92 L34,92 Z"
def art(color=AMB, burst=True, guard=True, logo="", uid="lp"):
    k9, k6, k4 = (f'stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' for w in (10, 6, 3.4)); b = ""
    # голова 3+3
    b += P("M-22,-420 C-24,-438 -40,-446 -42,-466 L-46,-566 C-47,-588 -34,-596 -18,-590 C-8,-586 -4,-580 0,-580 C4,-580 8,-586 18,-590 C34,-596 47,-588 46,-566 L42,-466 C40,-446 24,-438 22,-420 Z", INK, k9)
    for i in range(3):
        y = -462 - i * 40
        for s in (-1, 1): b += P(f"M{s * 44},{y} h{s * 17}", "none", k6) + f'<ellipse cx="{s * 68}" cy="{y}" rx="11" ry="8.5" fill="{PAPER}" {k4}/>' + C(s * 26, y, 6, "#CFC8BA", k4)
    if logo: b += f'<text x="0" y="-556" text-anchor="middle" font-family="Yusei" font-size="26" fill="{PAPER}">{logo}</text>'
    b += P(spline(BODY), color, k9)
    if burst: b += f'<clipPath id="{uid}b"><path d="{spline(BODY)}"/></clipPath><g clip-path="url(#{uid}b)"><path d="{spline(BODY)}" fill="none" stroke="url(#htg)" stroke-width="112"/><path d="{spline(BODY)}" fill="none" stroke="url(#htd)" stroke-width="70"/><path d="{spline(BODY)}" fill="none" stroke="{INK}" stroke-width="26" opacity=".92"/></g>'
    b += P(spline(BODY), "none", k9)
    if guard: b += P(GUARD, PAPER, k6)
    b += P("M-28,46 L-21.5,-422 L21.5,-422 L28,46 Z", "#6B4327", f'stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"')
    F = [205 - 628 * 2 ** (-n / 12) for n in range(1, 23)]
    b += "".join(f'<line x1="{-22.5 - i * .25:.1f}" y1="{y:.1f}" x2="{22.5 + i * .25:.1f}" y2="{y:.1f}" stroke="#D9CDB4" stroke-width="4"/>' for i, y in enumerate(F) if y < 44) + f'<rect x="-22" y="-427" width="44" height="9" fill="{WH}" {k4}/>'
    for n in (3, 5, 7, 9, 12, 15, 17, 19):
        y0, y1 = F[n - 2] + 5, F[n - 1] - 5; b += f'<path d="M-15,{y0:.1f} L15,{y0:.1f} L11,{y1:.1f} L-11,{y1:.1f} Z" fill="{PAPER}"/>'
    for y in (76, 160): b += R(-45, y - 24, 90, 48, PAPER, 4, k6) + R(-36, y - 18, 72, 36, "#CFC8BA", 5, k4) + "".join(C(-26 + i * 10.4, y - 8, 2.8, INK, 'stroke="none"') for i in range(6))
    b += R(-42, 198, 84, 14, "#CFC8BA", 6, k6) + C(-42, 205, 7, GRY, k4) + C(42, 205, 7, GRY, k4) + R(-48, 240, 96, 17, "#CFC8BA", 8, k6) + C(-48, 248, 8.5, GRY, k4) + C(48, 248, 8.5, GRY, k4)
    b += "".join(C(x, y, 15, INK, k6) + C(x, y, 8, AMB, 'stroke="none"') for x, y in ((84, 272), (122, 250), (100, 326), (138, 304)))
    b += C(-84, 4, 19, PAPER, k6) + C(-84, 4, 6, INK, 'stroke="none"') + P("M-84,4 L-78,-10", "none", f'stroke="{INK}" stroke-width="8" stroke-linecap="round"')
    b += "".join(f'<path d="M{-26 + i * 10.4:.1f},246 L{-26 + i * 10.4:.1f},205 L{-16.5 + i * 6.6:.1f},-420 L{(-26 if i < 3 else 26)},{-462 - (i if i < 3 else 5 - i) * 40}" fill="none" stroke="{INK}" stroke-width="{2.7 - i * .24:.1f}"/>' for i in range(6))
    return b
if __name__ == "__main__":
    import web, goods
    from goods import DEFS
    svg = lambda inner, x, y, r, s: f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{inner}</g>'
    H = f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="760" viewBox="0 0 1500 760" style="background:{PAPER}">{DEFS}' + svg(art(uid="a"), 230, 440, 0, .68) + svg(art("#D9B25A", False, uid="b"), 620, 440, 0, .68) + svg(art("#3a332c", False, uid="c"), 1000, 440, 0, .68) + svg(goods.guitar_art(), 1330, 450, 0, .66) + "</svg>"
    web.shot(H, 1500, 760, "../brand/_work/lp_test.png"); web.close()
