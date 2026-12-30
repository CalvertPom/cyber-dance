# -*- coding: utf-8 -*-
"""组装 E:\\单片机项目\\舞\\cyber-dance GitHub 仓库（与其他项目同结构）。"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.join(ROOT, "Dance")
DEST = r"E:\单片机项目\舞"
R = os.path.join(DEST, "cyber-dance")
PKG = os.path.join(DEST, "舞-一键包")
DOC = os.path.join(DEST, "舞-从买到玩.html")
IMGS = os.path.join(DEST, "界面图")
OWNER = "CalvertPom"
REPO_NAME = "cyber-dance"
VERSION = "2.0.0"


def w(rel, text, enc="utf-8"):
    p = os.path.join(R, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    data = text.encode(enc)
    if enc.lower() in ("gbk", "cp936", "gb2312"):
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    open(p, "wb").write(data)


def cp(src, rel):
    p = os.path.join(R, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(src, p)


os.makedirs(R, exist_ok=True)

# ---------- 换行/编码规则 ----------
w(".gitattributes", """* text=auto
*.bat -text
*.yml text eol=lf
*.py text eol=lf
*.md text eol=lf
""")

# ---------- Arduino 工程 ----------
for n in os.listdir(DEV):
    if n.endswith((".ino", ".h")):
        cp(os.path.join(DEV, n), os.path.join("Dance", n))

# ---------- 生成脚本 ----------
SCRIPTS = ["dance_data.py", "inject_poses.py", "gen_dance_preview.py",
           "gen_dance_ui.py", "gen_dance_doc.py", "build_dance_pkg.py",
           "build_dance_repo.py", "push_dance_repo.py"]
for n in SCRIPTS:
    p = os.path.join(ROOT, n)
    if os.path.exists(p): cp(p, os.path.join("scripts", n))

# ---------- 固件 ----------
cp(os.path.join(PKG, "dance-merged-16MB.bin"), os.path.join("firmware", "dance-merged-16MB.bin"))
cp(os.path.join(PKG, "一键烧录.bat"), os.path.join("firmware", "一键烧录.bat"))
cp(os.path.join(PKG, "先看我.txt"), os.path.join("firmware", "先看我.txt"))
for n in os.listdir(os.path.join(PKG, "firmware")):
    cp(os.path.join(PKG, "firmware", n), os.path.join("docs", "firmware", n))

# ---------- 说明与界面图 ----------
cp(DOC, os.path.join("docs", "舞-从买到玩.html"))
for n in os.listdir(IMGS):
    cp(os.path.join(IMGS, n), os.path.join("docs", "images", n))

# ---------- extras ----------
for n in os.listdir(os.path.join(PKG, "工具下载")):
    cp(os.path.join(PKG, "工具下载", n), os.path.join("extras", "工具下载", n))
cp(os.path.join(PKG, "firmware", "烧录地址与设置.txt"), os.path.join("extras", "烧录地址与设置.txt"))
cp(os.path.join(PKG, "源码", "编译烧录说明.txt"), os.path.join("extras", "编译烧录说明.txt"))

# ---------- ESP Web Tools ----------
manifest = {
    "name": "舞 · 3D 舞者 Dance",
    "version": VERSION,
    "new_install_prompt_erase": True,
    "new_install_improv_wait_time": 0,
    "builds": [{
        "chipFamily": "ESP32-S3",
        "parts": [
            {"path": "firmware/bootloader.bin", "offset": 0},
            {"path": "firmware/partitions.bin", "offset": 32768},
            {"path": "firmware/boot_app0.bin", "offset": 57344},
            {"path": "firmware/dance.bin", "offset": 65536},
        ]
    }]
}
w("docs/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

INDEX = '''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>舞 Dance · 烧录</title>
<style>*{box-sizing:border-box}body{margin:0;background:#03070d;color:#eafcff;font:16px/1.75 system-ui,"Microsoft YaHei",sans-serif}main{max-width:880px;margin:5vh auto;padding:30px;border:1px solid #1d5a75;border-radius:16px;background:#081a28;box-shadow:0 12px 48px rgba(0,0,0,.6)}header{margin:-30px -30px 24px;padding:10px 18px;background:#146e8a;color:#fff;font-weight:700;border-radius:16px 16px 0 0}h1{font-size:30px;line-height:1.25;margin:0 0 12px;color:#eafcff}a{color:#8fe4ff}button,.download{display:inline-block;padding:11px 20px;border:1px solid #3fb6d4;border-radius:12px;background:#146e8a;color:#fff;font:inherit;cursor:pointer;text-decoration:none}section{margin-top:26px}figcaption,small{font-size:13px;color:#8fb6cc}code{background:#123049;padding:2px 6px;border-radius:4px}table{border-collapse:collapse;width:100%;background:#0e2a41}td,th{border:1px solid #2b5670;text-align:left;padding:7px 11px}.notice{padding:14px;background:#102c42;border-left:4px solid #3fb6d4;border-radius:0 8px 8px 0}.actions{display:flex;gap:12px;flex-wrap:wrap;align-items:center}figure{margin:14px 0 0}figure img{width:100%;display:block;border:1px solid #2b5670;border-radius:10px}@media(max-width:600px){main{margin:16px;padding:20px}header{margin:-20px -20px 22px}h1{font-size:25px}}</style>
<script type="module" src="https://unpkg.com/esp-web-tools@10.5.2/dist/web/install-button.js?module"></script>
<main><header>Dance — Install</header>
<h1>舞：把一个 3D 舞者放进分棱镜里。</h1>
<p>ESP32-S3 + ST7789 240×240 的<b>分棱镜 3D 舞者</b>。屏幕纯黑在棱镜里就是透明，画面里只有一个<b>中分银灰发、银色项链、黑色上衣、白色背带的灰色背带裤、手拿篮球</b>的 3D 小人，没有舞台、地面、光晕或任何多余元素；<b>上电默认自动循环轮播六套舞步</b>，手机连热点可手动选舞并点「播放」，板子与手机 canvas 同步演出，手机另有动作要领与权威出处。无 App、无云服务。</p>
<figure><img src="images/ui-overview.png" alt="舞者界面总览：六套舞步与分棱镜成像对照"><figcaption>六套标准舞步的 3D 画面（各取代表帧），以及「LCD 水平镜像原始输出 / 分棱镜成像后」对照。</figcaption></figure>
<div class="notice"><b>六套舞步：</b>Thriller（僵尸步 + 爪手 + 头向右急抽）、Moonwalk（backslide 四相位，取 62° 侧后 3/4 视角让后滑可读）、马步前移（低重心 heel-toe 前行，俯视 14°）、Wave 电流（严格正面，指→腕→肘→肩→胸顺序波）、Dangerous（抓帽檐 / lunge / 机械转身 / point 定格）、鸡你太美（接球→胯下运球→铁山靠→顶胯背带→持球定格，「鸡你太美」为「只因你太美」空耳模因名）。每套 8 关键帧、专属相机角度，3.2~4.0 秒循环。<br><b>动作标准与权威资料：</b>CNN《Thriller at 40》、NBC Motown 25、dancesensei《How to Moonwalk: 4-Stage Guide》、Howcast 系列、KnowTheSteps《Side Glide》、udansa 手臂 Wave 8 拍表、1993 全美音乐奖首演、维基百科「蔡徐坤篮球视频事件」、NBA 2019 新春贺岁宣传片；辨误：anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地定格，非前移步法。<br><b>成像与颜色：</b>一次反射式分棱镜做的是<b>左右（水平）镜像</b>，默认 <code>flip=1</code> 整帧水平镜像补偿；<code>frameOut()</code> 统一 <code>__builtin_bswap16</code>，帧缓冲小端 RGB565 转推屏大端，与既有项目 <code>BSWAP16</code> 一致，直接看 LCD 也不偏色。<br><b>三端同构：</b><code>dance_data.py</code> 单一数据源生成 <code>dance_data.h</code> 与 <code>poses_js.txt</code>，固件 C++ / 网页 JS / 界面图模拟器用同一份 31 维关键帧、每套 CAM[6] 专属 yaw/pitch/zoom 真透视投影与层级骨骼正向运动学，画面严格一致（已做面数与投影坐标同构校验）。V2.0 用 8 面棱柱肢体 + 半兰伯特光照 + 高光，比 V1.0 的方块面片立体得多。</div>
<section class="actions"><esp-web-install-button manifest="manifest.json"><button slot="activate">连接开发板并安装 V2.0</button><span slot="unsupported">当前浏览器不支持 Web Serial，请换电脑 Chrome / Edge，或下载固件用 esptool 烧录。</span><span slot="not-allowed">请使用 HTTPS 打开此页面。</span></esp-web-install-button><a class="download" href="https://github.com/CalvertPom/cyber-dance/releases/latest">下载一键包</a><a class="download" href="舞-从买到玩.html">从买到玩图文指引</a></section>
<p><small>需电脑 Chrome / Edge、<b>能传数据</b>的 Type-C 线。iPhone 可以用手机网页控制台，但不能用 USB 烧录。</small></p>
<section><h2>接线（断电操作）</h2><table><tr><th>ST7789 屏幕</th><th>ESP32-S3</th></tr><tr><td>GND</td><td>GND</td></tr><tr><td>VCC / BL</td><td>3V3</td></tr><tr><td>SCL / SCK</td><td>GPIO12</td></tr><tr><td>SDA / MOSI</td><td>GPIO11</td></tr><tr><td>RST / DC / CS</td><td>GPIO8 / GPIO9 / GPIO10</td></tr></table><p><small>屏幕与板子都是公排针，用母对母杜邦线直插，全程免焊接。SDA/SCL 是 SPI 数据/时钟，不是 I²C。</small></p></section>
<section><h2>安装之后</h2><ol><li>板子启动后屏幕为纯黑背景（棱镜里即透明），中央是 3D 舞者，下方为舞步名；<b>默认自动循环轮播六套</b>（每套 2 个周期）。</li><li>手机连热点 <b>Dance</b>（无密码），打开 <a href="http://192.168.4.1/">http://192.168.4.1/</a>，提示「无互联网」选保持连接。</li><li>网页里选一套舞步、点「播放 · PLAY」：板子与手机 canvas 用同一相位同步演出，自动轮播暂停 60 秒；手机下方可看逐条标准要领与权威出处，「自动轮播 AUTO」可随时开关。</li><li>若棱镜里字左右反或上下颠倒，在「PRISM IMAGING」里换一种翻转；斜看压扁用两条校准滑杆。BOOT 键短按播放，长按换下一套。</li></ol></section>
<section><h2>源码构建</h2><p><small>Arduino CLI 安装 <code>esp32:esp32@3.2.1</code> 与 Adafruit GFX 1.13.0 / ST7735-ST7789 1.12.0 / BusIO 1.17.4，运行 <code>python3 scripts/build.py</code>；也可用 Arduino IDE 打开 <code>Dance/Dance.ino</code>，选 ESP32S3 Dev Module、16MB Flash、OPI PSRAM、Huge APP。<code>scripts/dance_data.py</code> 可重建关键帧数据，<code>scripts/gen_dance_preview.py</code> 可重出界面图。</small></p></section>
<p><a href="https://github.com/CalvertPom/cyber-dance">源码、完整说明与问题反馈</a> · <a href="https://esphome.github.io/esp-web-tools/">ESP Web Tools</a></p><small>V2.0 · MIT · 本项目为经典舞步与「鸡你太美」网络文化模因的 3D 显示与致敬演示，非官方编舞教材 · 无云服务</small></main></html>
'''
w("docs/index.html", INDEX)

# ---------- README ----------
README = open(os.path.join(DEST, "README.md"), encoding="utf-8").read()
w("README.md", README)
w("LICENSE", """MIT License

