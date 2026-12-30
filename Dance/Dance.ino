/*
 * 舞 · 3D 舞者 (Dance / Prism Dancer)
 * ESP32-S3-N16R8 + ST7789 240x240（BL 接 3V3，无触摸）
 *
 * 深蓝西装 + 黑色 fedora 礼帽的 3D 小人，纯黑背景（分棱镜里即透明），除舞者与
 * 底部一行极小舞步名外不画任何光晕 / 地面 / HUD / 背景色。
 * 手机连热点 Dance -> http://192.168.4.1 ：选《Thriller》/《Moonwalk》/ 马步前移 /
 * Wave 电流 /《Dangerous》即循环播放；板子与手机 canvas 用同一套骨骼关键帧、同一
 * 相位复算，画面严格一致；手机额外给出各舞步的标准要领与权威出处。
 *
 * 动作依据（详见 dance_data.py 与说明文档）：CNN Thriller 40 周年专题、
 * dancesensei/Howcast Moonwalk 四阶段、KnowTheSteps Side Glide + Howcast heel-toe、
 * udansa/book118 Wave 8 拍关节链、Howcast Dangerous 教学与 1993 AMA 首演。
 *
 * 成像约定：一次反射式分棱镜 = 水平（左右）镜像，默认 flip=1 对整帧水平镜像补偿；
 * 帧缓冲内是标准小端 RGB565，推屏前 frameOut() 统一 __builtin_bswap16 转大端
 * （与既有项目 BSWAP16 一致；少了会整帧偏色成彩虹油膜色）。
 */
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include <esp_heap_caps.h>
#include <WiFi.h>
#include <WebServer.h>
#include <math.h>
#include "config.h"
#include "types.h"
#include "font_ascii.h"
#include "dance_data.h"
#include "web.h"

Adafruit_ST7789 tft(&SPI, TFT_CS, TFT_DC, TFT_RST);
WebServer server(80);

#define FB_SIZE ((size_t)TFT_W * TFT_H)
#define PI_F 3.14159265f
#define MAXV 640
#define MAXF 400

static uint16_t* fb = nullptr;
static uint16_t* pushBuf = nullptr;

static const char* const DANCE_EN[5] = {"THRILLER", "MOONWALK", "HORSE GLIDE", "WAVE", "DANGEROUS"};

static DanceState D;
static uint8_t  flipMode   = 1;      // 1 = 水平镜像（一次反射式分棱镜）
static uint8_t  prismWarp  = 100;
static int8_t   prismShift = 0;
static uint32_t fpsMs = 0;
static int fpsCount = 0, fpsValue = 0;
static char notice[20] = "";
static uint32_t noticeMs = 0;
static inline void setNotice(const char* s) { snprintf(notice, sizeof(notice), "%s", s); noticeMs = millis(); }

// ---------------- 基础绘制 ----------------
static inline void px(uint16_t* b, int x, int y, uint16_t c) {
  if ((unsigned)x < TFT_W && (unsigned)y < TFT_H) b[y * TFT_W + x] = c;
}
static void hline(uint16_t* b, int x0, int x1, int y, uint16_t c) {
  if (y < 0 || y >= TFT_H) return;
  if (x0 < 0) x0 = 0;
  if (x1 >= TFT_W) x1 = TFT_W - 1;
  for (int x = x0; x <= x1; x++) b[y * TFT_W + x] = c;
}
static void fillrect(uint16_t* b, int x0, int y0, int x1, int y1, uint16_t c) {
  if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0;
  if (x1 >= TFT_W) x1 = TFT_W - 1; if (y1 >= TFT_H) y1 = TFT_H - 1;
  for (int y = y0; y <= y1; y++) hline(b, x0, x1, y, c);
}
static int glyphIdx(char c) {
  for (int i = 0; i < (int)sizeof(ASCII_CHARS) - 1; i++) if (ASCII_CHARS[i] == c) return i;
  return -1;
}
static void text5(uint16_t* b, int x, int y, const char* s, uint16_t c, int sc = 1) {
  for (const char* p = s; *p; p++) {
    int g = glyphIdx(*p);
    if (g >= 0)
      for (int r = 0; r < 7; r++) for (int col = 0; col < 5; col++)
        if (ASCII_BITS[g][r] & (1 << (4 - col)))
          for (int sy = 0; sy < sc; sy++) for (int sx = 0; sx < sc; sx++)
            px(b, x + col * sc + sx, y + r * sc + sy, c);
    x += 6 * sc;
  }
}
static void enCenter(uint16_t* b, int y, const char* s, uint16_t c, int sc = 1) {
  text5(b, STAGE_CX - (int)strlen(s) * 6 * sc / 2, y, s, c, sc);
}

