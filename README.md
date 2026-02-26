# Text-to-SQL 智能体项目部署文档

## 项目概述

本项目是一个基于FastAPI框架的Text-to-SQL智能体系统，实现了高效精准的SQL生成与对话交互功能。项目集成了FAISS、Redis与MySQL技术组件，采用FastAPI + LangGraph + Qwen + Redis + MySQL技术栈。

## 技术栈

- **Web框架**: FastAPI 0.109.0
- **数据库**: MySQL 8.0+
- **缓存**: Redis 6.0+
- **向量检索**: FAISS
- **状态管理**: LangGraph
- **大语言模型**: Qwen (通义千问)
- **ORM**: SQLAlchemy 2.0
- **认证**: JWT (python-jose)
- **密码加密**: bcrypt

## 系统要求

- Python 3.9+
- MySQL 8.0+
- Redis 6.0+
- CUDA 11.0+ (如使用GPU)
- 8GB+ RAM
- 20GB+ 磁盘空间

## 安装步骤

### 1. 克隆项目

```bash
cd "e:\python_project\text-to-sql web"
```

### 2. 创建虚拟环境

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
copy .env.example .env
```

编辑 `.env` 文件，配置以下关键参数：

```env
# MySQL配置
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=text_to_sql_db

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379

# Qwen模型配置
QWEN_MODEL_PATH=./models/qwen-7b-chat
QWEN_DEVICE=cuda

# 安全配置
SECRET_KEY=your-secret-key-here-change-in-production
```

### 5. 下载Qwen模型

```bash
# 使用Hugging Face下载
pip install huggingface_hub
huggingface-cli download Qwen/Qwen-7B-Chat --local-dir ./models/qwen-7b-chat

# 或使用modelscope下载
pip install modelscope
python -c "from modelscope import snapshot_download; snapshot_download('qwen/Qwen-7B-Chat', cache_dir='./models')"
```

### 6. 初始化数据库

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS text_to_sql_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 运行应用以自动创建表
python main.py
```

### 7. 启动Redis

```bash
# Windows (使用Docker)
docker run -d -p 6379:6379 redis:6-alpine

# 或使用Windows版Redis
redis-server.exe
```

## 启动服务

### 开发模式

```bash
python main.py
```

### 生产模式

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

## 访问应用

启动成功后，可以通过以下地址访问：

- **API主页**: http://localhost:8000
- **API文档 (Swagger)**: http://localhost:8000/docs
- **API文档 (ReDoc)**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/api/health

## API使用示例

### 1. 用户注册

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 2. 用户登录

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=password123"
```

### 3. 发送查询

```bash
curl -X POST "http://localhost:8000/api/chat/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "query": "查询所有用户的数量",
    "use_memory": true
  }'
```

### 4. 获取数据库Schema

```bash
curl -X GET "http://localhost:8000/api/chat/schema" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. 执行SQL

```bash
curl -X POST "http://localhost:8000/api/chat/sql/execute" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "sql": "SELECT COUNT(*) as count FROM users"
  }'
```

## 目录结构

```
text-to-sql web/
├── app/
│   ├── __init__.py              # FastAPI应用初始化
│   ├── api/                     # API路由
│   │   ├── __init__.py
│   │   ├── auth.py             # 认证相关API
│   │   ├── chat.py             # 聊天相关API
│   │   └── health.py           # 健康检查API
│   ├── core/                    # 核心功能
│   │   ├── database.py         # 数据库连接
│   │   ├── redis_client.py     # Redis客户端
│   │   ├── faiss_index.py      # FAISS向量索引
│   │   └── security.py         # 安全相关
│   ├── crud/                    # 数据库操作
│   │   ├── __init__.py
│   │   └── user.py             # 用户CRUD
│   ├── graph/                   # LangGraph相关
│   │   ├── __init__.py
│   │   ├── state.py            # 状态定义
│   │   ├── nodes.py            # 节点定义
│   │   └── graph.py            # 图定义
│   ├── middleware/              # 中间件
│   │   ├── __init__.py
│   │   ├── auth_middleware.py  # 认证中间件
│   │   └── redis_middleware.py # Redis中间件
│   ├── models/                  # 数据库模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── conversation.py
│   │   ├── sql_history.py
│   │   └── annotation.py
│   └── services/                # 业务服务
│       ├── __init__.py
│       ├── memory_service.py   # 记忆服务
│       ├── intent_service.py   # 意图识别
│       ├── qwen_service.py     # Qwen模型服务
│       └── sql_service.py      # SQL服务
├── config.py                    # 配置文件
├── main.py                      # 应用入口
├── requirements.txt             # 依赖列表
├── .env.example                 # 环境变量示例
└── .gitignore                   # Git忽略文件
```

