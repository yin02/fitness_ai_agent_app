# 快速开始指南 (Quick Start Guide)

## 📖 目录
1. [环境准备](#环境准备)
2. [API密钥配置](#api密钥配置)
3. [三种使用方式](#三种使用方式)
4. [常见问题](#常见问题)

---

## 环境准备

### 1. Python 版本要求
```bash
python --version  # 需要 >= 3.7
```

### 2. 激活虚拟环境
```bash
# macOS/Linux
source venv/bin/activate

# Windows
.\venv\Scripts\activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

**核心依赖**:
- `openai` - 与OpenRouter通信
- `httpx` - 异步HTTP请求
- `python-dotenv` - 环境变量管理

---

## API密钥配置

### 获取API密钥

#### 1. OpenRouter (必需)
- 访问: https://openrouter.ai/
- 注册并获取API Key
- 格式: `sk-or-v1-...`
- **用途**: 访问NVIDIA Nemotron模型

#### 2. Tavily (可选)
- 访问: https://tavily.com/
- 注册并获取API Key
- 格式: `tvly-...`
- **用途**: 网络搜索功能

#### 3. RapidAPI (可选)
- 访问: https://rapidapi.com/
- 搜索 "ExerciseDB"
- 订阅（有免费额度）
- 获取 API Key
- **用途**: 运动数据库查询

### 创建配置文件

在项目根目录创建 `secrets.env` 文件：

```env
# 必需：OpenRouter API Key
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# 可选：Tavily API Key（用于网络搜索）
TAVILY_API_KEY=tvly-your-key-here

# 可选：RapidAPI Key（用于运动数据库）
RAPIDAPI_KEY=your-rapidapi-key-here
```

⚠️ **重要**: 不要将 `secrets.env` 提交到Git！

---

## 三种使用方式

### 方式一：命令行聊天 (推荐新手)

**最简单的使用方式，适合日常对话**

```bash
python cli_chat.py
```

**功能**:
- ✅ 流式输出（打字机效果）
- ✅ 自动记忆对话历史
- ✅ 支持命令（/clear, /memory, /quit）

**示例对话**:
```
👤 你: 我想练背部，推荐一些动作

🤖 AI教练: 
以下是几个高效的背部训练动作：

1. **引体向上（Pull-ups）**
   - 目标肌群：背阔肌、大圆肌
   - 建议：3-4组，每组8-12次
...
```

**命令说明**:
- `/clear` - 清除对话记忆，开始新话题
- `/memory` - 查看当前记忆状态
- `/quit` - 退出程序

---

### 方式二：Jupyter Notebook (推荐开发者)

**适合测试、演示和学习Agent工作原理**

```bash
jupyter lab agent_start.ipynb
```

**Notebook 包含的演示**:
1. ✅ 基础API测试（OpenRouter, Tavily）
2. ✅ 工具调用演示（简单的add函数）
3. ✅ 完整Agent导入和使用
4. ✅ 流式输出演示（3种方式）
5. ✅ Markdown渲染
6. ✅ 实时更新动画
7. ✅ 交互式聊天循环
8. ✅ 记忆管理

**运行顺序**:
1. 按顺序执行前面的测试cells（验证API连接）
2. 跳到 Part 4 开始使用完整Agent
3. 尝试不同的演示效果：
   - Cell 18: 流式输出（打字机效果）
   - Cell 24: Markdown渲染
   - Cell 26: 实时更新动画

**交互模式**:
在 Cell 28 中，取消注释 `await interactive_chat()` 来启动交互式对话。

---

### 方式三：Python 代码集成

**适合将Agent集成到自己的项目**

#### 基础用法

```python
from fitness_agent import FitnessAgent
import asyncio

async def main():
    # 创建agent实例
    agent = FitnessAgent()
    
    # 同步对话（等待完整响应）
    response = await agent.chat("我想练背部")
    print(response)

asyncio.run(main())
```

#### 流式输出

```python
async def stream_example():
    agent = FitnessAgent()
    
    # 流式对话（逐token显示）
    async for chunk in agent.chat_stream("深蹲的正确姿势"):
        print(chunk, end="", flush=True)

asyncio.run(stream_example())
```

#### 记忆管理

```python
async def memory_example():
    agent = FitnessAgent()
    
    # 第一轮对话
    await agent.chat("我的目标是增肌")
    
    # 第二轮对话（Agent会记住目标）
    await agent.chat("推荐饮食方案")
    
    # 查看记忆状态
    print(agent.get_memory_summary())
    
    # 清除记忆
    agent.clear_memory()

asyncio.run(memory_example())
```

---

## 测试配置

运行测试脚本验证所有API配置：

```bash
python test_setup.py
```

**测试内容**:
- ✅ 检查API密钥是否配置
- ✅ 测试 OpenRouter 连接
- ✅ 测试 Tavily API（可选）
- ✅ 测试 ExerciseDB API（可选）
- ✅ 测试完整Agent初始化

**预期输出**:
```
🧪 Fitness AI Coach - API 配置测试
============================================================

📋 检查 API 密钥...
  ✅ OPENROUTER_API_KEY: 已配置 (sk-or-v1-...)
  ✅ TAVILY_API_KEY: 已配置 (tvly-...)
  ✅ RAPIDAPI_KEY: 已配置 (...)

🔌 测试 OpenRouter 连接...
  ✅ OpenRouter 连接成功！
  响应: Hello

...

✅ 所有核心功能测试通过！
```

---

## 使用场景示例

### 场景1：初学者咨询动作

```
你: 我是健身新手，想从简单的开始

AI: 很高兴帮助你！建议从以下基础动作开始：

1. **深蹲（Bodyweight Squat）**
   - 无需器械，锻炼腿部和核心
   - 先掌握正确姿势，每组12-15次

2. **俯卧撑（Push-ups）**
   - 锻炼胸部、肩部、手臂
   - 可从跪姿版本开始...
```

### 场景2：搜索最新信息

```
你: 搜索2025年最流行的健身趋势

🔧 正在调用工具: search_web
📝 参数: {"query": "2025年最流行的健身趋势"}

🔍 搜索结果：
1. **2025健身趋势报告**
   - 高强度间歇训练（HIIT）持续火热
   - 来源: https://example.com/...

AI: 根据搜索结果，2025年的主要健身趋势包括...
```

### 场景3：查询具体动作

```
你: 有哪些练背的动作？

🔧 正在调用工具: search_exercises
📝 参数: {"query": "back"}

💪 运动数据库结果：
1. **Pull-up**
   - 目标肌群: lats
   - 器械: body weight
   - 部位: back

AI: 为你找到了5个练背动作，包括...
```

---

## 常见问题

### Q1: 运行 `python cli_chat.py` 提示找不到模块？

**A**: 确保已激活虚拟环境并安装依赖：
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Q2: API 调用失败，提示 401 Unauthorized？

**A**: 检查 `secrets.env` 文件中的API密钥是否正确。重新从对应平台复制粘贴。

### Q3: Tavily 或 ExerciseDB 工具不工作？

**A**: 这两个是可选功能。如果没有配置对应的API密钥：
- Agent仍可正常对话
- 不会自动搜索网络或查询数据库
- 会显示友好的错误提示

### Q4: 如何只使用基本对话功能（不用工具）？

**A**: 只配置 `OPENROUTER_API_KEY`，其他可不配置。Agent会自动降级为纯对话模式。

### Q5: Jupyter Notebook 中如何停止正在运行的cell？

**A**: 点击工具栏的 ⏹️ 停止按钮，或按 `I, I`（按两次 I 键）。

### Q6: 响应速度很慢？

**A**: 
- 首次调用会有模型加载延迟（3-5秒）
- 使用流式输出可改善体验
- 检查网络连接
- OpenRouter免费额度可能有速率限制

### Q7: 如何查看Agent调用了哪些工具？

**A**: 
- CLI: 工具调用会自动显示 `🔧 正在调用工具`
- Notebook: 查看输出中的工具调用信息
- 代码: 查看 `agent.memory` 中的 `tool_calls`

### Q8: 可以更换其他LLM模型吗？

**A**: 可以！修改 `fitness_agent.py` 中的模型名称：
```python
self.model = "nvidia/nemotron-nano-9b-v2:free"  # 改为其他OpenRouter模型
```

查看可用模型: https://openrouter.ai/models

### Q9: 如何保存对话历史？

**A**: 当前版本对话历史在会话结束后会丢失。Phase 2 会添加持久化功能。

临时方案：手动保存
```python
import json

# 保存记忆
with open("chat_history.json", "w") as f:
    json.dump(agent.memory, f, ensure_ascii=False, indent=2)

# 加载记忆
with open("chat_history.json", "r") as f:
    agent.memory = json.load(f)
```

### Q10: 出现其他错误怎么办？

**A**: 
1. 检查 `test_setup.py` 的输出
2. 查看终端的完整错误信息
3. 确认Python版本 >= 3.7
4. 尝试重新安装依赖：`pip install --upgrade -r requirements.txt`

---

## 下一步

🎉 恭喜！现在你已经可以开始使用 Fitness AI Coach了。

**建议探索顺序**:
1. ✅ 先用 CLI 体验基本对话
2. ✅ 打开 Notebook 了解内部原理
3. ✅ 阅读 `/outline` 文档了解完整架构
4. ✅ 查看 Phase 2 计划，期待更多功能

**获取帮助**:
- 查看 `README.md` - 项目总览
- 查看 `outline/2_requirements.md` - 详细需求
- 查看 `outline/1_task.md` - 开发进度
- 查看 `.cursor/rules/` - 开发规范

**反馈和建议**:
遇到问题或有新想法？欢迎提交 Issue！

---

**保持健康，保持训练！💪**