// ---------------- 轻量 3D 面片引擎（与「卜」同构） ----------------
static V3   MV[MAXV];
static Face MF[MAXF];
static int  nv = 0, nf = 0;
static float gScale = 1.0f;
static float gYShift = 0.0f;
static const ObjX IDENT = {1, 0, 1, 0, 1, 0, 0, 0, 0};   // xf 恒等变换

static inline V3 xf(const ObjX& o, float x, float y, float z) {
  float X = x * o.cy + z * o.sy, Z = -x * o.sy + z * o.cy, Y = y;
  float Y2 = Y * o.cp - Z * o.sp, Z2 = Y * o.sp + Z * o.cp;
  float X3 = X * o.cr - Y2 * o.sr, Y3 = X * o.sr + Y2 * o.cr;
  return {X3 + o.tx, Y3 + o.ty, Z2 + o.tz};
}
static inline int mv(const ObjX& o, float x, float y, float z) {
  if (nv >= MAXV) return nv - 1;
  MV[nv] = xf(o, x * gScale, y * gScale, z * gScale);
  MV[nv].y += gYShift;
  return nv++;
}
static inline void mf(int a, int b, int c, int d, uint16_t col) {
  if (nf >= MAXF) return;
  Face& f = MF[nf++];
  f.v[0] = a; f.v[1] = b; f.v[2] = c; f.v[3] = d;
  f.n = d < 0 ? 3 : 4;
  f.col = col;
  f.depth = (MV[a].z + MV[b].z + MV[c].z) / 3.0f;
}
static uint16_t shadeCol(uint16_t col, float f) {
  int r = (col >> 11) & 31, g = (col >> 5) & 63, b = col & 31;
  r = min(31, (int)(r * f)); g = min(63, (int)(g * f)); b = min(31, (int)(b * f));
  return (uint16_t)((r << 11) | (g << 5) | b);
}
static void fillPoly(const int* xs, const int* ys, int n, uint16_t c) {
  int y0 = 1000, y1 = -1000;
  for (int i = 0; i < n; i++) { if (ys[i] < y0) y0 = ys[i]; if (ys[i] > y1) y1 = ys[i]; }
  if (y0 < 0) y0 = 0; if (y1 >= TFT_H) y1 = TFT_H - 1;
  for (int y = y0; y <= y1; y++) {
    float xi[8]; int cnt = 0;
    for (int i = 0; i < n; i++) {
      int j = (i + 1) % n, ya = ys[i], yb = ys[j];
      if ((ya <= y && yb > y) || (yb <= y && ya > y)) {
        float t = (float)(y - ya) / (float)(yb - ya);
        if (cnt < 8) xi[cnt++] = xs[i] + t * (xs[j] - xs[i]);
      }
    }
    for (int a = 0; a < cnt; a++) for (int b = a + 1; b < cnt; b++)
      if (xi[b] < xi[a]) { float q = xi[a]; xi[a] = xi[b]; xi[b] = q; }
    for (int k = 0; k + 1 < cnt; k += 2)
      hline(fb, (int)xi[k], (int)xi[k + 1], y, c);
  }
}
static uint16_t order[MAXF];
static void renderMesh() {
  const float LX = -0.42f, LY = -0.55f, LZ = 0.72f;
  for (int i = 0; i < nf; i++) order[i] = i;
  for (int i = 1; i < nf; i++) {
    uint16_t key = order[i]; int j = i;
    while (j > 0 && MF[order[j - 1]].depth < MF[key].depth) { order[j] = order[j - 1]; j--; }
    order[j] = key;
  }
  for (int q = 0; q < nf; q++) {
    const Face& f = MF[order[q]];
    const V3& a = MV[f.v[0]]; const V3& b = MV[f.v[1]]; const V3& c = MV[f.v[2]];
    float ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z;
    float vx = c.x - a.x, vy = c.y - a.y, vz = c.z - a.z;
    float nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    float len = sqrtf(nx * nx + ny * ny + nz * nz);
    float lit = 0.42f;
    if (len > 0.0001f) {
      float d = (nx * LX + ny * LY + nz * LZ) / len;
      lit = 0.30f + 0.70f * fabsf(d);
      if (d < 0) lit *= 0.82f;
    }
    uint16_t col = shadeCol(f.col, lit);
    int xs[4], ys[4];
    for (int i = 0; i < f.n; i++) {
      const V3& v = MV[f.v[i]];
      float s = 1.0f - v.z * 0.0016f;
      if (s < 0.45f) s = 0.45f;
      xs[i] = (int)(STAGE_CX + v.x * s);
      ys[i] = (int)(STAGE_CY + (v.y - 0.60f * v.z) * s);
    }
    fillPoly(xs, ys, f.n, col);
  }
  nv = 0; nf = 0;
}

