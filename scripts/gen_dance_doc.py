# -*- coding: utf-8 -*-
"""生成《舞：从买到玩》图文说明（离线 HTML，图片走相对路径 界面图/）。舞步章节直接由 dance_data.py 生成。"""
import os
import re
import html as H
import dance_data as DD

OUTS = [r"E:\单片机项目\舞\舞-从买到玩.html",
        r"E:\单片机项目\舞\舞-一键包\舞-从买到玩.html"]

CSS = """
body{max-width:980px;margin:36px auto;padding:0 22px 60px;color:#1f2937;background:#fff;font:16px/1.85 system-ui,-apple-system,"Microsoft YaHei","PingFang SC",sans-serif}
h1{font-size:31px;line-height:1.35;margin-bottom:6px;color:#0f2438}
h2{margin-top:38px;border-top:1px solid #dbe4ec;padding-top:20px;font-size:22px;color:#0f2438}
h3{margin-top:26px;font-size:17.5px;color:#163a5a}
h4{font-size:15.5px;margin:18px 0 8px;color:#163a5a}
p{margin:12px 0}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:14.5px}
th,td{border:1px solid #c3d1dd;padding:8px 10px;text-align:left;vertical-align:top}
th{background:#e8f1f7;color:#12314d}
tr:nth-child(even) td{background:#fafcfe}
code,pre{background:#f1f5f9;font-family:"DejaVu Sans Mono",Consolas,"Courier New",monospace}
code{padding:2px 5px;border-radius:3px;font-size:13.5px}
pre{padding:14px;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:8px;border:1px solid #dbe4ec}
.note{background:#f1f8fc;border-left:4px solid #1f7a9c;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
.warn{background:#fff7ec;border-left:4px solid #d98b2b;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
.danger{background:#fff1ee;border-left:4px solid #d95330;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
.good{background:#f0fbf5;border-left:4px solid #1f9d68;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
li{margin:7px 0}
a{color:#154886}
figure{margin:18px 0 8px;text-align:center}
figure img{max-width:100%;border-radius:12px;border:1px solid #d7dde5;box-shadow:0 6px 24px rgba(15,35,60,.12);background:#000}
figcaption{font-size:13.5px;color:#5c6675;margin-top:8px;line-height:1.65;text-align:left}
.shots{display:flex;gap:16px;align-items:flex-start;margin:16px 0}
.shots figure{flex:1;margin:0}
.toc{background:#f7fafc;border:1px solid #dbe4ec;border-radius:10px;padding:12px 18px;margin:18px 0;font-size:14.5px}
.toc a{margin-right:14px;white-space:nowrap}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12.5px;font-weight:700;margin-right:6px;vertical-align:1px}
.tag.a{background:#e3f4ec;color:#146c43}.tag.b{background:#e8f0fb;color:#1d4f91}
@media(max-width:720px){.shots{flex-direction:column}}
@media print{body{margin:0;max-width:none;font-size:12.5px}h2{break-after:avoid}table,.note,.warn,.danger,.good,figure{break-inside:avoid}a{color:inherit}.toc{display:none}}
"""

EN = ["thriller", "moonwalk", "horse-glide", "wave", "dangerous", "ji-ni-tai-mei"]
NUMS = ["①", "②", "③", "④", "⑤", "⑥"]
PICK = [1, 0, 2, 3, 0, 0]


def esc(s): return H.escape(str(s), quote=False)


def dance_sections():
    out = []
    for i, d in enumerate(DD.DANCES):
        en = EN[i]
        pts = "".join("<li>%s</li>" % esc(p) for p in d["points"])
        out.append("""
<h3 id="d%d">%s %s · %s <span class="tag b">%s</span></h3>
<p>%s</p>
<div class="shots">
<figure><img src="界面图/screen-%s-f%d.png" alt="%s 画面">
<figcaption>%s 的 3D 舞者画面（8 关键帧循环中的代表帧）。</figcaption></figure>
<figure><img src="界面图/strip-%s.png" alt="%s 分解条">
<figcaption>分解条：本套舞步 8 个关键帧按顺序展开，帧间线性插值后循环播放。</figcaption></figure>
</div>
<figure><img src="界面图/strip-%s.png" alt="%s 八帧分解">
<figcaption>%s · 8 关键帧分解（周期 %d ms，21 FPS，专属相机角度）。</figcaption></figure>
<h4>动作标准要领</h4>
<ol>%s</ol>
<div class="note"><b>权威出处：</b>%s</div>
""" % (i, NUMS[i], esc(d["cn"]), esc(d["en"]), esc(d["tag"]), esc(d["brief"]),
       en, PICK[i], esc(d["cn"]), esc(d["cn"]), en, esc(d["en"]),
       en, esc(d["en"]), esc(d["en"]), d["period"], pts, esc(d["sources"])))
    return "".join(out)


