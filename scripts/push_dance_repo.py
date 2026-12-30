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
        print("repo exists:", j["html_url"]); return
    s, j = api("POST", "/user/repos", {"name": REPO, "private": False,
        "description": "舞 · 3D 舞者：深蓝西装黑礼帽 3D 小人与五套标准 MJ 舞步（ESP32-S3 + ST7789 分棱镜）",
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
    c = git("commit", "-m", "V1.0 舞 · 深蓝西装黑礼帽 3D 舞者 / 五套标准 MJ 舞步 / 权威资料要领")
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
    s, j = api("GET", "/repos/%s/%s/releases/tags/v1.0.0" % (OWNER, REPO))
    if s == 200:
        rid = j["id"]; print("release exists id", rid)
    else:
        body = """V1.0 首发 · 深蓝西装 / 黑礼帽 / 标准舞步 / 纯黑透明舞台。

画面里只有一个 3D 小人：深蓝色西装（#1B2A5B）、黑色 fedora 软呢礼帽（帽冠凹陷、帽檐、黑缎带）、白衬衫黑领带，纯黑背景在分棱镜里即透明，不画舞台、地面、光晕或任何多余元素。

五套标准舞步各 8 个关键帧（3.2~4.0 秒循环，25 FPS）：Thriller（僵尸步直膝刚性、爪手全程、右肩上耸 + 头靠右肩落在 1/5/7 拍、头向右急抽定格式急停）、Moonwalk（backslide 四相位，滑动脚全掌贴地后推、支撑脚抬跟承重、上身微前倾、头部高度冻结）、马步前移（低重心半蹲宽距、heel-toe 脚跟脚尖链交替前移、上身平稳）、Wave 电流（指→腕→肘→肩→胸→对侧肩→肘→腕→指，每拍只有一个部位在峰值）、Dangerous（抓帽檐、lunge 弓步、机械转身、snake 扭身、顶胯、point 定格）。

动作标准与权威出处：CNN《Michael Jackson's Thriller at 40》(2023)、NBC《Motown 25》1983-05-16（Billie Jean 首次公演 backslide）、dancesensei《How to Moonwalk: 4-Stage Guide》、Howcast 系列教学、KnowTheSteps《Side Glide》、udansa 手臂 Wave 8 拍表、1993 年第 20 届全美音乐奖《Dangerous》首次现场；辨误：anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地 45° 定格，非前移步法，故不混用。

3D 实现：28 维姿势参数驱动层级骨骼正向运动学（躯干 / 头 / 礼帽倾斜 / 双肩 / 上臂 / 前臂 / 手 / 大腿 / 小腿 / 脚踝），面片透视投影 + 朗伯光照 + 深度排序。dance_data.py 为单一数据源，生成 dance_data.h 与 poses_js.txt，固件 C++ / 手机网页 JS / 界面图模拟器三端严格同构；手机额外显示逐条标准要领与权威出处。

成像沿用分棱镜项目结论：一次反射式棱镜只做左右（水平）镜像，默认 flip=1 整帧水平镜像补偿；frameOut() 统一 __builtin_bswap16，小端 RGB565 帧缓冲转推屏大端，直接看 LCD 也不偏色。

一键包内含《舞-从买到玩.html》完整图文指引（含界面图）、界面图/（41 张屏幕画面 + 5 张分解条）、GBK 一键烧录 bat + esptool + 16MB 合并镜像、四段固件、工具下载/ 与 源码/。解压到任意中文/空格路径都能一键烧录。"""
        s, j = api("POST", "/repos/%s/%s/releases" % (OWNER, REPO),
                   {"tag_name": "v1.0.0", "name": "舞 Dance V1.0 · 3D 舞者 · 五套标准舞步",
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
