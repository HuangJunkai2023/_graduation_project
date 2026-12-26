# 接触网规范问答系统

## 2026 年 12 月 26 日 · 当前版

从本机双击 `start_windows.cmd` 进入 [查询页](http://127.0.0.1:8501)。默认用本地 BM25，不发送问题和原文。工具只供学习和文档查询。首次启动会从已冻结的研究库建立独立的演示副本。此后资料管理只影响副本。新解压的源码包没有标准原文，需自行导入获准的 PDF 或 DOCX。没有凭据也可检索和定位。

1. 用「核对仪器精度」验证来源，选「放大相关段落」或「查看 PDF 原文页」。只有本机已收录的原件可打开，指纹变化时停止。问「那按2010版或2020版呢？」检查澄清和缺版分支。
2. 「Flash 同题对照」读取 12 月 26 日 80 道原测试题的 D0 与 B3 首次结果。题号 003 看定义与引文，041 看符号警告，065 看缺版，079 看有上文仍需澄清。点「查看两份回答」，再展开「核对 B3 引文与原件」。本页明示组别，先做遮蔽复核再看对照。这里不显示隐藏草稿或评分，记录有缺漏时停止，不会调用服务补齐。
3. 「离线回放」读 12 月 12 日的回答并重现当时规则。「对照案例」对同一段文字改变问题，按当前规则决定是否展示。两种回放都不发新请求。回放依赖受控数据，缺档时显示提示。
4. 当前校验检查显式数值、单位、范围、比较符、部分混淆装置和直接的禁止与允许反转。即使可展示，也请核对适用对象和条件。表头、等值换算和复杂改写仍可能出错。
5. 双击 `start_review.cmd` 进入本人核对。完整本机项目使用 [8516](http://127.0.0.1:8516)，首次打开不写判断。空白源码包只能打开 8502 的通用审核工作区。不要把通用测试当作已完成的本人复核。

历史实验锁定了运行时的代码。回到仓库根目录，使用下列命令在临时目录恢复两份原版程序并离线校验。直接在改进后的工作树执行旧实验会因代码指纹不同而拒绝运行。

```powershell
& .\project\qa_system\.venv-win\Scripts\python.exe -I -B -X utf8 .\outputs\iteration-20261226\repro\verify_snapshots.py all
```

以下按时间保留旧版说明。使用当前入口和运行环境时以本节为准。

## 2026-12-17 交大中期演示版

在本机双击 `start_windows.cmd`。用 BM25 并关闭生成，即可检查全角连接符的缺版请求（如 `TB/T 2074－2010`），以及只有年份、缺少标准范围的提问。前者提示缺版，后者要求补充标准。多年份二选一追问应先澄清，明确比较时保留两个版次。年份筛选只决定本库检索范围，不能判断工程适用性。

会话 JSONL 中 `claims[].citations[].quote` 每条最多保留 80 字符，每轮合计最多 240 字符。新增 `quote_length`、`quote_truncated`、`quote_sha256` 分别记录原长、截断状态和原始 UTF-8 引文指纹。导出仍保留问题、回答及陈述，请核对分享许可。原有研究快照与历史评分未改变。

## 2026-12-12 中期版

Windows 双击 `start_windows.cmd`，本机地址为 http://127.0.0.1:8501 。默认仅用 BM25，开启生成后界面预选 `deepseek-flash`，未开启时不会调用问答模型。旧实验回放的模型标签保留原始身份。向量检索使用本机已配置的 BAAI/bge-m3。CLI 沿用 .env 模型，可加 `--model deepseek-v4-pro`。离线回放取自本机归档的 003、041、069 三道题，切换模型后按“读取本机记录”。记录缺失或指纹异常时停止，不会自动发起请求。

新版将对话范围、检索、引文和量值、原页查看、历史回放分别放在 `dialogue.py`、`retrieval.py`、`grounding.py`、`reader.py`、`replay.py`。问答流程仍由 Pipeline.answer 统一调用。工作台每个会话复用自己的检索索引，每次云端生成前重读权限。会话导出保留短引文，去掉文件路径和候选正文。资料管理会改变当前数据库，演示时请使用问答或回放页。正式实验按归档代码复算。

量值检查能发现部分显式数值、符号、常见单位不一致。它不会推导等效单位、核对前提、识别所有表格，或判断一句话是否回答了正确对象。支持定位 PDF 原件及 Word 段落、表格行。原件的指纹变化会阻止预览。技术资料只用于学习查询。

```powershell
.\.venv-win\Scripts\python.exe -X utf8 -m pytest -q
.\.venv-win\Scripts\python.exe -X utf8 -m ocs_qa ask "TB/T 2074-2020 紧固力矩试验所用扭矩测试仪精度要求" --mode bm25
.\.venv-win\Scripts\python.exe -X utf8 ../../outputs/midterm-v2/source/analyze_replay.py
```

最后一条命令须有本机受控记录，只复核已保存的配对观测。11 月原实验与 12 月新模型回放分别见[中期研究记录](../../outputs/midterm-v2/README.md)。旧版指令保留在下文，旧版性能结果只对应当时的快照。


当前实现采用 **DeepSeek 问答 + 本地知识库**。无需 GPU，不训练大模型。原始教学参考实现保留在 `毕设资料/01_主要代码/`，本目录是独立实现。

## 先运行

### Windows 本机启动

已经配置好本机 `.venv-win` 时，双击本目录的 `start_windows.cmd`，或在 PowerShell 执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\project\qa_system\start_windows.ps1
```

启动后访问 <http://127.0.0.1:8501>。服务在后台运行，日志位于本目录 `runtime/streamlit-windows.*.log`；再次双击不会重复启动健康的服务。原有 Linux `.venv` 与 Windows `.venv-win` 相互独立。

首次创建 Windows 环境：

```powershell
python -m venv project/qa_system/.venv-win
& ./project/qa_system/.venv-win/Scripts/python.exe -m pip install -e './project/qa_system[dev]'
```

本机向量服务已选择独立的硅基流动 `BAAI/bge-m3`，兼容 `/embeddings`：

```dotenv
EMBEDDING_API_KEY=在本机填写硅基流动密钥
EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
EMBEDDING_MODEL=BAAI/bge-m3
```

在[硅基流动控制台](https://cloud.siliconflow.cn/account/ak)创建密钥，填入本目录 `.env`，保存后刷新页面。地址和模型参考[官方 Embedding 文档](https://docs.siliconflow.cn/docs/api/embeddings-post)，具体访问权限和费用以账户为准。DeepSeek 与 Embedding 的密钥分别填写，不能互换。未填写向量密钥时，仍可使用 BM25；填写后先确认文档在线处理许可，再补建向量并切换 Dense/Hybrid。

### Linux / 通用安装

在工程根目录，已有 `.venv` 可直接使用。首次安装：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e 'project/qa_system[dev]'
```

启动本地界面（在应用目录运行，以加载本目录的 Streamlit 配置）：

```bash
cd project/qa_system
../../.venv/bin/python -m streamlit run app.py
```

访问 `http://127.0.0.1:8501`。在“知识库”上传 PDF/DOCX，选择“关键词 BM25”即可检索原文，不需要 API Key。扫描件和低文本量页面会记录提示，首版未执行 OCR。

## DeepSeek 配置

将本目录 `.env.example` 复制为 `.env`，在本机编辑：

```dotenv
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-flash
```

模型名采用 2026-10-13 查阅的 [DeepSeek 官方示例](https://api-docs.deepseek.com/)，可替换为自己账户可用的模型。接口使用 `/chat/completions`，输出按 [官方 JSON Output](https://api-docs.deepseek.com/guides/json_mode/) 配置。密钥不写进代码、不显示在配置状态中，`.env` 已被 Git 忽略。

在“知识库”选择有权发送至模型服务的资料，点击“允许所选文档在线处理”，然后开启“使用 DeepSeek 生成答案”。导入时也可直接标记。这样发送的是检索到的文本片段；单纯本地 BM25 不需要开启在线处理。

本系统把问答和向量服务分开。**DeepSeek Key 足以运行 BM25 + DeepSeek 问答**；只有做向量或混合检索时，才需要额外配置兼容 `/embeddings` 的文本向量服务：

```dotenv
EMBEDDING_API_KEY=向量服务密钥
EMBEDDING_BASE_URL=https://你的服务提供商/API基址
EMBEDDING_MODEL=该服务的文本向量模型名
```

然后点击“补建允许在线处理文档的向量”，再切换检索模式。不要把对话模型名填入 Embedding 配置。已有批次会保存，失败后可重试补齐；更换服务地址或模型后须重建对应向量，系统不会混用不同模型的向量。

首版不依赖多模态模型：文本 PDF/DOCX 直接解析；扫描件需另加 OCR，图纸理解留作后续扩展。此处没有把文字提取成功等同于表格、公式或图纸理解正确。

## 已实现功能

- PDF 按文件页码、DOCX 按段落/表格行保留出处；正文顺序、数字、单位及换行尽量保留。
- 基于文件 SHA-256 去重，SQLite 事务保存文档和切片；解析失败和跳过页面有导入记录。
- 标准号统一处理空格、斜杠、连字符、分册号及年份；精确筛选版本。指定版本不存在时不退回其他年份；未指定年份且存在多版时要求澄清。
- BM25、向量、混合检索及消融开关；默认排除文件名标记的报批/讨论稿。文件名状态只是线索，不代表标准现行性认定。
- 简单追问在检索前继承主题；显式新标准覆盖旧主题；不明确且没有历史时要求补充。
- 启发式证据检查、模型明确拒答、逐条陈述引用、来源编号和原文摘录校验。未通过引用校验的模型输出不会作为正常答案展示。
- 本地页面可查看证据和 PDF 原文页、管理文档在线处理许可、移除索引文档、清空会话和导出 JSONL。
- DeepSeek 超时、鉴权失败、限流、空输出、截断/异常 JSON 分别报告；不会用通用知识伪装成规范答案。
- 批量评测导出配置、数据哈希、逐题结果、原始检索和阶段耗时；答案语义正确性保留人工评分栏。

## 命令行

以下均在工程根目录运行：

```bash
# 本地建库，不调用 API
.venv/bin/python -m ocs_qa ingest '/绝对路径/规范.pdf' '/绝对路径/规范.docx'

# 查看文档 ID、索引数量与配置状态（不输出密钥）
.venv/bin/python -m ocs_qa status

# 原文检索
.venv/bin/python -m ocs_qa ask 'TB/T 2073-2020 对零部件表面质量有什么要求？'

# 明确标记允许在线处理的文档（填写 status 输出中的 document id）
.venv/bin/python -m ocs_qa allow-cloud 文档ID

# 调用 DeepSeek 生成带出处的回答
.venv/bin/python -m ocs_qa ask 'TB/T 2073-2020 对零部件表面质量有什么要求？' --generate

# 向量化，然后使用混合检索
.venv/bin/python -m ocs_qa embed
.venv/bin/python -m ocs_qa ask '零部件表面缺陷如何处理？' --mode hybrid --generate
```

`--db /路径/kb.sqlite3` 放在子命令前，可使用独立知识库。目录中的 `runtime/` 保存默认数据库与上传副本，已被 Git 忽略。移除知识库文档不会删除原始资料。

## 实验接口

自行核对原文后建立 JSONL 文件，每行一题：

```json
{"question_id":"dev-001","split":"dev","category":"clause","question":"填写实际问题","history":[],"answerable":true,"reference_answer":"填写人工核验的答案","evidence_units":[{"document_id":"填写导入后的文档SHA-256","location":"PDF第7页","quote":"填写该位置中的准确连续原文"}]}
```

不可回答问题设 `answerable=false`、`evidence_units=[]`。历史字段使用前序 `question` 和可选 `resolved_query`，不把模型回答当事实证据。此示例是结构说明，不能直接用作已标注评测题。

```bash
.venv/bin/python -m ocs_qa evaluate /路径/dev.jsonl --mode bm25 --output project/qa_system/outputs/bm25.jsonl
.venv/bin/python -m ocs_qa evaluate /路径/dev.jsonl --mode dense --output project/qa_system/outputs/dense.jsonl
.venv/bin/python -m ocs_qa evaluate /路径/dev.jsonl --mode hybrid --generate --output project/qa_system/outputs/hybrid.jsonl
# 消融：分别添加 --no-edition-filter 或 --no-evidence-check
```

输出包含每题结果及同名 `.summary.json`。已有结果不会覆盖。Recall@5 按 gold 证据单元覆盖计算，MRR@5 为首个正确证据的排名倒数；必须同时满足文档、位置与原文片段匹配，仅同页不算命中。分母为 0 输出 null。证据门槛之前的检索结果单独保存，拒答题不会被移出检索评测分母。

2026-11-12已完成25份来源、3341块／3341个1024维向量的研究库，以及100题两轮助手原文核查、开发校准和400槽位正式实验。核查与评分使用 `assistant_source_review` 并保留执行者、时间和依据。方法调整由学生在本次计划中授权，研究报告记录共享助手准备与评价带来的局限。原库 `runtime/research/kb.sqlite3` 已封存。查阅界面和默认 CLI 在首次启动时复制到 `runtime/demo/kb.sqlite3`，以后复用副本。

研究命令见[开题计划执行说明](../../outputs/research/WORKFLOW_CN.md)，已完成结果见[实测汇总](../../outputs/research/closing-experiment/measured_results.json)。双击 `start_review.cmd` 打开本机本人复核台 <http://127.0.0.1:8516>。[本人原文复核说明](../../outputs/iteration-20261226/本人原文复核.md)列出五批任务及单独汇总方法。旧核查台仅供练习库使用。统一命令 `python -m ocs_qa.research` 支持状态检查、补建向量、开发校准、冻结、正式执行、独立恢复、评分汇总与参数启用。冻结检查核查记录及实际数据身份。历史费用未知时记录明确预算预留与依据。本次原实验设计及核查方式调整共同构成执行协议。

## 测试与边界

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest project/qa_system/tests -q
```

测试涵盖文件定位、扫描页报告、去重、版本缺失/歧义、追问、无关问题拒答、云处理许可、引用伪造、向量维度/模型切换、DeepSeek 请求结构和失败响应、评测公式，以及 Streamlit 提问与清空会话流程。模型契约测试使用模拟 HTTP 响应，不消耗 API 额度，不代表真实在线服务已验证。

最终开发集校准选择Hybrid权重0.50、词项覆盖阈值0.20、原始余弦阈值0.50，并已启用于本机演示。阈值属于启发式筛选信号。引用编号和摘录可验证来源定位，语义支持仍由原文评分判断。复杂追问、复杂PDF排版、跨页表格、OCR和标准有效性核验仍需扩展验证。当前追问处理使用规则。

公开工程包解压后的109项测试通过，受控快照恢复与全部指标复算一致。5页英文报告、交大模板Viva及演示资料见[结题交付包](../../outputs/closing/README.md)。视频画面稿待接入本人英文录音，Portfolio认可和学校提交按真实记录完成。

## 来源与个人工作记录

算法路线沿用资料包中的 BM25 + 向量融合 RAG 思路。实现参考来源：`毕设资料/01_主要代码/vector_store.py`、`document_parser.py`、`rag_pipeline.py`。新模块补充了持久化、来源定位、版本约束、DeepSeek 接口、输出校验、隔离会话、管理界面及评测入口。不要将通用 RAG/BM25 算法写成个人原创；实际改动与验证情况以 Git 和测试记录为准。

### 只读复算与重评

从本目录运行 `./.venv-win/Scripts/python.exe -I -X utf8 -m ocs_qa.research summarize --output runtime/reports/recomputed-01.json`。默认使用原始冻结目录和 Git 留存的首次结果摘要，核对 400 条记录后才输出。汇总不能覆盖已有文件。移植的研究材料需同时传入 `--freeze`、独立留存的 `--receipt`、`--runs` 和 `--grades`。本人另存评分用 `--manual`，要求所有记录明确标明 human，勿将部分评分拼接成全量人工评分。新实验须在历史研究目录外建库及保存结果，首次回执应另行保管。
