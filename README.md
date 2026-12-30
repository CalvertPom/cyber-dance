# 舞 · 3D 舞者 (Dance / Prism Stage)

ESP32-S3-N16R8 + ST7789 240×240 的**分棱镜 3D 舞者**：屏幕纯黑在棱镜里就是透明，
画面里只有一个 **深蓝色西装、黑色 fedora 礼帽、白衬衫黑领带**的 3D 小人，没有舞台、地面、光晕或任何多余元素。
手机连热点选 **Thriller / Moonwalk / 马步前移 / Wave 电流 / Dangerous** 五套舞步并点「播放」，
板子与手机 canvas 用同一套骨骼关键帧、同一相位同步演出；手机额外给出标准要领与权威出处。

- **热点**：`Dance`（无密码）→ `http://192.168.4.1`
- **五套标准舞步**（各 8 个关键帧，3.2~4.0 秒循环）：Thriller（僵尸步直膝刚性、爪手、头向右急抽）、
  Moonwalk（backslide 四相位，滑动脚全掌贴地、支撑脚抬跟、头部高度冻结）、马步前移（低重心半蹲、heel-toe 前行）、
  Wave 电流（指→腕→肘→肩→胸顺序波，每拍只有一个关节在峰值）、
  Dangerous（抓帽檐 / lunge 弓步 / 机械转身 / snake 扭身 / point 定格）
- **权威资料**：CNN《Thriller at 40》、NBC Motown 25、dancesensei《How to Moonwalk: 4-Stage Guide》、
  Howcast 系列教学、KnowTheSteps《Side Glide》、udansa 手臂 Wave 8 拍表、1993 全美音乐奖首演、
  US 5,255,452 专利（辨误：anti-gravity lean 是原地定格，非前移步法）
- **3D 引擎**：28 维姿势参数 → 层级骨骼正向运动学（躯干/头/礼帽/肩/上臂/前臂/手/大腿/小腿/脚踝）→
  面片透视投影 → 朗伯光照 `0.30+0.70|d|` → 深度排序填充，25 FPS
- **三端同构**：`dance_data.py` 单一数据源生成 `dance_data.h`（固件）与 `poses_js.txt`（网页），
  `gen_dance_preview.py` 直接 import；固件 C++ / 网页 JS / 界面图模拟器画面严格一致
- **手机专属**：逐条动作要领、权威出处、周期与关键帧数，外加成像校准区
- **成像**：一次反射式分棱镜 = 水平镜像，默认 `flip=1` 整帧**水平镜像补偿**；
  可选 不翻转 / 180° / 垂直镜像，另有垂直拉伸与上下平移校准（`prismWarp` / `prismShift`）
- **字节序**：`frameOut()` 统一 `__builtin_bswap16`，帧缓冲小端 RGB565 → 推屏大端，直接看 LCD 也不偏色
- **BOOT 键**：短按播放，长按换下一套舞步

## 目录
| 路径 | 内容 |
| --- | --- |
| `舞-一键包/` | 给朋友的一键烧录包（esptool + 16MB 合并镜像 + 四段固件 + 界面图 + 源码） |
| `舞-从买到玩.html` | 从买配件、接线、烧录到手机操作、五套舞步与分棱镜成像的图文指引 |
| `界面图/` | 待机 + 五套 × 8 关键帧共 41 张屏幕画面、5 张分解条、成像对照、总览、手机控制台、网页离线预览 |
| `dance-source/` | 完整 Arduino 工程与生成脚本 |
| `cyber-dance/` | GitHub 同步仓库（源码、CI、Pages、Release） |

## 硬件与编译
接线：`SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL/VCC=3V3 GND=GND`
编译参数：`esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app`，
合并镜像写 `0x0`。详见 `舞-一键包/源码/编译烧录说明.txt`。

本项目为 Michael Jackson 经典舞步的 3D 显示与文化致敬演示，动作要领整理自公开教学与媒体报道，非官方编舞教材。