BODY = r"""
<h1>舞 · 3D 舞者：从买到玩</h1>
<p>版本：V2.0 · 适用于 <b>ESP32-S3 N16R8（16MB Flash + 8MB PSRAM）+ 1.54 英寸 ST7789 240×240 SPI 屏</b>，
透过<b>分棱镜</b>观察。屏幕<b>纯黑背景在棱镜里就是透明</b>，画面里只有一个 3D 小人：
<b>中分银灰发、银色项链、黑色上衣、白色背带的灰色背带裤，手拿篮球</b>，没有舞台、地面、光晕或任何多余元素。
上电<b>默认自动循环轮播</b>六套舞步；手机连热点后可选
<b>Thriller / Moonwalk / 马步前移 / Wave 电流 / Dangerous / 鸡你太美</b> 六套舞步，点「播放」，
板子与手机 canvas 用<b>同一套骨骼关键帧、同一相位</b>同步演出；手机另外显示每套舞步的
<b>标准要领与权威出处</b>。本指引与全部图片都在本地，双击即可离线阅读。</p>

<figure><img src="界面图/ui-overview.png" alt="界面总览">
<figcaption>界面总览：六套标准舞步的 3D 画面（各取代表帧），以及分棱镜成像前后对照。</figcaption></figure>

<div class="toc"><b>目录：</b>
<a href="#buy">一、从买到接线</a><a href="#flash">二、一键烧录</a><a href="#play">三、手机怎么玩</a>
<a href="#routines">四、六套舞步详解</a><a href="#prism">五、成像与颜色</a>
<a href="#tech">六、3D 技术实现</a><a href="#files">七、文件与源码</a></div>

<h2 id="buy">一、从买到接线</h2>
<table><tr><th>物件</th><th>规格 / 说明</th></tr>
<tr><td>开发板</td><td>ESP32-S3-N16R8（16MB Flash + 8MB OPI PSRAM），Type-C 口</td></tr>
<tr><td>屏幕</td><td>1.54 英寸 ST7789，240×240，SPI 接口</td></tr>
<tr><td>分棱镜</td><td>一次反射式分光棱镜 / 半透半反镜片，用于把屏幕画面叠到现实视野</td></tr>
<tr><td>线材</td><td>Type-C 数据线（供电 + 烧录）、杜邦线若干</td></tr></table>
<p><b>引脚对照（与赛博鱼缸 / 一起捉水母 / 星球 / 卜 完全一致）：</b></p>
<pre>SCK = 12    MOSI = 11    CS = 10    DC = 9    RST = 8
BL  = 3V3   VCC = 3V3    GND = GND  BOOT = 板载 IO0</pre>
<figure><img src="界面图/wiring.svg" alt="接线示意">
<figcaption>接线示意：按上表把屏幕接到开发板，BL 与 VCC 都接 3V3，无需背光控制脚。</figcaption></figure>

<h2 id="flash">二、一键烧录</h2>
<ol>
<li>把 <code>舞-一键包</code> 整个文件夹（或直接解压 <code>舞-一键包.zip</code>）放到任意路径，中文、空格路径都可以。</li>
<li>用 Type-C 数据线连接板子与电脑，Windows 设备管理器会多出一个 COM 口。</li>
<li>双击 <code>一键烧录.bat</code>，按提示输入 COM 口号（例如 <code>COM3</code>）后回车。</li>
<li>脚本自动调用同目录 <code>esptool.exe</code>，把 <code>divination 风格</code> 的 16MB 合并镜像
<code>dance-merged-16MB.bin</code> 写到 <code>0x0</code>，出现 <b>Hash of data verified</b> 即成功。</li>
<li>板子自动重启，屏幕显示待机的 3D 舞者；电脑 WiFi 列表出现热点 <b>Dance</b>（无密码）。</li>
</ol>
<div class="warn"><b>如果提示找不到端口：</b>先安装 <code>工具下载/</code> 里的 USB 转串口驱动（CP210x / CH34x 任选其一，视板载芯片），
或按住 BOOT 键再插线进入下载模式。烧录 bat 为 GBK + CRLF 编码、<code>chcp 936</code>、<code>%~dp0</code> 相对路径，
任意解压位置都能直接运行。</div>
<figure><img src="界面图/flash-tool.svg" alt="烧录示意">
<figcaption>一键烧录：esptool 以 460800 波特率写入 16MB 合并镜像，末尾校验哈希。</figcaption></figure>

<h2 id="play">三、手机怎么玩</h2>
<ol>
<li>手机 WiFi 连到 <b>Dance</b>（开放网络，无密码）。</li>
<li>浏览器打开 <b>http://192.168.4.1</b>。</li>
<li>在「舞步 / ROUTINES」里选一套，点 <b>播放 · PLAY</b>；板子与手机同步开始 3D 演出，
下方英文舞步名与板子一致。手动选舞后<b>自动轮播暂停 60 秒</b>，随后恢复轮播。</li>
<li><b>再来一次</b> 从头播放，<b>停止</b> 暂停，<b>自动轮播 AUTO</b> 开关可随时开启/关闭；
板载 <b>BOOT 键短按</b> 播放、<b>长按</b> 换下一套。</li>
<li>手机比板子多显示：该舞步的<b>标准要领（逐条）</b>、<b>权威出处</b>、周期与关键帧数，以及成像校准区。</li>
</ol>
<figure><img src="界面图/web-ui.png" alt="手机控制台示意">
<figcaption>手机控制台示意：上半是同步的 3D 画面，中部是六套舞步与播放控制，下部是舞步详解与成像校准。</figcaption></figure>
<div class="note"><b>接口（供二次开发）：</b><code>/s</code> 返回
<code>{"d","pl","t","per","auto","hold","flip","warp","shift","fps"}</code>（当前舞步、播放中、已播毫秒、周期、自动轮播、剩余暂停秒数、翻转、几何校准、帧率）；
<code>/a?act=dance&amp;id=0..5</code> 选并播放，<code>play</code> / <code>again</code> 重播，<code>stop</code> 停止，
<code>auto&amp;v=0|1</code> 自动轮播开关，
<code>flip&amp;v=</code> / <code>warp&amp;v=</code> / <code>shift&amp;v=</code> / <code>cal</code> 做分棱镜校准。</div>

<h2 id="routines">四、六套舞步详解</h2>
<p>每套舞步按权威资料逐拍设计 <b>8 个关键帧</b>，按舞步质感选用 <b>线性 / Catmull-Rom / smoothstep / 定格缓动</b>
插值成连续循环（3.2~4.0 秒一轮），由 <b>31 维姿势参数</b>驱动层级骨骼：
躯干 / 头 / 发型 / 双肩耸动 / 上臂与前臂 / 手掌 / 大腿与小腿 / 脚踝 / 篮球球心，
共 6 套 × 8 帧；每套有<b>专属相机角度</b>（太空步取 62° 侧后 3/4 视角让后滑可读、Wave 严格正面、
马步前移俯视 14°）。以下「动作标准要领」与「权威出处」在手机网页上也可逐条查看。</p>
""" + dance_sections() + r"""

<h2 id="prism">五、成像与颜色</h2>
<div class="note">
<b>关于分棱镜成像（字体正反）：</b>一次反射式分棱镜做的是<b>左右（水平）镜像</b>，
不是 180° 旋转，也不是上下镜像。因此板子默认 <code>flip=1</code>，推屏前对<b>整帧做水平镜像补偿</b>：
LCD 原始输出上字左右相反但上下正常；透过棱镜看到的就是<b>字正</b>的画面。
若棱镜装法不同，在手机网页「PRISM IMAGING / 分棱镜成像」里换 不翻转 / 180° 翻转 / 垂直镜像，
另有垂直拉伸与画面上下两条滑杆做几何校准；<code>/a?act=cal</code> 恢复默认。手机 canvas 显示的始终是「棱镜成像后」的画面。
</div>
<div class="warn">
<b>关于颜色：</b>帧缓冲是标准小端 RGB565，推屏前 <code>frameOut()</code> 统一 <code>__builtin_bswap16</code>
转成大端再交给 <code>SPI.writeBytes()</code>，与既有项目 <code>BSWAP16</code> 一致；少了这步会出现整帧彩虹油膜色。
配色按「唱、跳、Rap、篮球」标志造型取：银灰发 <code>#C9D2D6</code>、银项链 <code>#D8E4E8</code>、
黑上衣 <code>#21282A</code> / 受光 <code>#394850</code>、灰背带裤、白背带 <code>#E5EFF0</code>、
篮球 <code>#ED7A29</code> + 深棕沟槽、肤色 <code>#C9976B</code>。<b>纯黑背景在棱镜里即透明，不画光晕、地面、舞台或任何多余装饰。</b>
</div>
<div class="shots">
<figure><img src="界面图/screen-lcd-hmirror.png" alt="LCD 原始输出">
<figcaption>① LCD 原始输出：整帧水平镜像补偿后，字左右相反但上下正常。</figcaption></figure>
<figure><img src="界面图/screen-prism-result.png" alt="分棱镜成像后">
<figcaption>② 分棱镜成像后：字是正的，只有悬浮的舞者，黑底透明。</figcaption></figure>
</div>

<h2 id="tech">六、3D 技术实现</h2>
<ul>
<li><b>单一数据源：</b><code>dance_data.py</code> 生成 <code>Dance/dance_data.h</code>（C 宏 + 关键帧数组）与
<code>poses_js.txt</code>（注入 <code>web.h</code>），<code>gen_dance_preview.py</code> 直接 import 它；
固件 C++ / 网页 JS / 界面图模拟器三端严格同构，画面一致。</li>
<li><b>相机与真透视：</b>每套舞步 <code>CAM[6]</code> 给出 yaw / pitch / zoom，先按 yaw 绕 Y 轴、pitch 绕 X 轴
旋转角色空间，再用 <code>s = FOCL/(FOCL+Z) * zoom</code> 投影（FOCL=260），近大远小真实；
这是 V2.0 「不够 3D」的主要改进。</li>
<li><b>层级骨骼正向运动学：</b>躯干 → 头 → 发型、躯干 → 肩 → 上臂 → 前臂 → 手、躯干 → 髋 → 大腿 → 小腿 → 脚，
逐级乘旋转矩阵；<code>yaw / pitch / roll</code> 与 <code>shrug / elbow / knee / ankle / ballX,Y,Z</code> 共 31 个通道。</li>
<li><b>3D 面片渲染：</b>肢体用 <b>8 面棱柱</b>（带侧面明暗）、头部用面片盒、篮球用 12×8 球面网格加沟槽；
半兰伯特光照 <code>0.42 + 0.58*(0.5+0.5*d)</code> 加高光项，按深度排序后填充，21 FPS。</li>
<li><b>节奏：</b><code>DANCE_PERIOD_MS[6] = {4000, 3200, 3200, 3600, 4000, 4000}</code>，
相位 = <code>(millis() - startMs) % period</code>，按每套 <code>ease</code> 在 8 个关键帧间插值，循环播放不跳帧；
上电默认每套播 2 个周期后自动切下一套（<code>AUTO_LOOPS=2</code>），手动干预暂停 60 秒。</li>
<li><b>字节序与帧缓冲：</b>两块 240×240×2 帧缓冲（内部 RAM + PSRAM），
<code>frameOut()</code> 处理 <code>xLut / yLut</code>（镜像 + 拉伸 + 上下位移）后整帧 <code>__builtin_bswap16</code> 推屏。</li>
</ul>

<h2 id="files">七、文件与源码</h2>
<ul>
<li><code>舞-一键包/</code>：<code>一键烧录.bat</code>、<code>esptool.exe</code>、<code>dance-merged-16MB.bin</code>、
四段固件、<code>先看我.txt</code>、<code>工具下载/</code>、<code>界面图/</code>、<code>源码/</code>、本说明。</li>
<li><code>界面图/</code>：49 张屏幕画面（待机 + 六套 × 8 关键帧）、6 张分解条、成像对照、总览、手机控制台、网页离线预览、硬件矢量图。</li>
<li><code>dance-source/</code>：完整 Arduino 工程（<code>Dance/</code>）、<code>dance_data.py</code>、
<code>inject_poses.py</code>、<code>gen_dance_preview.py</code>、<code>gen_dance_ui.py</code>、
<code>gen_dance_doc.py</code>、<code>build_dance_pkg.py</code>、<code>build_dance_repo.py</code>、
<code>push_dance_repo.py</code>。</li>
<li><code>cyber-dance/</code>：GitHub 仓库镜像（源码、CI、Pages、Release 素材）；在线说明页见仓库 Pages。</li>
</ul>
<div class="good">
<b>玩得开心。</b>本项目为 Michael Jackson 经典舞步与「鸡你太美」网络文化模因的 3D 显示与致敬演示，
动作要领与出处整理自公开教学与媒体报道，非官方编舞教材；服装与人物形象为原创低多边形演绎。
</div>
"""


def main():
    doc = ("<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"utf-8\">\n"
           "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
           "<title>舞 · 3D 舞者：从买到玩</title>\n<style>" + CSS + "</style>\n</head>\n<body>\n"
           + BODY + "\n</body>\n</html>\n")
    # 修正一处镜像名笔误
    doc = doc.replace("<code>divination 风格</code> 的 16MB 合并镜像", "16MB 合并镜像")
    for p in OUTS:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(doc)
        print(p, len(doc), "bytes")
    refs = re.findall(r'<img src="界面图/([^"]+)"', doc)
    miss = []
    for img in refs:
        for base in (r"E:\单片机项目\舞", r"E:\单片机项目\舞\舞-一键包"):
            if not os.path.exists(os.path.join(base, "界面图", img)):
                miss.append(os.path.join(base, "界面图", img))
    print("image refs:", len(refs), "missing:", len(miss))
    for m in miss: print("  MISSING", m)
    if miss: raise SystemExit("missing interface images")


if __name__ == "__main__":
    main()
