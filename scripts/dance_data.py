# -*- coding: utf-8 -*-
"""「舞」项目单一数据源：骨架参数 + 6 套标准舞步关键帧 + 专属相机角度 + 配色 + 权威资料。
生成 Dance/dance_data.h（C）与 poses_js.txt（注入 web.h），并被 gen_dance_preview.py 直接 import，
保证固件 / 手机网页 / 界面图模拟器三端严格同构。

姿势参数 NP=31，全部为 float；角度单位为「度」，长度单位为「模型单位」。
坐标系：X 右、Y 下、Z 远（观众在 -Z，角色正面朝 -Z）。
ballX/ballY/ballZ 是篮球球心在「角色空间」的绝对坐标（模型单位，原点为髋），
由 _fill_ball() 按每帧右手腕 FK 自动贴合手掌（篮球舞则采用专门设计的运球轨迹）。

V2.0 变化：真透视投影 + 每舞步专属相机角度；8 面圆柱肢体 + 半兰伯特光照；
Catmull-Rom 平滑插值与次级动作；默认自动循环轮播；银灰发/银项链/黑上衣/白背带灰背带裤/篮球造型；
新增第 6 套「鸡你太美」篮球舞；太空步改用 3/4 侧后视角并放大后滑腿相位。

权威依据（详见 DANCES[*].sources 与说明文档）：
- CNN《Thriller》40 周年专题（编舞 Michael Peters，1983）
- dancesensei《How to Moonwalk》四阶段 / Howcast《Moonwalk Backwards & Sideways》
- KnowTheSteps《Side Glide》/ Howcast《Head & Foot Walk》
- udansa 手臂 Wave 8 拍表 /《Popping 之 Wave 动作分解》
- Howcast《How to Do the Dangerous Dance》/ 1993 AMA 首演
- 维基百科「蔡徐坤篮球视频事件」/ 虎嗅·刺猬公社《蔡徐坤，逃离"鸡你太美"》/
  河南广电大象新闻《蹲一个蔡徐坤的"大瓜"》/ NBA 官方 2019-01-18 新春贺岁形象大使公告
"""

