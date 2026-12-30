# -*- coding: utf-8 -*-
"""「舞」屏幕画面模拟器：与固件 / 网页同构的骨骼 FK + 相机 + 透视 + 3D 面片渲染。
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
FOCL = 560.0
CAM_PIVOT_Y = -10.0
PI = 3.14159265
NP, NF, ND = DD.NP, DD.NF, DD.ND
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
MAXV, MAXF = 1200, 800
MV, MF = [], []
gScale, gYShift = 1.0, 0.0
camYaw = camPitch = 0.0
camZoom = 1.0

def shade_col(col, f):
    r, g, b = unpack(col)
    return (min(31, int(r * f)) << 11) | (min(63, int(g * f)) << 5) | min(31, int(b * f))

def cam_apply(v):
    y = v[1] - CAM_PIVOT_Y
    cy, sy = math.cos(camYaw), math.sin(camYaw)
    X, Z = v[0] * cy + v[2] * sy, -v[0] * sy + v[2] * cy
    cp, sp = math.cos(camPitch), math.sin(camPitch)
    Y2, Z2 = y * cp - Z * sp, y * sp + Z * cp
    return (X, Y2 + CAM_PIVOT_Y, Z2)

def mv(x, y, z):
    if len(MV) >= MAXV: return len(MV) - 1
    v = cam_apply((x * gScale, y * gScale + gYShift, z * gScale))
    MV.append(v)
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
            wrap = .5 + .5 * d
            lit = .24 + .84 * wrap
            if d < 0: lit *= .90
            lit += .10 * (wrap ** 8)
        cc = shade_col(col, lit)
        xs, ys = [], []
        for i in range(n):
            p = MV[v[i]]
            s = max(.50, min(1.55, FOCL / (FOCL + p[2])))
            xs.append(int(STAGE_CX + p[0] * s))
            ys.append(int(STAGE_CY + p[1] * s))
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
gHeadYaw = gHeadPitch = gHeadRoll = 0.0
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

def addLimb(a, b, w, d, col, N=8):
    dir = vn(vs(b, a))
    ref = (0, -1, 0) if abs(dir[1]) < .9 else (0, 0, -1)
    u = vm(vn(vc(dir, ref)), w/2)
    v = vm(vn(vc(dir, u)), d/2)
    lo, hi = [], []
    for i in range(N):
        ang = 2*PI*i/N
        c = va(vm(u, math.cos(ang)), vm(v, math.sin(ang)))
        lo.append(mw(va(a, c))); hi.append(mw(va(b, c)))
    ca, cb = mw(a), mw(b)
    for i in range(N):
        j = (i+1) % N
        mf(lo[i], lo[j], hi[j], hi[i], col)
        mf(lo[i], lo[j], ca, -1, col)
        mf(hi[j], hi[i], cb, -1, col)

def addBall(c, R):
    NU, NV = 12, 8
    g = []
    for j in range(NV+1):
        th = PI*j/NV; rr = R*math.sin(th); yy = -R*math.cos(th)
        g.append([mw(va(c, (rr*math.cos(2*PI*i/NU), yy, rr*math.sin(2*PI*i/NU)))) for i in range(NU)])
    for j in range(NV):
        for i in range(NU):
            seam = (i == 3 or i == 9 or j == 4)
            mf(g[j][i], g[j][(i+1) % NU], g[j+1][(i+1) % NU], g[j+1][i],
               PAL['ballLine'] if seam else (PAL['ballH'] if j < 2 else PAL['ball']))

# ---------------- 姿势采样 ----------------
def sample_pose(dance, phase):
    f = phase * NF
    i0 = int(f) % NF
    a = f - math.floor(f)
    ease = DD.EASE_ID[dance]
    if ease == 0:
        q = max(0.0, min(1.0, (a - .55) / .45)); a = q*q*(3-2*q)
    elif ease == 2:
        a = a*a*(3-2*a)
    p = []
    for k in range(NP):
        if ease == 1:
            im, i1, i2 = (i0-1) % NF, (i0+1) % NF, (i0+2) % NF
            p0, pm = DD.POSES[dance][i0][k], DD.POSES[dance][im][k]
            p1, p2 = DD.POSES[dance][i1][k], DD.POSES[dance][i2][k]
            t, t2, t3 = a, a*a, a*a*a
            p.append(.5*(2*p0 + (-pm+p1)*t + (2*pm-5*p0+4*p1-p2)*t2 + (-pm+3*p0-3*p1+p2)*t3))
        else:
            p.append(DD.POSES[dance][i0][k]*(1-a) + DD.POSES[dance][(i0+1) % NF][k]*a)
    s = DD.SEC[dance]
    if s > 0:
        w = 2*PI*phase
        p[I['ty']] += s*.9*math.sin(2*w)
        p[I['roll']] += s*1.4*math.sin(w+.7)
        p[I['headRoll']] += s*1.2*math.sin(2*w+.4)
        p[I['armLZ']] += s*1.6*math.sin(2*w+1.1)
        p[I['armRZ']] -= s*1.6*math.sin(2*w+1.1)
    return p

# ---------------- 3D 小人 ----------------
def draw_figure(dance, phase):
    global gScale, gYShift, gYaw, gPitch, gRoll, gTx, gTy, gTz
    global gHeadYaw, gHeadPitch, gHeadRoll, gHeadC, camYaw, camPitch, camZoom
    p = sample_pose(dance, phase)
    camYaw, camPitch, camZoom = rad(DD.CAM[dance][0]), rad(DD.CAM[dance][1]), DD.CAM[dance][2]
    gYaw, gPitch, gRoll = rad(p[I['yaw']]), rad(p[I['pitch']]), rad(p[I['roll']])
    gTx, gTy, gTz = p[I['tx']], p[I['ty']], p[I['tz']]
    gHeadYaw, gHeadPitch, gHeadRoll = rad(p[I['headYaw']]), rad(p[I['headPitch']]), rad(p[I['headRoll']])
    hip = (0, 0, 0); neck = (0, -SK['torso'], 0)
    gHeadC = (0, -SK['torso']-SK['neck']-SK['headH']/2, 0)
    chest = (0, -SK['torso']*.52, 0)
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
    gScale, gYShift = FIG_SCALE * camZoom, 0.0
    MV.clear(); MF.clear()

    addLimb(RW(hip), RW(chest), SK['torsoW'], SK['torsoD'], PAL['overall'])
    addLimb(RW(chest), RW(neck), SK['torsoW'], SK['torsoD'], PAL['top'])
    addLimb(RW(va(neck, (0,-1,0))), RW(va(neck, (0,-SK['neck'],0))), 7, 6, PAL['skin'])
    zf = -SK['torsoD']/2 - .45
    mf(mwR((-8, -SK['torso']*.52, zf)), mwR((8, -SK['torso']*.52, zf)),
       mwR((8, -SK['torso']+8, zf)), mwR((-8, -SK['torso']+8, zf)), PAL['overallH'])
    mf(mwR((-8.4, -SK['torso']+8, zf-.2)), mwR((8.4, -SK['torso']+8, zf-.2)),
       mwR((8.4, -SK['torso']+10, zf-.2)), mwR((-8.4, -SK['torso']+10, zf-.2)), PAL['strap'])
    # 银色项链
    zn = -SK['torsoD']/2 - .8
    n0, n1 = mwR((-6.5, -SK['torso']+2, zn)), mwR((-5.2, -SK['torso']+3.2, zn))
    n2, n3 = mwR((0, -SK['torso']+9.5, zn-.4)), mwR((5.2, -SK['torso']+3.2, zn))
    n4 = mwR((6.5, -SK['torso']+2, zn))
    mf(n0, n1, n2, -1, PAL['silver']); mf(n2, n3, n4, -1, PAL['silver'])
    mf(mwR((-1.5, -SK['torso']+9, zn-.8)), mwR((1.5, -SK['torso']+9, zn-.8)),
       mwR((0, -SK['torso']+13, zn-.8)), -1, PAL['silverH'])
    # 白背带 + 银扣
    for s in (-1, 1):
        x1, x2, zb = s*8.0, s*6.0, -SK['torsoD']/2 - 1.0
        mf(mwR((x1-2.4, -SK['torso']+2, zb)), mwR((x1+2.4, -SK['torso']+2, zb)),
           mwR((x2+2.4, -SK['torso']*.52, zb)), mwR((x2-2.4, -SK['torso']*.52, zb)), PAL['strap'])
        mf(mwR((x2-2.8, -SK['torso']*.52+1, zb-.2)), mwR((x2+2.8, -SK['torso']*.52+1, zb-.2)),
           mwR((x2+2.8, -SK['torso']*.52+4, zb-.2)), mwR((x2-2.8, -SK['torso']*.52+4, zb-.2)), PAL['buckle'])
    # 四肢
    addLimb(RW(shL), RW(elL), SK['boxW'], SK['boxD'], PAL['topH'])
    addLimb(RW(elL), RW(wrL), SK['boxW']*.88, SK['boxD']*.88, PAL['skin'])
    addLimb(RW(shR), RW(elR), SK['boxW'], SK['boxD'], PAL['topH'])
    addLimb(RW(elR), RW(wrR), SK['boxW']*.88, SK['boxD']*.88, PAL['skin'])
    addLimb(RW(hipL), RW(knL), SK['boxW']*1.12, SK['boxD']*1.05, PAL['overall'])
    addLimb(RW(knL), RW(anL), SK['boxW']*.98, SK['boxD']*.95, PAL['overall'])
    addLimb(RW(hipR), RW(knR), SK['boxW']*1.12, SK['boxD']*1.05, PAL['overall'])
    addLimb(RW(knR), RW(anR), SK['boxW']*.98, SK['boxD']*.95, PAL['overall'])
    addLimb(RW(anL), RW(toeL), SK['boxW']*.95, 5, PAL['shoe'], 6)
    addLimb(RW(anR), RW(toeR), SK['boxW']*.95, 5, PAL['shoe'], 6)
    addLimb(RW(va(anL, (0,-2.5,0))), RW(va(anL, (0,.5,0))), SK['boxW']*.9, 5.2, PAL['sock'], 6)
    addLimb(RW(va(anR, (0,-2.5,0))), RW(va(anR, (0,.5,0))), SK['boxW']*.9, 5.2, PAL['sock'], 6)
    addLimb(RW(wrL), RW(hdL), 6, 4, PAL['skin'], 6)
    addLimb(RW(wrR), RW(hdR), 6, 4, PAL['skin'], 6)
    def fingers(e, dir):
        perp = vn(vc(dir, (0,-1,0)))
        if sum(t*t for t in perp) < .001: perp = (1,0,0)
        for k in (-1,0,1):
            s2 = va(e, vm(perp, k*2.2))
            mf(mwR(va(s2, vm(perp,-.7))), mwR(va(s2, vm(perp,.7))),
               mwR(va(va(s2, vm(perp,.7)), vm(dir,5))),
               mwR(va(va(s2, vm(perp,-.7)), vm(dir,5))), PAL['skin'])
    if p[I['handL']] > .5: fingers(hdL, rX(armLf, -rad(8)))
    if p[I['handR']] > .5 and p[I['handR']] < 3.5: fingers(hdR, rX(armRf, -rad(8)))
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
    # 银灰中分发
    N = 10; yTop = gHeadC[1]-SK['headH']/2-SK['hairH']; yBot = gHeadC[1]-SK['headH']/2+1
    top, bot = [], []
    for i in range(N):
        a2 = 2*PI*i/N; ca, sa = math.cos(a2), math.sin(a2)
        top.append(mwH((SK['hairR']*.72*ca, yTop+1.5*(1-sa*sa), SK['hairR']*.72*sa)))
        bot.append(mwH((SK['hairR']*ca, yBot, SK['hairR']*sa)))
    for i in range(N):
        j = (i+1) % N
        mf(bot[i], bot[j], top[j], top[i], PAL['hairH'] if i % 3 == 0 else PAL['hair'])
    ctr = mwH((0, yTop-.5, 0))
    for i in range(N): mf(top[i], top[(i+1) % N], ctr, -1, PAL['hairH'])
    zf2 = -SK['headD']/2 - .4
    for s in (-1, 1):
        mf(mwH((0, yBot-1, zf2)), mwH((s*7.5, yBot+.5, zf2)),
           mwH((s*6, yBot+6.5, zf2+.6)), mwH((s*.8, yBot+3.5, zf2+.3)),
           PAL['hairH'] if s < 0 else PAL['hair'])
        mf(mwH((s*SK['hairR'], yBot+1, 0)), mwH((s*(SK['hairR']-1), yBot+7, -2)),
           mwH((s*(SK['hairR']-2), yBot+7, 2)), -1, PAL['hairD'])
    # 篮球（角色空间绝对球心）
    addBall(RW((p[I['ballX']], p[I['ballY']], p[I['ballZ']])), SK['ballR'])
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
    for d in range(ND):
        for f in range(NF):
            im = render(d, f / NF)
            im.save(os.path.join(OUT, "screen-%s-f%d.png" % (EN[d].lower().replace(" ", "-"), f)))
        print(EN[d], NF, "frames")
    print("total", 1 + ND * NF, "png")

if __name__ == "__main__":
    main()
