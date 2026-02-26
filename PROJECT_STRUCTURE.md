# Text-to-SQL 智能体项目结构说明

## 📁 完整项目结构

```
text-to-sql web/
├── app/                                    # 应用主目录
│   ├── __init__.py                         # FastAPI应用初始化
│   │
│   ├── api/                                # API路由层
│   │   ├── __init__.py                     # API模块初始化
│   │   ├── auth.py                         # 用户认证相关API
│   │   │   ├── POST /register              # 用户注册
│   │   │   ├── POST /login                 # 用户登录
│   │   │   ├── POST /refresh               # Token刷新
│   │   │   └── GET  /me                    # 获取当前用户信息
│   │   ├── chat.py                         # 聊天和SQL相关API
│   │   │   ├── POST /chat                  # 发送查询请求
│   │   │   ├── POST /sql/execute           # 执行SQL
│   │   │   ├── GET  /schema                # 获取数据库Schema
│   │   │   ├── GET  /history/{session_id}  # 获取对话历史
│   │   │   ├── DELETE /history/{session_id} # 清除对话历史
│   │   │   ├── GET  /sql/history           # 获取SQL历史
│   │   │   └── POST /sql/{id}/annotate     # 标注SQL
│   │   └── health.py                       # 健康检查API
│   │       ├── GET  /                      # 综合健康检查
│   │       ├── GET  /db                    # 数据库健康检查
│   │       ├── GET  /redis                 # Redis健康检查
│   │       └── GET  /faiss                 # FAISS健康检查
│   │
│   ├── core/                               # 核心功能模块
│   │   ├── database.py                     # 数据库连接和会话管理
│   │   │   ├── init_db()                   # 初始化数据库
│   │   │   ├── close_db()                  # 关闭数据库连接
│   │   │   └── get_db()                    # 获取数据库会话
│   │   ├── redis_client.py                 # Redis客户端封装
│   │   │   ├── init_redis()                # 初始化Redis
│   │   │   ├── cache_get()                 # 获取缓存
│   │   │   ├── cache_set()                 # 设置缓存
│   │   │   ├── cache_delete()              # 删除缓存
│   │   │   └── cache_exists()              # 检查缓存是否存在
│   │   ├── faiss_index.py                  # FAISS向量索引管理
│   │   │   ├── FAISSIndex类                # FAISS索引封装
│   │   │   ├── add_documents()             # 添加文档
│   │   │   ├── search()                    # 搜索文档
│   │   │   └── search_by_threshold()        # 按阈值搜索
│   │   └── security.py                     # 安全相关功能
│   │       ├── verify_password()            # 验证密码
│   │       ├── get_password_hash()          # 密码哈希
│   │       ├── create_access_token()        # 创建访问令牌
│   │       ├── create_refresh_token()       # 创建刷新令牌
│   │       ├── verify_token()               # 验证令牌
│   │       ├── encrypt_data()               # 数据加密
│   │       └── decrypt_data()               # 数据解密
│   │
│   ├── crud/                               # 数据库CRUD操作
│   │   ├── __init__.py                     # CRUD模块初始化
│   │   └── user.py                         # 用户相关CRUD
│   │       ├── get_user_by_id()             # 根据ID获取用户
│   │       ├── get_user_by_username()       # 根据用户名获取用户
│   │       ├── get_user_by_email()          # 根据邮箱获取用户
│   │       ├── create_user()                # 创建用户
│   │       ├── authenticate_user()          # 用户认证
│   │       ├── update_user()                # 更新用户
│   │       └── delete_user()                # 删除用户
│   │
│   ├── graph/                              # LangGraph状态管理
│   │   ├── __init__.py                     # Graph模块初始化
│   │   ├── state.py                        # 状态定义
│   │   │   ├── AgentState                  # 代理状态类型
│   │   │   └── ConversationState           # 对话状态枚举
│   │   ├── nodes.py                        # 图节点定义
│   │   │   ├── intent_recognition_node()   # 意图识别节点
│   │   │   ├── memory_retrieval_node()     # 记忆检索节点
│   │   │   ├── sql_generation_node()        # SQL生成节点
│   │   │   ├── sql_execution_node()        # SQL执行节点
│   │   │   ├── response_generation_node()  # 响应生成节点
│   │   │   ├── save_conversation_node()    # 保存对话节点
│   │   │   └── error_handler_node()        # 错误处理节点
│   │   └── graph.py                        # 图定义
│   │       ├── create_graph()              # 创建LangGraph
│   │       ├── should_generate_sql()        # 条件判断：是否生成SQL
│   │       ├── has_error()                 # 条件判断：是否有错误
│   │       └── initialize_state()            # 初始化状态
│   │
│   ├── middleware/                         # 中间件
│   │   ├── __init__.py                     # 中间件模块初始化
│   │   ├── auth_middleware.py              # 认证中间件
│   │   │   └── dispatch()                  # 请求拦截和认证
│   │   └── redis_middleware.py            # Redis中间件
│   │       └── dispatch()                  # 请求拦截和缓存
│   │
│   ├── models/                             # 数据库模型
│   │   ├── __init__.py                     # 模型模块初始化
│   │   ├── user.py                         # 用户模型
│   │   │   └── User                        # 用户表
│   │   ├── conversation.py                 # 对话模型
│   │   │   └── Conversation                # 对话表
│   │   ├── sql_history.py                  # SQL历史模型
│   │   │   └── SQLHistory                 # SQL历史表
│   │   └── annotation.py                   # 标注模型
│   │       └── Annotation                  # 标注表
│   │
│   └── services/                           # 业务服务层
│       ├── __init__.py                     # 服务模块初始化
│       ├── memory_service.py               # 记忆服务
│       │   ├── MemoryManager类              # 记忆管理器
│       │   ├── add_memory()                # 添加记忆
│       │   ├── retrieve_memories()          # 检索记忆
│       │   ├── should_load_memory()        # 判断是否加载记忆
│       │   └── get_conversation_history()   # 获取对话历史
│       ├── intent_service.py               # 意图识别服务
│       │   ├── IntentRecognizer类           # 意图识别器
│       │   ├── recognize()                  # 识别意图
│       │   ├── is_sql_query()              # 判断是否为SQL查询
│       │   └── extract_entities()           # 提取实体
│       ├── qwen_service.py                 # Qwen模型服务
│       │   ├── QwenService类               # Qwen服务封装
│       │   ├── generate_sql()              # 生成SQL
│       │   ├── generate_response()         # 生成响应
│       │   └── chat()                      # 聊天
│       └── sql_service.py                  # SQL服务
│           ├── validate_sql()              # 验证SQL
│           ├── execute_sql_safe()          # 安全执行SQL
│           ├── get_schema_info()           # 获取Schema信息
│           ├── format_schema_for_prompt()  # 格式化Schema
│           └── execute_analytics_sql()     # 执行分析SQL
│
├── static/                                # 静态文件
│   └── index.html                         # Web界面
│
├── config.py                              # 配置文件
│   ├── Settings类                          # 基础设置
│   ├── FastAPISettings类                  # FastAPI配置
│   ├── MySQLSettings类                     # MySQL配置
│   ├── RedisSettings类                     # Redis配置
│   ├── QwenSettings类                      # Qwen模型配置
│   ├── FAISSSettings类                     # FAISS配置
│   ├── SecuritySettings类                  # 安全配置
│   ├── CacheSettings类                     # 缓存配置
│   ├── LoggingSettings类                   # 日志配置
│   └── MemorySettings类                    # 记忆配置
│
├── main.py                                # 应用入口
├── requirements.txt                        # Python依赖列表
├── .env.example                           # 环境变量示例
├── .gitignore                             # Git忽略文件
├── setup_database.sql                     # 数据库初始化脚本
├── Dockerfile                             # Docker镜像构建文件
├── docker-compose.yml                     # Docker Compose配置
├── start.bat                              # Windows启动脚本
├── start.sh                               # Linux/Mac启动脚本
├── setup.bat                              # Windows设置脚本
├── test.sh                                # 测试脚本
├── README.md                              # 完整文档
├── QUICKSTART.md                          # 快速开始指南
└── API_EXAMPLES.md                        # API使用示例
```

