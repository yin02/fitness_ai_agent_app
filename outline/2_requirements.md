# 需求文档 (Requirements)

## 版本：v1.0
**项目名称**: Fitness AI Coach  
**更新时间**: 2025-10-13  
**负责人**: Development Team

---

## 1. 项目概述 (Overview)

Fitness AI Coach 是一个基于大语言模型（NVIDIA Nemotron）的智能健身助手，通过自然语言对话为用户提供：
- 个性化训练计划
- 运动动作指导
- 营养建议
- 知识检索和搜索
- 进度跟踪和反馈

**核心目标**:
1. 降低健身门槛，让初学者也能获得专业指导
2. 提供即时、准确、有来源的健身知识
3. 记住用户偏好，持续优化建议

---

## 2. 功能性需求 (Functional Requirements)

### FR-001: 智能对话系统
**描述**: 用户通过自然语言与AI教练对话  
**输入**: 文本消息（如"我想练背部"）  
**输出**: 结构化、Markdown格式的回复  
**约束**: 
- 响应时间 < 5秒（不含工具调用）
- 支持流式输出（逐token显示）
- 保持对话上下文（短期记忆）

**验收标准**:
- [x] 能够理解中文自然语言
- [x] 回复使用Markdown格式（标题、列表、加粗）
- [x] 支持多轮对话，记住上下文

---

### FR-002: 工具自动调用
**描述**: Agent 根据用户意图自动选择并调用外部工具  

**子功能**:

#### FR-002-A: 网络搜索工具
- **API**: Tavily Search API
- **触发条件**: 用户询问最新信息、趋势、研究
- **输入**: 搜索查询（如"2025健身趋势"）
- **输出**: 格式化的搜索结果（标题、摘要、来源链接）

#### FR-002-B: 运动数据库工具
- **API**: ExerciseDB (RapidAPI)
- **触发条件**: 用户询问具体动作、器械、肌群
- **输入**: 运动名称或目标肌群（如"back", "chest"）
- **输出**: 运动列表（名称、目标肌群、器械、部位）

**验收标准**:
- [x] 工具调用准确率 > 90%
- [x] 显示工具调用中间状态
- [x] 工具失败时有友好的错误提示

---

### FR-003: 短期记忆（会话记忆）
**描述**: 在单次对话会话中记住历史消息  
**实现**: Python List 存储 message history  
**容量**: 最多保留最近 20 轮对话（可配置）  

**功能**:
- 记住用户提到的目标（如"增肌"）
- 记住之前推荐的动作，避免重复
- 支持用户澄清或追问

**验收标准**:
- [x] 对话中能引用之前的信息
- [x] 提供 `/clear` 命令清除记忆
- [x] 提供 `/memory` 命令查看记忆状态

---

### FR-004: 流式输出
**描述**: AI回复逐步显示，而非等待完整响应  
**技术**: AsyncGenerator 异步生成器  
**用户体验**: 类似打字机效果，降低等待感

**适用场景**:
- CLI 命令行界面
- Jupyter Notebook
- 未来的 Web UI

**验收标准**:
- [x] 响应逐token显示
- [x] 工具调用过程实时显示
- [x] 支持中断（Ctrl+C）

---

### FR-005: 多种使用界面
**描述**: 提供多种交互方式，满足不同用户习惯

#### FR-005-A: 命令行界面 (CLI)
- **文件**: `cli_chat.py`
- **功能**: 终端中流式对话
- **命令**: `/clear`, `/memory`, `/quit`

#### FR-005-B: Jupyter Notebook
- **文件**: `agent_start.ipynb`
- **功能**: 交互式演示、Markdown渲染、动态更新
- **场景**: 开发测试、教学演示

#### FR-005-C: Python SDK
- **文件**: `fitness_agent.py`
- **功能**: 可导入到其他项目
- **示例**: `from fitness_agent import FitnessAgent`

