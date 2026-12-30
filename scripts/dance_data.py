# -*- coding: utf-8 -*-
"""「舞」项目单一数据源：骨架参数 + 5 套标准舞步关键帧 + 配色 + 舞步权威资料。
生成 Dance/dance_data.h（C）与 poses_js.txt（注入 web.h），并被 gen_dance_preview.py 直接 import，
保证固件 / 手机网页 / 界面图模拟器三端严格同构。

姿势参数 NP=28，全部为 float；角度单位为「度」，长度单位为「模型单位」。
坐标系：X 右、Y 下、Z 远（观众在 -Z，角色正面朝 -Z）。

权威依据（详见 DANCES[*].sources 与 doc）：
- CNN《Thriller》40 周年专题（编舞 Michael Peters，1983）：沉重踩踏+头向右急抽、双臂抬起、
  顶胯、双手过头拍手、爪手左右摆。
- dancesensei《How to Moonwalk》四阶段 / Howcast《Moonwalk Backwards & Sideways》：
  滑动脚全掌贴地后滑、支撑脚抬跟（踝跖屈 15-25°）承重、上身微前倾 3-8°、头部高度冻结。
- KnowTheSteps《Side Glide》/ Howcast《Head & Foot Walk》：低重心 glide 与 heel-toe 蹲身前行步，
  是"马步前移"最贴合的标准步；anti-gravity lean（US 5,255,452）是原地定格，不与之混用。
- udansa 手臂 Wave 8 拍表 /《Popping 之 Wave 动作分解》：指→腕→肘→肩→胸→对侧肩→肘→腕→指，
  每个姿态只有一个部位处于峰值；身体 wave 末段到膝（半弯内收）。
- Howcast《How to Do the Dangerous Dance》/ 1993 AMA 首演：lunge 弓步、右臂旋转、向左转身、
  snake 扭身、顶胯、拍肩响指；抓帽檐见《Blood on the Dance Floor x Dangerous》教学。
"""

