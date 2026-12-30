#pragma once
#include <stdint.h>
// 类型集中放在头文件：Arduino 的 .ino 自动原型生成会把函数原型插到 include 之后，
// 若 struct 定义在 .ino 里，原型处的类型尚未声明，会导致 "does not name a type"。

struct DanceState {
  uint8_t  dance;      // 当前舞步 0..4
  uint8_t  playing;    // 0 待机 1 循环播放
  uint32_t startMs;
};

// 3D 引擎：X 右、Y 下、Z 远
struct V3 { float x, y, z; };
struct Face { int16_t v[4]; uint8_t n; uint16_t col; float depth; };
struct ObjX { float cy, sy, cp, sp, cr, sr, tx, ty, tz; };
