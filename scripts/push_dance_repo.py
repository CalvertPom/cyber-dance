# -*- coding: utf-8 -*-
"""创建 GitHub 仓库 cyber-dance、推送源码、开 Pages 与 Release（凭据取本机 git credential）。"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from urllib.parse import quote

OWNER = "CalvertPom"
REPO = "cyber-dance"
R = r"E:\单片机项目\舞\cyber-dance"
DEST = r"E:\单片机项目\舞"
UA = "workbuddy"


def cred():
    p = subprocess.run(["git", "credential", "fill"],
                       input="protocol=https\nhost=github.com\nusername=CalvertPom\n\n",
                       capture_output=True, text=True)
    d = {}
    for l in p.stdout.splitlines():
        if "=" in l:
            k, v = l.split("=", 1); d[k] = v
    assert d.get("password"), "no github credential"
    return d["password"]


TOKEN = cred()
HDR = {"Authorization": "token " + TOKEN, "User-Agent": UA,
       "Accept": "application/vnd.github+json"}


def api(method, path, data=None, host="api.github.com", raw=False):
    url = "https://%s%s" % (host, path)
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers=dict(HDR))
    if body: req.add_header("Content-Type", "application/json")
    try:
        r = urllib.request.urlopen(req, timeout=30)
        b = r.read()
        return r.status, (b if raw else (json.loads(b) if b else {}))
    except urllib.error.HTTPError as e:
        b = e.read()
        try: j = json.loads(b)
        except Exception: j = {"raw": b[:400].decode("utf-8", "replace")}
        return e.code, j


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=R, capture_output=True, text=True)


def step(name, fn):
    print("=== %s ===" % name, flush=True)
    return fn()


def create_repo():
    s, j = api("GET", "/repos/%s/%s" % (OWNER, REPO))
    if s == 200:
        print("repo exists:", j["html_url"])
        api("PATCH", "/repos/%s/%s" % (OWNER, REPO),
            {"description": "舞 · 3D 舞者 V2.0：银灰发/黑上衣/灰背带裤/篮球 3D 小人，六套标准舞步与自动轮播（ESP32-S3 + ST7789 分棱镜）"})
        return
    s, j = api("POST", "/user/repos", {"name": REPO, "private": False,
        "description": "舞 · 3D 舞者 V2.0：银灰发/黑上衣/灰背带裤/篮球 3D 小人，六套标准舞步与自动轮播（ESP32-S3 + ST7789 分棱镜）",
        "homepage": "https://calvertpom.github.io/cyber-dance/"})
    print("create:", s, j.get("html_url") or j)
    if s not in (201, 200, 422): sys.exit("create failed")


def push():
    if not os.path.isdir(os.path.join(R, ".git")):
        print(git("init", "-b", "main").stdout.strip())
    print(git("remote", "remove", "origin").stdout.strip())
    print(git("remote", "add", "origin", "https://CalvertPom@github.com/%s/%s.git" % (OWNER, REPO)).stdout.strip())
    print(git("config", "credential.helper", "wincred").stdout.strip())
    print(git("config", "core.autocrlf", "false").stdout.strip())
    print(git("config", "user.name", OWNER).stdout.strip())
    print(git("config", "user.email", "calvertpom@users.noreply.github.com").stdout.strip())
    print(git("add", "-A").stdout.strip())
    c = git("commit", "-m", "V2.0 舞 · 真透视+专属相机+自动轮播 / 新造型与篮球 / 新增鸡你太美篮球舞")
    print((c.stdout or c.stderr).strip()[-500:])
    p = git("push", "-u", "origin", "main", "--force")
    print((p.stdout or p.stderr).strip()[-800:])
    if p.returncode: sys.exit("push failed")


def pages():
    s, j = api("GET", "/repos/%s/%s/pages" % (OWNER, REPO))
    if s == 200:
        print("pages already:", j.get("html_url")); return
    s, j = api("POST", "/repos/%s/%s/pages" % (OWNER, REPO),
               {"source": {"branch": "main", "path": "/docs"}})
    print("pages create:", s, j.get("html_url") or j)


def upload_asset(release_id, path, name):
    with open(path, "rb") as f: data = f.read()
    url = "https://uploads.github.com/repos/%s/%s/releases/%d/assets?name=%s" % (
        OWNER, REPO, release_id, quote(name))
    req = urllib.request.Request(url, data=data, method="POST",
        headers={"Authorization": "token " + TOKEN, "User-Agent": UA,
                 "Accept": "application/vnd.github+json", "Content-Type": "application/octet-stream"})
    try:
        r = urllib.request.urlopen(req, timeout=180)
        j = json.loads(r.read())
        print("  uploaded", name, "%.2f MB" % (len(data) / 1048576), r.status)
        return j
    except urllib.error.HTTPError as e:
        print("  upload failed", name, e.code, e.read()[:200]); return None


def release():
    s, j = api("GET", "/repos/%s/%s/releases/tags/v2.0.0" % (OWNER, REPO))
    if s == 200:
        rid = j["id"]; print("release exists id", rid)
    else:
        body = """V2.0 · 更精致的 3D 表现、新造型、自动轮播、新增「鸡你太美」篮球舞。

【本次改动，逐条对应用户反馈】
· 「不够 3D」→ 引入每套舞步专属相机角度 CAM[6]（yaw/pitch/zoom），角色空间先绕 Y/X 轴旋转，
  再按 s = FOCL/(FOCL+Z)*zoom 做真透视投影（FOCL=260），近大远小；肢体由方盒改为 8 面棱柱，
  半兰伯特光照 0.42+0.58*(0.5+0.5*d) 加高光，篮球为 12×8 球面网格加沟槽。
