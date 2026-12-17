# 交大中期答辩与毕设体检

黄俊凯 · 电子信息工程 · 2026 年 12 月 17 日

**在本机直接打开[答辩入口](请先打开.html)。换电脑请复制[完整离线包](OCS_Midterm_Defense_Kit.zip)，先全部解压，再双击“请先打开.html”。** 这是个人排练包，含学号、未签署的表格和参考答案。投影只共享放映窗口。标准原件、知识库、凭据和会话记录均不随包分发。

## 今晚先练什么

1. **用 10 分钟学会第 041 题。** 打开[原理与代码手册](training/项目原理与代码学习手册.pdf)第 4 节，算出两个候选的混合分。盖住答案，解释同一页为什么既有装配扭矩误差，又有仪器精度。能说清单位、对应条款和“±”被识成“士”分别影响了哪一步，再看[全面体检报告](毕设全面体检报告.pdf)中的四格表。
2. **完整计时一次。** 打开[离线练习室](training/中期答辩练习室.html)，先用[中文主讲图解](training/中文主讲图解.pdf)对图练习，再隐藏讲稿，讲到第 17 页收尾。记录自己的用时、卡住的页码和一句没讲清的结论。讲稿中的经历请逐项核对，只陈述有记录、本人能解释的工作，区分本人操作、工具协助和独立复核。
3. **练三轮追问。** 每轮 5 道题，先口答，再看追问，最后核对答案、标出薄弱题并下载自评。练习室收有[36 道中英问答](training/OCS_Midterm_QA_CN_EN.md)。纸笔练习用[15 道必会题](training/十五道必会题与三轮模拟.pdf)，上场前看[两页随身卡](training/中期答辩随身卡.pdf)。
4. **换电脑彩排。** 断网试放 PDF 和[46 秒无声录屏](training/OCS_Demo.mp4)。要演示程序时按[现场演示步骤](training/现场演示.md)操作，先说明缺版查询在本地运行、003 和 041 来自存档。短片可替代第 9 页讲解，也可留到提问时。

## 放映和院表

按英文投影、中文主讲，暂用 8 分钟汇报加 5 分钟提问排练。该时长参考[上届安排](https://leeds.swjtu.edu.cn/info/1034/19564.htm)，本届以[学院通知](https://leeds.swjtu.edu.cn/info/1034/24454.htm)和具体场次要求为准。下表为带停顿的中文合成语音估时，仍需本人实讲。

| PowerPoint 自定义放映 | 用页与时长 | 离线备用 | 讲稿 |
|---|---|---|---|
| Full briefing | 第 1–17 页，约 7 分 29 秒 | [完整版 PDF](OCS_Midterm_Defense_EN.pdf)，末五页备问 | [中英逐页稿](training/OCS_Midterm_CN_EN_Script.md) |
| Five-minute route | 跳过第 6、8 页，约 4 分 31 秒 | [精简 PDF](training/OCS_Midterm_5min.pdf) | [中文精简稿](training/五分钟中文讲稿.pdf) · [中英逐页稿](training/OCS_Midterm_5min_CN_EN.md) |

[英文 PPT](OCS_Midterm_Defense_EN.pptx)含中英备注及来源。普通放映在第 17 页停下，评委追问时再按页码跳转。第 18 页查目标与分母，19 页查融合和门控，20 页查模型漏项，21 页查评分，22 页查检索与答对的交叉表。

[中期检查表学生部分](school/4.2023115799_黄俊凯_中期检查表_学生部分.docx)与[中期检查报告审阅稿](school/5.2023115799_黄俊凯_中期检查报告_学生审阅稿.docx)供核对转填，均未代签或提交。按[填报与签署说明](school/填报与签署说明.md)核对正式模板、题目性质和时间。与导师讨论时可带[中期核对清单](training/中期核对与导师沟通.md)，按实际情况另记反馈。

## 讲结果时守住三个范围

- **试题范围。** 11 月冻结实验为 80 题乘 5 组，保留 400 次首次结果，另存 9 次恢复。64 道可答题涉及 5 份 PDF，52 题明确给出标准及版次，12 题从对话继承。BM25 前五命中 62/64、整题正确 59/64，混合检索分别为 61/64、57/64。这批数据未显示混合检索优于 BM25，也不能据此推断整库开放检索表现。
- **指标范围。** 12 月的 140 次补充记录中，Flash 与 Pro 在 64 道可答题上的展示引文重合分别为 50/64 与 56/64。这只反映引文是否重合。双版定位、答案正确性与门控触发分别统计。详见[体检报告及证据链接](毕设全面体检报告.md)、[文献与实验手册](training/文献研读与实验答辩手册.pdf)和[参考文献](research/OCS_References.bib)。
- **评分独立性。** Codex 参与制题和判分，隐藏配置名仍不能替代独立人工判断。[20 题复核方案](../midterm-v2/research/逐题分析与复核方案.md)已准备，本机授权环境有原文复核页。独立复核结果待补。看过答案后本人再查原页，按自查记录。

## 代码与验证

本次调整演示版的版次识别、年份追问和导出引文长度，保留原实验与[前版材料](../midterm-v2/README.md)。导出仍含问题和回答，分享前核查内容和权限。[演示源码](OCS_QA_source.zip)单独打包，运行环境和授权语料按[程序说明](../../project/qa_system/README.md)准备。

查看[离线测试](validation/regression.json)、[源码包核验](validation/portable.json)、[演示界面检查](validation/demo.json)、[练习室检查](validation/practice.json)、[合成估时](validation/rehearsal.json)和[交付核验](validation/delivery.json)。本次只回读存档和运行本地程序，没有新发模型请求。压缩包清单与离线播放结果分别保存于 `validation/kit.json` 和 `validation/offline.json`。

在原开发机仓库根目录运行以下命令可复查并重建离线包。程序测试使用项目的 Windows 环境，浏览器检查使用已装 Playwright 的 Python 和本机 Chrome。完整证据核对需要本机已授权的实验文件与前版输出。

```powershell
$source = 'outputs/midterm-ready/source'
$qaPython = 'project/qa_system/.venv-win/Scripts/python.exe'
& $qaPython -B -X utf8 "$source/check_portable.py"
python -B -X utf8 "$source/demo_check.py"
python -B -X utf8 "$source/practice_check.py"
& $qaPython -B -X utf8 "$source/check_release.py" --package
python -B -X utf8 "$source/offline_check.py"
```
