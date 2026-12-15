# 固定配乐版 · 湖上起风

解压后将 vv-semicircle-travel 整个目录放入技能目录。原版和含配乐版使用同一个技能名，选装其中一个。环境依赖见 [本地制作与检查](production.md)。

在工作区运行以下命令，替换示例地名和目标目录。目标目录不能预先存在。

```powershell
python -B -X utf8 "$skill/scripts/lakesong.py" --out outputs/NewTravel --zh 湖北 --en HUBEI
```

固定时长 20 秒、30 镜。首尾共用 00，其余为 01 至 28。按[动态素材与试片](motion.md)先验证两镜，逐镜检查轮廓，编辑 edit/shots.tsv 的内容、锚点和对应特效，保留 frames、role 和 id 列。额外可用 rain 细雨、river 下方水面、wheel 夜灯、clouds 山间流云。写入 sources.md。固定配乐不可调用 score 或 all。执行 proof、render、check、pack 四步，试听并检查回读结果。若调整了镜头数量或需要更改节拍，请改用原有 start.py 编写新配乐。

配乐为湖南版《湖上起风》的原创录音，D 宫五声。含 48 kHz 24 bit 立体声 WAV、MP3、四条分轨与乐谱生成脚本。音色库源自 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)（CC0 1.0）。未包含旧作画面。