# ---------------- 舞步元数据（手机详解 / 说明文档） ----------------
# cam: 每套舞步专属相机（yaw 绕竖轴旋转、pitch 俯仰、zoom 倍率），按动作特征选角度
DANCES = [
    dict(cn="颤栗", en="THRILLER", tag="1983 · Michael Peters 编舞", period=4000,
         cam=dict(yaw=-12, pitch=-5, zoom=1.00), ease="hold", sec=0.6,
         brief="僵尸步直膝刚性、爪手全程保持、右肩上耸+头靠右肩落在 1/5/7 拍、头向右急抽用定格式急停。",
         points=[
             "起势两小节沉重踩踏，配头部向右的 sharp head twitches（急抽，用定格而非缓动）",
             "双臂抬起先伸直、后带爵士感；一组紧密顶胯；双手过头拍手同时独立做头部动作",
             "招牌爪手（claw hands）左右摆动，五指张开、手型全程不松",
             "僵尸全身僵硬、膝盖基本不弯（<10°）；「一五七」右肩上耸 + 头向右肩靠",
             "相机取正面略偏 12°，保证爪手与头肩急抽同时可读",
         ],
         sources="CNN《Michael Jackson's Thriller at 40》(2023-12-02)；编舞 Michael Peters、导演 John Landis；1983-12-02 MTV 首播，2009 年入选美国 National Film Registry；六分钟版社区标准分解（mjjcn）。"),
    dict(cn="太空步", en="MOONWALK", tag="1983 · Motown 25 · Billie Jean", period=3200,
         cam=dict(yaw=-62, pitch=-9, zoom=1.06), ease="catmull", sec=0.0,
         brief="后滑步 backslide：滑动脚全掌贴地后推、支撑脚抬跟以前脚掌承重、上身微前倾、头部高度冻结。",
         points=[
             "双脚平行约 5cm、膝盖微屈不锁死",
             "支撑脚脚跟抬起（踝跖屈 15-25°）承重；滑动脚全脚掌贴地直线后推——非「脚尖点地」",
             "到位换脚：抬跟脚踩平、原滑动脚抬起成为新支撑脚；两脚同速、去掉换脚停顿",
             "上半身基本不动、微前倾 3-8°，手臂自然摆动；忌后仰、忌拖脚",
             "Freeze the Head：头部保持同一高度、不上下弹，只有腿在下面动",
             "本作取 62° 侧后 3/4 视角并放大后滑腿相位（±40° 髋摆 + 28° 抬跟），让滑行方向在画面上可读；头部冻结故关闭次级动作",
         ],
         sources="NBC《Motown 25: Yesterday, Today, Forever》1983-05-16 播出（Billie Jean 首次公演 backslide）；dancesensei《How to Moonwalk: 4-Stage Guide》；Howcast《How to Moonwalk Backwards/Sideways like MJ》；MJ 自传《Moonwalk》；百度百科「太空步」四类分级。"),
    dict(cn="马步前移", en="HORSE GLIDE", tag="低重心 glide · heel-toe 前行", period=3200,
         cam=dict(yaw=-30, pitch=-14, zoom=1.02), ease="catmull", sec=0.7,
         brief="低重心半蹲（马步）、双脚宽距，以 heel-toe 脚跟-脚尖链交替前移，上身平稳不上下起伏。",
         points=[
             "低重心：双膝深屈、双脚略比肩宽外分，重心下沉（马步/半蹲）",
             "前移靠不同脚的脚跟/脚尖交替：一脚脚跟落地→同脚脚尖承重→另一脚脚跟…",
             "滑行脚保持平贴地面且轻，落地才换跟；上半身保持平稳（keep the upper body smooth）",
             "与后滑同一 mechanics，只是脚跟转向前方、位移朝前；本作采用连续小幅前移以免循环跳帧",
             "相机俯视 14°、侧转 30°，把 heel-toe 交替与低重心同时交代清楚",
         ],
         sources="KnowTheSteps《Side Glide》（Boogaloo Sam / Electric Boogaloos, Fresno 1970s 末）；Howcast《How to Do Michael Jackson Footwork / Head & Foot Walk》；辨误：anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地 45° 定格（National Archives / Smooth Criminal 1988），非前移步法，故不混用。"),
    dict(cn="电流", en="WAVE", tag="Popping · Arm / Body Wave", period=3600,
         cam=dict(yaw=0, pitch=-4, zoom=1.00), ease="catmull", sec=0.45,
         brief="关节链顺序延迟的波：指→腕→肘→肩→胸→对侧肩→肘→腕→指，8 拍每拍只有一个部位在峰值。",
         points=[
             "起势双臂自然平伸、大拇指与手掌并拢",
             "8 拍依次：指尖→腕→肘→本侧肩→（过胸）对侧肩→对侧肘→对侧腕→对侧指",
             "根本规则：始终只有一个部位抬起，其余部位保持不动；用相位延迟实现顺序波",
             "身体 wave 链为颈→肩→胸→腹→胯→膝（双腿半弯、膝盖内收），膝是末段而非手臂主链",
             "相机严格正面，避免透视压缩掩盖手臂关节链的顺序延迟",
         ],
         sources="《街舞经典舞种-Popping 之 Wave 动作分解》(book118)；udansa 手臂波浪 8 拍表；Howcast《How to Do the Wave》；百度百科「波浪舞」；KRUSH 教学。"),
    dict(cn="危险", en="DANGEROUS", tag="1992-93 · Dangerous World Tour", period=4000,
         cam=dict(yaw=-26, pitch=-8, zoom=1.02), ease="smooth", sec=0.5,
         brief="抓帽檐、机械转身、lunge 弓步、顶胯、point 定格、单肩耸、snake 扭身与右臂旋转的组合定格。",
         points=[
             "抓帽檐（grab the rim of your hat）+ 帽檐微倾，手抬至眉/帽檐高度",
             "lunge 弓步（右腿前弓、左腿后伸）+ 顶胯；右臂旋转 twirl、向左 turn",
             "snake 左右扭身、单肩上耸、拍肩响指与 point 定格式急停（Robot 质感）",
             "教学可考片段：lunge、Mini-Mashed Potato、跳跃、右臂旋转、向左转身、snake、顶胯、响指",
             "用 smoothstep 缓动保留机械定格质感，避免三次插值过冲破坏急停",
         ],
         sources="Howcast《How to Do the Dangerous Dance》；Dangerous World Tour 1992-06-27~1993-11-11 共 69 场；1993-01-25 第 20 届全美音乐奖首次现场演出；Jayden Rodrigues《Blood on the Dance Floor x Dangerous》教学（grab the rim of your hat）。"),
    dict(cn="鸡你太美", en="JI NI TAI MEI", tag="2017 ·《偶像练习生》· 唱跳 Rap 篮球", period=4000,
         cam=dict(yaw=-18, pitch=-8, zoom=1.03), ease="catmull", sec=0.8,
         brief="接球→花式/胯下运球→《只因你太美》唱跳：铁山靠、顶胯、背带滑落、Rap 指向手势与定格。",
         points=[
             "原视频结构：iKON《B-DAY》伴奏下展示篮球（接场外传球、胯下运球、花式运球），音乐变奏后扔球起舞",
             "《只因你太美》段落为唱跳 Rap：胸前手势、指向观众、顶胯与肩部发力（媒体称「铁山靠」）",
             "「唱、跳、Rap、篮球」四合一，以及背带滑落、中分银灰发 + 银项链 + 黑上衣 + 白背带灰背带裤为其标志造型",
             "本作 8 拍：接球→右手运球→胯下运球→换手指向→铁山靠→顶胯背带→胸前比心→持球定格；球心由 ballX/Y/Z 驱动",
             "「只因你太美」因「只」字韵母过短/脱落被空耳成「鸡你太美」，属网络模因名称，非官方舞步名",
         ],
         sources="维基百科「蔡徐坤篮球视频事件」（2019-01-18 NBA 官方微博宣布首位新春贺岁形象大使；2017 年底《偶像练习生》自我介绍视频；SWIN-S《只因你太美》；2019-04-12 律师函）；虎嗅转载刺猬公社《蔡徐坤，逃离「鸡你太美」》(2020)；河南广电大象新闻《蹲一个蔡徐坤的「大瓜」》；百度百科百家号《蔡徐坤的最后一战》对「铁山靠 + 背带滑落 + 花式篮球」的动作概括；NBA 官方 2019 新春贺岁宣传片（与阿德托昆博、利拉德、克莱·汤普森合拍）。"),
]

