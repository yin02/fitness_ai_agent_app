# 👤 用户记忆和个性化系统

## ✅ 功能状态

**用户档案管理**: ✅ 完全实现  
**对话记忆保存**: ✅ 自动保存  
**个性化建议**: ✅ 动态生成  
**前端界面**: ✅ 完整设置页面

---

## 🎯 系统概述

用户记忆系统能够：
- 📝 **记录用户基本信息**：身高、体重、年龄、性别、体脂率
- 🏋️ **保存健身偏好**：健身水平、目标、可用设备、训练时间
- 💾 **持久化对话历史**：自动保存每次对话
- 📊 **追踪训练进展**：记录完成的训练、体重变化、体脂率变化
- 🤖 **个性化 AI 回答**：AI 根据用户档案提供定制化建议

---

## 📁 文件结构

```
fitness_app/
├── user_memory.py              # 用户记忆系统核心模块
├── fitness_agent.py            # 集成了用户记忆的 AI Agent
├── frontend.py                 # 包含用户档案 API 端点
├── static/
│   ├── chat.html               # 聊天界面（含档案入口）
│   └── profile.html            # 用户档案设置页面
└── user_data/                  # 用户数据存储目录（自动创建）
    ├── default_user_profile.json       # 用户档案
    └── default_user_conversations.json # 对话历史
```

---

## 📊 用户档案数据结构

### 基本信息 (basic_info)
```json
{
  "name": "张三",
  "gender": "male",
  "age": 28,
  "height_cm": 175,
  "weight_kg": 75,
  "body_fat_percentage": 18
}
```

### 健身信息 (fitness_info)
```json
{
  "fitness_level": "intermediate",
  "goals": ["增肌", "提高力量"],
  "available_equipment": ["哑铃", "杠铃", "健身房器械"],
  "available_days_per_week": 4,
  "preferred_workout_duration_minutes": 90,
  "injuries_or_limitations": [],
  "preferred_workout_time": "evening"
}
```

### 训练进展 (progress)
```json
{
  "start_date": "2025-01-01",
  "current_program": "",
  "completed_workouts": 15,
  "total_workout_days": 20,
  "weight_history": [
    {"date": "2025-01-01", "weight_kg": 75},
    {"date": "2025-02-01", "weight_kg": 73}
  ],
  "body_fat_history": [],
  "measurements": {},
  "achievements": []
}
```

---

## 🔧 核心功能

### 1. 自动保存对话

每次对话自动保存到 `user_data/` 目录：

```python
# fitness_agent.py 中自动调用
self.user_profile.save_conversation(user_message, ai_response)
```

### 2. 动态生成系统提示词

AI 会根据用户档案调整回答：

```python
def _generate_system_prompt(self) -> str:
    # 基础提示词 + 用户个性化信息
    user_context = self.user_profile.get_personalized_context()
    return base_prompt + user_context
```

### 3. 个性化训练计划

根据用户档案自动生成：

```python
plan = agent.get_personalized_plan()
# 考虑因素：
# - 健身水平（初学者/中级/高级）
# - 健身目标（减脂/增肌/耐力）
# - 可用设备（自重/哑铃/健身房）
# - 时间安排（每周X天，每次X分钟）
# - 伤病限制
```

### 4. 进展追踪

```python
# 记录体重
agent.add_weight_record(73.5)

# 记录体脂率
agent.add_body_fat_record(16.5)

# 记录完成训练
agent.record_workout_completion("背部训练")
```

---

## 🌐 Web 界面使用

### 访问用户档案页面

1. **通过聊天界面**  
   点击右上角 "👤 用户档案" 按钮

2. **直接访问**  
   http://localhost:8002/static/profile.html

### 设置用户档案

1. **基本信息**
   - 填写姓名、性别、年龄
   - 输入身高（cm）、体重（kg）
   - 体脂率（可选）

2. **健身信息**
   - 选择健身水平（初学者/中级/高级）
   - 勾选健身目标（可多选）
   - 勾选可用设备（可多选）
   - 设置每周训练天数和单次时长
   - 填写伤病限制（可选）

3. **保存档案**
   点击 "💾 保存档案" 按钮

4. **生成个性化计划**
   点击 "📋 生成个性化计划" 按钮  
   → 自动跳转到聊天界面并显示计划

---

## 🚀 API 端点

### 获取用户档案
```bash
GET /user/profile
```

### 更新基本信息
```bash
POST /user/profile/basic
Content-Type: application/json

{
  "name": "张三",
  "gender": "male",
  "age": 28,
  "height_cm": 175,
  "weight_kg": 75,
  "body_fat_percentage": 18
}
```

### 更新健身信息
```bash
POST /user/profile/fitness
Content-Type: application/json

{
  "fitness_level": "intermediate",
  "goals": ["增肌", "提高力量"],
  "available_equipment": ["哑铃", "杠铃"],
  "available_days_per_week": 4,
  "preferred_workout_duration_minutes": 90
}
```

