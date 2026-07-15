# LocalAI Chat

一个用于学习 Python 网络编程的本地 AI 聊天项目。后端使用 TCP Socket、MySQL 和 Ollama；网页端使用原生 HTML、CSS、JavaScript，并通过一个 Python HTTP 桥接服务与 TCP 服务通信。

> 这是学习项目，不建议直接暴露到公网使用。当前账号密码以明文保存，仅适合本地开发与学习。

## 功能

- 用户注册、登录与三次密码重试
- 基于 Socket 的多客户端聊天服务
- 使用本地 Ollama 模型生成回复
- MySQL 保存用户和聊天记录
- 简洁网页聊天界面，可供局域网设备访问
- 保留两个终端 Socket 客户端示例

## 技术栈

| 部分 | 技术 |
| --- | --- |
| 网页前端 | HTML + CSS + JavaScript |
| 网页桥接 | Python 标准库 `http.server` |
| 聊天服务 | Python Socket + Threading |
| 大模型 | Ollama（默认 `qwen2.5:7b`）|
| 数据库 | MySQL + PyMySQL |

Redis 已可安装在本机，但当前版本尚未在代码中使用；它是后续用于缓存会话和聊天上下文的扩展方向。

## 项目文件

```text
LocalAI-Chat/
├── Socket_server.py     # TCP Socket 聊天服务
├── Web_frontend.py      # HTTP 网页桥接服务
├── index.html           # 原生网页前端
├── MySQL.py             # MySQL 数据访问类
├── Client_1.py          # 命令行 Socket 客户端示例
├── Client_2.py          # 命令行 Socket 客户端示例
├── database/init.sql    # MySQL 初始化脚本
├── .env.example         # 配置模板（复制为 .env 后填写）
└── requirements.txt     # Python 项目依赖
```

## 环境要求

- Python 3.9+
- MySQL 8.0+（或兼容版本）
- [Ollama](https://ollama.com/)
- 至少一个已下载的 Ollama 模型（默认：`qwen2.5:7b`）

## 快速开始

### 1. 克隆并安装 Python 依赖

```bash
git clone <你的仓库地址>
cd LocalAI-Chat
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

### 2. 创建 MySQL 数据库和表

请先确保 MySQL 已启动，然后执行：

```bash
mysql -u root -p < database/init.sql
```

### 3. 配置本机环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填写你的 MySQL 密码；`.env` 已被 Git 忽略，不会上传到 GitHub。

### 4. 安装并启动 Ollama 模型

```bash
ollama pull qwen2.5:7b
ollama serve
```

如果 Ollama 已作为系统服务运行，不需要重复执行 `ollama serve`。

### 5. 启动聊天服务和网页

打开两个终端窗口，在第一个窗口执行：

```bash
python Socket_server.py
```

在第二个窗口执行：

```bash
python Web_frontend.py
```

本机打开 [http://127.0.0.1:8080](http://127.0.0.1:8080)。

局域网内的其他设备可访问：`http://你的电脑局域网IP:8080`，例如 `http://192.168.1.10:8080`。

## 配置说明

所有配置均可在 `.env` 中调整：

| 配置 | 默认值 | 说明 |
| --- | --- | --- |
| `MYSQL_HOST` | `127.0.0.1` | MySQL 地址 |
| `MYSQL_PORT` | `3306` | MySQL 端口 |
| `MYSQL_USER` | `root` | MySQL 用户名 |
| `MYSQL_PASSWORD` | 空 | MySQL 密码 |
| `MYSQL_DATABASE` | `localai_chat` | 数据库名 |
| `OLLAMA_MODEL` | `qwen2.5:7b` | 使用的本地模型 |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Ollama 服务地址 |
| `SOCKET_PORT` | `9527` | TCP Socket 服务端口 |
| `WEB_HOST` | `0.0.0.0` | 网页监听地址 |
| `WEB_PORT` | `8080` | 网页端口 |

## GitHub 上传前检查

```bash
git status
git add .
git commit -m "feat: add local AI chat web frontend"
```

确认列表中没有 `.env`、`.idea`、`__pycache__` 或真实密码后，再自行关联并推送远程 GitHub 仓库。

## 后续改进方向

- 使用哈希算法保存密码
- 用消息长度或 JSON 协议解决 TCP 粘包问题
- 使用 Redis 缓存会话和聊天上下文
- 替换为 FastAPI + WebSocket，实现流式输出
- 添加 Docker 部署配置与自动化测试