# ---------------- 舞步元数据（手机详解 / 说明文档） ----------------
DANCES = [
    dict(cn="颤栗", en="THRILLER", tag="1983 · Michael Peters 编舞", period=4000,
         brief="僵尸步直膝刚性、爪手全程保持、右肩上耸+头靠右肩落在 1/5/7 拍、头向右急抽用定格式急停。",
         points=[
             "起势两小节沉重踩踏，配头部向右的 sharp head twitches（急抽，用定格而非缓动）",
             "双臂抬起先伸直、后带爵士感；一组紧密顶胯；双手过头拍手同时独立做头部动作",
             "招牌爪手（claw hands）左右摆动，五指张开、手型全程不松",
             "僵尸全身僵硬、膝盖基本不弯（<10°）；「一五七」右肩上耸 + 头向右肩靠",
         ],
         sources="CNN《Michael Jackson's Thriller at 40》(2023-12-02)；编舞 Michael Peters、导演 John Landis；1983-12-02 MTV 首播，2009 年入选 National Film Registry；六分钟版社区标准分解（mjjcn）。"),
    dict(cn="太空步", en="MOONWALK", tag="1983 · Motown 25 · Billie Jean", period=3200,
         brief="后滑步 backslide：滑动脚全掌贴地后推、支撑脚抬跟以前脚掌承重、上身微前倾、头部高度冻结。",
         points=[
             "双脚平行约 5cm、膝盖微屈不锁死",
             "支撑脚脚跟抬起（踝跖屈 15-25°）承重；滑动脚全脚掌贴地直线后推——非「脚尖点地」",
             "到位换脚：抬跟脚踩平、原滑动脚抬起成为新支撑脚；两脚同速、去掉换脚停顿",
             "上半身基本不动、微前倾 3-8°，手臂自然摆动；忌后仰、忌拖脚",
             "Freeze the Head：头部保持同一高度、不上下弹，只有腿在下面动",
         ],
         sources="NBC《Motown 25: Yesterday, Today, Forever》1983-05-16 播出（Billie Jean 首次公演 backslide）；dancesensei《How to Moonwalk: 4-Stage Guide》；Howcast《How to Moonwalk Backwards/Sideways like MJ》；MJ 自传《Moonwalk》；百度百科「太空步」四类分级。"),
    dict(cn="马步前移", en="HORSE GLIDE", tag="低重心 glide · heel-toe 前行", period=3200,
         brief="低重心半蹲（马步）、双脚宽距，以 heel-toe 脚跟-脚尖链交替前移，上身平稳不上下起伏。",
         points=[
             "低重心：双膝深屈、双脚略比肩宽外分，重心下沉（马步/半蹲）",
             "前移靠不同脚的脚跟/脚尖交替：一脚脚跟落地→同脚脚尖承重→另一脚脚跟…",
             "滑行脚保持平贴地面且轻，落地才换跟；上半身保持平稳（keep the upper body smooth）",
             "与后滑同一 mechanics，只是脚跟转向前方、位移朝前；本作采用连续小幅前移以免循环跳帧",
         ],
         sources="KnowTheSteps《Side Glide》（Boogaloo Sam / Electric Boogaloos, Fresno 1970s 末）；Howcast《How to Do Michael Jackson Footwork / Head & Foot Walk》；辨误：anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地 45° 定格（National Archives / Smooth Criminal 1988），非前移步法，故不混用；The Robot 是 isolation+stop 的动作质感而非步法。"),
    dict(cn="电流", en="WAVE", tag="Popping · Arm / Body Wave", period=3600,
         brief="关节链顺序延迟的波：指→腕→肘→肩→胸→对侧肩→肘→腕→指，8 拍每拍只有一个部位在峰值。",
         points=[
             "起势双臂自然平伸、大拇指与手掌并拢",
             "8 拍依次：指尖→腕→肘→本侧肩→（过胸）对侧肩→对侧肘→对侧腕→对侧指",
             "根本规则：始终只有一个部位抬起，其余部位保持不动；用相位延迟实现顺序波",
             "身体 wave 链为颈→肩→胸→腹→胯→膝（双腿半弯、膝盖内收），膝是末段而非手臂主链",
             "常见错误：多关节同时动、耸肩到耳边、手指握拳",
         ],
         sources="《街舞经典舞种-Popping 之 Wave 动作分解》(book118)；udansa 手臂波浪 8 拍表；Howcast《How to Do the Wave》；百度百科「波浪舞」；KRUSH 教学。"),
    dict(cn="危险", en="DANGEROUS", tag="1992-93 · Dangerous World Tour", period=4000,
         brief="抓帽檐、机械转身、lunge 弓步、顶胯、point 定格、单肩耸、snake 扭身与右臂旋转的组合定格。",
         points=[
             "抓帽檐（grab the rim of your hat）+ 帽檐微倾，手抬至眉/帽檐高度",
             "lunge 弓步（右腿前弓、左腿后伸）+ 顶胯；右臂旋转 twirl、向左 turn",
             "snake 左右扭身、单肩上耸、拍肩响指与 point 定格式急停（Robot 质感）",
             "教学可考片段：lunge、Mini-Mashed Potato、跳跃、右臂旋转、向左转身、snake、顶胯、响指",
         ],
         sources="Howcast《How to Do the Dangerous Dance》；Dangerous World Tour 1992-06-27~1993-11-11 共 69 场；1993-01-25 第 20 届全美音乐奖首次现场演出；Jayden Rodrigues《Blood on the Dance Floor x Dangerous》教学（grab the rim of your hat）；服装 Dennis Tompkins / Michael Bush（Julien's 拍品）。注：「手划脸 / point 定格」为媒体概括性描述，非官方动作名录。"),
]

# ---------------- 参数索引（三端共用，务必与 dance_data.h 的宏一致） ----------------
NP = 28
IDX = dict(tx=0, ty=1, tz=2, yaw=3, pitch=4, roll=5,
           headYaw=6, headPitch=7, headRoll=8, hatTilt=9,
           shrugL=10, shrugR=11,
           armLZ=12, armLX=13, elbL=14, armRZ=15, armRX=16, elbR=17,
           handL=18, handR=19,
           legLZ=20, legLX=21, kneeL=22, legRZ=23, legRX=24, kneeR=25,
           ankleL=26, ankleR=27)
