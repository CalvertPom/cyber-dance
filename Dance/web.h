#pragma once
// 手机网页 · 舞 / 3D 舞者 V2.0：连热点 Dance 后打开 http://192.168.4.1
// canvas 与板子同一套骨骼关键帧、相位、专属相机、透视与光照；手机额外给出各舞步
// 的标准要领与权威出处（CNN / dancesensei / Howcast / KnowTheSteps / udansa / 1993 AMA /
// 维基百科「蔡徐坤篮球视频事件」/ 虎嗅·刺猬公社 / NBA 官方 2019 新春贺岁宣传片）。
static const char WEB_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>舞 · 3D 舞者</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:#08090d;color:#e8ecf4;font-family:"PingFang SC","Microsoft YaHei",sans-serif;
 padding:12px 12px 40px;max-width:520px;margin:0 auto}
h1{font-size:19px;margin:2px 0 2px;letter-spacing:6px;font-weight:600;color:#f0e7d2}
.sub{font-size:11px;color:#7d879b;letter-spacing:1px;margin-bottom:12px}
.stage{position:relative;width:100%;max-width:360px;margin:0 auto;border-radius:12px;overflow:hidden;
 background:#000;border:1px solid #1c2333;box-shadow:0 6px 30px rgba(0,0,0,.6)}
canvas{display:block;width:100%;height:auto;image-rendering:pixelated}
.tag{position:absolute;top:8px;left:10px;font:10px monospace;color:#ffb454;letter-spacing:1px;
 background:rgba(0,0,0,.45);padding:2px 6px;border-radius:4px}
.bar{position:absolute;bottom:0;left:0;right:0;display:flex;justify-content:space-between;
 font:10px monospace;color:#5fcfef;background:linear-gradient(transparent,rgba(0,0,0,.8));padding:14px 8px 5px}
.bar b{color:#f0e7d2}
.dances{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:14px 0 8px}
.dances button{background:#141a28;border:1px solid #26304a;color:#aeb9cf;border-radius:8px;
 padding:9px 2px;font-size:12px;line-height:1.5;cursor:pointer}
.dances button .en{display:block;font:8px monospace;color:#5e6b85;margin-top:3px;word-break:break-all}
.dances button.on{background:#1e3260;border-color:#4c70c0;color:#fff;box-shadow:0 0 12px rgba(76,112,192,.35)}
.row{display:flex;gap:8px;margin:8px 0 10px}
.row button{flex:1;padding:10px;border-radius:8px;border:1px solid #2a3550;background:#182238;
 color:#e8ecf4;font-size:13px;cursor:pointer}
.row button.pri{background:#27406e;border-color:#4c70c0}
.auto{display:flex;align-items:center;gap:8px;font-size:11px;color:#7d879b;margin:0 0 14px}
.auto button{background:#141a28;border:1px solid #26304a;color:#aeb9cf;border-radius:6px;
 padding:6px 10px;font-size:11px;cursor:pointer}
.auto button.on{background:#27406e;border-color:#4c70c0;color:#fff}
.auto .h{margin-left:auto;font:10px monospace;color:#5fcfef}
.card{background:#10141e;border:1px solid #1e2637;border-radius:10px;padding:14px;margin-bottom:12px}
.card h2{font-size:14px;margin:0 0 4px;color:#f0e7d2;letter-spacing:1px}
.card .tagline{font:10px monospace;color:#5fcfef;margin-bottom:8px}
.card .brief{font-size:12px;line-height:1.8;color:#c8d1e2;margin-bottom:10px}
.card ol{margin:0;padding-left:18px;font-size:12px;line-height:1.9;color:#b9c4d8}
.card .src{font-size:11px;line-height:1.8;color:#7d879b;margin-top:10px;padding-top:10px;
 border-top:1px dashed #26304a}
.card .src b{color:#ffb454;font-weight:600}
.cal{background:#10141e;border:1px solid #1e2637;border-radius:10px;padding:12px 14px}
.cal h3{font-size:12px;margin:0 0 10px;color:#9aa6bd;letter-spacing:1px;font-weight:600}
.frow{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.frow button{background:#141a28;border:1px solid #26304a;color:#aeb9cf;border-radius:6px;
 padding:6px 9px;font-size:11px;cursor:pointer}
.frow button.on{background:#27406e;border-color:#4c70c0;color:#fff}
.srow{display:flex;align-items:center;gap:8px;font:11px monospace;color:#7d879b;margin:6px 0}
.srow input{flex:1}
.srow .v{width:42px;text-align:right;color:#5fcfef}
.note{font-size:11px;line-height:1.8;color:#66718a;margin-top:14px}
.mono{font-family:monospace}
.toast{position:fixed;left:50%;top:16px;transform:translateX(-50%) translateY(-20px);opacity:0;
 background:#27406e;color:#fff;padding:8px 16px;border-radius:20px;font-size:12px;
 transition:.25s;pointer-events:none;z-index:9}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
</style>
</head>
<body>
<h1>舞</h1>
<div class="sub mono">3D DANCER V2.0 · SILVER HAIR / WHITE STRAPS / BASKETBALL · PRISM STAGE</div>

<div class="stage">
  <canvas id="cv" width="240" height="240"></canvas>
  <div class="tag" id="tagPh">播放中</div>
  <div class="bar mono"><span>AP <b>DANCE</b></span><span id="stD">THRILLER</span><span id="stFps">FPS --</span></div>
</div>

<div class="dances" id="dts"></div>
<div class="row">
  <button class="pri" onclick="play()">播放 / 重播</button>
  <button onclick="stop()">停止</button>
</div>
<div class="auto">
  <button id="autoBtn" onclick="toggleAuto()">自动轮播：开</button>
  <span>每套播 2 个周期后自动切下一套</span>
  <span class="h" id="autoHold"></span>
</div>

<div class="card" id="detCard"></div>

<div class="cal">
  <h3>分棱镜成像校准（通常无需改动）</h3>
  <div class="frow" id="flips"></div>
  <div class="srow">纵向 <input type="range" id="wr" min="100" max="220" value="100" oninput="setWarp(this.value)"><span class="v" id="wv">100%</span></div>
  <div class="srow">平移 <input type="range" id="sr" min="-60" max="60" value="0" oninput="setShift(this.value)"><span class="v" id="sv">0</span></div>
  <div class="frow"><button onclick="resetCal()">棱镜校准复位</button></div>
</div>

<div class="note">
V2.0：真透视投影 + 每套舞步专属相机角度（太空步用 62° 侧后视角看后滑腿）、8 面圆柱肢体、
半兰伯特光照、Catmull-Rom 平滑插值与次级动作；造型为银灰中分发 / 银项链 / 黑色上衣 /
白色背带的灰色背带裤 / 手拿篮球；上电默认自动循环轮播 6 套，手动选舞后暂停 60 秒恢复。
纯黑背景经分棱镜即透明；一次反射式分棱镜做左右镜像，默认 flip=1 整帧水平镜像补偿；
帧缓冲小端 RGB565 经 frameOut() 统一 __builtin_bswap16 转大端推屏。
</div>

<div class="toast mono" id="toast"></div>
<script>
/*POSES_BEGIN*/
var NP=31,NF=8,ND=6;
var PERIOD=[4000,3200,3200,3600,4000,4000];
var CAM=[[-12,-5,1],[-62,-9,1.06],[-30,-14,1.02],[0,-4,1],[-26,-8,1.02],[-18,-8,1.03]];
var EASE=[0,1,1,1,2,1];
var SEC=[0.6,0,0.7,0.45,0.5,0.8];
var DINFO=[
 {cn:"颤栗",en:"THRILLER",tag:"1983 · Michael Peters 编舞",brief:"僵尸步直膝刚性、爪手全程保持、右肩上耸+头靠右肩落在 1/5/7 拍、头向右急抽用定格式急停。",points:["起势两小节沉重踩踏，配头部向右的 sharp head twitches（急抽，用定格而非缓动）","双臂抬起先伸直、后带爵士感；一组紧密顶胯；双手过头拍手同时独立做头部动作","招牌爪手（claw hands）左右摆动，五指张开、手型全程不松","僵尸全身僵硬、膝盖基本不弯（<10°）；「一五七」右肩上耸 + 头向右肩靠","相机取正面略偏 12°，保证爪手与头肩急抽同时可读"],sources:"CNN《Michael Jackson's Thriller at 40》(2023-12-02)；编舞 Michael Peters、导演 John Landis；1983-12-02 MTV 首播，2009 年入选美国 National Film Registry；六分钟版社区标准分解（mjjcn）。"},
 {cn:"太空步",en:"MOONWALK",tag:"1983 · Motown 25 · Billie Jean",brief:"后滑步 backslide：滑动脚全掌贴地后推、支撑脚抬跟以前脚掌承重、上身微前倾、头部高度冻结。",points:["双脚平行约 5cm、膝盖微屈不锁死","支撑脚脚跟抬起（踝跖屈 15-25°）承重；滑动脚全脚掌贴地直线后推——非「脚尖点地」","到位换脚：抬跟脚踩平、原滑动脚抬起成为新支撑脚；两脚同速、去掉换脚停顿","上半身基本不动、微前倾 3-8°，手臂自然摆动；忌后仰、忌拖脚","Freeze the Head：头部保持同一高度、不上下弹，只有腿在下面动","本作取 62° 侧后 3/4 视角并放大后滑腿相位（±40° 髋摆 + 28° 抬跟），让滑行方向在画面上可读；头部冻结故关闭次级动作"],sources:"NBC《Motown 25: Yesterday, Today, Forever》1983-05-16 播出（Billie Jean 首次公演 backslide）；dancesensei《How to Moonwalk: 4-Stage Guide》；Howcast《How to Moonwalk Backwards/Sideways like MJ》；MJ 自传《Moonwalk》；百度百科「太空步」四类分级。"},
 {cn:"马步前移",en:"HORSE GLIDE",tag:"低重心 glide · heel-toe 前行",brief:"低重心半蹲（马步）、双脚宽距，以 heel-toe 脚跟-脚尖链交替前移，上身平稳不上下起伏。",points:["低重心：双膝深屈、双脚略比肩宽外分，重心下沉（马步/半蹲）","前移靠不同脚的脚跟/脚尖交替：一脚脚跟落地→同脚脚尖承重→另一脚脚跟…","滑行脚保持平贴地面且轻，落地才换跟；上半身保持平稳（keep the upper body smooth）","与后滑同一 mechanics，只是脚跟转向前方、位移朝前；本作采用连续小幅前移以免循环跳帧","相机俯视 14°、侧转 30°，把 heel-toe 交替与低重心同时交代清楚"],sources:"KnowTheSteps《Side Glide》（Boogaloo Sam / Electric Boogaloos, Fresno 1970s 末）；Howcast《How to Do Michael Jackson Footwork / Head & Foot Walk》；辨误：anti-gravity lean 为 US 5,255,452 专利鞋 + 舞台钩扣的原地 45° 定格（National Archives / Smooth Criminal 1988），非前移步法，故不混用。"},
 {cn:"电流",en:"WAVE",tag:"Popping · Arm / Body Wave",brief:"关节链顺序延迟的波：指→腕→肘→肩→胸→对侧肩→肘→腕→指，8 拍每拍只有一个部位在峰值。",points:["起势双臂自然平伸、大拇指与手掌并拢","8 拍依次：指尖→腕→肘→本侧肩→（过胸）对侧肩→对侧肘→对侧腕→对侧指","根本规则：始终只有一个部位抬起，其余部位保持不动；用相位延迟实现顺序波","身体 wave 链为颈→肩→胸→腹→胯→膝（双腿半弯、膝盖内收），膝是末段而非手臂主链","相机严格正面，避免透视压缩掩盖手臂关节链的顺序延迟"],sources:"《街舞经典舞种-Popping 之 Wave 动作分解》(book118)；udansa 手臂波浪 8 拍表；Howcast《How to Do the Wave》；百度百科「波浪舞」；KRUSH 教学。"},
 {cn:"危险",en:"DANGEROUS",tag:"1992-93 · Dangerous World Tour",brief:"抓帽檐、机械转身、lunge 弓步、顶胯、point 定格、单肩耸、snake 扭身与右臂旋转的组合定格。",points:["抓帽檐（grab the rim of your hat）+ 帽檐微倾，手抬至眉/帽檐高度","lunge 弓步（右腿前弓、左腿后伸）+ 顶胯；右臂旋转 twirl、向左 turn","snake 左右扭身、单肩上耸、拍肩响指与 point 定格式急停（Robot 质感）","教学可考片段：lunge、Mini-Mashed Potato、跳跃、右臂旋转、向左转身、snake、顶胯、响指","用 smoothstep 缓动保留机械定格质感，避免三次插值过冲破坏急停"],sources:"Howcast《How to Do the Dangerous Dance》；Dangerous World Tour 1992-06-27~1993-11-11 共 69 场；1993-01-25 第 20 届全美音乐奖首次现场演出；Jayden Rodrigues《Blood on the Dance Floor x Dangerous》教学（grab the rim of your hat）。"},
 {cn:"鸡你太美",en:"JI NI TAI MEI",tag:"2017 ·《偶像练习生》· 唱跳 Rap 篮球",brief:"接球→花式/胯下运球→《只因你太美》唱跳：铁山靠、顶胯、背带滑落、Rap 指向手势与定格。",points:["原视频结构：iKON《B-DAY》伴奏下展示篮球（接场外传球、胯下运球、花式运球），音乐变奏后扔球起舞","《只因你太美》段落为唱跳 Rap：胸前手势、指向观众、顶胯与肩部发力（媒体称「铁山靠」）","「唱、跳、Rap、篮球」四合一，以及背带滑落、中分银灰发 + 银项链 + 黑上衣 + 白背带灰背带裤为其标志造型","本作 8 拍：接球→右手运球→胯下运球→换手指向→铁山靠→顶胯背带→胸前比心→持球定格；球心由 ballX/Y/Z 驱动","「只因你太美」因「只」字韵母过短/脱落被空耳成「鸡你太美」，属网络模因名称，非官方舞步名"],sources:"维基百科「蔡徐坤篮球视频事件」（2019-01-18 NBA 官方微博宣布首位新春贺岁形象大使；2017 年底《偶像练习生》自我介绍视频；SWIN-S《只因你太美》；2019-04-12 律师函）；虎嗅转载刺猬公社《蔡徐坤，逃离「鸡你太美」》(2020)；河南广电大象新闻《蹲一个蔡徐坤的「大瓜」》；百度百科百家号《蔡徐坤的最后一战》对「铁山靠 + 背带滑落 + 花式篮球」的动作概括；NBA 官方 2019 新春贺岁宣传片（与阿德托昆博、利拉德、克莱·汤普森合拍）。"},
];
var POSES=[
 [[0,2,0,0,0,0,22,0,16,0,0,1.3,8,-78,0,-8,-78,0,1,1,4,0,3,-4,-18,3,0,0,18.563,-42.787,-61.973],[0,0,0,0,0,0,-2,0,0,0,0,0,8,-100,4,-8,-100,4,1,1,4,0,6,-4,0,6,0,0,15.695,-57.396,-61.405],[0,4,0,0,-8,0,0,0,0,0,0,0,55,-58,8,-20,-70,8,1,1,4,0,10,-4,0,10,0,0,23.317,-32.762,-60.944],[0,0,0,0,0,0,0,-8,0,0,0,0,165,0,20,-165,0,20,1,1,4,0,6,-4,0,6,0,0,30.976,-94.974,1.896],[0,0,0,0,0,0,20,0,18,0,0,1.3,40,-55,8,-40,-55,8,1,1,4,-16,3,-4,0,3,0,0,36.909,-33.618,-55.119],[0,0,0,0,0,0,25,0,0,0,0,0,95,-70,10,30,-60,18,1,1,4,0,6,-4,0,6,0,0,3.5,-31.359,-58.594],[0,0,0,0,0,0,-6,0,0,0,0,0,-30,-60,18,-95,-70,10,1,1,4,0,6,-4,0,6,0,0,35.399,-52.501,-58.874],[0,2,0,0,0,0,22,0,14,0,0,1.3,40,-70,8,-40,-70,8,1,1,4,-18,3,-4,0,3,0,0,28.872,-43.738,-60.631]],
 [[-10,0,-4,0,5,0,0,0,0,0,0,0,10,18,12,-10,-18,12,0,0,4,42,10,-4,-22,22,26,0,25.918,2.416,-32.236],[-5,0,-2,0,5,0,0,0,0,0,0,0,10,-18,12,-10,18,12,0,0,4,12,14,-4,10,14,8,8,25.918,6.934,0.542],[0,0,0,0,5,0,0,0,0,0,0,0,10,18,12,-10,-18,12,0,0,4,-22,22,-4,42,10,0,26,25.918,2.416,-32.236],[5,0,2,0,5,0,0,0,0,0,0,0,10,-18,12,-10,18,12,0,0,4,10,14,-4,10,14,8,8,25.918,6.934,0.542],[10,0,4,0,5,0,0,0,0,0,0,0,10,18,12,-10,-18,12,0,0,4,42,10,-4,-22,22,26,0,25.918,2.416,-32.236],[5,0,2,0,5,0,0,0,0,0,0,0,10,-18,12,-10,18,12,0,0,4,12,14,-4,10,14,8,8,25.918,6.934,0.542],[0,0,0,0,5,0,0,0,0,0,0,0,10,18,12,-10,-18,12,0,0,4,-22,22,-4,42,10,0,26,25.918,2.416,-32.236],[-5,0,-2,0,5,0,0,0,0,0,0,0,10,-18,12,-10,18,12,0,0,4,10,14,-4,10,14,8,8,25.918,6.934,0.542]],
 [[0,16,-6,0,8,0,0,-4,0,0,0,0,8,-14,14,-8,10,14,0,0,22,-20,38,-22,8,38,0,14,24.401,7.901,-7.951],[0,16,-9,0,8,0,0,-4,0,0,0,0,8,10,14,-8,-14,14,0,0,22,8,38,-22,-20,38,14,0,24.292,3.686,-29.758],[0,16,-12,0,8,0,0,-4,0,0,0,0,8,-14,14,-8,10,14,0,0,22,-20,38,-22,8,38,0,14,24.401,7.901,-7.951],[0,16,-9,0,8,0,0,-4,0,0,0,0,8,10,14,-8,-14,14,0,0,22,8,38,-22,-20,38,14,0,24.292,3.686,-29.758],[0,16,-6,0,8,0,0,-4,0,0,0,0,8,-14,14,-8,10,14,0,0,22,-20,38,-22,8,38,0,14,24.401,7.901,-7.951],[0,16,-3,0,8,0,0,-4,0,0,0,0,8,10,14,-8,-14,14,0,0,22,8,38,-22,-20,38,14,0,24.292,3.686,-29.758],[0,16,0,0,8,0,0,-4,0,0,0,0,8,-14,14,-8,10,14,0,0,22,-20,38,-22,8,38,0,14,24.401,7.901,-7.951],[0,16,-3,0,8,0,0,-4,0,0,0,0,8,10,14,-8,-14,14,0,0,22,8,38,-22,-20,38,14,0,24.292,3.686,-29.758]],
 [[0,0,0,0,0,0,0,0,0,0,0,0,88,0,8,-88,-6,6,0,1,4,0,6,-4,0,6,0,0,70.671,-43.581,-14.754],[0,0,0,0,0,0,0,0,0,0,0,0,88,0,8,-88,-6,16,0,0,4,0,6,-4,0,6,0,0,70.671,-44.153,-14.807],[0,0,0,0,0,0,0,0,0,0,0,0,88,0,8,-80,0,65,0,0,4,0,6,-4,0,6,0,0,70.18,-38.812,-13.791],[0,0,0,0,0,0,0,0,0,0,0,1.3,88,0,8,-88,0,10,0,0,4,0,6,-4,0,6,0,0,70.967,-50.941,-9.22],[0,0,0,0,-4,0,0,0,0,0,1.3,0,88,0,8,-88,0,8,0,0,8,0,10,-8,0,10,0,0,70.967,-43.134,-9.184],[0,0,0,0,0,0,0,0,0,0,0,0,80,0,65,-88,0,8,0,0,8,0,10,-8,0,10,0,0,70.967,-43.134,-9.184],[0,0,0,0,0,0,0,0,0,0,0,0,88,0,16,-88,0,8,0,0,8,0,10,-8,0,10,0,0,70.967,-43.134,-9.184],[0,0,0,0,0,0,0,0,0,0,0,0,88,0,6,-88,0,8,1,0,8,0,10,-8,0,10,0,0,70.967,-43.134,-9.184]],
 [[0,0,0,0,0,0,-10,0,0,10,1.3,0,8,0,8,-30,-125,105,0,2,4,0,6,-4,0,6,0,0,1.513,-75.98,-7.221],[0,0,0,-18,0,0,-12,0,0,0,0,0,8,0,8,-28,-95,120,0,2,4,0,6,-4,0,6,0,0,14.79,-70.882,-15.093],[0,8,0,-30,6,0,0,0,0,0,0,0,8,0,8,-70,-20,20,0,0,4,26,10,-4,-34,48,0,0,64.683,-32.23,-30.32],[0,0,0,-30,0,0,12,0,0,0,0,0,20,10,70,-92,-45,6,0,3,4,0,6,-4,0,6,0,0,55.161,-49.318,-46.826],[0,0,0,-48,0,6,0,0,0,0,0,0,70,0,8,-20,-10,40,0,0,4,0,6,-4,0,6,0,0,35.189,-5.728,-35.612],[0,0,0,-24,-6,-10,0,0,0,0,0,0,40,0,20,-60,-10,30,0,0,4,0,6,-4,0,6,0,0,63.055,-23.462,-25.412],[0,0,0,-12,-8,4,0,0,0,0,0,1.3,8,0,8,-40,0,60,0,1,4,0,6,-4,0,6,0,0,51.711,-23.693,-29.277],[0,0,0,0,0,0,0,0,0,6,0,0,8,0,8,-30,-110,100,0,2,4,0,6,-4,0,6,0,0,7.765,-77.754,-16.969]],
 [[0,4,0,0,6,0,0,-4,0,0,0,0,52,-42,60,-48,-46,62,0,4,4,0,16,-4,0,16,0,0,0,-30,-18],[0,6,0,0,9,0,0,6,0,0,0,0,26,-8,18,-18,22,20,0,4,4,0,20,-4,0,20,0,0,20,6,-16],[0,9,0,0,14,0,0,10,0,0,0,0,30,18,52,-30,24,54,1,4,12,0,24,-12,0,24,0,0,0,26,-6],[0,3,0,-16,4,0,16,0,-8,0,0,0,64,-30,26,-58,-58,70,3,4,4,0,6,-4,0,6,0,0,18,-26,-16],[0,2,0,12,-4,-14,-12,0,10,0,0,1.3,88,14,76,-76,16,80,0,4,4,0,6,-4,0,6,0,0,24,-20,-12],[0,-2,0,-10,-6,8,0,0,-12,0,0,0,140,-10,16,-34,-30,56,0,4,4,-10,18,-4,10,18,0,0,16,-36,-16],[0,6,0,0,2,0,8,0,12,0,0,0,62,-52,80,-62,-52,80,1,4,4,0,22,-4,0,22,0,0,0,-28,-18],[0,0,0,-8,0,0,10,-6,0,0,0,0,18,-16,20,-78,-72,88,3,4,4,0,6,-4,0,6,0,0,22,-30,-14]],
];
var SK={torso:46,neck:9,headW:10,headH:13,headD:9,shoulderW:17,hipW:10,upperArm:24,foreArm:22,handL:8,thigh:30,shin:28,foot:12,boxW:8.5,boxD:7,torsoW:19,torsoD:11,ballR:9,hairH:7,hairR:10.4};
var PAL={black:[0,0,0],top:[4,9,5],topH:[7,14,9],topD:[1,4,3],overall:[17,36,19],overallH:[21,44,23],overallD:[10,22,12],strap:[28,59,29],buckle:[25,52,27],hair:[20,44,23],hairH:[26,56,29],hairD:[13,28,16],silver:[20,44,22],silverH:[31,63,31],skin:[24,38,14],skinD:[18,28,10],shoe:[2,4,3],sock:[27,55,27],ball:[29,30,5],ballH:[31,42,8],ballLine:[10,12,3],amber:[31,40,8],dim:[6,40,50],white:[31,63,31]};
var IDX={tx:0,ty:1,tz:2,yaw:3,pitch:4,roll:5,headYaw:6,headPitch:7,headRoll:8,hatTilt:9,shrugL:10,shrugR:11,armLZ:12,armLX:13,elbL:14,armRZ:15,armRX:16,elbR:17,handL:18,handR:19,legLZ:20,legLX:21,kneeL:22,legRZ:23,legRX:24,kneeR:25,ankleL:26,ankleR:27,ballX:28,ballY:29,ballZ:30};
/*POSES_END*/

// ---------- 状态 / 工具 ----------
var S={d:0,pl:1,t:0,per:4000,auto:1,hold:0,flip:1,warp:100,shift:0,fps:0};
var FLIPS=["不翻转","水平镜像 ★","180° 翻转","垂直镜像"];
var cv=document.getElementById('cv'),ctx=cv.getContext('2d');
var W=240,H=240,CX=120,CY=120,FOCL=560,CAMPIV=-10;
var animStart=0;
function show(t){var e=document.getElementById('toast');e.textContent=t;e.classList.add('show');
 setTimeout(function(){e.classList.remove('show');},1400);}
function act(q){fetch('/a?'+q).then(function(r){return r.text()}).then(function(t){if(t!=='ok')show(t);});}
function now(){return (typeof performance!=='undefined')?performance.now():Date.now();}

// ---------- 颜色 / 3D 面片引擎（与固件同构） ----------
function C5(r,g,b){return [r*255/31,g*255/63,b*255/31];}
var CL={};for(var ck in PAL)CL[ck]=C5(PAL[ck][0],PAL[ck][1],PAL[ck][2]);
function shade(c,f){return [Math.min(255,c[0]*f),Math.min(255,c[1]*f),Math.min(255,c[2]*f)];}
function css(c){return 'rgb('+(c[0]|0)+','+(c[1]|0)+','+(c[2]|0)+')';}
var MV=[],MF=[],gs=1,gys=0,camYaw=0,camPitch=0,camZoom=1;
function camApply(v){var y=v.y-CAMPIV,cy=Math.cos(camYaw),sy=Math.sin(camYaw);
 var X=v.x*cy+v.z*sy,Z=-v.x*sy+v.z*cy,cp=Math.cos(camPitch),sp=Math.sin(camPitch);
 return {x:X,y:(y*cp-Z*sp)+CAMPIV,z:y*sp+Z*cp};}
function mv(x,y,z){var v=camApply({x:x*gs,y:y*gs+gys,z:z*gs});MV.push(v);return MV.length-1;}
function mf(a,b,c,d,col){MF.push({v:[a,b,c,d],n:d<0?3:4,col:col,
 depth:(MV[a].z+MV[b].z+MV[c].z)/3});}
function renderMesh(){
 var LX=-.42,LY=-.55,LZ=.72;
 MF.sort(function(a,b){return b.depth-a.depth;});
 for(var q=0;q<MF.length;q++){var f=MF[q],a=MV[f.v[0]],b=MV[f.v[1]],c=MV[f.v[2]];
  var ux=b.x-a.x,uy=b.y-a.y,uz=b.z-a.z,vx=c.x-a.x,vy=c.y-a.y,vz=c.z-a.z;
  var nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,
   len=Math.sqrt(nx*nx+ny*ny+nz*nz),lit=.42;
  if(len>.0001){var dd=(nx*LX+ny*LY+nz*LZ)/len,wrap=.5+.5*dd;
   lit=.24+.84*wrap;if(dd<0)lit*=.90;lit+=.10*Math.pow(wrap,8);}
  ctx.beginPath();
  for(var i=0;i<f.n;i++){var v=MV[f.v[i]],s=FOCL/(FOCL+v.z);
   if(s<.50)s=.50;if(s>1.55)s=1.55;
   var sx=CX+v.x*s,sy=CY+v.y*s;
   if(i===0)ctx.moveTo(sx,sy);else ctx.lineTo(sx,sy);}
  ctx.closePath();ctx.fillStyle=css(shade(f.col,lit));ctx.fill();
 }
 MV=[];MF=[];
}

// ---------- 向量工具（与固件同构） ----------
function va(a,b){return {x:a.x+b.x,y:a.y+b.y,z:a.z+b.z};}
function vs(a,b){return {x:a.x-b.x,y:a.y-b.y,z:a.z-b.z};}
function vm(a,s){return {x:a.x*s,y:a.y*s,z:a.z*s};}
function vc(a,b){return {x:a.y*b.z-a.z*b.y,y:a.z*b.x-a.x*b.z,z:a.x*b.y-a.y*b.x};}
function vn(a){var l=Math.sqrt(a.x*a.x+a.y*a.y+a.z*a.z);
 return l>.00001?vm(a,1/l):{x:0,y:1,z:0};}
function rY(v,a){var c=Math.cos(a),s=Math.sin(a);return {x:v.x*c+v.z*s,y:v.y,z:-v.x*s+v.z*c};}
function rX(v,a){var c=Math.cos(a),s=Math.sin(a);return {x:v.x,y:v.y*c-v.z*s,z:v.y*s+v.z*c};}
function rZ(v,a){var c=Math.cos(a),s=Math.sin(a);return {x:v.x*c-v.y*s,y:v.x*s+v.y*c,z:v.z};}
function rad(d){return d*Math.PI/180;}
function limbDir(az,ax){var a=rad(ax),b=rad(az);
 return {x:-Math.sin(b)*Math.cos(a),y:Math.cos(b)*Math.cos(a),z:Math.sin(a)};}

var gYaw,gPitch,gRoll,gTx,gTy,gTz,gHeadYaw,gHeadPitch,gHeadRoll,gHeadC;
function RW(v){v=rY(v,gYaw);v=rX(v,gPitch);v=rZ(v,gRoll);
 return {x:v.x+gTx,y:v.y+gTy,z:v.z+gTz};}
function RH(v){var d=vs(v,gHeadC);d=rY(d,gHeadYaw);d=rX(d,gHeadPitch);d=rZ(d,gHeadRoll);
 return va(gHeadC,d);}
function mw(v){return mv(v.x,v.y,v.z);}
function mwR(v){return mw(RW(v));}
function mwH(v){return mw(RW(RH(v)));}
function addLimb(a,b,w,d,col,N){
 N=N||8;
 var dir=vn(vs(b,a)),ref=Math.abs(dir.y)<.9?{x:0,y:-1,z:0}:{x:0,y:0,z:-1};
 var u=vm(vn(vc(dir,ref)),w/2),v=vm(vn(vc(dir,u)),d/2),lo=[],hi=[];
 for(var i=0;i<N;i++){var ang=2*Math.PI*i/N,
  c=va(vm(u,Math.cos(ang)),vm(v,Math.sin(ang)));
  lo[i]=mw(va(a,c));hi[i]=mw(va(b,c));}
 var ca=mw(a),cb=mw(b);
 for(i=0;i<N;i++){var j=(i+1)%N;
  mf(lo[i],lo[j],hi[j],hi[i],col);mf(lo[i],lo[j],ca,-1,col);mf(hi[j],hi[i],cb,-1,col);}
}
function addBall(c,R){
 var NU=12,NV=8,g=[];
 for(var j=0;j<=NV;j++){var th=Math.PI*j/NV,rr=R*Math.sin(th),yy=-R*Math.cos(th),row=[];
  for(var i=0;i<NU;i++)row.push(mw(va(c,{x:rr*Math.cos(2*Math.PI*i/NU),y:yy,z:rr*Math.sin(2*Math.PI*i/NU)})));
  g.push(row);}
 for(j=0;j<NV;j++)for(var i=0;i<NU;i++){
  var seam=(i===3||i===9||j===4);
  mf(g[j][i],g[j][(i+1)%NU],g[j+1][(i+1)%NU],g[j+1][i],
     seam?CL.ballLine:(j<3?CL.ballH:CL.ball));}
}

// ---------- 姿势采样（0=hold-snap 1=catmull-rom 2=smoothstep + 次级动作） ----------
function samplePose(dance,phase){
 var f=phase*NF,i0=Math.floor(f)%NF,a=f-Math.floor(f),e=EASE[dance];
 if(e===0){var q=(a-.55)/.45;if(q<0)q=0;if(q>1)q=1;a=q*q*(3-2*q);}
 else if(e===2)a=a*a*(3-2*a);
 var p=[];
 for(var k=0;k<NP;k++){
  if(e===1){var im=(i0-1+NF)%NF,i1=(i0+1)%NF,i2=(i0+2)%NF,
   p0=POSES[dance][i0][k],pm=POSES[dance][im][k],p1=POSES[dance][i1][k],p2=POSES[dance][i2][k],
   t=a,t2=t*t,t3=t2*t;
   p[k]=.5*(2*p0+(-pm+p1)*t+(2*pm-5*p0+4*p1-p2)*t2+(-pm+3*p0-3*p1+p2)*t3);
  }else p[k]=POSES[dance][i0][k]*(1-a)+POSES[dance][(i0+1)%NF][k]*a;
 }
 var s=SEC[dance];
 if(s>0){var w=2*Math.PI*phase;
  p[IDX.ty]+=s*.9*Math.sin(2*w);p[IDX.roll]+=s*1.4*Math.sin(w+.7);
  p[IDX.headRoll]+=s*1.2*Math.sin(2*w+.4);
  p[IDX.armLZ]+=s*1.6*Math.sin(2*w+1.1);p[IDX.armRZ]-=s*1.6*Math.sin(2*w+1.1);}
 return p;
}

// ---------- 3D 小人（银灰发 / 银项链 / 黑上衣 / 白背带灰背带裤 / 篮球） ----------
function drawFigure(dance,phase){
 var p=samplePose(dance,phase),I=IDX,SK2=SK;
 camYaw=rad(CAM[dance][0]);camPitch=rad(CAM[dance][1]);camZoom=CAM[dance][2];
 gYaw=rad(p[I.yaw]);gPitch=rad(p[I.pitch]);gRoll=rad(p[I.roll]);
 gTx=p[I.tx];gTy=p[I.ty];gTz=p[I.tz];
 gHeadYaw=rad(p[I.headYaw]);gHeadPitch=rad(p[I.headPitch]);gHeadRoll=rad(p[I.headRoll]);
 var hip={x:0,y:0,z:0},neck={x:0,y:-SK2.torso,z:0},chest={x:0,y:-SK2.torso*.52,z:0};
 gHeadC={x:0,y:-SK2.torso-SK2.neck-SK2.headH/2,z:0};
 var shL=va(neck,{x:-SK2.shoulderW,y:2-p[I.shrugL]*6,z:0});
 var shR=va(neck,{x:SK2.shoulderW,y:2-p[I.shrugR]*6,z:0});
 var hipL={x:-SK2.hipW,y:0,z:0},hipR={x:SK2.hipW,y:0,z:0};
 var armLu=limbDir(p[I.armLZ],p[I.armLX]),armRu=limbDir(p[I.armRZ],p[I.armRX]);
 var armLf=rX(armLu,-rad(p[I.elbL])),armRf=rX(armRu,-rad(p[I.elbR]));
 var elL=va(shL,vm(armLu,SK2.upperArm)),elR=va(shR,vm(armRu,SK2.upperArm));
 var wrL=va(elL,vm(armLf,SK2.foreArm)),wrR=va(elR,vm(armRf,SK2.foreArm));
 var hdL=va(wrL,vm(rX(armLf,-rad(8)),SK2.handL)),hdR=va(wrR,vm(rX(armRf,-rad(8)),SK2.handL));
 var legLu=limbDir(p[I.legLZ],p[I.legLX]),legRu=limbDir(p[I.legRZ],p[I.legRX]);
 var legLf=rX(legLu,rad(p[I.kneeL])),legRf=rX(legRu,rad(p[I.kneeR]));
 var knL=va(hipL,vm(legLu,SK2.thigh)),knR=va(hipR,vm(legRu,SK2.thigh));
 var anL=va(knL,vm(legLf,SK2.shin)),anR=va(knR,vm(legRf,SK2.shin));
 var ftL=rX({x:0,y:0,z:-1},rad(p[I.ankleL])),ftR=rX({x:0,y:0,z:-1},rad(p[I.ankleR]));
 var toeL=va(anL,vm(ftL,SK2.foot)),toeR=va(anR,vm(ftR,SK2.foot));
 gs=1.20*camZoom;gys=0;MV=[];MF=[];

 addLimb(RW(hip),RW(chest),SK2.torsoW,SK2.torsoD,CL.overall);
 addLimb(RW(chest),RW(neck),SK2.torsoW,SK2.torsoD,CL.top);
 addLimb(RW(va(neck,{x:0,y:-1,z:0})),RW(va(neck,{x:0,y:-SK2.neck,z:0})),7,6,CL.skin);
 // 胸兜 + 上缘白边
 var zf=-SK2.torsoD/2-.45;
 mf(mwR({x:-8,y:-SK2.torso*.52,z:zf}),mwR({x:8,y:-SK2.torso*.52,z:zf}),
    mwR({x:8,y:-SK2.torso+8,z:zf}),mwR({x:-8,y:-SK2.torso+8,z:zf}),CL.overallH);
 mf(mwR({x:-8.4,y:-SK2.torso+8,z:zf-.2}),mwR({x:8.4,y:-SK2.torso+8,z:zf-.2}),
    mwR({x:8.4,y:-SK2.torso+10,z:zf-.2}),mwR({x:-8.4,y:-SK2.torso+10,z:zf-.2}),CL.strap);
 // 银色项链 V + 吊坠
 var zn=-SK2.torsoD/2-.8;
 mf(mwR({x:-6.5,y:-SK2.torso+2,z:zn}),mwR({x:-5.2,y:-SK2.torso+3.2,z:zn}),
    mwR({x:0,y:-SK2.torso+9.5,z:zn-.4}),-1,CL.silver);
 mf(mwR({x:0,y:-SK2.torso+9.5,z:zn-.4}),mwR({x:5.2,y:-SK2.torso+3.2,z:zn}),
    mwR({x:6.5,y:-SK2.torso+2,z:zn}),-1,CL.silver);
 mf(mwR({x:-1.5,y:-SK2.torso+9,z:zn-.8}),mwR({x:1.5,y:-SK2.torso+9,z:zn-.8}),
    mwR({x:0,y:-SK2.torso+13,z:zn-.8}),-1,CL.silverH);
 // 白背带 + 银扣
 for(var s=-1;s<=1;s+=2){var x1=s*8,x2=s*6,zb=-SK2.torsoD/2-1;
  mf(mwR({x:x1-2.4,y:-SK2.torso+2,z:zb}),mwR({x:x1+2.4,y:-SK2.torso+2,z:zb}),
     mwR({x:x2+2.4,y:-SK2.torso*.52,z:zb}),mwR({x:x2-2.4,y:-SK2.torso*.52,z:zb}),CL.strap);
  mf(mwR({x:x2-2.8,y:-SK2.torso*.52+1,z:zb-.2}),mwR({x:x2+2.8,y:-SK2.torso*.52+1,z:zb-.2}),
     mwR({x:x2+2.8,y:-SK2.torso*.52+4,z:zb-.2}),mwR({x:x2-2.8,y:-SK2.torso*.52+4,z:zb-.2}),CL.buckle);}
 // 四肢
 addLimb(RW(shL),RW(elL),SK2.boxW,SK2.boxD,CL.topH);
 addLimb(RW(elL),RW(wrL),SK2.boxW*.88,SK2.boxD*.88,CL.skin);
 addLimb(RW(shR),RW(elR),SK2.boxW,SK2.boxD,CL.topH);
 addLimb(RW(elR),RW(wrR),SK2.boxW*.88,SK2.boxD*.88,CL.skin);
 addLimb(RW(hipL),RW(knL),SK2.boxW*1.12,SK2.boxD*1.05,CL.overall);
 addLimb(RW(knL),RW(anL),SK2.boxW*.98,SK2.boxD*.95,CL.overall);
 addLimb(RW(hipR),RW(knR),SK2.boxW*1.12,SK2.boxD*1.05,CL.overall);
 addLimb(RW(knR),RW(anR),SK2.boxW*.98,SK2.boxD*.95,CL.overall);
 addLimb(RW(anL),RW(toeL),SK2.boxW*.95,5,CL.shoe,6);
 addLimb(RW(anR),RW(toeR),SK2.boxW*.95,5,CL.shoe,6);
 addLimb(RW(va(anL,{x:0,y:-2.5,z:0})),RW(va(anL,{x:0,y:.5,z:0})),SK2.boxW*.9,5.2,CL.sock,6);
 addLimb(RW(va(anR,{x:0,y:-2.5,z:0})),RW(va(anR,{x:0,y:.5,z:0})),SK2.boxW*.9,5.2,CL.sock,6);
 addLimb(RW(wrL),RW(hdL),6,4,CL.skin,6);
 addLimb(RW(wrR),RW(hdR),6,4,CL.skin,6);
 function fingers(e,dir){var perp=vn(vc(dir,{x:0,y:-1,z:0}));
  if(perp.x*perp.x+perp.y*perp.y+perp.z*perp.z<.001)perp={x:1,y:0,z:0};
  for(var k=-1;k<=1;k++){var s2=va(e,vm(perp,k*2.2));
   mf(mwR(va(s2,vm(perp,-.7))),mwR(va(s2,vm(perp,.7))),
      mwR(va(va(s2,vm(perp,.7)),vm(dir,5))),mwR(va(va(s2,vm(perp,-.7)),vm(dir,5))),CL.skin);}}
 if(p[I.handL]>.5)fingers(hdL,rX(armLf,-rad(8)));
 if(p[I.handR]>.5&&p[I.handR]<3.5)fingers(hdR,rX(armRf,-rad(8)));
 // 头
 var ha=va(gHeadC,{x:0,y:SK2.headH/2,z:0}),hb=va(gHeadC,{x:0,y:-SK2.headH/2,z:0});
 var hdir=vn(vs(hb,ha)),hu=vm(vn(vc(hdir,{x:0,y:0,z:-1})),SK2.headW/2),
  hv=vm(vn(vc(hdir,hu)),SK2.headD/2),o=[],qh=[];
 o[0]=va(va(ha,hu),hv);o[1]=va(vs(ha,hu),hv);o[2]=vs(vs(ha,hu),hv);o[3]=vs(va(ha,hu),hv);
 o[4]=va(va(hb,hu),hv);o[5]=va(vs(hb,hu),hv);o[6]=vs(vs(hb,hu),hv);o[7]=vs(va(hb,hu),hv);
 for(var ii=0;ii<8;ii++)qh[ii]=mwH(o[ii]);
 mf(qh[0],qh[1],qh[2],qh[3],CL.skinD);mf(qh[4],qh[7],qh[6],qh[5],CL.skin);
 mf(qh[0],qh[3],qh[7],qh[4],CL.skin);mf(qh[1],qh[5],qh[6],qh[2],CL.skin);
 mf(qh[0],qh[4],qh[5],qh[1],CL.skin);mf(qh[3],qh[2],qh[6],qh[7],CL.skin);
 // 银灰中分发
 var N=10,yTop=gHeadC.y-SK2.headH/2-SK2.hairH,yBot=gHeadC.y-SK2.headH/2+1,top=[],bot=[];
 for(var i=0;i<N;i++){var a2=2*Math.PI*i/N,ca=Math.cos(a2),sa=Math.sin(a2);
  top.push(mwH({x:SK2.hairR*.72*ca,y:yTop+1.5*(1-sa*sa),z:SK2.hairR*.72*sa}));
  bot.push(mwH({x:SK2.hairR*ca,y:yBot,z:SK2.hairR*sa}));}
 for(i=0;i<N;i++){var j=(i+1)%N;mf(bot[i],bot[j],top[j],top[i],i%3===0?CL.hairH:CL.hair);}
 var ctr=mwH({x:0,y:yTop-.5,z:0});
 for(i=0;i<N;i++)mf(top[i],top[(i+1)%N],ctr,-1,CL.hairH);
 var zh=-SK2.headD/2-.4;
 for(s=-1;s<=1;s+=2){
  mf(mwH({x:0,y:yBot-1,z:zh}),mwH({x:s*7.5,y:yBot+.5,z:zh}),
     mwH({x:s*6,y:yBot+6.5,z:zh+.6}),mwH({x:s*.8,y:yBot+3.5,z:zh+.3}),s<0?CL.hairH:CL.hair);
  mf(mwH({x:s*SK2.hairR,y:yBot+1,z:0}),mwH({x:s*(SK2.hairR-1),y:yBot+7,z:-2}),
     mwH({x:s*(SK2.hairR-2),y:yBot+7,z:2}),-1,CL.hairD);}
 // 篮球（角色空间绝对球心）
 addBall(RW({x:p[I.ballX],y:p[I.ballY],z:p[I.ballZ]}),SK2.ballR);
 renderMesh();gs=1;
}

// ---------- 画面 ----------
function draw(t){
 ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
 var phase=S.pl?((t%S.per)/S.per):0;
 drawFigure(S.d,phase);
 ctx.font='8px monospace';ctx.textAlign='center';ctx.fillStyle='#2d6a78';
 ctx.fillText(DINFO[S.d].en,CX,224);ctx.textAlign='left';
}
function detail(){
 var d=DINFO[S.d],h='<h2>'+d.cn+' · '+d.en+'</h2><div class="tagline">'+d.tag+'</div>';
 h+='<div class="brief">'+d.brief+'</div><ol>';
 for(var i=0;i<d.points.length;i++)h+='<li>'+d.points[i]+'</li>';
 h+='</ol><div class="src"><b>权威依据：</b>'+d.sources+'</div>';
 document.getElementById('detCard').innerHTML=h;
}
function sync(){
 document.getElementById('tagPh').textContent=S.pl?'播放中':'待机';
 document.getElementById('stD').textContent=DINFO[S.d].en;
 document.getElementById('stFps').textContent='FPS '+S.fps;
 var ab=document.getElementById('autoBtn');
 ab.textContent='自动轮播：'+(S.auto?'开':'关');ab.className=S.auto?'on':'';
 document.getElementById('autoHold').textContent=S.hold>0?('手动锁定 '+S.hold+'s'):'';
 var bs=document.getElementById('dts').children;
 for(var i=0;i<bs.length;i++)bs[i].className=(i===S.d?'on':'');
 var fs=document.getElementById('flips').children;
 for(i=0;i<fs.length;i++)fs[i].className=(i===S.flip?'on':'');
 document.getElementById('wr').value=S.warp;document.getElementById('wv').textContent=S.warp+'%';
 document.getElementById('sr').value=S.shift;document.getElementById('sv').textContent=S.shift;
}
function poll(){fetch('/s').then(function(r){return r.json()}).then(function(d){
 var changed=(d.d!==S.d);S=d;animStart=now()-S.t;sync();if(changed)detail();}).catch(function(){});}
function sel(i){act('act=dance&id='+i);S.d=i;S.pl=1;S.hold=60;animStart=now();sync();detail();
 show('已选 '+DINFO[i].cn+' · 60 秒后恢复轮播');}
function play(){act('act=play');S.pl=1;S.hold=60;animStart=now();sync();show('播放 · '+DINFO[S.d].cn);}
function stop(){act('act=stop');S.pl=0;sync();show('已停止');}
function toggleAuto(){S.auto=S.auto?0:1;act('act=auto&v='+S.auto);S.hold=0;sync();
 show('自动轮播已'+(S.auto?'开启':'关闭'));}
function setFlip(v){S.flip=v;act('act=flip&v='+v);sync();show('成像 '+FLIPS[v]);}
function setWarp(v){S.warp=+v;act('act=warp&v='+v);document.getElementById('wv').textContent=v+'%';}
function setShift(v){S.shift=+v;act('act=shift&v='+v);document.getElementById('sv').textContent=v;}
function resetCal(){S.flip=1;S.warp=100;S.shift=0;act('act=cal');sync();show('棱镜校准已复位');}
(function(){
 var h='';for(var i=0;i<DINFO.length;i++)h+='<button onclick="sel('+i+')">'+DINFO[i].cn+'<span class="en">'+DINFO[i].en+'</span></button>';
 document.getElementById('dts').innerHTML=h;
 var f='';for(i=0;i<FLIPS.length;i++)f+='<button onclick="setFlip('+i+')">'+FLIPS[i]+'</button>';
 document.getElementById('flips').innerHTML=f;
 detail();sync();poll();setInterval(poll,1000);
})();
var last=0;
function frame(ms){if(ms-last>40){last=ms;draw(now()-animStart);}requestAnimationFrame(frame);}
requestAnimationFrame(frame);
</script>
</body>
</html>
)rawliteral";
