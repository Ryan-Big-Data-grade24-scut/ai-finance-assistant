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

解压 Windows 教师包，双击 `Start-ATLAS.cmd`。用「演示账本」查看报告，用「空白导入账本」试导入。随包样例全是虚构数据，不需要配置 AI。见[安装与启动](#install)和[快速验收](#no-ai)。

---

## 报告页的财务简报

打开当前账本的报告，选择包含今天的周、月或年，左侧会显示该周期的信纸。初次打开时正文为空。在报告页浮窗中对 ATLAS 说“根据当前账本，为本期写一份财务简报”，助手可以使用 `finance_report_brief_write` 写入。三个周期独立保存；再次撰写会更新同一封信。

预测范围为从撰写当天到期末尚未发生的收支。预计支出是义务性支出和弹性支出之和，预计收入减去义务性支出得到未来活钱，再减弹性支出得到预计结余。缺少依据的金额显示为“待估算”。信纸也可列出值得核对的支出和改善建议。

## 目录 / Contents

| 中文 | English |
|---|---|
| [1. 安装与启动](#install) | [Install & launch](#install) |
| [2. 无 AI 快速验收](#no-ai) | [No-AI smoke test](#no-ai) |
| [3. 数据边界与排错](#boundary) | [Data boundary & troubleshooting](#boundary) |
| [4. 开发与进一步验证](#dev) | [Development & verification](#dev) |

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

git clone https://github.com/Ryan-Big-Data-grade24-scut/ai-finance-assistant.git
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

<a id="no-ai"></a>

## 2. 无 AI 快速验收 / No-AI smoke test

1. 切到「空白导入账本」，或从首页新建一本空账。
2. 在「导入账单 → 如何导出并导入账单」下载五份虚构样例。一起选择后点「预览账单」，应显示 22 笔有效交易、各文件的支出和收支方向。预览不写入账本。
3. 确认导入：应新增 22 笔、失败 0 笔。重新选择同样五份文件并确认：应新增 0 笔、重复跳过 22 笔。导入历史会新增回执，但流水仍为 22 笔。
4. 切回「演示账本」，查看有流水的月份并打开一笔交易详情；试导入不应影响演示账本。重启后，试导入账本的流水和回执仍在。

需要用更多虚构账单做验证，可从源码运行 `scripts/generate_demo_statements.py`，或查看[虚构账单生成方法](synthetic-data/README.md)。

> **EN — No-AI smoke test.** Import the five fictional samples from the in-app guide into the blank ledger. Preview shows 22 rows without writing anything. The first import adds 22; repeating it skips all 22. Check a transaction in the demo ledger and verify that the blank ledger keeps its transactions and import history after restart.

---

<a id="boundary"></a>

## 3. 数据边界与排错 / Data boundary & troubleshooting

- **真实或真实衍生的逐笔账单、答案表、`db/*.db`、`private_input/`、`*.zip`、日志、截图和密钥都不入 Git。** 仓库里的练习数据均为虚构。
- **先用虚构账单试用 AI。** 在「AI 设置」填写模型服务商、Base URL、模型名及 API Key，保存后点「测试已保存的连接」。授权使用云模型后，必要的交易字段可能发送给服务商。
- **排错：** 端口占用见第 1 节；导入失败先看预览提示的行号；模型无响应先测试连接，再检查 Base URL 和模型名。

> **EN — Boundary.** Use fictional samples for testing. Real or derived per-row bills, answer keys, databases, statement archives, logs, screenshots and credentials stay out of Git. Cloud AI may receive necessary transaction fields when authorized.

---

<a id="dev"></a>

## 4. 开发与进一步验证 / Development & verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m backend.mcp.server --selftest
Push-Location frontend
npm.cmd run build
Pop-Location
```

应用链路：Vue 工作台和报告经 Vite `/api` 代理访问 FastAPI；`backend/importer/` 解析账单并保存原始流水，`backend/reports/` 负责汇总，`backend/ledger2/` 负责分组、金额计算和撤销，`backend/agentcore/` 让 ATLAS 通过业务工具访问同一账本。浏览器可从 <http://127.0.0.1:8000/docs> 查看 API。各账本写在当前安装目录的 `db/`，不提交到 Git。

接入外部 MCP 客户端时，从源码运行 `scripts/print_mcp_config.py` 生成配置，再用 `scripts/check_mcp_connection.py` 验证连接。

---

<h2 id="english">English</h2>

<p align="center"><a href="#start">中文</a> · <b>English</b></p>

ATLAS is a local-first personal finance app for Windows. It imports Alipay and WeChat Pay statements into one ledger, reports monthly spending, lets you build your own groups on top of the immutable raw transactions, and exposes the same ledger to an AI assistant through read/write tools.

**Quick start.** For the Windows x64 teacher ZIP, extract it and double-click `Start-ATLAS.cmd`. For source, run `scripts/setup.ps1` once and then use `一键启动财务助手.cmd`. [Install & launch](#install) covers launch modes, health checks, ports and packaging.

**No-AI check.** Use the [fictional samples](#no-ai) to verify previews, imports, deduplication, ledger isolation and persistence after restart. Keep real statements and credentials out of Git.
