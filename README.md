<h1 align="center">ATLAS · 个人记账系统</h1>

<p align="center">
  <code>Windows</code> · <code>FastAPI</code> · <code>Vue 3</code> · <code>SQLite</code> · <code>本地优先</code>
</p>

<p align="center">
  把微信支付和支付宝账单汇成一本账：先看钱花到哪里，再把原始流水整理成自己的分组，<br>
  最后用账本里的金额做预算。ATLAS 助手可以在同一本账上查询、核对和执行分组操作。
</p>

<p align="center">
  <b>中文</b> · <a href="#english">English</a>
</p>

---

<a id="start"></a>

## 老师先看这里 / Start here

> ### 验收用例：饮食支出梳理
>
> **用例文件：** [`docs/验收/饮食支出梳理-AI.md`](docs/验收/饮食支出梳理-AI.md)
>
> 用一份**真实来源、已脱敏**的 2025 年 10 月账单（210 笔支出），检查 ATLAS 能不能：
>
> 1. 找出所有可能是饮食的交易；
> 2. 逐笔分成 **正餐 / 零食饮品 / 待核对**，并给出理由；
> 3. 不把校园超市、个人转账、红包、退款、停车、药品等混进来；
> 4. 按列出的交易复算金额，而不是照抄平台分类。
>
> **需要：** 课程渠道单独发放的验收数据包（两份脱敏账单 + 答案表 + 确认清单）。**仓库内不含逐笔账单。**
> **时间：** 只读分类约 20–40 分钟；写账检查另加 10 分钟。
> **通过标准：** 逐笔分类与答案表一致，或差异能由商品说明解释；金额复算一致；只读阶段账本没有被改动。
>
> 不接模型也能验收：见[无 AI 操作验收](docs/验收/无AI操作验收.md)（完全虚构账单，16 笔主线 + 异常 + 批量）。需要大规模盲测数据时，见[虚构账单生成方法](synthetic-data/README.md)。

> **EN — Start here.** The acceptance case is [`docs/验收/饮食支出梳理-AI.md`](docs/验收/饮食支出梳理-AI.md). It uses a real-source, sanitized October 2025 statement (210 expenses) and checks whether ATLAS can find every possible food row, split it into *meal / snack & drink / needs review* with reasons, keep campus stores, transfers, red packets and refunds out, and recompute totals from the listed rows. The sanitized package is supplied separately through the course channel; the repository contains no per-row bills. For a no-AI check, see the [fictional-data walkthrough](docs/验收/无AI操作验收.md).

---

## 报告页的财务简报

打开当前账本的报告，选择包含今天的周、月或年，左侧会显示该周期的信纸。初次打开时正文为空。在报告页浮窗中对 ATLAS 说“根据当前账本，为本期写一份财务简报”，助手可以使用 `finance_report_brief_write` 写入。三个周期独立保存；再次撰写会更新同一封信。

预测范围为从撰写当天到期末尚未发生的收支。预计支出是义务性支出和弹性支出之和，预计收入减去义务性支出得到未来活钱，再减弹性支出得到预计结余。缺少依据的金额显示为“待估算”。信纸也可列出值得核对的支出和改善建议。

## 目录 / Contents

