# 半圆形文旅宣传片 · vv-semicircle-travel

用一条固定的弧线串起一座城。让拱桥、山脊、瓷碗边缘依次落在相近的位置，随鼓点加快切换，最后回到首镜。

这是一个面向 Codex 的中文技能。它提供取景与构图指南、双语排版、运镜和局部动效、配乐、剪辑、成片回读及工程打包脚本。默认输出 1920 × 1080、30 fps 的横屏视频。画面需要另行生成或提供，下载包不含目的地照片和成片。

## v2.0 · 让主体动起来

固定碗沿，筷子把面条挑起来。保持桥身稳定，让船从桥洞下驶过。先用两镜试片确认动作，再批量剪辑。

| 模式 | 参数 | 用途 |
| --- | --- | --- |
| 增强（默认） | `--mode enhanced` | 至少两个不同的动态素材 ID，可与静帧混剪 |
| 电影 | `--mode cinema` | 所有镜头使用 MP4 或连续 PNG |
| 快速 | `--mode quick` | 可复用原来的全静帧流程 |

[引导词、动态素材规则和验收说明](references/motion.md) · [历史版本](https://github.com/VVAIppp/vv-semicircle-travel/releases)

视频或逐帧动画需由用户、实拍素材库或可用生成工具提供。脚本负责本地剪辑和检测，未绑定云端图生视频服务。升级后请重新安装依赖（新增 OpenCV），并新建工程，旧工程自带的渲染脚本不会自动更新。

## 选一个版本

| 下载 | 配乐与节奏 |
| --- | --- |
| [配乐版 · 含基础版全部功能](https://github.com/VVAIppp/vv-semicircle-travel/releases/download/v2.0.0/vv-semicircle-travel-Lakesong.zip) | 可直接沿用《湖上起风》，20 秒、30 镜、29 张无字图。附 WAV、MP3 和四条分轨。 |
| [基础版](https://github.com/VVAIppp/vv-semicircle-travel/releases/download/v2.0.0/vv-semicircle-travel.zip) | 按时间线重新编曲，默认 20 秒、36 镜。可调整时长、镜数和音乐风格。 |

两个安装包使用同一个技能名。选一份解压，将整个 `vv-semicircle-travel` 文件夹放进 `~/.codex/skills/`。已有同名技能时，请先备份自己的修改。仓库主分支包含配乐版。

## 安装与使用

在 Windows 上使用 Python 3.13 测试。请准备包含 libx264 的 FFmpeg、ffprobe 和支持 OpenGL 3.3 的环境。默认字体为 Noto Serif SC 与 Bahnschrift，也可在新工程的 `edit/project.json` 中指定字体文件。

在 PowerShell 中安装 Python 依赖。

```powershell
$skill = Join-Path $HOME '.codex/skills/vv-semicircle-travel'
python -m pip install -r "$skill/scripts/requirements.txt"
```

打开新的 Codex 会话，试试这句指令。

> 用 $vv-semicircle-travel 做一支江西半圆文旅片，沿用《湖上起风》。先试两镜，滕王阁前的船驶过江面，景德镇陶工双手把旋转的瓷坯拉高。确认主体动作后再扩展到全片。固定中英双语标题，结尾回到首景。先核实地标，再生成无字图，最后交付 MP4 和逐镜预览。

## 手动建工程

在工作目录运行以下命令。输出目录需使用新的名字。

```powershell
$out = 'outputs/Jiangxi'
python -B -X utf8 "$skill/scripts/lakesong.py" --out $out --zh 江西 --en JIANGXI
```

此命令只创建工程并配置音乐。先放入 `clips/01.mp4` 和 `clips/02.mp4`，两段各需至少 32 帧（按 30 fps 计算）。先试两镜。

```powershell
python -B -X utf8 "$out/edit/build.py" pilot --ids 01 02
```

按正常速度检查 `review/pilot.mp4`。其余镜头可放入 `clips/镜号.mp4`、`frames/镜号/000000.png` 起的序列或 `art/镜号.png`。首尾共用 00，其余镜号 01 至 28。填写 `edit/shots.tsv` 的标题、弧顶位置和效果，保留镜号、帧数与角色。在 `sources.md` 记录素材来源。生成样帧后先检查构图与文字，再执行后续步骤。

```powershell
python -B -X utf8 "$out/edit/build.py" proof
python -B -X utf8 "$out/edit/build.py" render
python -B -X utf8 "$out/edit/build.py" check
python -B -X utf8 "$out/edit/build.py" pack
```

成片在 `film.mp4`，无字无声底片在 `clean.mp4`，逐镜预览在 `review/contact.jpg`。动态报告见 `review/motion.json` 与 `review/motion.jpg`。局部变化仅供筛查，需核实具体动作。打包前注意工程会收录完整源视频。如需另写配乐，请按[制作指南](references/production.md)使用 `start.py` 和 `score`。

[构图与取材](references/composition.md) · [固定配乐指南](references/lakesong.md) · [音色来源清单](assets/ensemble/source.json)

音色样本来自 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE)（CC0 1.0）。请分别标注用于核实地标的参考图、实际入片素材和 AI 生成画面。