**验收标准**:
- [x] CLI 界面流畅，无卡顿
- [x] Notebook 支持动态更新和Markdown渲染
- [x] SDK API 简洁易用

---

### FR-006: RAG 知识库检索（待实现）
**描述**: 从本地知识库检索健身相关文档  
**技术栈**: LlamaIndex + FAISS + NVIDIA Embeddings  
**数据来源**:
- 训练动作教学文档
- 营养知识文章
- 常见错误和纠正方法

**预期功能**:
- 用户询问时优先检索本地知识库
- 结果中标注来源 `[KB]`
- 支持知识库更新和重新索引

**验收标准**:
- [ ] 检索准确率 > 80%
- [ ] 响应包含来源引用
- [ ] 支持多文档格式（txt, md, pdf）

---

### FR-007: 长期记忆（用户画像）（待实现）
**描述**: 持久化用户数据，跨会话保持个性化  
**技术栈**: LlamaIndex + FAISS  

**存储内容**:
- 用户基本信息（身高、体重、年龄、性别）
- 健身目标（增肌/减脂/塑形）
- 运动偏好和禁忌
- 伤病历史
- 训练完成度记录
- 体重变化历史

**验收标准**:
- [ ] 用户信息可持久化存储
- [ ] 跨会话自动加载用户档案
- [ ] 支持档案导出/导入（JSON格式）

---

### FR-008: 用户反馈循环（待实现）
**描述**: 根据用户反馈动态调整训练计划  

**反馈类型**:
- 训练完成状态（✅已完成 / ⏸️未完成）
- 疲劳度反馈（😊轻松 / 😐适中 / 😫太累）
- 动作难度反馈（太简单 / 合适 / 太难）

**自动调整逻辑**:
- 若用户频繁"太累" → 降低训练强度 10-15%
- 若用户频繁"太简单" → 增加训练强度 10%
- 未完成训练 → 下次减少组数或重量

**验收标准**:
- [ ] 用户可标记训练状态
- [ ] 系统自动调整下次计划
- [ ] 生成进度报告

---

## 3. 非功能性需求 (Non-Functional Requirements)

### NFR-001: 性能
- **响应时间**: 无工具调用时 < 3秒，含工具调用时 < 10秒
- **并发支持**: 支持至少 10 个同时在线用户（未来Web版）
- **内存占用**: < 500MB（不含模型推理）

### NFR-002: 可靠性
- **API 失败处理**: 所有外部API调用有超时和重试机制
- **错误恢复**: Agent 出错时不崩溃，返回友好错误信息
- **数据备份**: 用户档案定期自动备份

### NFR-003: 可用性
- **学习曲线**: 新用户 < 5分钟上手
- **文档完整性**: README、API文档、示例代码齐全
- **错误提示**: 清晰、可操作的错误信息

### NFR-004: 可维护性
- **代码结构**: 模块化设计，单一职责原则
- **测试覆盖**: > 70% 代码覆盖率
- **日志系统**: 所有关键操作有日志记录

### NFR-005: 安全性
- **API密钥**: 使用 `.env` 文件，不提交到版本控制
- **用户隐私**: 用户数据本地存储，不上传到云端
- **输入验证**: 防止注入攻击

### NFR-006: 可扩展性
- **工具扩展**: 易于添加新工具（如营养计算器）
- **模型切换**: 支持更换不同LLM（通过配置）
- **多语言**: 架构支持未来添加其他语言

---

## 4. API 设计

### Agent 核心 API

#### `FitnessAgent.__init__()`
```python
agent = FitnessAgent()
```
初始化agent，加载API配置

#### `agent.chat(message: str) -> str`
```python
response = await agent.chat("我想练背部")
```
同步对话，返回完整响应

#### `agent.chat_stream(message: str) -> AsyncGenerator[str, None]`
```python
async for chunk in agent.chat_stream("深蹲姿势"):
    print(chunk, end="")
```
流式对话，逐步返回响应