# ---------------- 参数索引（三端共用，务必与 dance_data.h 的宏一致） ----------------
NP = 31
IDX = dict(tx=0, ty=1, tz=2, yaw=3, pitch=4, roll=5,
           headYaw=6, headPitch=7, headRoll=8, hatTilt=9,
           shrugL=10, shrugR=11,
           armLZ=12, armLX=13, elbL=14, armRZ=15, armRX=16, elbR=17,
           handL=18, handR=19,
           legLZ=20, legLX=21, kneeL=22, legRZ=23, legRX=24, kneeR=25,
           ankleL=26, ankleR=27,
           ballX=28, ballY=29, ballZ=30)
NF = 8                      # 每套 8 个关键帧（8 拍），三次插值后循环
ND = 6
PERIOD = [d["period"] for d in DANCES]
CAM = [(d["cam"]["yaw"], d["cam"]["pitch"], d["cam"]["zoom"]) for d in DANCES]
EASE = {"hold": 0, "catmull": 1, "smooth": 2}
EASE_ID = [EASE[d["ease"]] for d in DANCES]
SEC = [d["sec"] for d in DANCES]           # 次级动作（呼吸/惯性）幅度系数

# ---------------- 中性站姿 ----------------
BASE = [0.0] * NP
BASE[IDX["armLZ"]] = 8;   BASE[IDX["armRZ"]] = -8
BASE[IDX["elbL"]] = 8;    BASE[IDX["elbR"]] = 8
BASE[IDX["legLZ"]] = 4;   BASE[IDX["legRZ"]] = -4
BASE[IDX["kneeL"]] = 6;   BASE[IDX["kneeR"]] = 6
BASE[IDX["ballX"]] = 22;  BASE[IDX["ballY"]] = -30; BASE[IDX["ballZ"]] = -14


