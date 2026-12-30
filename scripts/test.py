#!/usr/bin/env python3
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
    check(re.search(r"#define\s+" + name + r"\s+" + str(value) + r"\b", cfg), "config.h pin mismatch: " + name)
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
check(bat.startswith(b"@echo off") and b"\r\n" in bat and b"chcp 936" in bat and b"%~dp0" in bat,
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