#### `agent.clear_memory() -> str`
```python
agent.clear_memory()
```
清除短期记忆

#### `agent.get_memory_summary() -> str`
```python
summary = agent.get_memory_summary()
```
获取记忆状态摘要

---

## 5. 数据模型

### UserProfile（未来实现）
```python
class UserProfile(BaseModel):
    user_id: str
    name: str
    age: int
    gender: str
    height: float  # cm
    current_weight: float  # kg
    target_weight: float | None
    fitness_goals: List[str]  # ["增肌", "减脂"]
    preferred_exercises: List[str]
    disliked_exercises: List[str]
    dietary_restrictions: List[str]
    injury_history: List[str]
    workout_frequency: int  # per week
    workout_history: List[WorkoutLog]
    weight_history: List[Tuple[datetime, float]]
    created_at: datetime
    last_updated: datetime
```

### WorkoutLog（未来实现）
```python
class WorkoutLog(BaseModel):
    date: datetime
    exercises: List[str]
    duration_minutes: int
    intensity: str  # "low", "medium", "high"
    completed: bool
    fatigue_level: int  # 1-5
    notes: str
```

---

## 6. 依赖项 (Dependencies)

### 核心依赖
- `openai >= 1.0.0` - OpenAI SDK (兼容OpenRouter)
- `python-dotenv >= 1.0.0` - 环境变量管理
- `httpx >= 0.24.0` - 异步HTTP客户端

### 可选依赖
- `rich >= 13.0.0` - CLI 美化
- `ipython >= 8.0.0` - Jupyter支持
- `langchain >= 0.1.0` - Agent框架（未来）
- `llama-index >= 0.10.0` - RAG系统（未来）
- `faiss-cpu >= 1.7.0` - 向量存储（未来）

---

## 7. 验收标准 (Acceptance Criteria)

### Phase 1 - MVP
- [x] 用户可通过CLI与AI教练对话
- [x] Agent能自动调用工具（搜索、运动查询）
- [x] 对话支持流式输出
- [x] 会话内保持记忆
- [x] 提供Jupyter演示环境
- [x] 有完整的README和文档

### Phase 2 - 增强（进行中）
- [ ] RAG系统能从本地知识库检索信息
- [ ] 用户档案持久化存储
- [ ] 根据用户反馈自动调整计划
- [ ] 测试覆盖率 > 70%

### Phase 3 - 高级（计划中）
- [ ] 支持语音输入/输出
- [ ] 支持图像识别（器械识别）
- [ ] 支持多语言（中/英/日）
- [ ] 提供Web UI界面

---

## 8. 约束和假设 (Constraints & Assumptions)

### 约束
1. 必须使用 OpenRouter 访问 NVIDIA Nemotron 模型
2. API密钥需用户自行申请
3. 本地运行，无服务器部署需求（当前阶段）
4. 仅支持文本输入/输出（Phase 1）

### 假设
1. 用户有稳定的互联网连接
2. 用户有基本的Python环境（3.7+）
3. 用户了解基础健身概念
4. 用户数据存储在本地（不涉及隐私问题）

---

## 9. 未来扩展 (Future Enhancements)

1. **社交功能**: 用户之间分享训练计划
2. **进度可视化**: 图表展示体重、力量进步
3. **智能提醒**: 定时推送训练提醒
4. **视频集成**: 直接播放动作教学视频
5. **可穿戴设备**: 集成智能手环数据

---

## 10. 风险和缓解 (Risks & Mitigation)

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| API 费用超支 | 中 | 设置调用频率限制，使用免费模型 |
| 模型回复不准确 | 高 | 添加RAG系统，引用权威来源 |
| 用户数据丢失 | 中 | 定期备份，提供导出功能 |
| 依赖API服务中断 | 低 | 实现降级方案，缓存常用查询 |

---

**文档结束**