## 核心功能说明

### 1. 意图识别
- 自动识别用户查询意图（SQL查询、数据探索、澄清等）
- 基于规则和模式匹配实现
- 支持多种查询类型

### 2. 对话记忆
- 基于FAISS的向量检索
- 智能记忆加载机制
- 支持上下文理解和指代消解

### 3. SQL生成
- 集成Qwen大语言模型
- 支持复杂SQL语句生成
- 考虑历史对话和数据库Schema

### 4. SQL执行
- 安全的SQL执行机制
- SQL注入防护
- 执行结果格式化

### 5. 缓存机制
- Redis缓存用户Session
- Schema信息缓存
- 模型中间结果缓存

### 6. 用户认证
- JWT Token认证
- 用户注册和登录
- Token刷新机制

## 安全配置

### 1. SQL注入防护
- 只允许SELECT查询
- 禁止危险SQL操作
- 输入验证和过滤

### 2. 数据加密
- 密码使用bcrypt加密
- 敏感数据使用Fernet加密
- JWT Token签名验证

### 3. 访问控制
- 基于Token的认证
- 用户权限管理
- API访问限制

## 性能优化

### 1. 缓存策略
- Session缓存: 1小时
- Schema缓存: 24小时
- 模型结果缓存: 30分钟

### 2. 数据库优化
- 连接池管理
- 索引优化
- 查询优化

### 3. 模型优化
- 模型量化
- 批处理推理
- GPU加速

## 监控和日志

### 日志配置
- 日志级别: INFO
- 日志文件: ./logs/app.log
- 日志轮转: 10MB
- 日志保留: 30天

### 健康检查
- 数据库连接检查
- Redis连接检查
- FAISS索引检查

## 故障排查

### 1. 数据库连接失败
- 检查MySQL服务是否启动
- 验证连接配置
- 检查防火墙设置

### 2. Redis连接失败
- 检查Redis服务是否启动
- 验证连接配置
- 检查端口占用

### 3. 模型加载失败
- 检查模型文件是否存在
- 验证模型路径配置
- 检查CUDA环境（如使用GPU）

### 4. SQL执行错误
- 检查SQL语法
- 验证数据库Schema
- 查看错误日志

## 部署建议

### 1. 生产环境配置
- 使用Gunicorn或Uvicorn Workers
- 配置Nginx反向代理
- 启用HTTPS
- 配置日志收集

### 2. Docker部署
```bash
# 构建镜像
docker build -t text-to-sql-agent .

# 运行容器
docker run -d -p 8000:8000 \
  -e MYSQL_HOST=host.docker.internal \
  -e REDIS_HOST=host.docker.internal \
  text-to-sql-agent
```

### 3. Kubernetes部署
- 创建Deployment
- 配置Service
- 设置Ingress
- 配置ConfigMap和Secret

## 维护和更新

### 1. 数据库备份
```bash
mysqldump -u root -p text_to_sql_db > backup.sql
```

### 2. 日志清理
```bash
find ./logs -name "*.log" -mtime +30 -delete
```

### 3. 模型更新
- 下载新模型版本
- 更新配置文件
- 重启服务

## 常见问题

### Q: 如何更换大语言模型？
A: 修改 `.env` 文件中的 `QWEN_MODEL_PATH` 和 `QWEN_MODEL_NAME` 配置。

### Q: 如何增加缓存时间？
A: 修改 `.env` 文件中的 `CACHE_TTL_*` 配置项。

### Q: 如何禁用记忆功能？
A: 在发送查询时设置 `use_memory: false`。

### Q: 如何查看详细日志？
A: 修改 `.env` 文件中的 `LOG_LEVEL=DEBUG`。

## 技术支持

如有问题，请查看：
- API文档: http://localhost:8000/docs
- 日志文件: ./logs/app.log
- GitHub Issues

## 许可证

本项目仅供学习和研究使用。
