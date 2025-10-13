# 项目结构说明 (Project Structure)

## 📁 完整目录树

```
fitness_app/
├── .cursor/                          # Cursor AI 规则配置
│   └── rules/
│       ├── 01-project-architecture.mdc      # 核心架构
│       ├── 02-api-integrations.mdc          # API集成规范
│       ├── 03-rag-implementation.mdc        # RAG系统指南
│       ├── 04-memory-system.mdc             # 记忆系统设计
│       ├── 05-feature-requirements.mdc      # 功能需求
│       ├── 06-agent-architecture.mdc        # Agent架构
│       ├── 07-streaming-and-ui.mdc          # 流式输出规范
│       ├── 08-testing-strategy.mdc          # 测试策略
│       └── 09-documentation-resources.mdc   # 文档资源链接
│
├── outline/                          # 项目文档中心
│   ├── 0_cursor_rules_summary.md           # Cursor规则总结
│   ├── 1_task.md                           # 任务清单
│   ├── 2_requirements.md                   # 需求文档
│   ├── 3_quickstart.md                     # 快速开始指南
│   └── 4_project_structure.md              # 本文件
│
├── venv/                             # Python虚拟环境（不提交）
│   ├── bin/
│   ├── lib/
│   └── ...
│
├── data/                             # 数据目录（未来用于RAG）
│   └── fitness-knowledge-base/
│       ├── exercises/
│       ├── nutrition/
│       └── recovery/
│
├── tests/                            # 测试文件（未来）
│   ├── __init__.py
│   ├── test_api_integrations.py
│   ├── test_agent.py
│   └── ...
│
├── fitness_agent.py                  # 🌟 核心Agent模块
├── cli_chat.py                       # 🌟 命令行聊天界面
├── agent_start.ipynb                 # 🌟 Jupyter演示Notebook
├── test_setup.py                     # 🛠️ API配置测试脚本
├── requirements.txt                  # 📦 Python依赖列表
├── README.md                         # 📖 项目说明
├── secrets.env                       # 🔐 API密钥（不提交到Git）
├── plan.md                           # 📝 原始需求文档
└── .gitignore                        # Git忽略配置

```

---

## 🌟 核心文件说明

### `fitness_agent.py` - 核心Agent模块

**职责**: 封装所有Agent逻辑

**包含组件**:
```python
class FitnessAgent:
    - __init__()              # 初始化配置
    - search_web()            # Tavily搜索工具
    - search_exercises()      # ExerciseDB查询工具
    - execute_tool()          # 工具执行器
    - chat()                  # 同步对话
    - chat_stream()           # 流式对话
    - clear_memory()          # 清除记忆
    - get_memory_summary()    # 记忆状态
```

**依赖**:
- `openai` - LLM调用
- `httpx` - 异步HTTP
- `dotenv` - 环境变量

**配置项**:
- `self.model` - LLM模型名称
- `self.tools` - 工具定义列表
- `self.system_prompt` - 系统提示词
- `self.memory` - 会话记忆

**使用示例**:
```python
from fitness_agent import FitnessAgent
agent = FitnessAgent()
response = await agent.chat("我想练背部")
```

---

### `cli_chat.py` - 命令行界面

**职责**: 提供终端交互式聊天体验

**功能**:
- 流式输出显示
- 命令支持（/clear, /memory, /quit）
- 错误处理和友好提示
- Ctrl+C 优雅退出

**运行方式**:
```bash
python cli_chat.py
```

**架构**:
```python
async def main():
    agent = FitnessAgent()
    while True:
        user_input = input("👤 你: ")
        async for chunk in agent.chat_stream(user_input):
            print(chunk, end="", flush=True)
```

---

### `agent_start.ipynb` - Jupyter演示

**职责**: 教学、演示、开发测试

**包含部分**:
1. **Part 1-3**: 基础测试
   - OpenRouter连接测试
   - Tavily API测试
   - 简单工具调用示例（add函数）

2. **Part 4**: 完整Agent演示
   - 4.1: Agent初始化
   - 4.2: 流式输出演示（打字机效果）
   - 4.3: 网络搜索工具演示
   - 4.4: 运动数据库工具演示
   - 4.5: Markdown渲染
   - 4.6: 实时更新动画
   - 4.7: 交互式聊天循环
   - 4.8: 查看对话记忆
   - 4.9: 清除记忆

