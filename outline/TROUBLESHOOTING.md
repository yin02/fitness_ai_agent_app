# 故障排查指南

## 🐛 常见问题和解决方案

### 问题1: ExerciseDB返回"未找到关于'chest'的运动动作"

#### 症状
```
👤 你: 有哪些针对胸部的训练动作？
🤖 AI教练: 未找到关于'chest'的运动动作
```

#### 诊断结果
✅ API测试正常（`diagnose_api.py`显示所有API工作正常）
❌ Jupyter Notebook中Agent调用失败

#### 根本原因
**Jupyter Notebook的kernel缓存了旧的环境变量**

当你修改了`secrets.env`文件后，Jupyter kernel需要重启才能加载新的环境变量。

#### 解决方案

**方法1: 重启Kernel（推荐）** ⭐
1. 在Jupyter Lab菜单栏点击 **Kernel** → **Restart Kernel**
2. 或者按快捷键 **0 + 0**（连按两次数字0）
3. 重新运行以下Cells:
   ```
   Cell 0  → 测试连接
   Cell 10 → 导入FitnessAgent
   Cell 11 → 初始化Agent (重要!)
   Cell 20 → 创建交互界面
   Cell 21 → 启动界面
   ```

**方法2: 强制重新加载环境变量**
在Cell 11之前添加一个新Cell:
```python
# 强制重新加载环境变量
from dotenv import load_dotenv
load_dotenv("secrets.env", override=True)
import os
print("✅ 环境变量已重新加载")
print(f"RAPIDAPI_KEY: {os.getenv('RAPIDAPI_KEY')[:20]}...")
print(f"TAVILY_API_KEY: {os.getenv('TAVILY_API_KEY')[:20]}...")
```

**方法3: 使用诊断脚本验证**
```bash
cd /Users/sunyin/github/fitness_app
source venv/bin/activate
python diagnose_api.py
```

如果诊断脚本显示✅，但Notebook显示❌，那就是kernel缓存问题。

---

### 问题2: Tavily搜索JSON解析错误

#### 症状
```
❌ 出错了: Expecting ',' delimiter: line 1 column 26 (char 25)
```

#### 根本原因
1. **API密钥错误** - Tavily返回了错误消息（非JSON格式）
2. **网络问题** - 响应不完整
3. **API限流** - 超过免费额度

#### 解决方案

**步骤1: 检查API密钥**
```python
import os
from dotenv import load_dotenv
load_dotenv("secrets.env")
print(f"Tavily Key: {os.getenv('TAVILY_API_KEY')}")
```

**步骤2: 测试Tavily API**
```python
from fitness_agent import FitnessAgent
import asyncio

agent = FitnessAgent()
result = await agent.search_web("test query", max_results=1)
print(result)
```

**步骤3: 查看调试日志**
运行后查看控制台输出：
```
🔍 Tavily调试信息:
   查询: test query
   响应状态: 200
   响应内容前200字符: {...}
```

如果看到`响应状态: 401`或`403`，说明API密钥有问题。

**步骤4: 验证API密钥**
访问 https://tavily.com 检查：
- API密钥是否有效
- 是否还有免费额度
- 是否需要升级账户

---

### 问题3: ipywidgets废弃警告

#### 症状
```
DeprecationWarning: on_submit is deprecated. Instead, set the .continuous_update attribute to False and observe the value changing with: mywidget.observe(callback, 'value').
```

#### 状态
✅ **已修复** - 更新后的`agent_start.ipynb`已使用`observe`方法

#### 验证修复
重新运行Cell 20和Cell 21，如果没有看到警告，说明已修复。

---

### 问题4: GIF动图不显示

#### 症状
只显示文本链接，不显示实际图片

#### 可能原因
1. **网络问题** - 图片加载失败
2. **正则匹配失败** - URL格式不符合预期
3. **Markdown渲染问题** - Jupyter未正确渲染HTML

#### 解决方案