## 🏗️ 架构设计

### 1. 分层架构

```
┌─────────────────────────────────────────┐
│         Presentation Layer              │
│  (FastAPI Routes + Web Interface)       │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         Business Logic Layer            │
│  (LangGraph + Services)                 │
│  - Intent Recognition                   │
│  - Memory Management                    │
│  - SQL Generation                       │
│  - Response Generation                  │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         Data Access Layer               │
│  (CRUD + Database Models)               │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         Infrastructure Layer            │
│  (MySQL + Redis + FAISS)                │
└─────────────────────────────────────────┘
```

### 2. 数据流

```
User Query
    ↓
Intent Recognition
    ↓
Memory Retrieval (if needed)
    ↓
SQL Generation (Qwen)
    ↓
SQL Execution (with validation)
    ↓
Response Generation (Qwen)
    ↓
Save to Database
    ↓
Return to User
```

### 3. 缓存策略

```
┌─────────────────────────────────────┐
│         Redis Cache                 │
│  ├─ Session Data (1 hour)          │
│  ├─ Schema Info (24 hours)         │
│  └─ Model Results (30 minutes)     │
└─────────────────────────────────────┘
```

### 4. 安全机制

```
┌─────────────────────────────────────┐
│         Security Layer              │
│  ├─ JWT Authentication              │
│  ├─ Password Hashing (bcrypt)      │
│  ├─ Data Encryption (Fernet)       │
│  ├─ SQL Injection Protection       │
│  └─ Input Validation               │
└─────────────────────────────────────┘
```