### 添加体重记录
```bash
POST /user/weight
Content-Type: application/json

{
  "weight_kg": 73.5
}
```

### 添加体脂率记录
```bash
POST /user/bodyfat
Content-Type: application/json

{
  "body_fat_percentage": 16.5
}
```

### 记录完成训练
```bash
POST /user/workout
Content-Type: application/json

{
  "workout_name": "背部训练"
}
```

### 获取个性化训练计划
```bash
GET /user/plan
```

---

## 💡 使用示例

### 示例 1: 首次设置档案

1. 访问 http://localhost:8002/static/profile.html
2. 填写信息：
   - 姓名：李四
   - 性别：男
   - 年龄：25
   - 身高：170cm
   - 体重：70kg
   - 健身水平：初学者
   - 目标：减脂、提高耐力
   - 设备：自重、哑铃
   - 每周：3天
   - 时长：45分钟
3. 点击"保存档案"
4. 点击"生成个性化计划"

### 示例 2: 对话中体现个性化

**没有设置档案时**：
```
用户：推荐背部训练
AI：为您推荐以下背部训练动作...（通用建议）
```

**设置档案后（初学者，只有哑铃）**：
```
用户：推荐背部训练
AI：根据您的情况（初学者，可用设备：哑铃），
    推荐以下适合您的背部训练...
    1. 哑铃单臂划船（初学者友好）
    2. 哑铃俯身划船
    ...
```

### 示例 3: 记录训练进展

```python
# 在 Python 中
agent = FitnessAgent()

# 完成一次训练
agent.record_workout_completion("胸部训练")

# 更新体重
agent.add_weight_record(69.5)

# 查看进展
print(agent.get_user_profile_summary())
```

---

## 🎨 个性化效果

### AI 会自动考虑：

✅ **健身水平**  
- 初学者 → 简单动作，低强度
- 中级 → 复合动作，中等强度
- 高级 → 高级技巧，高强度

✅ **可用设备**  
- 只有自重 → 推荐徒手动作
- 有哑铃 → 推荐哑铃训练
- 有健身房 → 推荐器械训练

✅ **时间安排**  
- 每周3天 → 全身训练
- 每周4-5天 → 上下肢分化
- 每周6天 → 精细分化

✅ **健身目标**  
- 减脂 → 高次数，结合有氧
- 增肌 → 中高重量，充分休息
- 耐力 → 高次数，短间歇

✅ **伤病限制**  
- 腰痛 → 避免硬拉、深蹲
- 膝盖问题 → 避免深蹲跳
- 肩部问题 → 避免过头推举

---

## 📈 数据隐私和安全

### 本地存储
- 所有用户数据存储在本地 `user_data/` 目录
- 不会上传到云端
- 可随时删除

### 数据格式
- JSON 格式，易于备份和迁移
- 人类可读

### 多用户支持
```python
# 可以为不同用户创建不同档案
agent1 = FitnessAgent(user_id="user_001")
agent2 = FitnessAgent(user_id="user_002")
```

---

## 🧪 测试用户记忆系统

### 测试 1: 创建和加载档案

```bash
cd /Users/sunyin/github/fitness_app
python user_memory.py
```

### 测试 2: Web 界面测试

1. 访问档案页面
2. 填写完整信息
3. 保存
4. 返回聊天界面
5. 提问："根据我的情况推荐训练"
6. 观察 AI 是否提到您的档案信息

### 测试 3: 对话记忆测试

1. 在聊天界面提问："我想练背部"
2. 等待 AI 回答
3. 检查 `user_data/default_user_conversations.json`
4. 确认对话已保存

---

## 🛠️ 故障排查

### 问题 1: 档案保存失败

**可能原因**: 权限问题

**解决方案**:
```bash
# 确保 user_data 目录可写
chmod 755 user_data/
```

### 问题 2: AI 没有使用档案信息

**可能原因**: 档案为空或未设置

**解决方案**:
1. 访问档案页面
2. 填写完整信息
3. 保存后重新提问

### 问题 3: 对话历史丢失

**可能原因**: JSON 文件损坏

**解决方案**:
```bash
# 删除损坏的文件，系统会自动重建
rm user_data/default_user_conversations.json
```

---

## 📚 相关文档

- [快速开始](./3_quickstart.md)
- [项目结构](./4_project_structure.md)
- [媒体渲染指南](./MEDIA_RENDERING_GUIDE.md)

---

## 🎯 未来增强

### 计划中的功能

- [ ] 体重/体脂率可视化图表
- [ ] 训练日历和提醒
- [ ] 营养摄入记录
- [ ] 训练照片对比
- [ ] 导入/导出档案
- [ ] 多语言支持

---

**最后更新**: 2025-10-13  
**状态**: ✅ 完全实现  
**前端地址**: http://localhost:8002  
**档案设置**: http://localhost:8002/static/profile.html