| 中文 | English |
|---|---|
| [1. 安装与启动](#install) | [Install & launch](#install) |
| [2. 饮食支出梳理（AI 用例）](#ai-case) | [Food-spending case](#ai-case) |
| [3. 无 AI 快速验收](#no-ai) | [No-AI smoke test](#no-ai) |
| [4. 数据边界与排错](#boundary) | [Data boundary & troubleshooting](#boundary) |
| [5. 开发与进一步验证](#dev) | [Development & verification](#dev) |

---

<a id="install"></a>

## 1. 安装与启动 / Install & launch

| 你手上有什么 | 从哪里启动 |
|---|---|
| 教师测试包 ZIP | 解压后双击 `Start-ATLAS.cmd` |
| GitHub 仓库或源码 ZIP | 安装一次依赖后双击 `一键启动财务助手.cmd` |
| 要调试或编译源码 | 见下方的「前后端分开启动」或「用单进程启动编译版」 |

### 1.1 教师包，Windows x64

1. **完整解压**教师包 ZIP，进入 `ATLAS-Teacher` 文件夹。
2. 双击 **`Start-ATLAS.cmd`**。启动器会选择一个可用的本地端口并打开默认浏览器。浏览器若未打开，复制窗口里的 `http://127.0.0.1:端口`。
3. 可选 **演示账本**查看预置流水、账单报告和账本工作台。建议选账本有流水的月份，再从报告点击具体分类或交易，核对数字来源。
4. 可选 **空白导入账本**复现导入。在「导入账单」下载虚构样例，预览、确认后检查新增笔数，再导入同一文件检查去重。
5. 带已保存 AI 配置的包，可打开「AI 设置」并点「测试已保存的连接」。云端模型运行需要联网，也受服务可用性和 Key 额度影响。
6. 使用完毕，在启动窗口按 Ctrl+C 或关闭窗口。账本保存在解压目录的 `app/db/`。重新解压到另一目录可得到一个全新的测试副本。

教师包已带 Python 运行时和编译好的 Vue 网页，服务绑定本机。需要固定端口或手动打开浏览器时，可在解压目录运行：

```powershell
.\Start-ATLAS.cmd --port 8765 --no-browser
Invoke-RestMethod http://127.0.0.1:8765/health
```

第二行请在另一个 PowerShell 执行，预期返回 `status: ok`。本地接口文档为同一地址的 `/docs`。若固定端口被占用，可双击启动器让系统重新选端口。包含现有账本或有效 AI Key 的教师包应通过课程私有渠道交付。

### 1.2 从源码安装并一键启动

在 **Windows PowerShell** 中执行。准备 Windows x64、Python 3.12 和 Node.js LTS（含 npm）。通过 Git 克隆时还需要 Git。通过 ZIP 获取源码时，解压后直接打开源码根目录。首次安装项目依赖需要联网。

```powershell
python --version
node --version
npm.cmd --version

git clone --branch 项目整理 https://github.com/Ryan-Big-Data-grade24-scut/ai-finance-assistant.git
cd ai-finance-assistant
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

`setup.ps1` 在仓库内建立 `.venv`，安装后端、测试和前端依赖。以下命令与资源管理器双击同一个入口等效：

```powershell
.\一键启动财务助手.cmd
```

默认页面为 <http://127.0.0.1:5173>，后端健康检查为 <http://127.0.0.1:8000/health>，接口文档为 <http://127.0.0.1:8000/docs>。界面出现「选择一本账本」即可开始。关闭启动窗口或按 Ctrl+C 会同时停止前后端。

端口占用时可指定成对的端口，浏览器用新的前端端口：

```powershell
.\一键启动财务助手.cmd -BackendPort 18000 -FrontendPort 15173 -NoBrowser
Invoke-RestMethod http://127.0.0.1:18000/health
```

上例的健康检查在另一窗口运行，手动打开 <http://127.0.0.1:15173>。移除 `-NoBrowser` 可自动打开浏览器。日志位于仓库上一级 `.runtime/`，先看 `backend-error.log` 和 `frontend-error.log`，再看对应的普通日志。缺依赖时可重跑安装脚本。项目数据写入仓库内 `db/`。

### 1.3 用两个窗口启动源码

先完成 1.2 的初始化。在项目根目录分别打开两个 PowerShell 窗口。

```powershell
# 窗口 A，后端
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-backend.ps1 -Port 8000 -NoReload

# 窗口 B，前端
$env:API_TARGET = 'http://127.0.0.1:8000'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-frontend.ps1 -Port 5173
```

浏览器打开 <http://127.0.0.1:5173>。后端需要热重载时移除 `-NoReload`。更换后端端口时同步修改 `API_TARGET`。两个窗口各按 Ctrl+C 停止。

也可用仓库的双窗口启动脚本。它会启动或复用可识别的项目服务，并打开星图入口。换端口时同时传两个参数。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-all.ps1 -BackendPort 8000 -FrontendPort 5173
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\check.ps1
```

`check.ps1` 检查默认端口和业务接口。使用自定义端口时，改用相应的 `/health` 和前端地址手工检查。结束双窗口模式时关掉对应的前端和后端窗口。

### 1.4 从源码编译再启动

仍需先完成 1.2 的初始化。这个模式由一个 Python 进程同时提供 API 和编译好的页面。

```powershell
Push-Location .\frontend
npm.cmd run build
Pop-Location
.\.venv\Scripts\python.exe -m backend.serve_web --port 8765
```

打开 <http://127.0.0.1:8765>，健康检查及接口文档分别在 `/health` 和 `/docs`。可用 `--no-browser` 禁止自动开页，省略 `--port` 时系统会自动选端口。在启动窗口按 Ctrl+C 停止。更新前端源码后重新构建。

### 1.5 制作新的教师包

先按 1.2 安装依赖，并按 1.4 编译前端。下载 [Python 3.12.10 官方 Windows x64 嵌入式运行时](https://www.python.org/downloads/release/python-31210/#files)，选 **Windows embeddable package (64-bit)**。在源码目录执行：

```powershell
.\.venv\Scripts\python.exe -m scripts.build_teacher_package `
  --runtime-zip 'C:\Downloads\python-3.12.10-embed-amd64.zip' `
  --output '..\ATLAS-V9-Teacher-Windows-x64.zip'
```

默认用当前账本的 SQLite 快照作为演示账本。可用 `--demo-db 路径` 指定另一个有流水的账本。构建时使用新输出文件名。需要把有效 AI 配置一起带走时追加 `--include-ai-settings`，打包工具会给副本重新加密，并同时配置两本测试账本。该选项生成的 ZIP 含可恢复的凭据，只走课程私有渠道。发给老师前，把 ZIP 解压到一个新路径，检查双击启动、两本账切换和预览导入。

> **EN — Launch options.** On Windows x64, extract the teacher ZIP and double-click `Start-ATLAS.cmd`. The browser opens on a free localhost port. Select the demonstration ledger to inspect populated reports and the ledger workspace, or the blank ledger to practice importing the downloadable examples. For source setup, install Python 3.12 and Node.js LTS and run `scripts/setup.ps1`. Use the one-click command, the two development scripts, or build the frontend and run `python -m backend.serve_web --port 8765`. Optional saved AI credentials require access to their provider.

从首页选择或新建账本，打开「导入账单」→「如何导出并导入账单」，按账单来源查看导出步骤和所需文件。没有现成文件时，可新建空账本，从指引下载虚构样例练习。选择一份或多份文件，先预览平台、日期范围和笔数，再确认写入当前账本。

> **EN — Import statements.** Choose or create a ledger, then open `导入账单` (Import statements). Expand `如何导出并导入账单` and choose a statement source for export steps and a downloadable fictional example. Select one or more files, review the preview, and confirm the import.

---

<a id="ai-case"></a>

## 2. 饮食支出梳理（AI 用例）/ Food-spending case

**完整步骤、提示词、答案表和判分方法都在：[`docs/验收/饮食支出梳理-AI.md`](docs/验收/饮食支出梳理-AI.md)。** 本节只给出一页概览。

### 2.1 五步跑完

1. **建空账本**，先导入 `sanitized-账单-支付宝.csv`（873 笔），再导入 `sanitized-账单-微信支付.xlsx`（198 笔），合计 1,071 笔；把全部原始流水放到总账。
2. **设置模型**：OpenAI 兼容或 Anthropic；本地 Ollama 用 `http://127.0.0.1:11434/v1`，Key 可填占位值。只对脱敏包开启外发。
3. **只读分类**：打开左侧导航「✎ ATLAS」，点「新对话」，粘贴用例里的提示词；先跑 2025-10-01 ~ 10-07，再跑其余三周。提示词含一条**原样执行的 SQL**，不要改写。
4. **对照答案**：每周的笔数和金额应回到用例第 2.2 节的表；逐笔差异用 `教师答案-key-中文.csv` 的「理由」列抽查。
5. **可选写账**：把 67 笔已确认交易的 `tx_no,类别` 清单交给 ATLAS，建「饮食」及「正餐 / 零食饮品」子组，再回工作台核对树和原始流水。

### 2.2 预期结果（脱敏包口径）

| 范围 | 支出 | 正餐 | 零食饮品 | 饮食小计 | 待核对 | 非饮食 | 排除 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10-01 ~ 10-07 | 27 | 4 / 40.85 | 0 / 0.00 | **4 / 40.85** | 2 / 15.35 | 2 / 24.49 | 19 / 1,454.63 |
| 10-08 ~ 10-14 | 50 | 11 / 241.60 | 1 / 2.35 | **12 / 243.95** | 13 / 301.49 | 4 / 35.40 | 21 / 1,176.37 |
| 10-15 ~ 10-21 | 57 | 18 / 353.68 | 6 / 128.44 | **24 / 482.12** | 6 / 87.29 | 6 / 958.06 | 21 / 727.20 |
| 10-22 ~ 10-31 | 76 | 25 / 439.14 | 2 / 74.42 | **27 / 513.56** | 23 / 196.30 | 10 / 702.90 | 16 / 561.78 |
| **10 月合计** | **210** | **58 / 1,075.27** | **9 / 205.21** | **67 / 1,280.48** | **44 / 600.43** | **22 / 1,720.85** | **77 / 3,919.98** |

四类合计应等于 210 笔总额 **¥7,521.74**。金额均为脱敏包口径，不是你原始账单的金额。

> **EN — Case in one page.** Create a fresh ledger, import 873 Alipay rows then 198 WeChat rows, move all 1,071 raw rows to the root, configure a model, and run the prompts in the case document week by week. The prompt contains exact SQL. Expected weekly and monthly counts/sums are in the table; all four categories must add up to ¥7,521.74. The optional write phase creates `饮食` (67 / ¥1,280.48) with `正餐` (58 / ¥1,075.27) and `零食饮品` (9 / ¥205.21).

---

<a id="no-ai"></a>

## 3. 无 AI 快速验收 / No-AI smoke test

没有模型或数据包时，用项目生成的**完全虚构**账单检查主流程。详细步骤见[无 AI 操作验收](docs/验收/无AI操作验收.md)。

```powershell
.\.venv\Scripts\python.exe .\scripts\generate_demo_statements.py --out ..\.runtime\demo-statements
```

新建空账本，导入 `alipay-demo.csv`（9 笔）和 `wechat-demo.xlsx`（7 笔），共 16 笔。报告应为 2026 年 10 月支出 **¥300.00 / 6 笔**、11 月支出 **¥310.00 / 8 笔**；工作台可完成「午饭」分组、移出买书、撤销/重做，以及两月饮食 **¥200.00 → ¥240.00**、下月少花 10% 得 **¥216.00** 的试算。

异常与批量用例（仅预览、重复、好坏混合、全部无效、3,000 笔去重）见详细页。

> **EN — No-AI smoke test.** Generate the fictional statements, import 16 rows, and verify the October/November report figures, the lunch group with undo/redo, and the ¥200 → ¥240 → ¥216 budget calculation. Exception and 3,000-row dedupe cases are in the detailed page.

---

<a id="boundary"></a>

## 4. 数据边界与排错 / Data boundary & troubleshooting

- **仓库只放说明、提示词、方法和聚合结果。** 真实或真实衍生的逐笔账单、答案表、`db/*.db`、`private_input/`、`*.zip`、逐笔 CSV、原始日志、截图和密钥都不入 Git。
- **仓库里的示例逐笔数据均为虚构。** `sample_data/` 存放 CSV/ZIP，导入页另附明确标记的虚构练习文件。
- **AI 用例只使用课程渠道的脱敏包。** 不要把个人账单替换进去；用云端模型时，必要交易字段会发送给该服务商。
- **排错：** 端口占用见第 1 节；导入失败先看预览提示的行号；模型无响应先点「测试已保存的连接」，再检查 Base URL 和模型名；只读阶段发现账本被改动，立即停止并记录，不要继续写账。

> **EN — Boundary.** Only docs, prompts, method and aggregated results are committed. Per-row bills, answer keys, databases, archives and logs stay local. `sample_data/` is fictional only. The AI case uses the sanitized course package; a cloud model receives the necessary transaction fields.

---

<a id="dev"></a>

## 5. 开发与进一步验证 / Development & verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Push-Location frontend
npm.cmd run build
Pop-Location
```

应用链路：Vue 工作台和报告经 Vite `/api` 代理访问 FastAPI；`backend/importer/` 解析账单并保存原始流水，`backend/reports/` 负责汇总，`backend/ledger2/` 负责分组、金额计算和撤销，`backend/agentcore/` 让 ATLAS 通过业务工具访问同一账本。浏览器可从 <http://127.0.0.1:8000/docs> 查看 API。各账本写在当前安装目录的 `db/`，不提交到 Git。

本页的安装、无 AI 主线和异常/批量用例已在 Windows 上用**独立的新克隆**验证：从本地代码基线 `1230812` 克隆后，重新安装依赖，从空账本完成浏览器主线、异常及批量用例，最后关闭服务；后端测试 **718 通过、1 跳过**，前端构建通过。AI 用例的本地运行记录（模型、分块、限制）见用例文档第 5 节；自动测试中的脚本化模型响应**不算**真实模型通过。

更多资料：[项目文档索引](docs/README.md) · [饮食支出梳理用例](docs/验收/饮食支出梳理-AI.md) · [无 AI 操作验收](docs/验收/无AI操作验收.md) · [账本引擎验收](docs/验收/V3.0-引擎验收说明.md) · [MCP 客户端接入与验证](docs/MCP客户端接入与验证.md) · [网页 AI 智能导入（独立工作流）](docs/使用/网页AI智能导入.md)。

> **EN — Development.** Run `pytest -q` and `npm run build`. The UI talks to FastAPI through Vite's `/api` proxy; importers, reports, ledger2 and agentcore are separate backend packages. The install and no-AI paths were verified in an isolated Windows clone (718 tests passed, 1 skipped; frontend build passed). The AI case's local run log is in its §5; scripted test models do not count as a real-model pass.

---

<h2 id="english">English</h2>

<p align="center"><a href="#start">中文</a> · <b>English</b></p>

ATLAS is a local-first personal finance app for Windows. It imports Alipay and WeChat Pay statements into one ledger, reports monthly spending, lets you build your own groups on top of the immutable raw transactions, and exposes the same ledger to an AI assistant through read/write tools.

**Acceptance case (the main thing to review):** [`docs/验收/饮食支出梳理-AI.md`](docs/验收/饮食支出梳理-AI.md). Using a real-source, sanitized October 2025 statement (210 expenses), it checks whether ATLAS can list every possible food row and classify it as *meal*, *snack & drink* or *needs review*, with a reason per row, while keeping campus stores, transfers, red packets, refunds, parking, medicine and other non-food items out. Expected weekly/monthly counts and sums are in the case. The sanitized package is delivered separately; the repository contains no per-row bills.

**Quick start.** For the Windows x64 teacher ZIP, extract it and double-click `Start-ATLAS.cmd`. For source, run `scripts/setup.ps1` once and then use `一键启动财务助手.cmd`. [Section 1](#install) covers all launch modes, health checks, ports and packaging.

**No-AI check:** [`docs/验收/无AI操作验收.md`](docs/验收/无AI操作验收.md) uses fully fictional statements to verify import, reports, grouping, undo/redo, budget arithmetic, exception handling and 3,000-row dedupe.

**Data boundary:** only docs, prompts, method and aggregated results are committed. Personal bills, databases, archives, per-row CSVs, logs and keys never enter Git. `sample_data/` is fictional. The AI case must use the sanitized package only.