NF = 8                      # 每套 8 个关键帧（8 拍），线性插值后循环
PERIOD = [d["period"] for d in DANCES]

# ---------------- 中性站姿 ----------------
BASE = [0.0] * NP
BASE[IDX["armLZ"]] = 8;   BASE[IDX["armRZ"]] = -8
BASE[IDX["elbL"]] = 8;    BASE[IDX["elbR"]] = 8
BASE[IDX["legLZ"]] = 4;   BASE[IDX["legRZ"]] = -4
BASE[IDX["kneeL"]] = 6;   BASE[IDX["kneeR"]] = 6


def P(**kw):
    """从 BASE 拷贝并覆盖，得到一个完整 28 维姿势。"""
    p = list(BASE)
    for k, v in kw.items():
        assert k in IDX, k
        p[IDX[k]] = float(v)
    return p


# ---------------- 5 套舞步关键帧（逐拍按权威要领设计） ----------------
THRILLER = [
    P(shrugR=1.3, headRoll=16, headYaw=22, armLX=-78, armRX=-78, elbL=0, elbR=0,
      legRX=-18, kneeR=3, kneeL=3, ty=2),
    P(headYaw=-2, armLX=-100, armRX=-100, elbL=4, elbR=4),
    P(pitch=-8, armLZ=55, armRZ=-20, armLX=-58, armRX=-70, ty=4, kneeL=10, kneeR=10),
    P(armLZ=165, armRZ=-165, armLX=0, armRX=0, elbL=20, elbR=20, headPitch=-8),
    P(shrugR=1.3, headRoll=18, headYaw=20, armLZ=40, armRZ=-40, armLX=-55, armRX=-55,
      legLX=-16, kneeL=3, kneeR=3),
    P(armLZ=95, armRZ=30, armLX=-70, armRX=-60, headYaw=25, elbL=10, elbR=18),
    P(armLZ=-30, armRZ=-95, armLX=-60, armRX=-70, headYaw=-6, elbL=18, elbR=10),
    P(shrugR=1.3, headRoll=14, headYaw=22, armLZ=40, armRZ=-40, armLX=-70, armRX=-70,
      legLX=-18, kneeL=3, kneeR=3, ty=2),
]
for _p in THRILLER:          # 爪手全程保持（教程强调手型不松）
    _p[IDX["handL"]] = 1; _p[IDX["handR"]] = 1

MOONWALK = []
# dancesensei 四阶段：抬跟(pop heel) -> 平脚后滑(slide) -> 停下换脚 -> 取消停顿；
# 8 帧 = 4 相位 x 2，形成连续「后滑—换脚」循环；滑动脚全掌贴地、支撑脚抬跟承重。
_MW = [ (32, -16, 28, 0), (8, 8, 6, 6), (-16, 32, 0, 28), (8, 8, 6, 6) ]
for k in range(8):
    lx, rx, al, ar = _MW[k % 4]
    MOONWALK.append(P(
        pitch=5, ty=0, tz=[0, 3, 5, 3, 0, -3, -5, -3][k],
        armLZ=10, armRZ=-10,
        armLX=(12 if k % 2 == 0 else -12), armRX=(-12 if k % 2 == 0 else 12),
        legLX=lx, legRX=rx,
        kneeL=(20 if al > 0 else 10), kneeR=(20 if ar > 0 else 10),
        ankleL=al, ankleR=ar,
    ))

HORSE_GLIDE = []
for k in range(8):
    even = (k % 2 == 0)
    HORSE_GLIDE.append(P(
        ty=16, pitch=8, tz=[-6, -9, -12, -9, -6, -3, 0, -3][k],
        legLZ=22, legRZ=-22, kneeL=38, kneeR=38,
        legLX=(-20 if even else 8), legRX=(8 if even else -20),
        ankleL=(0 if even else 14), ankleR=(14 if even else 0),
        armLX=(-14 if even else 10), armRX=(10 if even else -14),
        elbL=14, elbR=14, headPitch=-4,
    ))