## 🔧 核心组件说明

### 1. FastAPI应用 ([app/__init__.py](app/__init__.py))
- 应用初始化和配置
- 中间件注册
- 路由注册
- 异常处理
- 生命周期管理

### 2. LangGraph状态管理 ([app/graph/](app/graph/))
- 状态定义和管理
- 节点实现
- 图构建和执行
- 条件路由

### 3. 意图识别 ([app/services/intent_service.py](app/services/intent_service.py))
- 基于规则的意图识别
- 实体提取
- 上下文理解

### 4. 记忆管理 ([app/services/memory_service.py](app/services/memory_service.py))
- FAISS向量检索
- 对话历史管理
- 智能记忆加载

### 5. SQL生成 ([app/services/qwen_service.py](app/services/qwen_service.py))
- Qwen模型集成
- SQL生成
- 响应生成

### 6. SQL执行 ([app/services/sql_service.py](app/services/sql_service.py))
- SQL验证
- 安全执行
- 结果格式化

## 📊 数据库设计

### 表结构

1. **users** - 用户表
   - 用户基本信息
   - 认证信息
   - 权限信息

2. **conversations** - 对话表
   - 对话记录
   - 消息内容
   - 意图标记

3. **sql_histories** - SQL历史表
   - 自然语言查询
   - 生成的SQL
   - 执行结果
   - 执行时间

4. **annotations** - 标注表
   - 用户反馈
   - SQL正确性标注
   - 改进建议

## 🔐 安全特性

1. **认证与授权**
   - JWT Token认证
   - 用户权限管理
   - Token刷新机制

2. **数据安全**
   - 密码bcrypt加密
   - 敏感数据Fernet加密
   - SQL注入防护

3. **访问控制**
   - 中间件拦截
   - API访问限制
   - 用户会话管理

## 🚀 性能优化

1. **缓存策略**
   - Redis多层缓存
   - 智能缓存失效
   - 缓存预热

2. **数据库优化**
   - 连接池管理
   - 索引优化
   - 查询优化

3. **模型优化**
   - 模型量化
   - 批处理推理
   - GPU加速

## 📝 配置说明

所有配置通过环境变量管理，详见 [.env.example](.env.example)：

- FastAPI配置
- MySQL配置
- Redis配置
- Qwen模型配置
- FAISS配置
- 安全配置
- 缓存配置
- 日志配置
- 记忆配置

## 🧪 测试建议

1. **单元测试**
   - 测试各个服务模块
   - 测试CRUD操作
   - 测试工具函数

2. **集成测试**
   - 测试API端点
   - 测试数据库操作
   - 测试缓存功能

3. **端到端测试**
   - 测试完整对话流程
   - 测试SQL生成和执行
   - 测试错误处理

## 📈 监控和日志

1. **日志记录**
   - 应用日志
   - 错误日志
   - 性能日志

2. **健康检查**
   - 数据库健康
   - Redis健康
   - FAISS健康

3. **性能监控**
   - 响应时间
   - 查询性能
   - 缓存命中率

## 🔧 扩展建议

1. **功能扩展**
   - 支持更多数据库类型
   - 添加更多LLM模型
   - 实现多轮对话优化

2. **性能扩展**
   - 分布式缓存
   - 负载均衡
   - 水平扩展

3. **安全扩展**
   - OAuth2集成
   - API限流
   - 审计日志

## 📚 相关文档

- [README.md](README.md) - 完整部署文档
- [QUICKSTART.md](QUICKSTART.md) - 快速开始指南
- [API_EXAMPLES.md](API_EXAMPLES.md) - API使用示例
- [.env.example](.env.example) - 配置示例

## 🤝 贡献指南

1. Fork项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 📄 许可证

本项目仅供学习和研究使用。
