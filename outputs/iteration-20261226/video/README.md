# 本人录音与视频交付

[字幕版画面](OCS_Demo_EN_Visual_Draft.mp4)有 21 段，含 12 段当前工程实录。全长 4 分 27 秒，1280 × 720，30 fps，13,338,566 字节。**目前无声，不能当成最终提交件。** [中英文稿](OCS_Demo_CN_EN_Script.md)按画面分段，英文计空白分词 576 词，另有[英文字幕](OCS_Demo_EN.srt)和[中文字幕](OCS_Demo_CN.srt)。画面内嵌英文字幕，播放时无需重复导入英文轨。

1. 在项目原目录用 Edge 或 Chrome 打开[本地跟读页面](录音与跟读.html)。先选片段练习。每个画面显示当前英文、中文意思和下一句。若已复制到别处，MP4 和 HTML 需放在一起。
2. 请本人先操作系统、确认第一人称叙述，按真实工作和学校要求核对署名、技术表述与辅助工具说明。准备好后再按“录制整段英文”。此时浏览器才会请求麦克风，倒数三秒后播放。语速以跟上画面为准。不要朗读时间码或每一行图表。
3. 视频结束后试听并下载本人的 `student_narration.webm`。录制过程在本机完成，页面关闭前需要下载。可以使用自己的录音机另存为 WAV 或 M4A。中途停止的录音只供练习。
4. 本机把整段文件拖到[合并本人录音.cmd](合并本人录音.cmd)。或者在本机仓库根目录运行下方命令。输出是本地新文件，位于 `project/qa_system/runtime/submission/`，不会覆盖旧件。工具检查音轨时长、大段近乎静音、尾部截断、输出大小和完整解码。它不能判断说话人、发音或画面同步。

```powershell
& "$HOME\anaconda3\python.exe" -B -X utf8 .\outputs\iteration-20261226\video\mix.py "$HOME\Downloads\student_narration.webm"
```

5. 从头到尾本人听一遍，特别看 01:00 的原件符号、02:32 的质量对照和 03:16 的评分说明。检查校内共享权限是否涵盖画面中的少量引文。需要调整内容时，先改演示和讲稿，再生成并匹配新的录音。正式上传和 OneDrive 权限核验见[学校提交核对单](../portfolio/README.md)。只分享符合授权范围的最终视频。

## 画面与证据

| 时间 | 片段 | 实际来源 |
|---|---|---|
| 00:00–00:38 | 项目、同页两个装置、系统流程 | 已核对的 050 和 Viva 第 4、7 页 |
| 00:38–01:34 | 本地查询、PDF 定位、冲突年版与缺版 | 临时副本上的实际 BM25 操作，未请求外网 |
| 01:34–02:07 | 多标准指代与证据不足 | 真实澄清与选择，切换后门控保留零段 |
| 02:07–02:32 | 003 和 041 | 12 月 12 日的 Pro 存档，引用检查沿用当时规则 |
| 02:32–03:03 | 质量与长度、相邻条款 | 12 月 26 日固定候选草稿，后续显示规则复放 |
| 03:03–04:27 | 评测、评分限制、检索差异、风险与使用边界 | 主实验与补充实验分开说明，评分为初评 |

实际录屏的操作时间为方便讲述做了剪辑，停在每段操作得到的真实画面上。左侧控制条展示的是当前会话设置，存档使用的模型及路径看右侧标记。窄幅原件和局部遮挡用于控制原文展示量。滑块、字幕及字幕版视频都没有替代本人录音。

## 本机重建

视频使用现有文档环境中的 Chrome、Playwright、FFmpeg、Pillow、PyMuPDF、NumPy 和 OpenCV。录屏要有完整的本地授权数据。原始 WebM、截图和录音不进入交付仓库。重新录制可能改变等待时间。保留原视频后，再从仓库根目录按顺序运行。检查工具会连续解码并完整播放，最后一项需至少 4 分 27 秒。

```powershell
$py = "$HOME\anaconda3\python.exe"
$dir = '.\outputs\iteration-20261226\video'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Resolve-Path '.\project\qa_system\runtime\iteration-20261226') 'pw'
& $py -m playwright install ffmpeg
& $py -B -X utf8 "$dir\record.py"
& $py -B -X utf8 "$dir\edit.py"
& $py -B -X utf8 "$dir\practice.py"
& $py -B -X utf8 "$dir\verify.py"
& $py -B -X utf8 "$dir\test_mix.py"
& $py -B -X utf8 "$dir\verify_player.py"
```

[21 段画面上半](scenes-1.jpg) · [下半](scenes-2.jpg) · [合成记录](../checks/video-build.json) · [逐帧及字幕核对](../checks/video.json) · [整段播放](../checks/player.json)