**特色功能**:
- `chat_with_animation()` - 打字机效果
- `chat_with_markdown()` - Markdown渲染
- `chat_with_live_update()` - 动态更新（clear_output）
- `interactive_chat()` - 交互式对话

---

### `test_setup.py` - 配置测试脚本

**职责**: 验证环境配置是否正确

**测试内容**:
1. ✅ 检查API密钥是否存在
2. ✅ 测试OpenRouter连接
3. ✅ 测试Tavily API（可选）
4. ✅ 测试ExerciseDB API（可选）
5. ✅ 测试Agent初始化

**运行方式**:
```bash
python test_setup.py
```

**预期输出**:
```
✅ 所有核心功能测试通过！
🚀 现在你可以运行：
  1. python cli_chat.py
  2. jupyter lab agent_start.ipynb
```

---

## 📂 目录详解

### `.cursor/` - Cursor AI 配置

**用途**: 为Cursor AI提供项目开发规范

**规则分类**:
- **架构类**: 01, 04, 06（整体设计）
- **集成类**: 02, 03（API和RAG）
- **功能类**: 05, 07（需求和UI）
- **质量类**: 08（测试）
- **文档类**: 09（资源链接）

**如何使用**:
- Cursor会自动读取 `alwaysApply: true` 的规则
- 其他规则按需引用（如文件路径匹配）

---

### `outline/` - 文档中心

**用途**: 集中管理项目文档

**文档类型**:

| 文件 | 用途 | 更新频率 |
|------|------|----------|
| `0_cursor_rules_summary.md` | Cursor规则总结 | 新增规则时 |
| `1_task.md` | 任务清单和进度 | 每完成一个任务 |
| `2_requirements.md` | 详细需求规范 | 需求变更时 |
| `3_quickstart.md` | 快速开始指南 | 使用方式变更时 |
| `4_project_structure.md` | 项目结构说明 | 文件结构变更时 |

---

### `venv/` - 虚拟环境

**用途**: 隔离项目依赖

**创建方式**:
```bash
python3 -m venv venv
```

**激活方式**:
```bash
# macOS/Linux
source venv/bin/activate

# Windows
.\venv\Scripts\activate
```

⚠️ **不要提交到Git！** (已在 `.gitignore` 中)

---

### `data/` - 数据目录（未来）

**规划结构**:
```
data/
├── fitness-knowledge-base/
│   ├── exercises/
│   │   ├── strength/
│   │   │   ├── deadlift.md
│   │   │   └── squat.md
│   │   ├── cardio/
│   │   └── flexibility/
│   ├── nutrition/
│   │   ├── macros/
│   │   └── meal-plans/
│   └── recovery/
│       ├── rest-tips.md
│       └── injury-prevention.md
└── user-profiles/
    └── {user_id}.json
```

**用途** (Phase 2):
- RAG知识库源文档
- 用户档案持久化存储

---

### `tests/` - 测试目录（未来）

**规划结构**:
```
tests/
├── __init__.py
├── test_api_integrations.py    # API调用测试
├── test_agent.py                # Agent逻辑测试
├── test_memory_system.py        # 记忆系统测试
├── test_streaming.py            # 流式输出测试
└── fixtures/
    ├── sample_exercises.json
    └── sample_user_profile.json
```

**运行方式** (未来):
```bash
pytest tests/
```

---

## 🔐 配置文件

### `secrets.env` - API密钥

**格式**:
```env
OPENROUTER_API_KEY=sk-or-v1-...
TAVILY_API_KEY=tvly-...
RAPIDAPI_KEY=...
```

**安全提示**:
- ❌ 不要提交到Git
- ❌ 不要硬编码在代码中
- ✅ 使用 `os.getenv()` 读取
- ✅ 提供 `secrets.env.example` 模板

---

### `requirements.txt` - 依赖管理

**当前依赖**:
```
openai>=1.0.0           # 核心
python-dotenv>=1.0.0    # 核心
httpx>=0.24.0           # 核心
rich>=13.0.0            # 可选（CLI美化）
ipython>=8.0.0          # 可选（Jupyter）
```