def P(**kw):
    """从 BASE 拷贝并覆盖，得到一个完整 31 维姿势。"""
    p = list(BASE)
    for k, v in kw.items():
        assert k in IDX, k
        p[IDX[k]] = float(v)
    return p


# ---------------- 6 套舞步关键帧（逐拍按权威要领设计） ----------------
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

# 太空步：dancesensei 四阶段（抬跟 -> 平脚后滑 -> 换脚 -> 取消停顿）。
# V2.0 大幅放大髋摆与抬跟，配合 62° 侧后视角让后滑在屏幕上可读；ty 恒定 = 头部高度冻结。
MOONWALK = []
_MW = [
    # legLX, legRX, ankleL, ankleR, kneeL, kneeR, tx
    ( 42, -22, 26,  0, 10, 22, -10),
    ( 12,  10,  8,  8, 14, 14,  -5),
    (-22,  42,  0, 26, 22, 10,   0),
    ( 10,  10,  8,  8, 14, 14,   5),
    ( 42, -22, 26,  0, 10, 22,  10),
    ( 12,  10,  8,  8, 14, 14,   5),
    (-22,  42,  0, 26, 22, 10,   0),
    ( 10,  10,  8,  8, 14, 14,  -5),
]
for k, (lx, rx, al, ar, kl, kr, tx) in enumerate(_MW):
    MOONWALK.append(P(
        pitch=5, ty=0, tx=tx, tz=[-4, -2, 0, 2, 4, 2, 0, -2][k],
        armLZ=10, armRZ=-10,
        armLX=(18 if k % 2 == 0 else -18), armRX=(-18 if k % 2 == 0 else 18),
        elbL=12, elbR=12,
        legLX=lx, legRX=rx,
        kneeL=kl, kneeR=kr,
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

# 鸡你太美：ball 坐标由 BALL_TRACK 统一覆盖（角色空间绝对坐标），此处仅描述动作
# 0 接球持胸 / 1 右手下压运球 / 2 胯下运球 / 3 换手指向 / 4 铁山靠 / 5 顶胯背带 / 6 胸前比心 / 7 持球定格
BASKETBALL = [
    P(pitch=6, ty=4, kneeL=16, kneeR=16, armLZ=52, armRZ=-48,
      armLX=-42, armRX=-46, elbL=60, elbR=62, handR=4, headPitch=-4,),
    P(pitch=9, ty=6, kneeL=20, kneeR=20, armLZ=26, armRZ=-18,
      armLX=-8, armRX=22, elbL=18, elbR=20, handR=4, headPitch=6,),
    P(pitch=14, ty=9, legLZ=12, legRZ=-12, kneeL=24, kneeR=24,
      armLZ=30, armRZ=-30, armLX=18, armRX=24, elbL=52, elbR=54,
      handL=1, handR=4, headPitch=10,),
    P(yaw=-16, pitch=4, ty=3, armLZ=64, armRZ=-58, armLX=-30, armRX=-58,
      elbL=26, elbR=70, handL=3, handR=4, headYaw=16, headRoll=-8,),
    P(yaw=12, roll=-14, pitch=-4, ty=2, shrugR=1.3,
      armLZ=88, armRZ=-76, armLX=14, armRX=16, elbL=76, elbR=80,
      headYaw=-12, headRoll=10, handR=4,),
    P(yaw=-10, roll=8, pitch=-6, ty=-2, legLX=-10, legRX=10, kneeL=18, kneeR=18,
      armLZ=140, armRZ=-34, armLX=-10, armRX=-30, elbL=16, elbR=56,
      headRoll=-12, handR=4,),
    P(pitch=2, ty=6, kneeL=22, kneeR=22, armLZ=62, armRZ=-62,
      armLX=-52, armRX=-52, elbL=80, elbR=80, headRoll=12, headYaw=8,
      handL=1, handR=4,),
    P(yaw=-8, pitch=0, ty=0, armLZ=18, armRZ=-78, armLX=-16, armRX=-72,
      elbL=20, elbR=88, handL=3, handR=4, headPitch=-6, headYaw=10,),
]

POSES = [THRILLER, MOONWALK, HORSE_GLIDE, WAVE, DANGEROUS, BASKETBALL]
assert len(POSES) == ND and all(len(s) == NF for s in POSES) and all(len(p) == NP for s in POSES for p in s)

# ---------------- 篮球轨迹（角色空间绝对坐标，原点为髋） ----------------
# 前 5 套：按该帧右手腕 FK 自动贴合手掌；第 6 套：接球→运球→胯下→换手→铁山靠→顶胯→胸前→定格
BALL_TRACK = [
    (0, -30, -18), (20, 6, -16), (0, 26, -6), (18, -26, -16),
    (24, -20, -12), (16, -36, -16), (0, -28, -18), (22, -30, -14),
]

def _fk_wrist_r(p):
    """与固件 drawFigure 完全同构的右上肢正向运动学，返回右手末端 hdR。"""
    import math
    def limb_dir(az, ax):
        a, b = math.radians(ax), math.radians(az)
        return (-math.sin(b)*math.cos(a), math.cos(b)*math.cos(a), math.sin(a))
    def rotx(v, a):
        c, s = math.cos(a), math.sin(a)
        return (v[0], v[1]*c - v[2]*s, v[1]*s + v[2]*c)
    def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
    def mul(a, s): return (a[0]*s, a[1]*s, a[2]*s)
    shR = (SKEL["shoulderW"], -SKEL["torso"] + 2 - p[IDX["shrugR"]]*6, 0)
    armRu = limb_dir(p[IDX["armRZ"]], p[IDX["armRX"]])
    armRf = rotx(armRu, -math.radians(p[IDX["elbR"]]))
    elR = add(shR, mul(armRu, SKEL["upperArm"]))
    wrR = add(elR, mul(armRf, SKEL["foreArm"]))
    return add(wrR, mul(rotx(armRf, -math.radians(8)), SKEL["handL"]))

def _fill_ball():
    """把每帧 ballX/Y/Z 写成角色空间绝对球心坐标（覆盖 P(ball...) 传入的占位值）。"""
    for d, seq in enumerate(POSES):
        for k, p in enumerate(seq):
            if d == ND - 1:
                x, y, z = BALL_TRACK[k]
            else:
                w = _fk_wrist_r(p)
                x, y, z = w[0], w[1] - 1.0, w[2] - 9.0
            p[IDX["ballX"]], p[IDX["ballY"]], p[IDX["ballZ"]] = x, y, z

# ---------------- 骨架尺寸（模型单位；整体 gScale 缩放到屏幕 75% 高） ----------------
SKEL = dict(torso=46, neck=9, headW=10, headH=13, headD=9,
            shoulderW=17, hipW=10,
            upperArm=24, foreArm=22, handL=8,
            thigh=30, shin=28, foot=12,
            boxW=8.5, boxD=7.0,      # 肢体平均宽/厚
            torsoW=19, torsoD=11,
            ballR=9.0,               # 篮球半径
            hairH=7.0, hairR=10.4)   # 银灰发体积

_fill_ball()                          # 依赖 SKEL，须在骨架尺寸之后调用

# ---------------- 配色（RGB565 分量 0..31/0..63/0..31，按标准实物分层） ----------------
# 中分银灰发 / 银色项链 / 黑色上衣 / 白色背带的灰色背带裤 / 橙色篮球
PAL = dict(
    black=(0, 0, 0),
    top=(4, 9, 5),           # #21282A 黑色上衣主体（黑背景上仍可读轮廓）
    topH=(7, 14, 9),         # #394850 受光（袖/肩线）
    topD=(1, 4, 3),          # 暗部
    overall=(17, 36, 19),    # #8B939B 灰色背带裤
    overallH=(21, 44, 23),   # 受光
    overallD=(10, 22, 12),   # 暗部
    strap=(28, 59, 29),      # #E5EFF0 白色背带
    buckle=(25, 52, 27),     # 银色金属扣
    hair=(20, 44, 23),       # #A5B2BC 银灰发
    hairH=(26, 56, 29),      # 发丝高光
    hairD=(13, 28, 16),      # 发根暗部
    silver=(20, 44, 22),     # 冷银灰项链（明显暗于白背带，避免混淆）
    silverH=(31, 63, 31),    # 银饰高光
    skin=(24, 38, 14),       # #C69A72 肤色
    skinD=(18, 28, 10),      # 肤色暗部
    shoe=(2, 4, 3),          # 黑鞋
    sock=(27, 55, 27),       # 白袜
    ball=(29, 30, 5),        # #ED7A29 篮球橙
    ballH=(31, 42, 8),       # 球面受光橙
    ballLine=(10, 12, 3),    # 深棕沟槽（细，非纯黑宽带）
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
    L.append("// 自动生成，请勿手改：dance_data.py -> 骨架/配色/相机/6 套标准舞步关键帧")
    L.append("// 姿势参数索引（与 dance_data.py 的 IDX 一致）")
    for k, i in IDX.items():
        L.append("#define P_%-9s %d" % (k.upper(), i))
    L.append("#define NP %d" % NP)
    L.append("#define NF %d" % NF)
    L.append("#define ND %d" % ND)
    L.append("static const uint16_t DANCE_PERIOD_MS[%d] = {%s};" % (ND, ",".join(str(x) for x in PERIOD)))
    L.append("// 每套舞步专属相机：{yaw(deg), pitch(deg), zoom}")
    L.append("static const float DANCE_CAM[%d][3] = {%s};" % (
        ND, ",".join("{%s}" % ",".join(_fmt(v) for v in c) for c in CAM)))
    L.append("// 插值模式 0=hold-snap 1=catmull-rom 2=smoothstep；次级动作幅度")
    L.append("static const uint8_t DANCE_EASE[%d] = {%s};" % (ND, ",".join(str(x) for x in EASE_ID)))
    L.append("static const float DANCE_SEC[%d] = {%s};" % (ND, ",".join(_fmt(x) for x in SEC)))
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
    L.append("// %d 套 x %d 关键帧 x %d 参数（角度/长度单位见文件头）" % (ND, NF, NP))
    L.append("static const float POSES[%d][%d][%d] = {" % (ND, NF, NP))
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
    body = "var NP=%d,NF=%d,ND=%d;\n" % (NP, NF, ND)
    body += "var PERIOD=%s;\n" % ("[" + ",".join(str(x) for x in PERIOD) + "]")
    body += "var CAM=[" + ",".join("[%s]" % ",".join(_fmt(v) for v in c) for c in CAM) + "];\n"
    body += "var EASE=%s;\n" % ("[" + ",".join(str(x) for x in EASE_ID) + "]")
    body += "var SEC=%s;\n" % ("[" + ",".join(_fmt(x) for x in SEC) + "]")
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
