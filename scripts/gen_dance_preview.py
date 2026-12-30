# -*- coding: utf-8 -*-
"""「舞」屏幕画面模拟器：与固件 / 网页同构的骨骼 FK + 3D 面片渲染。
直接 import dance_data.py（单一数据源），输出 assets/screen-*.png，供界面图与说明文档引用。
"""
import os, re, math
from PIL import Image
import dance_data as DD

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)
W = H = 240
STAGE_CX = STAGE_CY = 120
FIG_SCALE = 1.20
PI = 3.14159265
NP, NF = DD.NP, DD.NF
I = DD.IDX
SK = DD.SKEL

# ---------------- 颜色 / 字模 ----------------
def rgb565(r, g, b): return (r << 11) | (g << 5) | b
PAL = {k: rgb565(*v) for k, v in DD.PAL.items()}

def unpack(c): return ((c >> 11) & 31, (c >> 5) & 63, c & 31)
def rgb565_to_888(c):
    r, g, b = unpack(c)
    return (r * 255 // 31, g * 255 // 63, b * 255 // 31)

src = open(os.path.join(ROOT, "Dance", "font_ascii.h"), encoding="utf-8").read()
ASCII_CHARS = re.search(r'ASCII_CHARS\[\] = "([^"]+)"', src).group(1)
rows = re.search(r'ASCII_BITS\[\d+\]\[7\] = \{(.*?)\};', src, re.S).group(1)
ASCII_BITS = [[int(v, 16) for v in m.split(",")]
              for m in re.findall(r'\{([^}]+)\}', rows)]

# ---------------- 帧缓冲 ----------------
class FB:
    def __init__(self): self.b = [0] * (W * H)
    def px(self, x, y, c):
        if 0 <= x < W and 0 <= y < H: self.b[y * W + x] = c
    def hl(self, x0, x1, y, c):
        if y < 0 or y >= H: return
        for x in range(max(0, x0), min(W - 1, x1) + 1): self.b[y * W + x] = c
    def text5(self, x, y, s, c, sc=1):
        for ch in s:
            g = ASCII_CHARS.find(ch)
            if g >= 0:
                for r in range(7):
                    for col in range(5):
                        if ASCII_BITS[g][r] & (1 << (4 - col)):
                            for sy in range(sc):
                                for sx in range(sc):
                                    self.px(x + col * sc + sx, y + r * sc + sy, c)
            x += 6 * sc
        return x
    def en_center(self, y, s, c, sc=1):
        return self.text5(STAGE_CX - len(s) * 6 * sc // 2, y, s, c, sc)
    def png(self):
        im = Image.new("RGB", (W, H)); im.putdata([rgb565_to_888(c) for c in self.b]); return im

fb = FB()
MAXV, MAXF = 640, 400
MV, MF = [], []
gScale, gYShift = 1.0, 0.0

def shade_col(col, f):
    r, g, b = unpack(col)
    return (min(31, int(r * f)) << 11) | (min(63, int(g * f)) << 5) | min(31, int(b * f))

def mv(x, y, z):
    if len(MV) >= MAXV: return len(MV) - 1
    MV.append((x * gScale, y * gScale + gYShift, z * gScale))
    return len(MV) - 1

def mf(a, b, c, d, col):
    if len(MF) >= MAXF: return
    MF.append(([a, b, c, d], 3 if d < 0 else 4, col,
               (MV[a][2] + MV[b][2] + MV[c][2]) / 3.0))

def fill_poly(xs, ys, n, c):
    y0, y1 = max(0, min(ys[:n])), min(H - 1, max(ys[:n]))
    for y in range(y0, y1 + 1):
        xi = []
        for i in range(n):
            j = (i + 1) % n
            ya, yb = ys[i], ys[j]
            if (ya <= y < yb) or (yb <= y < ya):
                xi.append(xs[i] + (y - ya) / (yb - ya) * (xs[j] - xs[i]))
        xi.sort()
        for k in range(0, len(xi) - 1, 2): fb.hl(int(xi[k]), int(xi[k + 1]), y, c)

def render_mesh():
    LX, LY, LZ = -0.42, -0.55, 0.72
    order = sorted(range(len(MF)), key=lambda i: -MF[i][3])
    for q in order:
        v, n, col, _ = MF[q]
        a, b, c = MV[v[0]], MV[v[1]], MV[v[2]]
        ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
        nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
        ln = math.sqrt(nx*nx + ny*ny + nz*nz)
        lit = 0.42
        if ln > 0.0001:
            d = (nx*LX + ny*LY + nz*LZ) / ln
            lit = 0.30 + 0.70 * abs(d)
            if d < 0: lit *= 0.82
        cc = shade_col(col, lit)
        xs, ys = [], []
        for i in range(n):
            p = MV[v[i]]
            s = max(0.45, 1.0 - p[2] * 0.0016)
            xs.append(int(STAGE_CX + p[0] * s))
            ys.append(int(STAGE_CY + (p[1] - 0.60 * p[2]) * s))
        fill_poly(xs, ys, n, cc)
    MV.clear(); MF.clear()

# ---------------- 向量工具（与固件/网页同构） ----------------
def va(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vs(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vm(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def vc(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def vn(a):
    l = math.sqrt(sum(t*t for t in a))
    return vm(a, 1/l) if l > 1e-5 else (0, 1, 0)
def rY(v, a):
    c, s = math.cos(a), math.sin(a); return (v[0]*c+v[2]*s, v[1], -v[0]*s+v[2]*c)
def rX(v, a):
    c, s = math.cos(a), math.sin(a); return (v[0], v[1]*c-v[2]*s, v[1]*s+v[2]*c)
def rZ(v, a):
    c, s = math.cos(a), math.sin(a); return (v[0]*c-v[1]*s, v[0]*s+v[1]*c, v[2])
def rad(d): return d * PI / 180.0
def limbDir(az, ax):
    a, b = rad(ax), rad(az)
    return (-math.sin(b)*math.cos(a), math.cos(b)*math.cos(a), math.sin(a))

gYaw = gPitch = gRoll = gTx = gTy = gTz = 0.0
gHeadYaw = gHeadPitch = gHeadRoll = gHatTilt = 0.0
gHeadC = (0, 0, 0)

def RW(v):
    v = rY(v, gYaw); v = rX(v, gPitch); v = rZ(v, gRoll)
    return (v[0]+gTx, v[1]+gTy, v[2]+gTz)
def RH(v):
    d = vs(v, gHeadC)
    d = rY(d, gHeadYaw); d = rX(d, gHeadPitch); d = rZ(d, gHeadRoll)
    return va(gHeadC, d)
def mw(v): return mv(v[0], v[1], v[2])
def mwR(v): return mw(RW(v))
def mwH(v): return mw(RW(RH(v)))

def addBox(a, b, w, d, col):
    dir = vn(vs(b, a))
    ref = (0, -1, 0) if abs(dir[1]) < 0.9 else (0, 0, -1)
    u = vm(vn(vc(dir, ref)), w/2)
    v = vm(vn(vc(dir, u)), d/2)
    q = [mw(va(va(a, u), v)), mw(va(vs(a, u), v)),
         mw(vs(vs(a, u), v)), mw(vs(va(a, u), v)),
         mw(va(va(b, u), v)), mw(va(vs(b, u), v)),
         mw(vs(vs(b, u), v)), mw(vs(va(b, u), v))]
    mf(q[0], q[1], q[2], q[3], col); mf(q[4], q[7], q[6], q[5], col)
    mf(q[0], q[3], q[7], q[4], col); mf(q[1], q[5], q[6], q[2], col)
    mf(q[0], q[4], q[5], q[1], col); mf(q[3], q[2], q[6], q[7], col)

# ---------------- 姿势采样 ----------------
def sample_pose(dance, phase):
    f = phase * NF
    i0 = int(f) % NF; i1 = (i0 + 1) % NF; a = f - math.floor(f)
    if dance == 0:
        q = max(0.0, min(1.0, (a - 0.55) / 0.45)); a = q*q*(3-2*q)
    return [DD.POSES[dance][i0][k]*(1-a) + DD.POSES[dance][i1][k]*a for k in range(NP)]

# ---------------- 3D 小人 ----------------
def draw_figure(dance, phase):
    global gScale, gYShift, gYaw, gPitch, gRoll, gTx, gTy, gTz
    global gHeadYaw, gHeadPitch, gHeadRoll, gHatTilt, gHeadC
    p = sample_pose(dance, phase)
    gYaw, gPitch, gRoll = rad(p[I['yaw']]), rad(p[I['pitch']]), rad(p[I['roll']])
    gTx, gTy, gTz = p[I['tx']], p[I['ty']], p[I['tz']]
    gHeadYaw, gHeadPitch, gHeadRoll = rad(p[I['headYaw']]), rad(p[I['headPitch']]), rad(p[I['headRoll']])
    gHatTilt = rad(p[I['hatTilt']])
    hip = (0, 0, 0); neck = (0, -SK['torso'], 0)
    gHeadC = (0, -SK['torso']-SK['neck']-SK['headH']/2, 0)
    shL = va(neck, (-SK['shoulderW'], 2-p[I['shrugL']]*6, 0))
    shR = va(neck, (SK['shoulderW'], 2-p[I['shrugR']]*6, 0))
    hipL, hipR = (-SK['hipW'], 0, 0), (SK['hipW'], 0, 0)
    armLu, armRu = limbDir(p[I['armLZ']], p[I['armLX']]), limbDir(p[I['armRZ']], p[I['armRX']])
    armLf, armRf = rX(armLu, -rad(p[I['elbL']])), rX(armRu, -rad(p[I['elbR']]))
    elL, elR = va(shL, vm(armLu, SK['upperArm'])), va(shR, vm(armRu, SK['upperArm']))
    wrL, wrR = va(elL, vm(armLf, SK['foreArm'])), va(elR, vm(armRf, SK['foreArm']))
    hdL = va(wrL, vm(rX(armLf, -rad(8)), SK['handL']))
    hdR = va(wrR, vm(rX(armRf, -rad(8)), SK['handL']))
    legLu, legRu = limbDir(p[I['legLZ']], p[I['legLX']]), limbDir(p[I['legRZ']], p[I['legRX']])
    legLf, legRf = rX(legLu, rad(p[I['kneeL']])), rX(legRu, rad(p[I['kneeR']]))
    knL, knR = va(hipL, vm(legLu, SK['thigh'])), va(hipR, vm(legRu, SK['thigh']))
    anL, anR = va(knL, vm(legLf, SK['shin'])), va(knR, vm(legRf, SK['shin']))
    ftL, ftR = rX((0, 0, -1), rad(p[I['ankleL']])), rX((0, 0, -1), rad(p[I['ankleR']]))
    toeL, toeR = va(anL, vm(ftL, SK['foot'])), va(anR, vm(ftR, SK['foot']))
    gScale, gYShift = FIG_SCALE, 0.0
    MV.clear(); MF.clear()

    addBox(RW(hip), RW(neck), SK['torsoW'], SK['torsoD'], PAL['suit'])
    addBox(RW(va(neck, (0,-1,0))), RW(va(neck, (0,-SK['neck'],0))), 7, 6, PAL['skin'])
    zf = -SK['torsoD']/2 - 0.35
    c0, c1 = (0, -SK['torso']+3, zf), (0, -SK['torso']+18, zf)
    mf(mwR(va(c0, (-5,0,0))), mwR(va(c0, (5,0,0))),
       mwR(va(c1, (3,0,0))), mwR(va(c1, (-3,0,0))), PAL['shirt'])
    mf(mwR(va(c0, (-1.6,1,-.3))), mwR(va(c0, (1.6,1,-.3))),
       mwR(va(c1, (1.1,4,-.3))), mwR(va(c1, (-1.1,4,-.3))), PAL['tie'])
    for s in (-1, 1):
        mf(mwR((s*1.8, -SK['torso']+2, zf-.2)), mwR((s*8.5, -SK['torso']+10, zf-.2)),
           mwR((s*4, -SK['torso']+22, zf-.2)), -1, PAL['lapel'])
    addBox(RW(shL), RW(elL), SK['boxW'], SK['boxD'], PAL['suit'])
    addBox(RW(elL), RW(wrL), SK['boxW']*.88, SK['boxD']*.88, PAL['suit'])
    addBox(RW(shR), RW(elR), SK['boxW'], SK['boxD'], PAL['suit'])
    addBox(RW(elR), RW(wrR), SK['boxW']*.88, SK['boxD']*.88, PAL['suit'])
    addBox(RW(hipL), RW(knL), SK['boxW']*1.05, SK['boxD'], PAL['pants'])
    addBox(RW(knL), RW(anL), SK['boxW']*.92, SK['boxD']*.92, PAL['pants'])
    addBox(RW(hipR), RW(knR), SK['boxW']*1.05, SK['boxD'], PAL['pants'])
    addBox(RW(knR), RW(anR), SK['boxW']*.92, SK['boxD']*.92, PAL['pants'])
    addBox(RW(anL), RW(toeL), SK['boxW']*.95, 5, PAL['shoe'])
    addBox(RW(anR), RW(toeR), SK['boxW']*.95, 5, PAL['shoe'])
    addBox(RW(va(anL, (0,-2.5,0))), RW(va(anL, (0,.5,0))), SK['boxW']*.9, 5.2, PAL['sock'])
    addBox(RW(va(anR, (0,-2.5,0))), RW(va(anR, (0,.5,0))), SK['boxW']*.9, 5.2, PAL['sock'])
    addBox(RW(wrL), RW(hdL), 6, 4, PAL['skin'])
    addBox(RW(wrR), RW(hdR), 6, 4, PAL['glove'])
    def fingers(e, dir, col):
        perp = vn(vc(dir, (0,-1,0)))
        if sum(t*t for t in perp) < .001: perp = (1,0,0)
        for k in (-1,0,1):
            s2 = va(e, vm(perp, k*2.2))
            mf(mwR(va(s2, vm(perp,-.7))), mwR(va(s2, vm(perp,.7))),
               mwR(va(va(s2, vm(perp,.7)), vm(dir,5))),
               mwR(va(va(s2, vm(perp,-.7)), vm(dir,5))), col)
    if p[I['handL']] > .5: fingers(hdL, rX(armLf, -rad(8)), PAL['skin'])
    if p[I['handR']] > .5 and p[I['handR']] < 1.5: fingers(hdR, rX(armRf, -rad(8)), PAL['glove'])
    # 头
    ha, hb = va(gHeadC, (0,SK['headH']/2,0)), va(gHeadC, (0,-SK['headH']/2,0))
    hdir = vn(vs(hb, ha))
    hu = vm(vn(vc(hdir, (0,0,-1))), SK['headW']/2)
    hv = vm(vn(vc(hdir, hu)), SK['headD']/2)
    o = [va(va(ha,hu),hv), va(vs(ha,hu),hv), vs(vs(ha,hu),hv), vs(va(ha,hu),hv),
         va(va(hb,hu),hv), va(vs(hb,hu),hv), vs(vs(hb,hu),hv), vs(va(hb,hu),hv)]
    qh = [mwH(t) for t in o]
    mf(qh[0],qh[1],qh[2],qh[3],PAL['skinD']); mf(qh[4],qh[7],qh[6],qh[5],PAL['skin'])
    mf(qh[0],qh[3],qh[7],qh[4],PAL['skin']); mf(qh[1],qh[5],qh[6],qh[2],PAL['skin'])
    mf(qh[0],qh[4],qh[5],qh[1],PAL['skin']); mf(qh[3],qh[2],qh[6],qh[7],PAL['skin'])
    # 黑 fedora
    N = 12; yBrim = gHeadC[1] - SK['headH']/2 - 3.0
    bo, bi, cb, ct = [], [], [], []
    for i in range(N):
        a2 = 2*PI*i/N; ca, sa = math.cos(a2), math.sin(a2)
        yb = yBrim + ((-.8 if sa > 0 else 1.4)*.6)
        bo.append(mwH((SK['brimR']*ca, yb, SK['brimR']*sa)))
        bi.append(mwH((SK['crownR']*ca, yb, SK['crownR']*sa)))
        cb.append(mwH((SK['crownR']*ca, yb-.6, SK['crownR']*sa)))
        pinch = .86 if (sa < -.3 and abs(ca) > .4) else 1.0
        ct.append(mwH((SK['crownR']*.88*ca*pinch, yb-SK['crownH'], SK['crownR']*.88*sa)))
    for i in range(N):
        j = (i+1)%N
        mf(bo[i],bo[j],bi[j],bi[i],PAL['hat']); mf(bi[i],bi[j],bo[j],bo[i],PAL['hatD'])
        mf(cb[i],cb[j],ct[j],ct[i],PAL['hat']); mf(bo[i],bi[i],bi[j],bo[j],PAL['hatD'])
    ctr = mwH((0, yBrim-SK['crownH']+2, 0))
    for i in range(N): mf(ct[i], ct[(i+1)%N], ctr, -1, PAL['hatH'])
    for i in range(N):
        j = (i+1)%N; a2 = 2*PI*i/N; ca, sa = math.cos(a2), math.sin(a2)
        yb = yBrim + ((-.8 if sa > 0 else 1.4)*.6); aj = 2*PI*j/N
        mf(mwH((SK['crownR']*1.01*ca, yb-.6, SK['crownR']*1.01*sa)),
           mwH((SK['crownR']*1.01*math.cos(aj), yb-.6, SK['crownR']*1.01*math.sin(aj))),
           mwH((SK['crownR']*1.01*math.cos(aj), yb-.6-SK['hatBandH'], SK['crownR']*1.01*math.sin(aj))),
           mwH((SK['crownR']*1.01*ca, yb-.6-SK['hatBandH'], SK['crownR']*1.01*sa)), PAL['band'])
    render_mesh()
    gScale = 1.0

# ---------------- 渲染一帧 ----------------
EN = [d["en"] for d in DD.DANCES]
def render(dance, phase):
    fb.b = [0] * (W * H)
    draw_figure(dance, phase)
    fb.en_center(224, EN[dance], PAL['dim'], 1)
    return fb.png()

def main():
    render(0, 0.0).save(os.path.join(OUT, "screen-idle.png"))
    print("screen-idle.png")
    for d in range(5):
        for f in range(NF):
            im = render(d, f / NF)
            im.save(os.path.join(OUT, "screen-%s-f%d.png" % (EN[d].lower().replace(" ", "-"), f)))
        print(EN[d], NF, "frames")
    print("total", 1 + 5 * NF, "png")

if __name__ == "__main__":
    main()
