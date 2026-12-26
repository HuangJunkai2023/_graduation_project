# 接触网标准问答　Flash 结题审阅版

黄俊凯　西南交通大学–利兹学院　2026 年 12 月 26 日

**[打开结题手册](打开结题手册.html)**　解压后用 Edge 或 Chrome 打开。内含系统回放截图、可切换的 34 组配对比较、36 题中英答辩练习和按用途整理的交付清单。准备本人判分时先看[收尾与本人复核](收尾与本人复核.md)，避免提前接触更多初评。

| 要做的事 | 直接打开 |
|---|---|
| 交大中期 | [英文 PPT](defense/OCS_Midterm_Flash_EN.pptx) · [静态 PDF](defense/OCS_Midterm_Flash_EN.pdf) · [逐页中英讲稿](defense/OCS_Midterm_Flash_CN_EN.pdf) · [5 页报告](school/5.2023115799_黄俊凯_中期检查报告.pdf) · [填表](school/填表与中文对照.md) |
| 利兹报告 | [6 页技术报告 PDF](completion/OCS_Final_Report_Flash_EN.pdf) · [Word](completion/OCS_Final_Report_Flash_EN.docx) · [含行政页未签稿](completion/OCS_Submission_Flash_Review_Draft.docx) · [4 页补充研究](report/Flash_Supplement_EN.pdf) |
| 练习 Viva | [英文 PPT](defense/OCS_Viva_Flash_EN.pptx) · [静态 PDF](defense/OCS_Viva_Flash_EN.pdf) · [逐页中英讲稿](defense/OCS_Viva_Flash_CN_EN.pdf) · [双语问答](defense/OCS_Viva_Flash_QA_CN_EN.pdf) · [中文两页速查](report/Flash_Defense_CN.pdf) |
| 准备视频 | [4:54 无声画面](demo/OCS_Flash_Demo_EN_Visual_Draft.mp4) · [录音与跟读](demo/录音与跟读.html) · [合并及试听](demo/README.md) |
| 证据与复算 | [设计约定](PROTOCOL.md) · [评分与局限](SCORING.md) · [两批判分映射](lineage/README.md) · [逐次运行](tables/slots.csv) · [差值与区间](tables/paired.csv) · [稳健性](tables/robustness.json) · [应用源码](reproduce/OCS_Flash_QA_Source.zip) |

## 先读懂一组数字

问一个懂技术的人和给他一本已经翻到相关页的标准，效果会差多少？比较中，D0 只有用户当前问题和上文，B3 还会检查标准和版本、召回候选、筛证据、给出出处、校验数值。两组用同一个 Flash。区别同时涉及资料、提示词和校验，因此只能比较两套流程。

| 数据范围 | 可以从记录中读出什么 |
|---|---|
| 十一月冻结首测 | 80 题 × 5 组产生 400 个首次记录，保留 9 次首次引用失败，恢复另记。64 道可答题的前五命中为 BM25 62、Dense 49、Hybrid 61。Hybrid 完整答对初评为 57/64。错版作答两组均为 0/68，门控开关两组均为 1/80 无依据回答 |
| 十二月原题复测 | 以完整答对为准，D0 为 6/64，B3 为 52/64。46 题仅 B3 答全，6 题两组都答全，12 题两组都未答全。按 36 个关联组重抽 2,000 次，差 +71.9 个百分点，95% 区间 [+59.7, +83.9] |
| 回答与证据 | B3 在 64 题中展示 55 份，答全 52 份，答全且每条主张都得到引文支持的有 48 份。D0 无引文，不能分配引文得分。若只给 D0 更宽松的计分，D0 升至 27/64 |
| 更换检索方法 | B1、B2、B3 同用新展示规则，分别答全 53、41、52 道。没有证据表明混合检索总优于关键词。关闭版本检查时有 4 次错年材料送入模型，但模型都拒答。关闭门控多调用 4 次，64 道可答题给模型的输入相同 |
| 同库新事实与压力测试 | 32 道新增可答题中 D0、B3 分别答全 3、28 道。另 8 道需拒答或澄清。只给干扰段落时 8 次都拒答，7 段本可通过门控。门控无法证明事实正确 |

**不能把两次实验的分母加在一起。** 十一月按整条评分输入严格去重，400 次对应 296 份内容与证据共同判定。十二月改为内容、主张及其引用分别去重，744 次运行对应 416 份内容判定和 284 条主张核验。制题与初评有同一软件助手参与。组名遮蔽无法消除共同偏差，区间也未包含评分误差。参考依据和语义评分待本人对照原件复核。新增事实仍在同一资料库内。两个正式版本都可用的完整问答对照尚不具备条件。

十二月 E1 至 E6 共 744 个位置，包含 160 次核心对照、320 次检索与消融、160 次重复、80 次同库新增题和 24 次干扰实验。E7 只计资源。52 次由本地处理，另 692 次 Flash 生成和 120 次查询向量请求均返回成功。模型有时仍会答错、拒答或被展示校验拦截。生成量 1,097,230 tokens，按[当次适用的官方费率](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)估算约 ¥0.8661。只计本轮 Flash，不含其他项目时段和向量服务，也不能当成账户账单。明细见[汇总](tables/summary.json)和[运行回执](receipts/all.json)。

## 如何核验

**解压后的审阅包**　使用 Python 3.12。在含本说明的目录先运行 `python -B verify_package.py` 检查清单和 SHA-256，再在已装 NumPy 的环境运行 `python -B verify_public.py`。后者从 744 行数据及配套表复算 8 个组别汇总、34 个配对比较、两组重复实验和三种干扰条件，不需要 API 或原文。再运行 `python -B verify_lineage.py` 核对两批实验的判分映射，复算十一月的 300 项总体和分类计数、40 个区间以及 15 行延时。这些计算无法代替人核对引文。原仓库没有解压后的清单，直接使用两条数据复算命令。

**软件单独安装**　解压 [OCS_Flash_QA_Source.zip](reproduce/OCS_Flash_QA_Source.zip)，按包内 START_HERE.md 建立 Windows Python 3.12 环境，再运行离线样例。新环境在同一台电脑用本地依赖安装并通过 [252 项测试](reproduce/clean-install.json)。源码默认空库和本地检索。便携包省略真实归档和密钥，不能在新电脑凭空恢复 80 对原文回答。受控环境的浏览器检查见[记录](reproduce/local-ui.json)。不随便携包分享受限标准。

**原仓库受控复算**　以下命令在仓库根目录运行。需保有本机研究档案和依赖环境。不会请求生成，也不会改写首次成绩。

```powershell
$p = '.\project\qa_system\.venv-win\Scripts\python.exe'
$d = '.\outputs\iteration-20261226'
& $p -I -B -X utf8 "$d\repro\verify_snapshots.py" all
& $p -B -X utf8 "$d\expansion\ledger.py" --replay
& $p -B -X utf8 "$d\expansion\robustness.py" --private-check
& $p -B -X utf8 "$d\expansion\verify_public.py"
& $p -B -X utf8 "$d\expansion\verify_lineage.py"
& $p -B -X utf8 "$d\expansion\student_outcomes.py"
```

**适用范围**　仅供技术文档查阅与学习。演示和报告引用有限原文，限获准人员内部审阅。不要公开分发整包。正式提交需本人核实复核状态、签署、个人反思、会议认可和解说、最终视频链接与权限。开题材料、原冻结记录、恢复记录及旧版文件均保留。