**未来依赖** (Phase 2):
```
langchain>=0.1.0
langchain-nvidia-ai-endpoints>=0.1.0
llama-index>=0.10.0
faiss-cpu>=1.7.0
pytest>=7.0.0
```

**安装方式**:
```bash
pip install -r requirements.txt
```

---

## 📊 文件大小和代码量

| 文件 | 行数 | 大小 | 类型 |
|------|------|------|------|
| `fitness_agent.py` | ~250 | ~8KB | Python |
| `cli_chat.py` | ~80 | ~3KB | Python |
| `agent_start.ipynb` | ~50 cells | ~15KB | Jupyter |
| `test_setup.py` | ~150 | ~5KB | Python |
| `.cursor/rules/` (9文件) | ~1800 | ~60KB | Markdown |
| `outline/` (5文件) | ~2000 | ~70KB | Markdown |

**总代码量**: ~500行Python + ~3800行文档

---

## 🔄 文件依赖关系

```mermaid
graph TD
    A[cli_chat.py] --> B[fitness_agent.py]
    C[agent_start.ipynb] --> B
    B --> D[secrets.env]
    B --> E[OpenRouter API]
    B --> F[Tavily API]
    B --> G[ExerciseDB API]
    H[test_setup.py] --> B
    H --> E
    H --> F
    H --> G
```

---

## 🚀 开发工作流

### 1. 新功能开发
```
1. 更新 outline/1_task.md（添加任务）
2. 在 fitness_agent.py 中实现功能
3. 在 agent_start.ipynb 中测试
4. 更新 outline/2_requirements.md（如有需求变更）
5. 更新 README.md（如有使用方式变更）
6. 标记任务完成 ✅
```

### 2. Bug修复
```
1. 在对应文件中修复
2. 在 agent_start.ipynb 中验证
3. 运行 test_setup.py 确保无破坏
4. 更新文档（如有影响）
```

### 3. 文档更新
```
1. 修改 outline/ 中的对应文档
2. 同步更新 README.md（如需要）
3. 更新 .cursor/rules/（如规范变更）
```

---

## 📖 阅读顺序推荐

### 新用户（想快速上手）
1. ✅ `README.md` - 项目概览
2. ✅ `outline/3_quickstart.md` - 快速开始
3. ✅ 运行 `test_setup.py` - 验证配置
4. ✅ 运行 `cli_chat.py` - 开始使用

### 开发者（想了解原理）
1. ✅ `outline/4_project_structure.md` - 本文件
2. ✅ `outline/2_requirements.md` - 详细需求
3. ✅ `fitness_agent.py` - 核心代码
4. ✅ `agent_start.ipynb` - 演示和测试
5. ✅ `.cursor/rules/01-project-architecture.mdc` - 架构设计

### 贡献者（想参与开发）
1. ✅ `outline/1_task.md` - 查看待办任务
2. ✅ `.cursor/rules/` - 阅读所有开发规范
3. ✅ `outline/2_requirements.md` - 理解需求
4. ✅ 选择一个任务开始贡献

---

## 🎯 未来扩展计划

### Phase 2 预期新增文件
```
fitness_app/
├── rag_system.py              # RAG知识库模块
├── user_profile.py            # 用户画像管理
├── memory_manager.py          # 长期记忆管理
├── data/
│   ├── fitness-knowledge-base/  # 知识库数据
│   └── user-profiles/           # 用户档案
└── tests/
    ├── test_rag.py
    └── test_user_profile.py
```

### Phase 3 预期新增文件
```
fitness_app/
├── voice_input.py             # 语音输入模块
├── voice_output.py            # TTS模块
├── image_recognition.py       # 图像识别模块
├── web_app/                   # Web界面
│   ├── backend/
│   │   └── main.py           # FastAPI服务
│   └── frontend/
│       ├── app/
│       └── components/
```

---

## 📝 维护清单

### 定期检查
- [ ] 依赖包是否有安全更新
- [ ] API文档是否有变化
- [ ] .gitignore是否覆盖所有敏感文件
- [ ] 文档是否与代码同步

### 代码审查
- [ ] 是否遵循PEP 8规范
- [ ] 函数是否有docstring
- [ ] 错误处理是否完善
- [ ] 是否有硬编码的API密钥

---

**文档版本**: v1.0  
**最后更新**: 2025-10-13  
**维护者**: Development Team