// ---------------- 向量工具 ----------------
static inline V3 vadd(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V3 vsub(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V3 vmul(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static inline V3 vcross(V3 a, V3 b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
static inline V3 vnorm(V3 a) {
  float l = sqrtf(a.x * a.x + a.y * a.y + a.z * a.z);
  return l > 0.00001f ? vmul(a, 1.0f / l) : V3{0, 1, 0};
}
static inline V3 rotY(V3 v, float a) {
  float c = cosf(a), s = sinf(a); return {v.x * c + v.z * s, v.y, -v.x * s + v.z * c};
}
static inline V3 rotX(V3 v, float a) {
  float c = cosf(a), s = sinf(a); return {v.x, v.y * c - v.z * s, v.y * s + v.z * c};
}
static inline V3 rotZ(V3 v, float a) {
  float c = cosf(a), s = sinf(a); return {v.x * c - v.y * s, v.x * s + v.y * c, v.z};
}
static inline float radf(float d) { return d * PI_F / 180.0f; }

// 肢体方向：默认 (0,1,0) 向下，先绕 X（ax 前后摆，负=朝观众前伸），再绕 Z（az 侧摆，正=向角色左）
static inline V3 limbDir(float az, float ax) {
  float a = radf(ax), b = radf(az);
  return {-sinf(b) * cosf(a), cosf(b) * cosf(a), sinf(a)};
}

// ---------------- 整体 / 头部变换 ----------------
static float gYaw, gPitch, gRoll, gTx, gTy, gTz;
static float gHeadYaw, gHeadPitch, gHeadRoll, gHatTilt;
static V3 gHeadC;

static inline V3 RW(V3 v) {                 // 角色空间 -> 世界（不含 gScale）
  v = rotY(v, gYaw); v = rotX(v, gPitch); v = rotZ(v, gRoll);
  return {v.x + gTx, v.y + gTy, v.z + gTz};
}
static inline V3 RH(V3 v) {                 // 头部局部旋转（绕头中心）
  V3 d = vsub(v, gHeadC);
  d = rotY(d, gHeadYaw); d = rotX(d, gHeadPitch); d = rotZ(d, gHeadRoll);
  return vadd(gHeadC, d);
}
static inline int mw(V3 v) { return mv(IDENT, v.x, v.y, v.z); }
static inline int mwR(V3 v) { return mw(RW(v)); }
static inline int mwH(V3 v) { return mw(RW(RH(v))); }

// 一段肢体 = 沿 a->b 的棱柱（8 顶点 / 6 面），朗伯光照自动产生明暗面
static void addBox(V3 a, V3 b, float w, float d, uint16_t col) {
  V3 dir = vnorm(vsub(b, a));
  V3 ref = fabsf(dir.y) < 0.9f ? V3{0, -1, 0} : V3{0, 0, -1};
  V3 u = vmul(vnorm(vcross(dir, ref)), w / 2.0f);
  V3 v = vmul(vnorm(vcross(dir, u)), d / 2.0f);
  int q[8];
  q[0] = mw(vadd(vadd(a, u), v)); q[1] = mw(vadd(vsub(a, u), v));
  q[2] = mw(vsub(vsub(a, u), v)); q[3] = mw(vsub(vadd(a, u), v));
  q[4] = mw(vadd(vadd(b, u), v)); q[5] = mw(vadd(vsub(b, u), v));
  q[6] = mw(vsub(vsub(b, u), v)); q[7] = mw(vsub(vadd(b, u), v));
  mf(q[0], q[1], q[2], q[3], col);
  mf(q[4], q[7], q[6], q[5], col);
  mf(q[0], q[3], q[7], q[4], col);
  mf(q[1], q[5], q[6], q[2], col);
  mf(q[0], q[4], q[5], q[1], col);
  mf(q[3], q[2], q[6], q[7], col);
}

// ---------------- 姿势采样（三端同构） ----------------
// Thriller 用「定格式急停」插值（每拍前 55% 保持、后 45% 快速过渡），其余线性平滑。
static void samplePose(int dance, float phase, float* p) {
  float f = phase * NF;
  int i0 = (int)f % NF; if (i0 < 0) i0 += NF;
  int i1 = (i0 + 1) % NF;
  float a = f - floorf(f);
  if (dance == 0) {
    float q = (a - 0.55f) / 0.45f;
    if (q < 0) q = 0; if (q > 1) q = 1;
    a = q * q * (3.0f - 2.0f * q);
  }
  for (int k = 0; k < NP; k++)
    p[k] = POSES[dance][i0][k] * (1.0f - a) + POSES[dance][i1][k] * a;
}

// ---------------- 3D 小人（深蓝西装 + 黑 fedora 礼帽） ----------------
static void drawFigure(int dance, float phase) {
  float p[NP];
  samplePose(dance, phase, p);
  gYaw = radf(p[P_YAW]); gPitch = radf(p[P_PITCH]); gRoll = radf(p[P_ROLL]);
  gTx = p[P_TX]; gTy = p[P_TY]; gTz = p[P_TZ];
  gHeadYaw = radf(p[P_HEADYAW]); gHeadPitch = radf(p[P_HEADPITCH]);
  gHeadRoll = radf(p[P_HEADROLL]); gHatTilt = radf(p[P_HATTILT]);

  V3 hip{0, 0, 0};
  V3 neck{0, -SK_TORSO, 0};
  gHeadC = {0, -SK_TORSO - SK_NECK - SK_HEADH / 2.0f, 0};
  V3 shL{-SK_SHOULDERW, 2.0f - p[P_SHRUGL] * 6.0f, 0};
  shL = vadd(neck, shL);
  V3 shR{SK_SHOULDERW, 2.0f - p[P_SHRUGR] * 6.0f, 0};
  shR = vadd(neck, shR);
  V3 hipL{-SK_HIPW, 0, 0}, hipR{SK_HIPW, 0, 0};

  V3 armLu = limbDir(p[P_ARMLZ], p[P_ARMLX]);
  V3 armRu = limbDir(p[P_ARMRZ], p[P_ARMRX]);
  V3 armLf = rotX(armLu, -radf(p[P_ELBL]));
  V3 armRf = rotX(armRu, -radf(p[P_ELBR]));
  V3 elL = vadd(shL, vmul(armLu, SK_UPPERARM));
  V3 elR = vadd(shR, vmul(armRu, SK_UPPERARM));
  V3 wrL = vadd(elL, vmul(armLf, SK_FOREARM));
  V3 wrR = vadd(elR, vmul(armRf, SK_FOREARM));
  V3 hdL = vadd(wrL, vmul(rotX(armLf, -radf(8)), SK_HANDL));
  V3 hdR = vadd(wrR, vmul(rotX(armRf, -radf(8)), SK_HANDL));

  V3 legLu = limbDir(p[P_LEGLZ], p[P_LEGLX]);
  V3 legRu = limbDir(p[P_LEGRZ], p[P_LEGRX]);
  V3 legLf = rotX(legLu, radf(p[P_KNEEL]));
  V3 legRf = rotX(legRu, radf(p[P_KNEER]));
  V3 knL = vadd(hipL, vmul(legLu, SK_THIGH));
  V3 knR = vadd(hipR, vmul(legRu, SK_THIGH));
  V3 anL = vadd(knL, vmul(legLf, SK_SHIN));
  V3 anR = vadd(knR, vmul(legRf, SK_SHIN));
  V3 ftL = rotX(V3{0, 0, -1}, radf(p[P_ANKLEL]));
  V3 ftR = rotX(V3{0, 0, -1}, radf(p[P_ANKLER]));
  V3 toeL = vadd(anL, vmul(ftL, SK_FOOT));
  V3 toeR = vadd(anR, vmul(ftR, SK_FOOT));

  gScale = FIG_SCALE; gYShift = 0;
  nv = 0; nf = 0;

  // 躯干（深蓝西装）与颈
  addBox(RW(hip), RW(neck), SK_TORSOW, SK_TORSOD, C_SUIT);
  addBox(RW(vadd(neck, V3{0, -1, 0})), RW(vadd(neck, V3{0, -SK_NECK, 0})), 7.0f, 6.0f, C_SKIN);

  // 白衬衫 V 片 + 黑领带 + 两条翻领（贴在躯干前面 -Z）
  {
    float zf = -SK_TORSOD / 2.0f - 0.35f;
    V3 c0{0, -SK_TORSO + 3.0f, zf}, c1{0, -SK_TORSO + 18.0f, zf};
    int a0 = mwR(vadd(c0, V3{-5.0f, 0, 0})), a1 = mwR(vadd(c0, V3{5.0f, 0, 0})),
        a2 = mwR(vadd(c1, V3{3.0f, 0, 0})), a3 = mwR(vadd(c1, V3{-3.0f, 0, 0}));
    mf(a0, a1, a2, a3, C_SHIRT);
    int t0 = mwR(vadd(c0, V3{-1.6f, 1.0f, -0.3f})), t1 = mwR(vadd(c0, V3{1.6f, 1.0f, -0.3f})),
        t2 = mwR(vadd(c1, V3{1.1f, 4.0f, -0.3f})), t3 = mwR(vadd(c1, V3{-1.1f, 4.0f, -0.3f}));
    mf(t0, t1, t2, t3, C_TIE);
    for (int s = -1; s <= 1; s += 2) {
      int l0 = mwR(V3{s * 1.8f, -SK_TORSO + 2.0f, zf - 0.2f});
      int l1 = mwR(V3{s * 8.5f, -SK_TORSO + 10.0f, zf - 0.2f});
      int l2 = mwR(V3{s * 4.0f, -SK_TORSO + 22.0f, zf - 0.2f});
      mf(l0, l1, l2, -1, C_LAPEL);
    }
  }

  // 四肢
  addBox(RW(shL), RW(elL), SK_BOXW, SK_BOXD, C_SUIT);
  addBox(RW(elL), RW(wrL), SK_BOXW * 0.88f, SK_BOXD * 0.88f, C_SUIT);
  addBox(RW(shR), RW(elR), SK_BOXW, SK_BOXD, C_SUIT);
  addBox(RW(elR), RW(wrR), SK_BOXW * 0.88f, SK_BOXD * 0.88f, C_SUIT);
  addBox(RW(hipL), RW(knL), SK_BOXW * 1.05f, SK_BOXD, C_PANTS);
  addBox(RW(knL), RW(anL), SK_BOXW * 0.92f, SK_BOXD * 0.92f, C_PANTS);
  addBox(RW(hipR), RW(knR), SK_BOXW * 1.05f, SK_BOXD, C_PANTS);
  addBox(RW(knR), RW(anR), SK_BOXW * 0.92f, SK_BOXD * 0.92f, C_PANTS);
  addBox(RW(anL), RW(toeL), SK_BOXW * 0.95f, 5.0f, C_SHOE);
  addBox(RW(anR), RW(toeR), SK_BOXW * 0.95f, 5.0f, C_SHOE);
  // 白袜亮点
  addBox(RW(vadd(anL, V3{0, -2.5f, 0})), RW(vadd(anL, V3{0, 0.5f, 0})), SK_BOXW * 0.9f, 5.2f, C_SOCK);
  addBox(RW(vadd(anR, V3{0, -2.5f, 0})), RW(vadd(anR, V3{0, 0.5f, 0})), SK_BOXW * 0.9f, 5.2f, C_SOCK);

  // 手：右手单只白手套（Billie Jean 标志）；爪状/指向时加指片
  uint16_t hcL = C_SKIN, hcR = C_GLOVE;
  addBox(RW(wrL), RW(hdL), 6.0f, 4.0f, hcL);
  addBox(RW(wrR), RW(hdR), 6.0f, 4.0f, hcR);
  auto fingers = [&](V3 e, V3 dir, uint16_t col) {
    V3 perp = vnorm(vcross(dir, V3{0, -1, 0}));
    if (perp.x * perp.x + perp.y * perp.y + perp.z * perp.z < 0.001f) perp = V3{1, 0, 0};
    for (int k = -1; k <= 1; k++) {
      V3 s = vadd(e, vmul(perp, k * 2.2f));
      int f0 = mwR(vadd(s, vmul(perp, -0.7f)));
      int f1 = mwR(vadd(s, vmul(perp, 0.7f)));
      int f2 = mwR(vadd(vadd(s, vmul(perp, 0.7f)), vmul(dir, 5.0f)));
      int f3 = mwR(vadd(vadd(s, vmul(perp, -0.7f)), vmul(dir, 5.0f)));
      mf(f0, f1, f2, f3, col);
    }
  };
  if (p[P_HANDL] > 0.5f) fingers(hdL, rotX(armLf, -radf(8)), hcL);
  if (p[P_HANDR] > 0.5f && p[P_HANDR] < 1.5f) fingers(hdR, rotX(armRf, -radf(8)), hcR);

  // 头（肤色块，随头旋转）
  {
    V3 a = vadd(gHeadC, V3{0, SK_HEADH / 2.0f, 0});
    V3 b = vadd(gHeadC, V3{0, -SK_HEADH / 2.0f, 0});
    V3 dir = vnorm(vsub(b, a));
    V3 u = vmul(vnorm(vcross(dir, V3{0, 0, -1})), SK_HEADW / 2.0f);
    V3 v = vmul(vnorm(vcross(dir, u)), SK_HEADD / 2.0f);
    V3 o[8];
    o[0] = vadd(vadd(a, u), v); o[1] = vadd(vsub(a, u), v);
    o[2] = vsub(vsub(a, u), v); o[3] = vsub(vadd(a, u), v);
    o[4] = vadd(vadd(b, u), v); o[5] = vadd(vsub(b, u), v);
    o[6] = vsub(vsub(b, u), v); o[7] = vsub(vadd(b, u), v);
    int q[8]; for (int i = 0; i < 8; i++) q[i] = mwH(o[i]);
    mf(q[0], q[1], q[2], q[3], C_SKIND);
    mf(q[4], q[7], q[6], q[5], C_SKIN);
    mf(q[0], q[3], q[7], q[4], C_SKIN);
    mf(q[1], q[5], q[6], q[2], C_SKIN);
    mf(q[0], q[4], q[5], q[1], C_SKIN);
    mf(q[3], q[2], q[6], q[7], C_SKIN);
  }

  // 黑色 fedora：宽帽檐（前压后翘）+ 中央凹槽水滴帽冠前部 pinch + grosgrain 帽带
  {
    const int N = 12;
    float yBrim = gHeadC.y - SK_HEADH / 2.0f - 3.0f;
    int bo[N], bi[N], cb[N], ct[N];
    for (int i = 0; i < N; i++) {
      float a = 2.0f * PI_F * i / N, ca = cosf(a), sa = sinf(a);
      float yb = yBrim + (sa > 0 ? -0.8f : 1.4f) * 0.6f;   // 前檐下压 / 后檐上翘
      bo[i] = mwH(V3{SK_BRIMR * ca, yb, SK_BRIMR * sa});
      bi[i] = mwH(V3{SK_CROWNR * ca, yb, SK_CROWNR * sa});
      cb[i] = mwH(V3{SK_CROWNR * ca, yb - 0.6f, SK_CROWNR * sa});
      float pinch = (sa < -0.3f && fabsf(ca) > 0.4f) ? 0.86f : 1.0f;   // 前部两侧 pinch
      ct[i] = mwH(V3{SK_CROWNR * 0.88f * ca * pinch, yb - SK_CROWNH, SK_CROWNR * 0.88f * sa});
    }
    for (int i = 0; i < N; i++) {
      int j = (i + 1) % N;
      mf(bo[i], bo[j], bi[j], bi[i], C_HAT);          // 帽檐上
      mf(bi[i], bi[j], bo[j], bo[i], C_HATD);         // 帽檐下
      mf(cb[i], cb[j], ct[j], ct[i], C_HAT);          // 帽冠侧
      mf(bo[i], bi[i], bi[j], bo[j], C_HATD);         // 外缘厚度（近似）
    }
    // 中央凹槽顶（水滴/C-crown）：顶面中心略低
    int ctr = mwH(V3{0, yBrim - SK_CROWNH + 2.0f, 0});
    for (int i = 0; i < N; i++) mf(ct[i], ct[(i + 1) % N], ctr, -1, C_HATH);
    // 帽带（grosgrain，左侧蝴蝶结）
    for (int i = 0; i < N; i++) {
      int j = (i + 1) % N;
      float a = 2.0f * PI_F * i / N, ca = cosf(a), sa = sinf(a);
      float yb = yBrim + (sa > 0 ? -0.8f : 1.4f) * 0.6f;
      int b0 = mwH(V3{SK_CROWNR * 1.01f * ca, yb - 0.6f, SK_CROWNR * 1.01f * sa});
      int b1 = mwH(V3{SK_CROWNR * 1.01f * cosf(2.0f * PI_F * j / N), yb - 0.6f,
                      SK_CROWNR * 1.01f * sinf(2.0f * PI_F * j / N)});
      int b2 = mwH(V3{SK_CROWNR * 1.01f * cosf(2.0f * PI_F * j / N), yb - 0.6f - SK_HATBANDH,
                      SK_CROWNR * 1.01f * sinf(2.0f * PI_F * j / N)});
      int b3 = mwH(V3{SK_CROWNR * 1.01f * ca, yb - 0.6f - SK_HATBANDH, SK_CROWNR * 1.01f * sa});
      mf(b0, b1, b2, b3, C_BAND);
    }
  }

  renderMesh();
  gScale = 1.0f;
}

// ---------------- 画面（纯黑背景，只有舞者 + 底部一行极小舞步名） ----------------
static void render(uint32_t ms) {
  memset(fb, 0, FB_SIZE * sizeof(uint16_t));
  if (D.playing) {
    uint32_t per = DANCE_PERIOD_MS[D.dance];
    float phase = (float)((ms - D.startMs) % per) / (float)per;
    drawFigure(D.dance, phase);
  } else {
    drawFigure(D.dance, 0.0f);     // 待机：中立定格
  }
  enCenter(fb, 224, DANCE_EN[D.dance], C_DIM, 1);
  if (notice[0] && ms - noticeMs < 1200) enCenter(fb, 12, notice, C_AMBER, 1);
}

// ---------------- 分棱镜成像补偿 ----------------
static uint8_t xLut[TFT_W];
static int16_t yLut[TFT_H];
static uint16_t* frameOut() {
  bool mx = (flipMode == 1 || flipMode == 2);
  bool my = (flipMode == 2 || flipMode == 3);
  for (int x = 0; x < TFT_W; x++) xLut[x] = mx ? (TFT_W - 1 - x) : x;
  const int Cc = (TFT_H - 1) / 2;
  for (int y = 0; y < TFT_H; y++) {
    int s = my ? (TFT_H - 1 - y) : y;
    long v = Cc + (long)(s - Cc) * 100L / prismWarp - prismShift;
    yLut[y] = (v < 0 || v >= TFT_H) ? -1 : (int16_t)v;
  }
  for (int y = 0; y < TFT_H; y++) {
    uint16_t* d = pushBuf + y * TFT_W;
    int sy = yLut[y];
    if (sy < 0) { memset(d, 0, TFT_W * sizeof(uint16_t)); continue; }
    const uint16_t* s = fb + sy * TFT_W;
    for (int x = 0; x < TFT_W; x++) d[x] = __builtin_bswap16(s[xLut[x]]);
  }
  return pushBuf;
}

// ---------------- HTTP ----------------
static void handleRoot() { server.send(200, "text/html; charset=utf-8", WEB_HTML); }
static void handleStatus() {
  char buf[220];
  snprintf(buf, sizeof(buf),
           "{\"d\":%d,\"pl\":%d,\"t\":%lu,\"per\":%u,\"flip\":%d,\"warp\":%d,"
           "\"shift\":%d,\"fps\":%d}",
           (int)D.dance, (int)D.playing, (unsigned long)(millis() - D.startMs),
           (unsigned)DANCE_PERIOD_MS[D.dance], (int)flipMode, (int)prismWarp,
           (int)prismShift, fpsValue);
  server.send(200, "application/json", buf);
}
static void handleAction() {
  String act = server.arg("act");
  if (act == "dance" || act == "play" || act == "again") {
    int id = (act == "dance") ? server.arg("id").toInt() : (int)D.dance;
    if (id < 0 || id > 4) { server.send(400, "text/plain", "bad id"); return; }
    D.dance = (uint8_t)id; D.playing = 1; D.startMs = millis();
    char b[20]; snprintf(b, sizeof(b), "%s", DANCE_EN[id]); setNotice(b);
  } else if (act == "stop") {
    D.playing = 0; D.startMs = millis(); setNotice("STOP");
  } else if (act == "flip") {
    flipMode = (uint8_t)constrain(server.arg("v").toInt(), 0, 3); setNotice("FLIP SET");
  } else if (act == "warp") {
    prismWarp = (uint8_t)constrain(server.arg("v").toInt(), 100, 220); setNotice("WARP SET");
  } else if (act == "shift") {
    prismShift = (int8_t)constrain(server.arg("v").toInt(), -60, 60); setNotice("SHIFT SET");
  } else if (act == "cal") {
    flipMode = 1; prismWarp = 100; prismShift = 0; setNotice("PRISM RESET");
  } else { server.send(400, "text/plain", "unknown act"); return; }
  server.send(200, "text/plain", "ok");
}

// ---------------- 入口 ----------------
void setup() {
  Serial.begin(115200);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  SPI.begin(TFT_SCLK, -1, TFT_MOSI, TFT_CS);
  tft.init(TFT_W, TFT_H, SPI_MODE0);
  tft.setSPISpeed(TFT_SPI_SPEED);
  tft.setRotation(TFT_ROTATION);
  tft.fillScreen(ST77XX_BLACK);

  fb = (uint16_t*)heap_caps_malloc(FB_SIZE * sizeof(uint16_t), MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (!fb) fb = (uint16_t*)heap_caps_malloc(FB_SIZE * sizeof(uint16_t), MALLOC_CAP_SPIRAM);
  pushBuf = (uint16_t*)heap_caps_malloc(FB_SIZE * sizeof(uint16_t), MALLOC_CAP_SPIRAM);
  if (!fb || !pushBuf) { Serial.println("FRAMEBUFFER ALLOC FAILED"); while (1) delay(1000); }

  memset(&D, 0, sizeof(D));
  D.dance = 0; D.playing = 0; D.startMs = millis();

  Serial.printf("prism imaging: flip=%d (1 = horizontal mirror), warp=%d%%, shift=%d\n",
                (int)flipMode, (int)prismWarp, (int)prismShift);
  Serial.println("pixel format: fb little-endian RGB565 -> frameOut() bswap16 -> SPI.writeBytes()");
  Serial.println("V1.0: navy suit / black fedora / standard MJ choreography / transparent black stage");
  Serial.printf("3D mesh: MAXV=%d MAXF=%d, free heap %u, free psram %u\n", MAXV, MAXF,
                (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL),
                (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));

  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID);
  server.on("/", handleRoot);
  server.on("/a", handleAction);
  server.on("/s", handleStatus);
  server.begin();
  Serial.print("AP IP: "); Serial.println(WiFi.softAPIP());
  Serial.println("Dance ready: http://192.168.4.1");
}

static bool prevBoot = false;
void loop() {
  server.handleClient();
  uint32_t ms = millis();

  bool boot = digitalRead(PIN_BOOT) == LOW;
  static uint32_t bootDown = 0;
  if (boot && !prevBoot) bootDown = ms;
  if (!boot && prevBoot) {
    if (ms - bootDown < 1000) { D.playing = 1; D.startMs = ms; }
    else { D.dance = (D.dance + 1) % 5; D.playing = 1; D.startMs = ms; }
  }
  prevBoot = boot;

  render(ms);
  tft.startWrite();
  tft.setAddrWindow(0, 0, TFT_W, TFT_H);
  tft.writePixels(frameOut(), (uint32_t)FB_SIZE, true, true);
  tft.endWrite();

  fpsCount++;
  if (ms - fpsMs >= 1000) { fpsValue = fpsCount; fpsCount = 0; fpsMs = ms; }
  uint32_t used = millis() - ms;
  if (used < FRAME_MS) delay(FRAME_MS - used);
}
