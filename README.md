# AI主线决策看板

这是从 `theme-heat` 中迁移出来的 v2 骨架项目，目标是围绕“A股 AI 产业链主线研究辅助系统”重新收敛产品结构。

当前骨架包含：

- 后端：`GET /api/mainline-decisions`
- 前端：首页双栏看板
- 静态预览：`docs/v2-preview.html`
- Mock API：`scripts/v2-mock-api-server.mjs`

## 本地预览

推荐一键启动后端和前端：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start-dev.ps1
```

如果当前不在项目根目录，可以使用绝对路径：

```powershell
powershell -ExecutionPolicy Bypass -File "F:\projects\AI主线决策看板\start-dev.ps1"
```

脚本会保持在前台运行。打开：

```text
http://127.0.0.1:3000
```

如需只启动 mock API：

```bash
node scripts/v2-mock-api-server.mjs
```

如需手动启动前端：

```bash
cd frontend
npm install
npm run dev
```

也可以直接打开静态预览：

```text
docs/v2-preview.html
```

## 后端测试

```bash
cd backend
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## 阶段五：本地数据接入

当前 v2 已支持从本地 JSON 文件读取主线决策输入。默认读取：

```text
backend/data/mainline_signals.json
```

也可以通过环境变量指定：

```bash
set MAINLINE_DATA_PATH=F:\path\to\mainline_signals.json
```

字段模板见：

```text
backend/data/mainline_signals.sample.json
```

如果真实数据文件不存在，系统会自动回落到样例数据，并在首页显示“当前使用样例数据”的提示，避免把样例判断误认为真实行情结论。

### 刷新真实数据

当前项目提供了一个本地导入脚本，会通过 AkShare/同花顺拉取真实板块数据，并生成默认数据文件：

```powershell
$env:NO_PROXY="*"
$env:no_proxy="*"
C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe scripts\import-mainline-data.py --output backend\data\mainline_signals.json
```

生成成功后，后端会自动读取 `backend/data/mainline_signals.json`，不再回落到样例数据。

## 生产部署

项目提供 Docker Compose 生产配置，默认对外暴露：

```text
http://134.175.189.189:8888/
```

服务器需要安装 `git`、`docker` 和 `docker compose`，并开放 TCP `8888` 端口。部署命令：

```bash
git clone https://github.com/ammannbaumeister900-ops/ThemePulse-AI.git
cd ThemePulse-AI
docker compose -f docker-compose.prod.yml up -d --build
```

后续更新：

```bash
sh scripts/deploy-prod.sh
```

生产环境手动刷新真实数据：

```bash
sh scripts/refresh-mainline-data.sh
```

服务器已配置工作日自动刷新任务：

```cron
30 16 * * 1-5 flock -n /tmp/themepulse-refresh.lock sh /opt/ThemePulse-AI/scripts/refresh-mainline-data.sh >> /var/log/themepulse-refresh.log 2>&1
```

该任务使用服务器本地时区 `Asia/Shanghai`，在周一到周五 16:30 拉取真实数据、写入 `backend/data/mainline_signals.json`，并重启后端容器。
