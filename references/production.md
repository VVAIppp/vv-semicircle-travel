# 本地制作与检查

## 初始化和可移植性

模板在 Windows、Python 3.13、FFmpeg/ffprobe、OpenGL 3.3 以上环境验证。Python 依赖见 [requirements.txt](../scripts/requirements.txt)。缺少依赖时先检查现有虚拟环境，也可在工程目录创建本地虚拟环境。需支持 libx264 的 FFmpeg。内置渲染器为横屏 1920 × 1080，30 fps。若用户指定不同画幅、帧率或动画方式，调整新工程内的脚本和排版并重新验证。

下列示例在项目根目录用 PowerShell 执行，$skill 是本技能目录绝对路径，$out 是未使用的新目录。先读[动态素材与试片](motion.md)，默认增强模式需要至少两个不同的动态 ID。脚本无需澳洲工程、样片或联网即可完成已备图项目的配乐和剪辑。

```powershell
$out = 'outputs/Travel_New'
python -B -X utf8 "$skill/scripts/start.py" --out $out --zh '湖南' --en 'HUNAN' --seconds 20 --shots 36 --style pentatonic
python -B -X utf8 "$out/edit/build.py" score
```

默认 20 秒为 36 镜，最后一镜复用首图。变更秒数时省略 --shots 可按时长自动调整镜数。可用 --seed 区分同一目的地的不同音乐版本。初始化会拒绝现存目录。重复渲染会更新该工程内的同名派生文件。先备份已交付版本或使用新目录。

## 编辑镜头和配乐

编辑新工程内 UTF-8 制表符分隔的 edit/shots.tsv，保留表头和镜号前导零。

|字段|填写方式|
|---|---|
|id|仅字母、数字、下划线和连字符。关联同名无字视频、连续帧或图片。首末两行设置相同 ID|
|media、in_frame|素材类型及 30 fps 源入点，详见[动态素材](motion.md)|
|zh、en|双语标题。中间全角分隔点使用 ·。一般英文使用大写|
|y0、y1|原图弧顶及目标弧顶距上边的比例。默认 0.47|
|zoom|起始放大倍数。先试 1.03，必要时增加，避免截掉识别信息|
|ink|亮底用 d 深色字，暗底用 w 浅色字|
|effect|从下表选一个，未知名称会报错|
|frames|正整数帧数。不含出点，首尾含在总时长内|
|role|hero 为首尾主标题，hold 为结尾前的停顿，detail 为普通镜头|
|birds|主标题海鸟为 1，关闭为 0。内陆、建筑特写通常关闭|

|effect|适用画面|
|---|---|
|still、motes、shine|仅运镜、浮尘、材质掠光|
|mist、wind、flurry、steam|山雾、风沙、飘雪、热饮蒸汽|
|harbour、diving、spray、salt、shallows、coast|上方青色水面、水下、浪花、盐湖、浅滩、岸边泡沫|
|sunset、bridge、glow、rock、aurora、burst|日轮、桥面车灯、暖色透光、岩体日落、极光、焰火|

首末两行除 frames 外保持一致，保证首尾运动连续。特殊效果假定特定色域和位置，先看样帧，错位时改用克制的效果或修改工程副本中的 scenes.frag。桥灯假定桥面高度约 71.6%。

edit/project.json 的 style 支持 pentatonic 五声和 cinematic 管弦。seed 控制乐句、节奏细节和混响，key 为主音 MIDI 编号。可将自己的 MIDI 音高序列填入 melody，长度为镜头数减二，每个值 50–93。留空由脚本作曲，写入 audio/melody.json 供修改。每次重新配乐要试听，避免不同目的地只做机械移调。伴奏音色来自 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE)，附精简的单声道 FLAC 和逐条来源，鼓声另有合成层。曲子按每帧 1600 采样对齐。中文和英文默认字体为 Noto Serif SC 与 Bahnschrift，可在 project.json 设置 cn_font 和 en_font 指向本机字体。

## 制作命令

```powershell
python -B -X utf8 "$out/edit/build.py" proof
python -B -X utf8 "$out/edit/build.py" render
python -B -X utf8 "$out/edit/build.py" check
python -B -X utf8 "$out/edit/build.py" pack
```

- proof 读图和 TSV，排字后查看 review/proof.jpg 并按需检查单镜大图。文字、位置或标签有错先修。手动填写 sources.md。
- render 导出 film.mp4、无字无声 clean.mp4、edit/titles.srt、edit/beat-map.csv、透明 PNG 及 timeline.xml。XML 是 Final Cut Pro 7 交换格式，移动工程后执行 edit/exchange.py 重建路径。结构检查不等于在剪辑软件中实测导入。
- check 先查看 review/motion.json 和 review/motion.jpg。脚本从两条视频回读画面，检查切点、字幕覆盖及音频整体偏移，比较单独鼓轨和成片音轨。查看 review/contact.jpg、sync.csv、measurements.json。遇到弱切口检查相邻镜头，遇到弱起音检查鼓声瞬态。按实际分轨数据报告峰值偏差，不能只报调度时刻。播放或抽听最终音轨。
- pack 打包工程并校验 ZIP。默认包含成片、所用视频原文件、序列、图片、音色、分轨、无字片、脚本、字幕及素材记录。若存在不可再分发的输入，只交付可分发部分并说明。
- all 依次运行 score、proof、render、check、pack。调整过帧数必须重新 score。脚本不自动检索景点或生成图片，选题、生图、观感审查由使用 Skill 的助手负责。