WAVE = [
    P(armLZ=88, armRZ=-88, armRX=-6, elbR=6, handR=1),
    P(armLZ=88, armRZ=-88, armRX=-6, elbR=16),
    P(armLZ=88, armRZ=-80, elbR=65),
    P(armLZ=88, armRZ=-88, shrugR=1.3, elbR=10),
    P(armLZ=88, armRZ=-88, shrugL=1.3, pitch=-4, legLZ=8, legRZ=-8, kneeL=10, kneeR=10),
    P(armLZ=80, armRZ=-88, elbL=65, legLZ=8, legRZ=-8, kneeL=10, kneeR=10),
    P(armLZ=88, armRZ=-88, elbL=16, legLZ=8, legRZ=-8, kneeL=10, kneeR=10),
    P(armLZ=88, armRZ=-88, elbL=6, handL=1, legLZ=8, legRZ=-8, kneeL=10, kneeR=10),
]

DANGEROUS = [
    P(armRZ=-30, armRX=-125, elbR=105, handR=2, hatTilt=10, shrugL=1.3, headYaw=-10),
    P(yaw=-18, armRX=-95, elbR=120, handR=2, armRZ=-28, headYaw=-12),
    P(legRX=-34, kneeR=48, legLX=26, kneeL=10, ty=8, pitch=6,
      armRZ=-70, armRX=-20, elbR=20, yaw=-30, handR=0),
    P(armRZ=-92, armRX=-45, elbR=6, handR=3, armLZ=20, armLX=10, elbL=70,
      yaw=-30, headYaw=12),
    P(yaw=-48, roll=6, armLZ=70, armRZ=-20, armRX=-10, elbR=40, handR=0),
    P(roll=-10, pitch=-6, yaw=-24, armRZ=-60, armRX=-10, armLZ=40, elbL=20, elbR=30),
    P(shrugR=1.3, pitch=-8, handR=1, armRZ=-40, elbR=60, yaw=-12, roll=4),
    P(yaw=0, roll=0, armRX=-110, elbR=100, handR=2, hatTilt=6, armRZ=-30),
]

POSES = [THRILLER, MOONWALK, HORSE_GLIDE, WAVE, DANGEROUS]
assert len(POSES) == 5 and all(len(s) == NF for s in POSES) and all(len(p) == NP for s in POSES for p in s)

# ---------------- 骨架尺寸（模型单位；整体 gScale 缩放到屏幕 75% 高） ----------------
SKEL = dict(torso=46, neck=9, headW=10, headH=13, headD=9,
            shoulderW=17, hipW=10,
            upperArm=24, foreArm=22, handL=8,
            thigh=30, shin=28, foot=12,
            boxW=8.5, boxD=7.0,      # 肢体平均宽/厚
            torsoW=19, torsoD=11,
            brimR=12.5, brimH=1.4, crownR=8.2, crownH=8.0,
            hatBandH=2.0)

# ---------------- 配色（RGB565 分量 0..31/0..63/0..31，按标准实物分层） ----------------
# 深蓝西装 / 黑礼帽 / 白衬衫黑领带 / 单只白手套；黑色系至少两档，避免 RGB565 下塌成一片。
PAL = dict(
    black=(0, 0, 0),
    suit=(4, 12, 12),        # #1E3260 深蓝西装主体
    suitH=(6, 20, 17),       # #35508C 受光（翻领/肩线）
    suitD=(2, 7, 7),         # #101B36 暗部
    lapel=(5, 16, 15),       # #294578 翻领
    shirt=(28, 57, 28),      # #E8E8E4 白衬衫
    tie=(2, 2, 3),           # #101014 黑领带
    hat=(4, 8, 4),           # #202828 黑毛毡礼帽
    hatH=(7, 12, 7),         # #38403A 帽冠受光
    hatD=(1, 3, 2),          # #0B0B10 帽带 / 帽檐暗
    band=(1, 1, 2),          # #080810 grosgrain 帽带
    pants=(3, 5, 8),         # #18203A 西裤（略深于上衣）
    shoe=(1, 2, 2),          # #0C0E14 黑皮鞋
    sock=(27, 55, 27),       # 白袜亮点
    skin=(24, 38, 14),       # #C99A72 肤色
    skinD=(18, 28, 10),      # 肤色暗部
    glove=(30, 61, 30),      # 单只白手套（右手，Billie Jean 标志）
    amber=(31, 40, 8),       # 屏幕极小字（暖白/琥珀）
    dim=(6, 40, 50),         # 暗青小字
    white=(31, 63, 31),
)

