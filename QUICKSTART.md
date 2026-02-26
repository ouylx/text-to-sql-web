# Text-to-SQL 智能体项目 - 快速开始指南

## 🚀 快速启动

### Windows 用户

1. **双击运行启动脚本**
   ```
   start.bat
   ```

2. **首次运行时，脚本会自动：**
   - 创建Python虚拟环境
   - 安装所有依赖
   - 创建必要的目录结构
   - 提示您配置环境变量

3. **配置环境变量**
   - 编辑 `.env` 文件
   - 设置MySQL和Redis连接信息
   - 设置SECRET_KEY

4. **启动应用**
   - 应用会自动在 http://localhost:8000 启动

### Linux/Mac 用户

1. **运行启动脚本**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件
   ```

3. **启动应用**
   ```bash
   python main.py
   ```

## 📦 使用 Docker 部署

### 使用 Docker Compose（推荐）

1. **启动所有服务**
   ```bash
   docker-compose up -d
   ```

2. **查看日志**
   ```bash
   docker-compose logs -f
   ```

3. **停止服务**
   ```bash
   docker-compose down
   ```

### 单独使用 Docker

1. **构建镜像**
   ```bash
   docker build -t text-to-sql-agent .
   ```

2. **运行容器**
   ```bash
   docker run -d -p 8000:8000 \
     -e MYSQL_HOST=host.docker.internal \
     -e REDIS_HOST=host.docker.internal \
     text-to-sql-agent
   ```

## 🌐 访问应用

启动成功后，可以通过以下方式访问：

### Web界面
- 打开浏览器访问: `static/index.html`
- 或直接双击 `static/index.html` 文件

### API文档
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### API端点
- 健康检查: http://localhost:8000/api/health
- 用户认证: http://localhost:8000/api/auth
- 聊天接口: http://localhost:8000/api/chat

## 🔧 首次配置

### 1. 数据库设置

```bash
# 创建数据库
mysql -u root -p < setup_database.sql

# 或手动创建
mysql -u root -p
CREATE DATABASE text_to_sql_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Redis 设置

```bash
# Windows (Docker)
docker run -d -p 6379:6379 redis:6-alpine

# Linux/Mac
sudo systemctl start redis
# 或
redis-server
```

### 3. 下载 Qwen 模型

```bash
# 使用 Hugging Face
pip install huggingface_hub
huggingface-cli download Qwen/Qwen-7B-Chat --local-dir ./models/qwen-7b-chat

# 使用 ModelScope
pip install modelscope
python -c "from modelscope import snapshot_download; snapshot_download('qwen/Qwen-7B-Chat', cache_dir='./models')"
```

## 📝 基本使用

### 1. 注册用户

访问 `static/index.html`，点击"还没有账号？点击注册"，填写信息完成注册。

### 2. 登录系统

使用注册的用户名和密码登录。

### 3. 开始查询

在输入框中输入自然语言查询，例如：
- "查询所有用户的数量"
- "列出所有订单"
- "统计每个用户的订单数"

### 4. 查看结果

系统会自动：
- 识别查询意图
- 生成对应的SQL语句
- 执行SQL并返回结果
- 提供友好的解释

## 🧪 测试 API

使用提供的 `API_EXAMPLES.md` 中的示例进行测试：

```bash
# 健康检查
curl http://localhost:8000/api/health

# 用户注册
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"123456"}'

# 用户登录
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test&password=123456"

# 发送查询（需要先登录获取token）
curl -X POST http://localhost:8000/api/chat/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"query":"查询所有用户"}'
```

## 🐛 常见问题

### 问题1: 端口被占用

**错误信息**: `Address already in use`

**解决方案**:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### 问题2: 数据库连接失败

**错误信息**: `Can't connect to MySQL server`

**解决方案**:
1. 检查MySQL服务是否启动
2. 验证 `.env` 文件中的数据库配置
3. 检查防火墙设置

### 问题3: Redis连接失败

**错误信息**: `Redis connection failed`

**解决方案**:
1. 检查Redis服务是否启动
2. 验证 `.env` 文件中的Redis配置
3. 确认Redis端口未被占用

### 问题4: 模型加载失败

**错误信息**: `Failed to load Qwen model`

**解决方案**:
1. 确认模型文件已下载到正确路径
2. 检查磁盘空间是否充足
3. 如果使用GPU，确认CUDA环境正确配置

### 问题5: 依赖安装失败

**错误信息**: `pip install failed`

**解决方案**:
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 📊 性能优化建议

### 1. 启用GPU加速

编辑 `.env` 文件：
```env
QWEN_DEVICE=cuda
```

### 2. 调整缓存时间

编辑 `.env` 文件：
```env
CACHE_TTL_SESSION=3600
CACHE_TTL_SCHEMA=86400
CACHE_TTL_MODEL_RESULT=1800
```

### 3. 使用多进程

生产环境启动：
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🔒 安全建议

1. **修改默认SECRET_KEY**
   ```env
   SECRET_KEY=your-very-secure-random-key-here
   ```

2. **使用强密码**
   - 至少12位
   - 包含大小写字母、数字和特殊字符

3. **启用HTTPS**
   - 配置Nginx反向代理
   - 使用SSL证书

4. **限制访问**
   - 配置防火墙规则
   - 使用VPN或IP白名单

## 📚 更多资源

- 完整文档: [README.md](README.md)
- API示例: [API_EXAMPLES.md](API_EXAMPLES.md)
- 在线文档: http://localhost:8000/docs

## 💡 提示

- 首次启动可能需要较长时间加载模型
- 建议使用Chrome或Edge浏览器访问Web界面
- 生产环境建议使用Docker部署
- 定期备份数据库和日志文件

## 🆘 获取帮助

如遇到问题，请：
1. 查看日志文件: `./logs/app.log`
2. 检查API文档: http://localhost:8000/docs
3. 运行健康检查: http://localhost:8000/api/health

祝您使用愉快！🎉