· 「动作太僵硬」→ 31 维姿势参数，按舞步质感选用线性 / Catmull-Rom / smoothstep / 定格缓动插值，
  并加入次级动作（髋摆、肩耸、头延迟 0.7s 等）；三端同构校验已通过（面数一致、仅 ±1px 取整边界）。
· 「太空步完全看不出来，根据动作选择合适角度」→ Moonwalk 取 62° 侧后 3/4 视角，
  放大后滑腿相位（±40° 髋摆 + 28° 抬跟）、支撑脚抬跟、滑动脚全掌贴地后推，
  并保持「Freeze the Head」头部高度冻结；另 Wave 严格正面、马步前移俯视 14°、鸡你太美侧转 18°。
· 「希望默认自动循环播放」→ 上电默认 autoCycle=1，每套播 2 个周期后自动切下一套；
  手动选舞暂停 60 秒（AUTO_HOLD_MS），手机「自动轮播 AUTO」与 /a?act=auto&v=0|1 可随时开关。
· 「服装换成…」→ 中分银灰发、银色项链、黑色上衣、白色背带的灰色背带裤、手拿篮球；
  纯黑背景在分棱镜里即透明，仍不画舞台、地面、光晕或任何多余元素。
· 「再增加蔡徐坤的鸡你太美篮球舞」→ 第六套 8 关键帧：接球→右手运球→胯下运球→换手指向→
  铁山靠→顶胯背带→胸前比心→持球定格；球心由 BALL_TRACK 角色空间绝对轨迹驱动。

【权威资料】原五套沿用 CNN《Thriller at 40》、NBC《Motown 25》1983-05-16、
dancesensei《How to Moonwalk: 4-Stage Guide》、Howcast 系列、KnowTheSteps《Side Glide》、
udansa 手臂 Wave 8 拍表、1993 年第 20 届全美音乐奖；新增第六套依据
维基百科「蔡徐坤篮球视频事件」（2017 年底《偶像练习生》自我介绍视频、2019-01-18 NBA 官方
新春贺岁形象大使、SWIN-S《只因你太美》）、NBA 2019 新春贺岁宣传片、
虎嗅转载刺猬公社《蔡徐坤，逃离「鸡你太美」》(2020) 等。
「鸡你太美」为「只因你太美」空耳网络模因名，非官方舞步名，已在文档与手机详解中标注。
辨误：anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地 45° 定格，非前移步法，故不混用。

【交付】编译 1,017,870 bytes；16MB 合并镜像 SHA256 62975dbc1a787f676015bf451d2a4296586d42f4de8e8fd6bcf0a7e7c463fcf7，
已烧录 COM3 并实测 /s、/a?act=dance&id=5、auto 开关、again 与根页面（默认 auto=1，21 FPS）。
一键包内含《舞-从买到玩.html》完整图文指引（24 处图引用 0 缺失）、界面图/（49 张屏幕画面 +
6 张分解条 + 成像对照/总览/手机控制台/网页离线预览）、GBK 一键烧录 bat + esptool + 16MB 合并镜像、
四段固件、工具下载/ 与 源码/。解压到任意中文/空格路径都能一键烧录。"""
        s, j = api("POST", "/repos/%s/%s/releases" % (OWNER, REPO),
                   {"tag_name": "v2.0.0", "name": "舞 Dance V2.0 · 精致 3D / 六套舞步 / 自动轮播",
                    "body": body, "draft": False, "prerelease": False})
        print("release create:", s, j.get("html_url") or j)
        if s not in (201,): sys.exit("release create failed")
        rid = j["id"]
    s, assets = api("GET", "/repos/%s/%s/releases/%d/assets" % (OWNER, REPO, rid))
    have = {a["name"] for a in assets} if s == 200 else set()
    print("existing assets:", have)
    files = [
        (r"E:\单片机项目\舞\舞-一键包.zip", "dance-one-click.zip"),
        (r"E:\单片机项目\舞\舞-一键包\dance-merged-16MB.bin", "dance-merged-16MB.bin"),
        (r"E:\单片机项目\舞\舞-从买到玩.html", "dance-guide.html"),
    ]
    z = r"E:\单片机项目\舞\舞-界面图集.zip"
    import zipfile
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        base = r"E:\单片机项目\舞\界面图"
        for fn in os.listdir(base):
            zf.write(os.path.join(base, fn), os.path.join("界面图", fn))
    files.append((z, "dance-screenshots.zip"))
    for p, n in files:
        if n in have:
            print("  skip", n); continue
        if os.path.exists(p): upload_asset(rid, p, n)
        else: print("  MISSING", p)


def checks():
    s, j = api("GET", "/repos/%s/%s/actions/runs?per_page=8" % (OWNER, REPO))
    if s == 200:
        for r in j.get("workflow_runs", [])[:8]:
            print("  run", r["name"], r["status"], r.get("conclusion"), r["html_url"])
    s, j = api("GET", "/repos/%s/%s/commits/main/check-runs" % (OWNER, REPO))
    if s == 200:
        for c in j.get("check_runs", []):
            print("  check", c["name"], c["status"], c.get("conclusion"))


STEPS = [("create repo", create_repo), ("push", push), ("pages", pages),
         ("release", release), ("checks", checks)]
if len(sys.argv) > 1:
    STEPS = [s for s in STEPS if s[0] in sys.argv[1:]]
for name, fn in STEPS:
    step(name, fn)
print("DONE")