# ---------------- 生成 C 头 ----------------
def _fmt(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def gen_h(path):
    L = []
    L.append("#pragma once\n#include <stdint.h>")
    L.append("// 自动生成，请勿手改：dance_data.py -> 骨架/配色/5 套标准舞步关键帧")
    L.append("// 姿势参数索引（与 dance_data.py 的 IDX 一致）")
    for k, i in IDX.items():
        L.append("#define P_%-9s %d" % (k.upper(), i))
    L.append("#define NP %d" % NP)
    L.append("#define NF %d" % NF)
    L.append("#define ND 5")
    L.append("static const uint16_t DANCE_PERIOD_MS[5] = {%s};" % ",".join(str(x) for x in PERIOD))
    L.append("")
    L.append("// 骨架尺寸（模型单位）")
    for k, v in SKEL.items():
        L.append("#define SK_%-10s %.3ff" % (k.upper(), v))
    L.append("")
    L.append("// RGB565 配色")
    L.append("#define RGB565(r,g,b) ((uint16_t)(((r)<<11)|((g)<<5)|(b)))")
    for k, (r, g, b) in PAL.items():
        L.append("#define C_%-8s RGB565(%d,%d,%d)" % (k.upper(), r, g, b))
    L.append("")
    L.append("// 5 套 x 8 关键帧 x 28 参数（角度/长度单位见文件头）")
    L.append("static const float POSES[5][8][28] = {")
    for d, seq in enumerate(POSES):
        L.append("  { // %d %s" % (d, DANCES[d]["en"]))
        for f, p in enumerate(seq):
            L.append("    {%s}," % ",".join(_fmt(v) for v in p))
        L.append("  },")
    L.append("};")
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    return len("\n".join(L))


def _jsstr(s):
    import json
    return json.dumps(s, ensure_ascii=False)


def gen_js(path):
    body = "var NP=%d,NF=%d,ND=5;\n" % (NP, NF)
    body += "var PERIOD=%s;\n" % ("[" + ",".join(str(x) for x in PERIOD) + "]")
    body += "var DINFO=[\n"
    for d in DANCES:
        body += " {cn:%s,en:%s,tag:%s,brief:%s,points:[%s],sources:%s},\n" % (
            _jsstr(d["cn"]), _jsstr(d["en"]), _jsstr(d["tag"]), _jsstr(d["brief"]),
            ",".join(_jsstr(x) for x in d["points"]), _jsstr(d["sources"]))
    body += "];\n"
    body += "var POSES=[\n"
    for d, seq in enumerate(POSES):
        body += " [" + ",".join("[" + ",".join(_fmt(v) for v in p) + "]" for p in seq) + "],\n"
    body += "];\n"
    body += "var SK=%s;\n" % ("{" + ",".join("%s:%s" % (k, _fmt(v)) for k, v in SKEL.items()) + "}")
    body += "var PAL=%s;\n" % ("{" + ",".join("%s:[%d,%d,%d]" % (k, *v) for k, v in PAL.items()) + "}")
    body += "var IDX=%s;\n" % ("{" + ",".join("%s:%d" % (k, i) for k, i in IDX.items()) + "}")
    open(path, "w", encoding="utf-8", newline="\n").write(body)
    return len(body)


if __name__ == "__main__":
    import os
    root = os.path.dirname(os.path.abspath(__file__))
    print("dance_data.h", gen_h(os.path.join(root, "Dance", "dance_data.h")), "bytes")
    print("poses_js.txt", gen_js(os.path.join(root, "poses_js.txt")), "bytes")
