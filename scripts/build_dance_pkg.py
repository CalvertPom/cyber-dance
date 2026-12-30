# -*- coding: utf-8 -*-
"""组装 E:\\单片机项目\\舞 交付目录与一键包 zip。"""
import hashlib
import os
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(ROOT)
DEST = r"E:\单片机项目\舞"
PKG = os.path.join(DEST, "舞-一键包")
REF = r"E:\单片机项目\一起捉水母\一起捉水母-一键包"
BUILD = os.path.join(WS, "build_dance")
SRC = os.path.join(ROOT, "Dance")
MERGED_NAME = "dance-merged-16MB.bin"


def w(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.encode(enc)
    if enc.lower() in ("gbk", "cp936", "gb2312"):
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    open(path, "wb").write(data)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cp(a, b):
    os.makedirs(os.path.dirname(b), exist_ok=True)
    shutil.copyfile(a, b)


# ---------- 目录 ----------
for d in (DEST, PKG, os.path.join(PKG, "firmware"), os.path.join(PKG, "源码"),
          os.path.join(PKG, "界面图"), os.path.join(PKG, "工具下载"), os.path.join(DEST, "界面图")):
    os.makedirs(d, exist_ok=True)

# ---------- 固件 ----------
merged = os.path.join(BUILD, "Dance.ino.merged.bin")
cp(merged, os.path.join(PKG, MERGED_NAME))
FOUR = [("bootloader.bin", "Dance.ino.bootloader.bin", "0x0"),
        ("partitions.bin", "Dance.ino.partitions.bin", "0x8000"),
        ("boot_app0.bin", os.path.join(REF, "firmware", "boot_app0.bin"), "0xe000"),
        ("dance.bin", "Dance.ino.bin", "0x10000")]
lines = []
for out, src, addr in FOUR:
    a = src if os.path.isabs(src) else os.path.join(BUILD, src)
    cp(a, os.path.join(PKG, "firmware", out))
    lines.append("%s  %s  (%s)" % (sha(os.path.join(PKG, "firmware", out)), out, addr))
lines.append("%s  %s  (0x0)" % (sha(os.path.join(PKG, MERGED_NAME)), MERGED_NAME))
w(os.path.join(PKG, "firmware", "SHA256SUMS.txt"), "\n".join(lines) + "\n")

w(os.path.join(PKG, "firmware", "烧录地址与设置.txt"), """舞 · 3D 舞者  四段固件烧录说明
================================
芯片：ESP32-S3 / Flash 16MB / SPI MODE DIO / SPI SPEED 80MHz
工具：Flash Download Tool 3.9.11（工具下载/ 里有官方与镜像地址）
模式：Develop（不是 Factory）

地址        文件
0x0         bootloader.bin
0x8000      partitions.bin
0xe000      boot_app0.bin
0x10000     dance.bin

四行全部勾选，波特率可用 460800，COM 口按设备管理器里的填。
也可以只勾第一行、文件换成上一级目录的 dance-merged-16MB.bin（地址 0x0），
与一键烧录.bat 完全等价，二选一即可，不要两种都烧。

SHA256SUMS.txt 可核对固件完整性。
""", "gbk")

# ---------- 工具 ----------
cp(os.path.join(WS, "cyber-jellyfish", "firmware", "esptool.exe"), os.path.join(PKG, "esptool.exe"))
if os.path.isdir(os.path.join(REF, "工具下载")):
    for fn in os.listdir(os.path.join(REF, "工具下载")):
        cp(os.path.join(REF, "工具下载", fn), os.path.join(PKG, "工具下载", fn))

# ---------- 一键烧录 bat（GBK + CRLF + chcp 936 + %~dp0） ----------
w(os.path.join(PKG, "一键烧录.bat"), """@echo off
chcp 936 >nul 2>nul
setlocal
title 舞 Dance - 一键烧录
echo ============================================
echo   舞 · 3D 舞者  一键烧录
echo   ESP32-S3-N16R8 + ST7789 240x240
echo ============================================
echo.
set "PORT=COM3"
set /p "PORT=请输入板子的 COM 口（直接回车用 COM3）："
echo.
echo [1/1] 正在烧录整片 16MB 镜像到 %PORT%，约 1 分钟……
"%~dp0esptool.exe" --chip esp32s3 --port %PORT% --baud 460800 --before default_reset --after hard_reset write_flash --flash_mode dio --flash_size 16MB --flash_freq 80m 0x0 "%~dp0dance-merged-16MB.bin"
if errorlevel 1 (
  echo.
  echo [失败] 烧录没成功：确认板子插好、用的是能传数据的 Type-C 线、COM 口填对了。
  pause
  exit /b 1
)
echo.
echo 完成！板子重启后：
echo   手机连 WiFi 热点 Dance（无密码）
echo   浏览器打开 http://192.168.4.1
echo   上电默认自动循环轮播 6 套舞步；手机也可手动选舞
echo   选 Thriller / Moonwalk / 马步前移 / Wave 电流 / Dangerous / 鸡你太美
echo   点「播放」看 3D 舞者；手机另有标准要领与权威出处
echo   默认整帧水平镜像补偿，字在分棱镜里看是正的
echo   BOOT 键：短按播放，长按换下一套舞步
echo   手机「自动轮播 AUTO」可随时开关
echo.
pause
""", "gbk")

w(os.path.join(PKG, "先看我.txt"), """舞 · 3D 舞者  一键包
================================

【最省事】双击「一键烧录.bat」，输入板子的 COM 口（直接回车用 COM3），
等出现 Hash of data verified 就好了，不用装任何东西。

【烧录完怎么玩】
1. 板子重启后屏幕是纯黑背景（透过分棱镜就是透明），中央只有一个
   银灰发、黑上衣、白背带灰背带裤、手拿篮球的 3D 小人，
   没有任何多余元素，下方是舞步名。上电默认自动循环轮播 6 套舞步。
2. 手机 WiFi 连热点 Dance（无密码），提示无互联网时选「保持连接」。
3. 浏览器打开 http://192.168.4.1
4. 选舞步：Thriller / Moonwalk / 马步前移 / Wave 电流 / Dangerous / 鸡你太美，
   点「播放 · PLAY」。板子与手机 canvas 用同一套骨骼关键帧、同一相位
   同步演出，8 个关键帧按舞步质感缓动插值后循环（3.2~4.0 秒一轮，21 FPS）。
   每套有专属 3D 相机角度；手动选舞后自动轮播暂停 60 秒。
5. 手机比板子多显示：该舞步逐条「标准要领」与「权威出处」
   （CNN / dancesensei / Howcast / KnowTheSteps / udansa / 1993 AMA /
   维基百科「蔡徐坤篮球视频事件」/ NBA 2019 新春贺岁等）、周期与关键帧数。
6. 「PRISM IMAGING / 分棱镜成像」默认「水平镜像 ★」：一次反射式棱镜做
   左右（水平）镜像（不是 180 度旋转、也不是上下镜像），板子已做整帧
   水平镜像补偿，透过棱镜看到的字是正的。
   若棱镜装法不同，在这里换 不翻转 / 180 度 / 垂直镜像。
7. 斜着看棱镜会压扁字：用垂直拉伸与画面上下两条滑杆实时调；
   「恢复默认校准」一键还原。
8. 「自动轮播 AUTO」开关：开启后上电自动依次演完 6 套并循环。
9. 板子 BOOT 键：短按播放，长按换下一套舞步。

【其它】
· 想用官方图形工具：看 firmware/烧录地址与设置.txt 和《舞-从买到玩.html》第二节。
· 界面图/ 里有待机 + 六套舞步 8 关键帧共 49 张屏幕画面、6 张分解条、
  成像对照、总览与手机控制台示意、网页离线预览。
· 源码/ 里是完整 Arduino 工程、舞步单一数据源与各生成脚本。
· 包可以解压到任何路径（中文、带空格都行），bat 不会乱码。

本项目为 Michael Jackson 经典舞步与「鸡你太美」网络文化模因的 3D 显示与致敬演示，
动作要领整理自公开教学与媒体报道，非官方编舞教材。

硬件：ESP32-S3-N16R8（16MB Flash + 8MB PSRAM）+ ST7789 240x240 1.54 寸屏
接线：SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL/VCC=3V3 GND=GND
""", "gbk")

# ---------- 界面图 ----------
for fn in os.listdir(os.path.join(DEST, "界面图")):
    cp(os.path.join(DEST, "界面图", fn), os.path.join(PKG, "界面图", fn))

# ---------- 源码 ----------
SCRIPTS = ("dance_data.py", "inject_poses.py", "gen_dance_preview.py",
           "gen_dance_ui.py", "gen_dance_doc.py", "build_dance_pkg.py",
           "build_dance_repo.py", "push_dance_repo.py")
for fn in os.listdir(SRC):
    if fn.endswith((".ino", ".h")):
        cp(os.path.join(SRC, fn), os.path.join(PKG, "源码", fn))
for fn in SCRIPTS:
    p = os.path.join(ROOT, fn)
    if os.path.exists(p): cp(p, os.path.join(PKG, "源码", fn))
w(os.path.join(PKG, "源码", "编译烧录说明.txt"), """舞 · 3D 舞者  源码编译说明
================================
环境：Arduino-ESP32 3.2.1-cn（esp32:esp32 板卡包），Arduino CLI 或 Arduino IDE 均可。
板卡：ESP32S3 Dev Module
参数：Flash Size=16MB(128Mb) / PSRAM=OPI PSRAM / Partition Scheme=Huge APP
接线：SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL=-1（接 3V3 常亮）

Arduino CLI 命令（在含 tools/arduino-cli.exe 的工作区执行）：
tools\\arduino-cli.exe compile --fqbn "esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app" --libraries "C:/Users/Administrator/AppData/Local/Arduino15/libraries" --build-path build_dance cyber-dance/Dance

合并镜像在 build_dance/Dance.ino.merged.bin，用 esptool 写 0x0：
esptool.exe --chip esp32s3 --port COM3 --baud 460800 --before default_reset --after hard_reset write_flash --flash_mode dio --flash_size 16MB --flash_freq 80m 0x0 Dance.ino.merged.bin

生成脚本（Python 3 + Pillow）：
  dance_data.py        -> 单一数据源：骨架 / 配色 / 专属相机 / 6 套 x 8 关键帧 / 篮球轨迹 / 舞步要领与权威出处
                          生成 Dance/dance_data.h 与 poses_js.txt
  inject_poses.py      -> 把 poses_js.txt 注入 web.h 的 WEBPOSES 块
  gen_dance_preview.py -> assets/screen-*.png，与固件同构的 240x240 屏幕画面模拟器
  gen_dance_ui.py      -> 交付界面图（分解条、总览、手机控制台示意、网页离线预览）
  gen_dance_doc.py     -> 《舞-从买到玩.html》
  build_dance_pkg.py   -> 一键包与 zip
  build_dance_repo.py  -> GitHub 仓库内容（源码、CI、Pages、Release 素材）
  push_dance_repo.py   -> 创建/推送仓库、Pages、Release

AP 热点 Dance（无密码）-> http://192.168.4.1
接口：/s 状态（d/pl/t/per/auto/hold/flip/warp/shift/fps）
      /a?act=dance&id=0..5；/a?act=play；/a?act=again；/a?act=stop；/a?act=auto&v=0|1；
      /a?act=flip&v=0..3；/a?act=warp&v=100..220；/a?act=shift&v=-60..60；/a?act=cal

3D 实现（V2.0）：31 维姿势参数驱动层级骨骼正向运动学；每套舞步 CAM[6] 专属 yaw/pitch/zoom，
角色空间先绕 Y/X 轴旋转再按 s = FOCL/(FOCL+Z)*zoom 真透视投影（FOCL=260）；
肢体为 8 面棱柱、篮球为 12x8 球面网格；半兰伯特光照 0.42+0.58*(0.5+0.5*d) + 高光，
深度排序填充，21 FPS。上电默认自动轮播 6 套（AUTO_LOOPS=2，手动干预暂停 60 秒）。
周期 DANCE_PERIOD_MS[6] = {4000, 3200, 3200, 3600, 4000, 4000}，
相位按每套 ease（linear / catmull / smooth / hold）在 8 关键帧间插值循环。
三端同构：固件 C++ / 网页 JS / 界面图模拟器都用 dance_data.py 生成的同一份关键帧。

分棱镜成像：屏幕纯黑即透明；一次反射式分棱镜做左右（水平）镜像，所以逻辑画面在
推屏前按 flipMode 整帧补偿：0 不翻转 / 1 水平镜像（默认）/ 2 180 度 / 3 垂直镜像。
prismWarp / prismShift 用 xLut、yLut 查表实现垂直预拉伸与平移。
frameOut() 统一 __builtin_bswap16：帧缓冲是标准小端 RGB565，推屏须转大端，
否则整帧偏色成彩虹油膜色（与既有项目 BSWAP16 一致）。

配色：中分银灰发 #C9D2D6、银项链 #D8E4E8、黑上衣 #21282A / 受光 #394850、
灰背带裤、白背带 #E5EFF0、篮球 #ED7A29 + 深棕沟槽、肤色 #C9976B；
不画光晕、地面、舞台等多余装饰。
""", "gbk")

# ---------- 外层 README ----------
w(os.path.join(DEST, "README.md"), """# 舞 · 3D 舞者 V2.0 (Dance / Prism Stage)

ESP32-S3-N16R8 + ST7789 240×240 的**分棱镜 3D 舞者**：屏幕纯黑在棱镜里就是透明，
画面里只有一个 **中分银灰发、银色项链、黑色上衣、白色背带的灰色背带裤、手拿篮球** 的 3D 小人，
没有舞台、地面、光晕或任何多余元素。**上电默认自动循环轮播六套舞步**；
手机连热点可手动选舞并点「播放」，板子与手机 canvas 用同一套骨骼关键帧、同一相位同步演出。

- **热点**：`Dance`（无密码）→ `http://192.168.4.1`
- **六套标准舞步**（各 8 个关键帧，3.2~4.0 秒循环，各带专属 3D 相机角度）：
  - **Thriller**（1983 · Michael Peters 编舞，正面偏 12°）：僵尸步直膝刚性、爪手全程、右肩上耸 + 头靠右肩落在 1/5/7 拍、头向右急抽定格式急停
  - **Moonwalk**（1983 · Motown 25 · Billie Jean，**62° 侧后 3/4 视角**）：backslide 四相位，滑动脚全掌贴地后推、支撑脚抬跟承重、上身微前倾、头部高度冻结；放大后滑腿相位让滑行方向在画面上可读
  - **马步前移**（低重心 glide · heel-toe 前行，俯视 14°）：半蹲宽距、脚跟-脚尖链交替前移、上身平稳；不与 anti-gravity lean 混用
  - **Wave 电流**（Popping Arm / Body Wave，严格正面）：指→腕→肘→肩→胸→对侧肩→肘→腕→指，每拍只有一个关节在峰值
  - **Dangerous**（1992-93 巡演，侧转 26°）：抓帽檐、lunge 弓步、机械转身、snake 扭身、顶胯、point 定格
  - **鸡你太美**（2017 ·《偶像练习生》· 唱跳 Rap 篮球，侧转 18°）：接球→花式/胯下运球→铁山靠→顶胯背带滑落→Rap 指向→持球定格；「鸡你太美」为「只因你太美」空耳模因名，非官方舞步名
- **权威资料**：CNN《Thriller at 40》、NBC Motown 25、dancesensei《How to Moonwalk: 4-Stage Guide》、
  Howcast 系列教学、KnowTheSteps《Side Glide》、udansa 手臂 Wave 8 拍表、1993 全美音乐奖首演、
  维基百科「蔡徐坤篮球视频事件」、NBA 2019 新春贺岁宣传片；
  严谨辨误（anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地定格，非前移步法）
- **3D 引擎 V2.0**：31 维姿势参数 → 层级骨骼正向运动学 → 每套 `CAM[6]` 专属 yaw/pitch/zoom 旋转 →
  真透视投影 `s = FOCL/(FOCL+Z)*zoom`（FOCL=260）→ 8 面棱柱肢体 / 12×8 球面篮球 →
  半兰伯特光照 `0.42+0.58*(0.5+0.5*d)` + 高光 → 深度排序填充，21 FPS
- **自动轮播**：每套播 2 个周期后自动切下一套（`AUTO_LOOPS=2`）；手动选舞暂停 60 秒（`AUTO_HOLD_MS`）；
  手机「自动轮播 AUTO」开关与 `/a?act=auto&v=0|1` 可随时切换
- **三端同构**：`dance_data.py` 单一数据源生成 `dance_data.h`（固件）与 `poses_js.txt`（网页），
  `gen_dance_preview.py` 直接 import；固件 C++ / 网页 JS / 界面图模拟器画面严格一致（已做面数与投影坐标同构校验）
- **手机专属**：逐条动作要领、权威出处、周期与关键帧数，外加成像校准区
- **成像**：一次反射式分棱镜 = 水平镜像，默认 `flip=1` 整帧**水平镜像补偿**；
  可选 不翻转 / 180° / 垂直镜像，另有垂直拉伸与上下平移校准（`prismWarp` / `prismShift`）
- **字节序**：`frameOut()` 统一 `__builtin_bswap16`，帧缓冲小端 RGB565 → 推屏大端，直接看 LCD 也不偏色
- **BOOT 键**：短按播放，长按换下一套舞步

## 目录
| 路径 | 内容 |
| --- | --- |
| `舞-一键包/` | 给朋友的一键烧录包（esptool + 16MB 合并镜像 + 四段固件 + 界面图 + 源码） |
| `舞-一键包.zip` | 同上压缩包 |
| `舞-从买到玩.html` | 从买配件、接线、烧录到手机操作、六套舞步与分棱镜成像的图文指引 |
| `界面图/` | 待机 + 六套 × 8 关键帧共 49 张屏幕画面、6 张分解条、成像对照、总览、手机控制台、网页离线预览 |
| `dance-source/` | 完整 Arduino 工程与生成脚本 |
| `cyber-dance/` | GitHub 同步仓库（源码、CI、Pages、Release） |

## 硬件与编译
接线：`SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL/VCC=3V3 GND=GND`
编译参数：`esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app`，
合并镜像写 `0x0`。详见 `舞-一键包/源码/编译烧录说明.txt`。

本项目为 Michael Jackson 经典舞步与「鸡你太美」网络文化模因的 3D 显示与致敬演示，
动作要领整理自公开教学与媒体报道，非官方编舞教材。
""")

# ---------- 外层源码副本 ----------
SRCOUT = os.path.join(DEST, "dance-source")
os.makedirs(SRCOUT, exist_ok=True)
for fn in os.listdir(SRC):
    if fn.endswith((".ino", ".h")): cp(os.path.join(SRC, fn), os.path.join(SRCOUT, fn))
for fn in SCRIPTS:
    p = os.path.join(ROOT, fn)
    if os.path.exists(p): cp(p, os.path.join(SRCOUT, fn))

# ---------- 文档 ----------
sys.path.insert(0, ROOT)
import gen_dance_doc  # noqa: E402  生成两份《从买到玩》
gen_dance_doc.main()

# ---------- zip ----------
zpath = os.path.join(DEST, "舞-一键包.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for base, _, files in os.walk(PKG):
        for fn in files:
            p = os.path.join(base, fn)
            z.write(p, os.path.join("舞-一键包", os.path.relpath(p, PKG)))

print("=== 交付校验 ===")
bat = open(os.path.join(PKG, "一键烧录.bat"), "rb").read()
print("bat GBK:", bool(bat.decode("gbk")), "CRLF:", bat.count(b"\r\n") == bat.count(b"\n"),
      "chcp936:", b"chcp 936" in bat, "dp0:", b"%~dp0" in bat)
print("merged sha256:", sha(os.path.join(PKG, MERGED_NAME)))
print("merged == build:", open(merged, "rb").read() == open(os.path.join(PKG, MERGED_NAME), "rb").read())
print("four files:", [f for f in os.listdir(os.path.join(PKG, "firmware")) if f.endswith(".bin")])
print("ui images:", len([f for f in os.listdir(os.path.join(PKG, "界面图")) if f.endswith(".png")]))
print("zip size: %.2f MB" % (os.path.getsize(zpath) / 1048576))