**检查图片URL**
```python
test_content = """
💪 **运动数据库结果**

1. **Pull-up**
   🖼️ 图片: https://cdn.exercisedb.dev/w/images/qx0CUFh/41n2hsBtDXapcADg__Pull-up_Back.png
"""

# 测试正则匹配
import re
pattern = r'🖼️ 图片: (https?://[^\s\)]+)'
matches = re.findall(pattern, test_content)
print(f"找到 {len(matches)} 个图片URL:")
for url in matches:
    print(f"  - {url}")
```

**手动测试图片**
```python
from IPython.display import Image, display
url = "https://cdn.exercisedb.dev/w/images/qx0CUFh/41n2hsBtDXapcADg__Pull-up_Back.png"
display(Image(url=url, width=300))
```

如果手动显示成功，但交互界面不显示，检查`InteractiveFitnessChat.render_with_images()`方法。

---

### 问题5: Agent记忆不工作

#### 症状
AI不记得之前的对话内容

#### 检查记忆状态
```python
# 在对话后运行
print(agent.get_memory_summary())
```

应该显示：
```
💭 已保存 2 条对话记录
```

#### 解决方案
1. 确保使用同一个Agent实例
2. 不要每次都创建新的Agent
3. 使用"清除记忆"按钮来重置

---

## 🔍 完整诊断流程

### 步骤1: 运行诊断脚本
```bash
cd /Users/sunyin/github/fitness_app
source venv/bin/activate
python diagnose_api.py
```

**期望输出**:
```
============================================================
🔍 API诊断测试
============================================================

1️⃣ 测试FitnessAgent初始化...
✅ Agent初始化成功
   RapidAPI Key: 已配置
   Tavily Key: 已配置

2️⃣ 测试ExerciseDB查询...
   测试查询: 'back'
   ✅ 查询成功

3️⃣ 测试Tavily网络搜索...
   ✅ 搜索成功

4️⃣ 测试完整对话流程...
   ✅ 对话流程正常
```

### 步骤2: 如果诊断通过，但Notebook失败
→ **重启Jupyter Kernel**

### 步骤3: 如果诊断也失败
检查以下内容：

**3.1 环境变量文件**
```bash
cat secrets.env
```

应该包含：
```
TAVILY_API_KEY=tvly-dev-...
RAPIDAPI_KEY=8bb24ab06amsh...
OPENROUTER_API_KEY=sk-or-v1-...
```

**3.2 虚拟环境**
```bash
which python
# 应该显示: /Users/sunyin/github/fitness_app/venv/bin/python
```

**3.3 依赖包**
```bash
pip list | grep -E "openai|httpx|dotenv"
```

应该显示：
```
openai>=1.0.0
httpx>=0.24.0
python-dotenv>=1.0.0
```

---

## 📞 寻求帮助

如果以上方法都无法解决问题：

1. **收集信息**:
   ```bash
   python diagnose_api.py > diagnosis_report.txt 2>&1
   ```

2. **查看完整错误**:
   - Jupyter: 查看Cell输出
   - CLI: 查看终端输出
   - 复制完整错误消息

3. **提供环境信息**:
   ```bash
   python --version
   pip list | grep -E "openai|httpx|dotenv|ipywidgets"
   cat secrets.env | sed 's/=.*/=***/'  # 隐藏密钥
   ```

---

## ✅ 快速修复清单

- [ ] 重启Jupyter Kernel
- [ ] 重新运行Cell 0, 10, 11
- [ ] 运行`python diagnose_api.py`验证
- [ ] 检查`secrets.env`文件格式
- [ ] 确认虚拟环境已激活
- [ ] 清除浏览器缓存（如果UI问题）
- [ ] 尝试在CLI中运行（`python cli_chat.py`）

---

**最后更新**: 2025-10-13  
**诊断脚本**: `diagnose_api.py`  
**测试脚本**: `test_enhanced_agent.py`

