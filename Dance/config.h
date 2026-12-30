#pragma once
#include <Arduino.h>

// 舞 · 3D 舞者 —— 与既有赛博鱼缸 / 一起捉水母 / 星球 / 卜 完全一致的接线
#define TFT_SCLK   12
#define TFT_MOSI   11
#define TFT_DC      9
#define TFT_RST     8
#define TFT_CS     10
#define TFT_BL     -1        // BL 接 3V3 常亮
#define PIN_BOOT    0

#define TFT_W      240
#define TFT_H      240
#define TFT_ROTATION 0
#define TFT_SPI_SPEED 40000000
#define FRAME_MS      40     // 25 FPS

#define AP_SSID "Dance"

// 居中舞台：240x240 屏幕，舞者居中占约 75% 高（180px），纯黑背景在分棱镜里即透明
#define STAGE_CX   120
#define STAGE_CY   120
#define FIG_SCALE  1.20f
