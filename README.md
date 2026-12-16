# 半圆形文旅宣传片 · vv-semicircle-travel

用一条固定的弧线串起一座城。让拱桥、山脊、瓷碗边缘依次落在相近的位置，随鼓点加快切换，最后回到首镜。

这是一个面向 Codex 的中文技能。它提供取景与构图指南、双语排版、运镜和局部动效、配乐、剪辑、成片回读及工程打包脚本。默认输出 1920 × 1080、30 fps 的横屏视频。画面需要另行生成或提供，下载包不含目的地照片和成片。

## 选一个版本

| 下载 | 配乐与节奏 |
| --- | --- |
| [配乐版 · 含基础版全部功能](https://github.com/cecilPENG53/vv-semicircle-travel/releases/download/v1.0.0/vv-semicircle-travel-Lakesong.zip) | 可直接沿用《湖上起风》，20 秒、30 镜、29 张无字图。附 WAV、MP3 和四条分轨。 |
| [基础版](https://github.com/cecilPENG53/vv-semicircle-travel/releases/download/v1.0.0/vv-semicircle-travel.zip) | 按时间线重新编曲，默认 20 秒、36 镜。可调整时长、镜数和音乐风格。 |

两个安装包使用同一个技能名。选一份解压，将整个 `vv-semicircle-travel` 文件夹放进 `~/.codex/skills/`。已有同名技能时，请先备份自己的修改。仓库主分支包含配乐版。

## 安装与使用

在 Windows 上使用 Python 3.13 测试。请准备包含 libx264 的 FFmpeg、ffprobe 和支持 OpenGL 3.3 的环境。默认字体为 Noto Serif SC 与 Bahnschrift，也可在新工程的 `edit/project.json` 中指定字体文件。

在 PowerShell 中安装 Python 依赖。

```powershell
$skill = Join-Path $HOME '.codex/skills/vv-semicircle-travel'
python -m pip install -r "$skill/scripts/requirements.txt"
```

打开新的 Codex 会话，试试这句指令。

> 用 $vv-semicircle-travel 做一支江西半圆文旅片，沿用《湖上起风》。从滕王阁的屋檐切到景德镇的瓷碗，再切到庐山云海。固定中英双语标题，结尾回到首景。先核实地标，再生成无字图，最后交付 MP4 和逐镜预览。

## 手动建工程

在工作目录运行以下命令。输出目录需使用新的名字。

```powershell
$out = 'outputs/Jiangxi'
python -B -X utf8 "$skill/scripts/lakesong.py" --out $out --zh 江西 --en JIANGXI
```

此命令只创建工程并配置音乐。将无字图放入 `art/00.png` 至 `art/28.png`，首尾共用第一张图。填写 `edit/shots.tsv` 的标题、弧顶位置和效果，保留镜号、帧数与角色。在 `sources.md` 记录素材来源。生成样帧后先检查构图与文字，再执行后续步骤。

```powershell
python -B -X utf8 "$out/edit/build.py" proof
python -B -X utf8 "$out/edit/build.py" render
python -B -X utf8 "$out/edit/build.py" check
python -B -X utf8 "$out/edit/build.py" pack
```

成片在 `film.mp4`，无字无声底片在 `clean.mp4`，逐镜预览在 `review/contact.jpg`。如需另写配乐，请按[制作指南](references/production.md)使用 `start.py` 和 `score`。

[构图与取材](references/composition.md) · [固定配乐指南](references/lakesong.md) · [音色来源清单](assets/ensemble/source.json)

音色样本来自 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE)（CC0 1.0）。请分别标注用于核实地标的参考图、实际入片素材和 AI 生成画面。

