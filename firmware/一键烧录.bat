@echo off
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