Copyright (c) 2026 CalvertPom

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""")

# ---------- CI ----------
BUILD_YML = r'''name: Build firmware and release

on:
  push:
    branches: [main]
    paths-ignore:
      - "docs/firmware/**"
  workflow_dispatch:

permissions:
  contents: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: arduino/setup-arduino-cli@v2
      - name: Install ESP32 core and Adafruit libraries
        run: |
          arduino-cli core update-index
          arduino-cli core install esp32:esp32@3.2.1
          arduino-cli lib install "Adafruit GFX Library@1.13.0" "Adafruit ST7735 and ST7789 Library@1.12.0" "Adafruit BusIO@1.17.4"
      - name: Verify firmware builds from source
        run: python3 scripts/build.py
      - name: Package Windows one-click archive
        run: |
          mkdir -p release/firmware release/工具下载 release/界面图 release/源码
          cp firmware/dance-merged-16MB.bin release/
          cp "firmware/一键烧录.bat" release/
          cp "firmware/先看我.txt" release/
          cp docs/firmware/*.bin release/firmware/
          sha256sum firmware/dance-merged-16MB.bin | sed 's#  firmware/#  #' > release/firmware/SHA256SUMS.txt
          cat docs/firmware/SHA256SUMS.txt >> release/firmware/SHA256SUMS.txt
          cp "extras/烧录地址与设置.txt" release/firmware/
          cp extras/工具下载/* release/工具下载/
          cp -r docs/images/. release/界面图/
          cp "docs/舞-从买到玩.html" "release/舞-从买到玩.html"
          cp Dance/* scripts/dance_data.py scripts/inject_poses.py release/源码/ 2>/dev/null || true
          curl -fsSL https://github.com/espressif/esptool/releases/download/v5.3.0/esptool-v5.3.0-windows-amd64.zip -o esptool.zip
          unzip -oq esptool.zip -d esptool_tmp
          find esptool_tmp -name "esptool.exe" -exec cp {} release/esptool.exe \;
          mkdir -p pkg
          cp -r release "pkg/舞-一键包"
          (cd pkg && zip -q -r ../dance-firmware.zip "舞-一键包")
          ls -la dance-firmware.zip
      - uses: softprops/action-gh-release@v2
        with:
          tag_name: v2.0.0
          name: 舞 Dance V2.0 · 3D 舞者 / 6 套 / 自动轮播
          body: |
            V2.0：更精致的 3D 表现——真透视投影 + 每套专属相机角度（太空步 62° 侧后 3/4 视角让后滑可读、
            Wave 严格正面、马步前移俯视 14°）、8 面棱柱肢体、半兰伯特光照 + 高光、12×8 球面篮球；
            造型换为中分银灰发 / 银项链 / 黑上衣 / 白背带灰背带裤 / 手拿篮球，纯黑透明背景无多余元素。
            上电默认自动循环轮播六套舞步（手动选舞暂停 60 秒）。
            新增第六套「鸡你太美」篮球舞（接球→胯下运球→铁山靠→顶胯背带→持球定格），
            依据维基百科「蔡徐坤篮球视频事件」与 NBA 2019 新春贺岁宣传片等权威资料。
            原五套（Thriller / Moonwalk / 马步前移 / Wave 电流 / Dangerous）各 8 关键帧，
            按 CNN / dancesensei / Howcast / KnowTheSteps / udansa 等权威资料逐拍设计。

            板子与手机 canvas 用 dance_data.py 生成的同一份 31 维关键帧与层级骨骼正向运动学复算，
            画面严格一致（已做面数与投影坐标同构校验）；手机额外显示逐条标准要领与权威出处。

            成像沿用分棱镜项目结论：一次反射式棱镜只做左右（水平）镜像，默认 flip=1 整帧水平
            镜像补偿；frameOut() 统一 __builtin_bswap16，小端 RGB565 帧缓冲转推屏大端，
            直接看 LCD 也不偏色。

            一键包内含《舞-从买到玩.html》完整图文指引（含界面图）、界面图/、
            GBK 一键烧录 bat + esptool + 16MB 合并镜像、四段固件、工具下载/ 与 源码/。
          files: |
            dance-firmware.zip
'''
w(".github/workflows/build.yml", BUILD_YML)
w(".github/workflows/tests.yml", '''name: Checks

on:
  push:
  pull_request:

jobs:
  static:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 scripts/test.py
''')

# ---------- scripts/build.py ----------
BUILD_PY = '''#!/usr/bin/env python3
"""Build Dance firmware with arduino-cli and stage four flash segments."""
import glob
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKETCH = ROOT / "Dance"
BUILD = ROOT / "build"
OUT = ROOT / "docs" / "firmware"
FQBN = "esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app"


def find_boot_app0():
    candidates = []
    for base in (os.environ.get("ARDUINO_DIRECTORIES_DATA"),
                 str(Path.home() / "AppData" / "Local" / "Arduino15"),
                 str(Path.home() / ".arduino15")):
        if base:
            candidates += glob.glob(os.path.join(base, "packages", "esp32", "hardware",
                                                 "esp32", "*", "tools", "partitions", "boot_app0.bin"))
    if not candidates:
        raise SystemExit("boot_app0.bin not found; install esp32 core first")
    return Path(sorted(candidates)[-1])


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    cli = os.environ.get("ARDUINO_CLI", "arduino-cli")
    cmd = [cli, "compile", "--fqbn", FQBN, "--build-path", str(BUILD),
           "--output-dir", str(BUILD), str(SKETCH)]
    libs = os.environ.get("ARDUINO_LIBS")
    if libs:
        for lib in libs.split(":"):
            cmd += ["--libraries", lib]
    subprocess.run(cmd, check=True)
    OUT.mkdir(parents=True, exist_ok=True)
    parts = [("Dance.ino.bootloader.bin", "bootloader.bin", 0),
             ("Dance.ino.partitions.bin", "partitions.bin", 0x8000),
             (find_boot_app0(), "boot_app0.bin", 0xe000),
             ("Dance.ino.bin", "dance.bin", 0x10000)]
    lines = []
    for src, dst, off in parts:
        p = src if isinstance(src, Path) else BUILD / src
        shutil.copyfile(p, OUT / dst)
        lines.append("%s  %s  (%s)" % (sha256(OUT / dst), dst, hex(off)))
    (OUT / "SHA256SUMS.txt").write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    print("staged four segments, sha256:")
    print("\\n".join(lines))


if __name__ == "__main__":
    main()
'''
w("scripts/build.py", BUILD_PY)

TEST_PY = '''#!/usr/bin/env python3
"""Static consistency checks for the Dance repository."""
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
ino = (root / "Dance" / "Dance.ino").read_text(encoding="utf-8")
cfg = (root / "Dance" / "config.h").read_text(encoding="utf-8")
web = (root / "Dance" / "web.h").read_text(encoding="utf-8")
datah = (root / "Dance" / "dance_data.h").read_text(encoding="utf-8")
readme = (root / "README.md").read_text(encoding="utf-8")
guide = (root / "docs" / "舞-从买到玩.html").read_text(encoding="utf-8")
manifest = json.loads((root / "docs" / "manifest.json").read_text(encoding="utf-8"))
bat = (root / "firmware" / "一键烧录.bat").read_bytes()
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


for name, value in {"TFT_SCLK": 12, "TFT_MOSI": 11, "TFT_RST": 8, "TFT_DC": 9, "TFT_CS": 10}.items():
    check(re.search(r"#define\\s+" + name + r"\\s+" + str(value) + r"\\b", cfg), "config.h pin mismatch: " + name)
for tok in ("SCK = 12", "MOSI = 11", "CS = 10", "DC = 9", "RST = 8"):
    check(tok in guide, "guide missing pin mapping: " + tok)
check('AP_SSID "Dance"' in cfg, "Wrong AP SSID")
check("flipMode   = 1" in ino, "default flip must be horizontal mirror (1)")
check("horizontal mirror" in ino, "prism log should state horizontal mirror")
check("flipMode = 1; prismWarp" in ino, "cal reset must restore flip=1")
check('var FLIPS=["不翻转","水平镜像 ★"' in web, "web default flip must be 1")
for token in ("__builtin_bswap16", "xLut", "yLut", "renderMesh", "prismWarp", "prismShift",
              "DANCE_PERIOD_MS", "samplePose", "drawFigure", "FIG_SCALE"):
    check(token in ino, "Missing implementation token: " + token)
check("pixel format: fb little-endian" in ino, "serial log must state pixel format")
for token in ("#define NP 31", "#define NF 8", "#define ND 6",
              "DANCE_PERIOD_MS[6] = {4000,3200,3200,3600,4000,4000}"):
    check(token in datah, "Missing dance data token: " + token)
check("DANCE_CAM[6][3]" in datah, "per-routine camera angles required (V2.0)")
for token in ("C_HAIR", "C_SILVER", "C_TOP", "C_STRAP", "C_BALL", "C_BALLLINE"):
    check(token in datah, "silver hair / silver necklace / black top / white strap / basketball palette required: " + token)
for token in ("AUTO_LOOPS", "AUTO_HOLD_MS", "autoCycle", "autoHoldUntil", "FOCL"):
    check(token in ino, "auto loop / true perspective token required: " + token)
check("act=auto&v=" in web and "自动轮播" in web, "web must expose auto loop control")
for act in ("act=dance&id=", "act=play", "act=stop", "act=auto&v=", "act=flip&v=",
            "act=warp&v=", "act=shift&v=", "act=cal"):
    check(act in web or act in ino, "Missing action: " + act)
check("分棱镜" in guide and "flip=1" in guide, "guide must describe prism imaging / flip=1")
check("__builtin_bswap16" in guide, "guide must document pixel byte order")
for cn in ("颤栗", "太空步", "马步前移", "电流", "危险", "鸡你太美"):
    check(cn in guide, "guide missing routine: " + cn)
for en in ("Thriller", "Moonwalk", "Dangerous", "Wave", "鸡你太美"):
    check(en in readme, "README missing routine: " + en)
check('act == "again"' in ino, "again action must be handled in firmware")
check("dancesensei" in readme and "Howcast" in guide, "authority sources required")
check(bat.startswith(b"@echo off") and b"\\r\\n" in bat and b"chcp 936" in bat and b"%~dp0" in bat,
      "bat must be GBK + CRLF + chcp 936 + %~dp0")
try:
    bat.decode("gbk")
except UnicodeDecodeError:
    errors.append("bat is not GBK decodable")
parts = manifest["builds"][0]["parts"]
check([p["offset"] for p in parts] == [0, 32768, 57344, 65536], "manifest offsets mismatch")
for p in parts:
    check((root / "docs" / p["path"]).exists(), "manifest missing " + p["path"])
for img in ("ui-overview.png", "web-ui.png", "screen-idle.png",
            "screen-thriller-f1.png", "screen-moonwalk-f0.png", "screen-horse-glide-f2.png",
            "screen-wave-f3.png", "screen-dangerous-f0.png",
            "screen-ji-ni-tai-mei-f0.png", "strip-thriller.png",
            "strip-moonwalk.png", "strip-horse-glide.png", "strip-wave.png", "strip-dangerous.png",
            "strip-ji-ni-tai-mei.png",
            "screen-lcd-hmirror.png", "screen-prism-result.png"):
    check((root / "docs" / "images" / img).exists(), "missing interface image: " + img)
check(len(list((root / "docs" / "firmware").glob("*.bin"))) == 4, "four flash segments required")
check((root / "firmware" / "dance-merged-16MB.bin").stat().st_size == 16777216, "merged image must be 16MB")
if errors:
    print("FAIL:")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("OK: pins, flip=1, byte order, six routines, V2.0 camera/auto/perspective, images, manifest, firmware, bat encoding are consistent")
'''
w("scripts/test.py", TEST_PY)

# ---------- 校验 ----------
run = subprocess.run([sys.executable, os.path.join(R, "scripts", "test.py")],
                     capture_output=True, text=True)
print(run.stdout.strip())
print(run.stderr.strip()[-1500:])
if run.returncode:
    raise SystemExit("repo check failed")
