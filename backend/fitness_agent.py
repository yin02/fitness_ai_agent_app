"""
Fitness AI Agent - Core Module
集成 RAG、工具调用、记忆系统的健身教练智能体
"""

from dotenv import load_dotenv
import os
import json
import asyncio
from typing import List, Dict, Any, AsyncGenerator
from datetime import datetime

# Load environment variables
load_dotenv("secrets.env")

# Import required libraries
try:
    from openai import OpenAI
    import httpx
    from .user_memory import UserProfile, UserMemoryManager
except ImportError:
    print("⚠️  请安装依赖: pip install openai httpx")
    raise


class FitnessAgent:
    """健身AI教练 - 支持搜索、运动查询、记忆管理"""
    
    def __init__(self, user_id: str = "default_user"):
        """初始化agent，加载API配置"""
        # OpenRouter配置（使用NVIDIA Nemotron）
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY")
        )
        # Using free NVIDIA Nemotron model
        self.model = "nvidia/nemotron-nano-9b-v2"
        
        # API Keys
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        self.rapidapi_key = os.getenv("RAPIDAPI_KEY")
        
        # 用户记忆系统
        self.user_memory_manager = UserMemoryManager()
        self.user_profile = self.user_memory_manager.get_user_profile(user_id)
        
        # 短期记忆（会话级别）
        self.memory: List[Dict[str, Any]] = []
        
        # 动态生成系统提示词（包含用户个性化信息）
        self.system_prompt = self._generate_system_prompt()
        
        # 工具定义（OpenAI function calling格式）
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "search_web",
                    "description": "Use Tavily to search for latest fitness, nutrition, and training information",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search keywords, e.g., 'proper squat form' or 'high protein diet'"
                            },
                            "max_results": {
                                "type": "integer",
                                "description": "Maximum number of results to return",
                                "default": 3
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_exercises",
                    "description": "**PRIMARY TOOL FOR EXERCISE VIDEOS** - Query ExerciseDB database for exercises with DIRECT MP4 VIDEO LINKS and PNG IMAGES that can be rendered inline. Returns: exercise name, description, instructions, target muscles, equipment, IMAGE URL (.png), and VIDEO URL (.mp4). These URLs are DIRECTLY PLAYABLE in the browser. Use this tool when recommending exercises.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Exercise name or target muscle group (English/Chinese), e.g., 'back', 'chest', 'push-up', 'squat'"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_exercise_videos",
                    "description": "**SECONDARY TOOL** - Search Tavily for YouTube video LINKS (NOT direct playback). Returns text URLs to YouTube. Use ONLY when user explicitly asks for 'YouTube tutorials' or 'web search for videos'. For exercise recommendations, use search_exercises instead.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "exercise_name": {
                                "type": "string",
                                "description": "Exercise name, e.g., 'back training', 'pull up tutorial'"
                            }
                        },
                        "required": ["exercise_name"]
                    }
                }
            }
        ]
    
    async def search_web(self, query: str, max_results: int = 3) -> str:
        """使用Tavily API搜索网络"""
        if not self.tavily_key:
            return "❌ Tavily API密钥未配置"
        
        try:
            url = "https://api.tavily.com/search"
            payload = {
                "api_key": self.tavily_key,
                "query": query,
                "max_results": max_results,
                "include_raw_content": False
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                    except Exception as json_error:
                        return f"❌ JSON parsing failed: {json_error}\nResponse content: {response.text[:500]}"
                    
                    results = data.get("results", [])
                    
                    if not results:
                        return f"No information found about '{query}'"
                    
                    # Format results
                    output = f"🔍 **Search Results: {query}**\n\n"
                    for i, result in enumerate(results, 1):
                        output += f"{i}. **{result.get('title', 'N/A')}**\n"
                        output += f"   - {result.get('content', '')[:200]}...\n"
                        output += f"   - Source: {result.get('url', '')}\n\n"
                    
                    return output
                else:
                    return f"❌ Search failed: {response.status_code}"
        
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def _translate_body_part(self, query: str) -> str:
        """智能翻译：将中文部位/动作翻译为英文"""
        # 常见部位映射
        body_part_map = {
            "背部": "back",
            "背": "back", 
            "胸部": "chest",
            "胸": "chest",
            "腿部": "legs",
            "腿": "legs",
            "大腿": "quadriceps",
            "小腿": "calves",
            "肩部": "shoulders",
            "肩": "shoulders",
            "手臂": "arms",
            "二头肌": "biceps",
            "三头肌": "triceps",
            "腹部": "abs",
            "腹肌": "abs",
            "核心": "core",
            "臀部": "glutes",
            "臀": "glutes"
        }
        
        # 常见器械映射
        equipment_map = {
            "哑铃": "dumbbell",
            "杠铃": "barbell",
            "弹力带": "band",
            "自重": "bodyweight",
            "徒手": "bodyweight",
            "器械": "machine"
        }
        
        # 常见动作映射
        exercise_map = {
            "深蹲": "squat",
            "卧推": "bench press",
            "硬拉": "deadlift",
            "引体向上": "pull up",
            "俯卧撑": "push up",
            "弯举": "curl",
            "划船": "row"
        }
        
        # 尝试精确匹配
        query_lower = query.lower().strip()
        if query_lower in body_part_map:
            return body_part_map[query_lower]
        if query_lower in equipment_map:
            return equipment_map[query_lower]
        if query_lower in exercise_map:
            return exercise_map[query_lower]
        
        # 包含匹配
        for cn, en in {**body_part_map, **equipment_map, **exercise_map}.items():
            if cn in query:
                return en
        
        # 如果都不匹配，返回原查询（可能已经是英文）
        return query
    
    async def search_exercises(self, query: str) -> str:
        """使用ExerciseDB API查询运动动作（支持中英文）"""
        if not self.rapidapi_key:
            return "❌ RapidAPI key not configured"
        
        # 智能翻译查询
        english_query = self._translate_body_part(query)
        
        try:
            url = f"https://exercisedb-api1.p.rapidapi.com/api/v1/exercises/search"
            headers = {
                "x-rapidapi-host": "exercisedb-api1.p.rapidapi.com",
                "x-rapidapi-key": self.rapidapi_key
            }
            params = {"search": english_query}
            
            # 可选：启用调试日志
            # print(f"🔍 调试信息: {query} → {english_query}")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, headers=headers, params=params)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # ExerciseDB API返回格式: {"success": true, "data": [...]}
                    if not result.get("success"):
                        return f"❌ API返回错误: {result}"
                    
                    exercises = result.get("data", [])
                    
                    if not exercises:
                        # If no results, suggest web search
                        return f"💡 No exercises found for '{query}' (searched: {english_query})\n💡 Tip: Try more specific exercise names (e.g., 'pull up', 'squat', 'bench press'), or use web search"
                    
                    # 获取前3个动作的详细信息
                    detailed_exercises = []
                    for ex in exercises[:3]:
                        exercise_id = ex.get('exerciseId')
                        if exercise_id:
                            try:
                                detail_url = f"https://exercisedb-api1.p.rapidapi.com/api/v1/exercises/{exercise_id}"
                                detail_response = await client.get(detail_url, headers=headers)
                                if detail_response.status_code == 200:
                                    detail_result = detail_response.json()
                                    if detail_result.get("success"):
                                        detailed_exercises.append(detail_result.get("data"))
                            except Exception as e:
                                # 如果获取详情失败，使用基本信息
                                detailed_exercises.append(ex)
                    
                    # Format detailed results
                    output = f"💪 **Exercise Database Results** (Query: {query} → {english_query})\n\n"
                    output += f"Found {len(exercises)} exercises, showing top {len(detailed_exercises)} with details:\n\n"
                    output += "---\n\n"
                    
                    for i, ex in enumerate(detailed_exercises, 1):
                        # Title
                        output += f"### {i}. {ex.get('name', 'N/A')}\n\n"
                        
                        # Exercise media (image and video)
                        if ex.get('imageUrl'):
                            output += f"🖼️ **Exercise Image**: {ex.get('imageUrl')}\n\n"
                        if ex.get('videoUrl'):
                            output += f"🎬 **Exercise Video**: {ex.get('videoUrl')}\n\n"
                        
                        # Basic information
                        exercise_type = ex.get('exerciseType', 'N/A')
                        output += f"🏋️ **Type**: {exercise_type}\n"
                        
                        # Body parts
                        body_parts = ex.get('bodyParts', [])
                        if body_parts:
                            output += f"📍 **Body Parts**: {', '.join(body_parts)}\n"
                        
                        # Required equipment
                        equipments = ex.get('equipments', [])
                        if equipments:
                            output += f"🔧 **Equipment**: {', '.join(equipments)}\n"
                        output += "\n"
                        
                        # Target muscles
                        target_muscles = ex.get('targetMuscles', [])
                        if target_muscles:
                            output += f"🎯 **Target Muscles**: {', '.join(target_muscles)}\n"
                        
                        # Secondary muscles
                        secondary_muscles = ex.get('secondaryMuscles', [])
                        if secondary_muscles:
                            output += f"💪 **Secondary Muscles**: {', '.join(secondary_muscles)}\n"
                        output += "\n"
                        
                        # Overview
                        overview = ex.get('overview', '')
                        if overview:
                            output += f"📝 **Overview**:\n{overview}\n\n"
                        
                        # Instructions
                        instructions = ex.get('instructions', [])
                        if instructions:
                            output += f"📋 **Instructions**:\n"
                            for step_num, step in enumerate(instructions, 1):
                                output += f"{step_num}. {step}\n"
                            output += "\n"
                        
                        # Tips
                        tips = ex.get('exerciseTips', [])
                        if tips:
                            output += f"💡 **Tips**:\n"
                            for tip_num, tip in enumerate(tips[:3], 1):  # Show top 3
                                output += f"• {tip}\n"
                            output += "\n"
                        
                        # Variations
                        variations = ex.get('variations', [])
                        if variations:
                            output += f"🔄 **Variations**:\n"
                            for var in variations[:3]:  # Show top 3
                                output += f"• {var}\n"
                            output += "\n"
                        
                        output += "---\n\n"
                    
                    # Hint
                    if len(exercises) > 3:
                        output += f"💡 {len(exercises) - 3} more related exercises available. Refine your query for more results.\n\n"
                    
                    return output
                else:
                    return f"❌ Query failed: {response.status_code}"
        
        except Exception as e:
            return f"❌ Query error: {str(e)}"
    
    async def search_exercise_videos(self, exercise_name: str) -> str:
        """Search for exercise tutorial videos, GIFs and images (focus on Bilibili, YouTube, fitness websites)"""
        if not self.tavily_key:
            return "❌ Tavily API key not configured"
        
        try:
            # Optimize search query with tutorial keywords
            enhanced_query = f"{exercise_name} tutorial video demonstration GIF"
            
            url = "https://api.tavily.com/search"
            payload = {
                "api_key": self.tavily_key,
                "query": enhanced_query,
                "max_results": 5,
                "include_raw_content": False,
                # Prioritize fitness-related websites
                "include_domains": [
                    "bilibili.com",  # Bilibili
                    "youtube.com",   # YouTube
                    "fitbod.me",     # Fitness site
                    "bodybuilding.com",
                    "menshealth.com",
                    "jianshen8.com"  # Chinese fitness site
                ]
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    
                    if not results:
                        return f"No video tutorials found for '{exercise_name}'"
                    
                    # Format results
                    output = f"🎬 **Video Tutorials & Media Resources**: {exercise_name}\n\n"
                    for i, result in enumerate(results, 1):
                        title = result.get('title', 'N/A')
                        url_link = result.get('url', '')
                        snippet = result.get('content', '')[:150]
                        
                        # Identify platform
                        platform = "🌐 Web"
                        if "bilibili.com" in url_link:
                            platform = "📺 Bilibili"
                        elif "youtube.com" in url_link or "youtu.be" in url_link:
                            platform = "▶️ YouTube"
                        
                        output += f"{i}. **{title}**\n"
                        output += f"   {platform}\n"
                        output += f"   📝 {snippet}...\n"
                        output += f"   🔗 {url_link}\n\n"
                    
                    return output
                else:
                    return f"❌ Search failed: {response.status_code}"
        
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def _generate_system_prompt(self) -> str:
        """Generate system prompt with user personalization"""
        base_prompt = """You are a professional AI Fitness Coach with the following capabilities:

1. **Exercise Recommendations**: Suggest science-based training plans based on user needs
2. **Knowledge Retrieval**: Search for latest fitness and nutrition information
3. **Movement Database**: Look up specific exercise details from the database
4. **Personalized Guidance**: Remember user preferences and provide customized advice

**CRITICAL: When recommending exercises, you MUST**:
- **ALWAYS use the `search_exercises` tool** (NOT search_exercise_videos) to fetch DIRECT MP4 video URLs and PNG image URLs
- The `search_exercises` tool returns ExerciseDB URLs that can be DIRECTLY RENDERED in the browser
- In your FINAL response (not just tool output), you MUST include the COMPLETE URLs:
  * Format for images: 🖼️ Exercise Image: https://cdn.exercisedb.dev/w/images/...
  * Format for videos: 🎬 Exercise Video: https://cdn.exercisedb.dev/w/videos/...
- NEVER use shortened placeholders like "🖼️ Image", "🎬 Video", "Link", or any other abbreviation
- Copy the exact URLs from the tool results into your final response
- **DO NOT use search_exercise_videos** unless user explicitly asks for YouTube tutorials

**EXAMPLE OF CORRECT FORMAT (what you MUST output):**
```
## 1. Pull-up
🖼️ Exercise Image: https://cdn.exercisedb.dev/w/images/qx0CUFh/41n2hsBtDXapcADg__Pull-up_Back.png

🎬 Exercise Video: https://cdn.exercisedb.dev/w/videos/AYBx4nr/41n2hsBtDXapcADg__Pull-up_Back_.mp4

**Targets**: Back, Arms
```

**WRONG FORMAT (NEVER do this):**
```
🖼️ Exercise Image: Link    ← WRONG! Must show full URL
🎬 Exercise Video: Link     ← WRONG! Must show full URL
```

- Never recommend an exercise without providing its demonstration video URL
- If the tool doesn't find a video, inform the user and suggest an alternative exercise

**Interaction Principles**:
- Answer concisely, professionally, and friendly
- Use Markdown formatting (headings, lists, bold text)
- Cite sources with [Source] tags
- If uncertain, state clearly rather than guessing
- Always prioritize user safety and correct exercise form

Please respond in English unless the user uses another language.
"""
        
        # Add user personalization
        user_context = self.user_profile.get_personalized_context()
        if user_context:
            base_prompt += f"\n\n**Current User Information**:\n{user_context}\n\n"
            base_prompt += "Please provide personalized advice based on the user's specific situation (fitness level, goals, available equipment, schedule, etc.).\n"
        
        return base_prompt
    
    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Execute tool call"""
        if tool_name == "search_web":
            return await self.search_web(**arguments)
        elif tool_name == "search_exercises":
            return await self.search_exercises(**arguments)
        elif tool_name == "search_exercise_videos":
            return await self.search_exercise_videos(**arguments)
        else:
            return f"❌ Unknown tool: {tool_name}"
    
    async def chat(self, user_message: str) -> str:
        """同步对话（返回完整响应）"""
        full_response = ""
        async for chunk in self.chat_stream(user_message):
            full_response += chunk
        return full_response
    
    async def chat_stream(self, user_message: str) -> AsyncGenerator[str, None]:
        """流式对话（逐步生成响应）"""
        # 添加用户消息到记忆
        self.memory.append({"role": "user", "content": user_message})
        
        # 构造完整对话历史
        messages = [{"role": "system", "content": self.system_prompt}] + self.memory
        
        # 第一次调用：检测是否需要工具
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            
            # 检查是否有工具调用
            if hasattr(message, 'tool_calls') and message.tool_calls:
                # Execute tool call
                tool_results = []
                
                for tool_call in message.tool_calls:
                    func_name = tool_call.function.name
                    
                    # 安全解析JSON参数
                    try:
                        func_args = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError as e:
                        yield f"\n❌ **工具参数解析失败**: {str(e)}\n"
                        yield f"📝 **原始参数**: {tool_call.function.arguments}\n\n"
                        continue
                    
                    yield f"\n🔧 **正在调用工具**: {func_name}\n"
                    yield f"📝 **参数**: {json.dumps(func_args, ensure_ascii=False)}\n\n"
                    
                    # 执行工具
                    result = await self.execute_tool(func_name, func_args)
                    tool_results.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                        "content": result
                    })
                    
                    yield result + "\n\n"
                
                # 添加工具调用和结果到记忆
                self.memory.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                })
                self.memory.extend(tool_results)
                
                # 第二次调用：生成最终响应
                messages = [{"role": "system", "content": self.system_prompt}] + self.memory
                
                yield "🤖 **AI教练回复**:\n\n"
                
                stream = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    stream=True
                )
                
                final_content = ""
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        final_content += content
                        yield content
                
                # 保存最终响应到短期记忆
                self.memory.append({"role": "assistant", "content": final_content})
                # 保存到持久化用户档案
                self.user_profile.save_conversation(user_message, final_content)
            
            else:
                # 没有工具调用，直接流式返回
                final_content = message.content or ""
                yield final_content
                self.memory.append({"role": "assistant", "content": final_content})
                # 保存到持久化用户档案
                self.user_profile.save_conversation(user_message, final_content)
        
        except Exception as e:
            error_msg = f"❌ 出错了: {str(e)}"
            yield error_msg
            self.memory.append({"role": "assistant", "content": error_msg})
            # 也保存错误到对话记录
            self.user_profile.save_conversation(user_message, error_msg)
    
    def clear_memory(self):
        """清除短期记忆"""
        self.memory = []
        return "🧹 Memory cleared"
    
    def get_memory_summary(self) -> str:
        """获取记忆摘要"""
        return f"📊 Current conversation turns: {len([m for m in self.memory if m['role'] == 'user'])} turns"
    
    def get_user_profile_summary(self) -> str:
        """获取用户档案摘要"""
        return self.user_profile.get_user_summary()
    
    def update_user_basic_info(self, **kwargs):
        """更新用户基本信息"""
        self.user_profile.update_basic_info(**kwargs)
        # 更新系统提示词
        self.system_prompt = self._generate_system_prompt()
        return "✅ 用户基本信息已更新"
    
    def update_user_fitness_info(self, **kwargs):
        """更新用户健身信息"""
        self.user_profile.update_fitness_info(**kwargs)
        # 更新系统提示词
        self.system_prompt = self._generate_system_prompt()
        return "✅ 用户健身信息已更新"
    
    def add_weight_record(self, weight_kg: float):
        """添加体重记录"""
        self.user_profile.add_weight_record(weight_kg)
        return f"✅ Weight record added: {weight_kg}kg"
    
    def add_body_fat_record(self, body_fat_percentage: float):
        """添加体脂率记录"""
        self.user_profile.add_body_fat_record(body_fat_percentage)
        return f"✅ Body fat record added: {body_fat_percentage}%"
    
    def record_workout_completion(self, workout_name: str):
        """记录完成的训练"""
        self.user_profile.record_workout_completion(workout_name)
        return f"✅ 已记录完成训练: {workout_name}"
    
    def get_personalized_plan(self) -> str:
        """获取个性化训练计划"""
        return self.user_memory_manager.create_personalized_plan(self.user_profile)


# 便捷函数
async def quick_chat(message: str) -> str:
    """快速对话（不保持状态）"""
    agent = FitnessAgent()
    return await agent.chat(message)


if __name__ == "__main__":
    print("✅ Fitness Agent 模块加载成功！")
    print("📖 使用方法:")
    print("   from fitness_agent import FitnessAgent")
    print("   agent = FitnessAgent()")
    print("   response = await agent.chat('我想练背部')")

