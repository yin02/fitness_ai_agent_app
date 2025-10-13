"""
LlamaIndex 长期记忆系统
使用 LlamaIndex + FAISS 实现用户长期记忆和档案检索
"""

from dotenv import load_dotenv
import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import json

load_dotenv("secrets.env")

try:
    from llama_index.core import (
        VectorStoreIndex,
        Document,
        StorageContext,
        load_index_from_storage
    )
    from llama_index.core.node_parser import SentenceSplitter
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    from llama_index.core import Settings
    from llama_index.llms.openai import OpenAI as LlamaOpenAI
    import faiss
except ImportError:
    print("⚠️  请安装依赖: pip install llama-index llama-index-embeddings-huggingface")
    raise


class LlamaUserMemory:
    """用户长期记忆系统（基于 LlamaIndex）"""
    
    def __init__(self, user_id: str = "default_user"):
        self.user_id = user_id
        self.storage_dir = Path("data/llama_storage") / user_id
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        # 配置全局设置
        print("📦 初始化 LlamaIndex 嵌入模型和 LLM...")
        
        # 配置嵌入模型
        Settings.embed_model = HuggingFaceEmbedding(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # 配置 LLM（使用 OpenRouter）
        api_key = os.getenv("OPENROUTER_API_KEY")
        if api_key:
            # 使用 gpt-3.5-turbo 作为模型名
            Settings.llm = LlamaOpenAI(
                api_key=api_key,
                api_base="https://openrouter.ai/api/v1",
                model="gpt-3.5-turbo",
                temperature=0.7
            )
        else:
            # 如果没有 API key，禁用 LLM（仅使用向量检索）
            print("⚠️  未找到 OPENROUTER_API_KEY，将禁用 LLM 功能")
            Settings.llm = None
        
        Settings.chunk_size = 512
        Settings.chunk_overlap = 50
        
        # 加载或创建索引
        self.index = self._load_or_create_index()
    
    def _load_or_create_index(self):
        """加载或创建用户记忆索引"""
        persist_path = self.storage_dir / "storage"
        
        if persist_path.exists():
            try:
                print(f"📂 加载用户 {self.user_id} 的记忆索引...")
                storage_context = StorageContext.from_defaults(
                    persist_dir=str(persist_path)
                )
                index = load_index_from_storage(storage_context)
                print("✅ 记忆索引加载成功！")
                return index
            except Exception as e:
                print(f"⚠️  加载失败: {e}")
        
        # 创建新索引
        print(f"🔨 为用户 {self.user_id} 创建新的记忆索引...")
        documents = [
            Document(
                text=f"用户 ID: {self.user_id}",
                metadata={"type": "user_init", "created_at": datetime.now().isoformat()}
            )
        ]
        index = VectorStoreIndex.from_documents(documents)
        
        # 持久化
        self._persist_index(index)
        
        return index
    
    def _persist_index(self, index):
        """持久化索引"""
        persist_path = self.storage_dir / "storage"
        print(f"💾 保存记忆索引到 {persist_path}")
        index.storage_context.persist(persist_dir=str(persist_path))
        print("✅ 记忆索引保存成功！")
    
    def add_memory(self, content: str, memory_type: str = "general", metadata: Dict = None):
        """添加记忆到长期存储"""
        if metadata is None:
            metadata = {}
        
        metadata.update({
            "type": memory_type,
            "user_id": self.user_id,
            "timestamp": datetime.now().isoformat()
        })
        
        document = Document(text=content, metadata=metadata)
        self.index.insert(document)
        
        # 持久化更新
        self._persist_index(self.index)
        
        print(f"✅ 添加记忆: {memory_type} - {content[:50]}...")
    
    def query_memory(self, query: str, top_k: int = 3) -> str:
        """查询相关记忆"""
        query_engine = self.index.as_query_engine(similarity_top_k=top_k)
        response = query_engine.query(query)
        return str(response)
    
    def add_workout_record(self, workout_name: str, details: Dict):
        """记录训练"""
        content = f"""
训练记录：{workout_name}
日期：{datetime.now().strftime('%Y-%m-%d')}
详情：{json.dumps(details, ensure_ascii=False)}
"""
        self.add_memory(content, memory_type="workout", metadata=details)
    
    def add_body_metrics(self, weight: float = None, body_fat: float = None, 
                        measurements: Dict = None):
        """记录身体数据"""
        metrics = {}
        if weight:
            metrics['weight'] = weight
        if body_fat:
            metrics['body_fat'] = body_fat
        if measurements:
            metrics.update(measurements)
        
        content = f"""
身体数据记录
日期：{datetime.now().strftime('%Y-%m-%d')}
数据：{json.dumps(metrics, ensure_ascii=False)}
"""
        self.add_memory(content, memory_type="body_metrics", metadata=metrics)
    
    def add_preference(self, preference_type: str, content: str):
        """记录用户偏好"""
        full_content = f"用户偏好 - {preference_type}: {content}"
        self.add_memory(full_content, memory_type="preference", 
                       metadata={"preference_type": preference_type})
    
    def add_injury_note(self, injury_description: str, severity: str = "mild"):
        """记录伤病"""
        content = f"""
伤病记录
日期：{datetime.now().strftime('%Y-%m-%d')}
描述：{injury_description}
严重程度：{severity}
"""
        self.add_memory(content, memory_type="injury", 
                       metadata={"severity": severity})
    
    def get_recent_progress(self) -> str:
        """获取最近进展"""
        return self.query_memory("最近的训练记录和身体数据变化")
    
    def get_injury_history(self) -> str:
        """获取伤病史"""
        return self.query_memory("用户的伤病历史和限制")
    
    def get_preferences(self) -> str:
        """获取用户偏好"""
        return self.query_memory("用户的运动偏好和不喜欢的项目")


class HybridMemorySystem:
    """混合记忆系统：整合短期和长期记忆"""
    
    def __init__(self, user_id: str = "default_user"):
        self.user_id = user_id
        self.long_term_memory = LlamaUserMemory(user_id)
        self.short_term_memory = []  # 简单列表存储短期记忆
        self.max_short_term = 10  # 保留最近10条对话
    
    def add_conversation(self, user_message: str, ai_response: str):
        """添加对话到短期记忆"""
        self.short_term_memory.append({
            "user": user_message,
            "assistant": ai_response,
            "timestamp": datetime.now().isoformat()
        })
        
        # 保持短期记忆大小
        if len(self.short_term_memory) > self.max_short_term:
            # 将旧对话移到长期记忆
            old_conv = self.short_term_memory.pop(0)
            self.long_term_memory.add_memory(
                f"对话 - 用户: {old_conv['user']}\nAI: {old_conv['assistant']}",
                memory_type="conversation"
            )
    
    def get_full_context(self, current_query: str) -> str:
        """获取完整上下文（短期 + 长期）"""
        # 短期记忆
        short_term_context = "\n".join([
            f"用户: {conv['user']}\nAI: {conv['assistant']}"
            for conv in self.short_term_memory[-5:]  # 最近5条
        ])
        
        # 长期记忆查询
        long_term_context = self.long_term_memory.query_memory(current_query)
        
        full_context = f"""
## 最近对话（短期记忆）:
{short_term_context}

## 相关历史信息（长期记忆）:
{long_term_context}

## 当前查询:
{current_query}
"""
        return full_context
    
    def record_workout(self, workout_name: str, **details):
        """记录训练"""
        self.long_term_memory.add_workout_record(workout_name, details)
    
    def record_metrics(self, **metrics):
        """记录身体数据"""
        self.long_term_memory.add_body_metrics(**metrics)


def test_llama_memory():
    """测试 LlamaIndex 记忆系统"""
    print("\n" + "="*60)
    print("🧪 测试 LlamaIndex 长期记忆系统")
    print("="*60 + "\n")
    
    # 创建记忆系统
    memory = LlamaUserMemory("test_user_llama")
    
    # 添加一些测试记忆
    print("\n📝 添加测试记忆...")
    
    memory.add_workout_record("胸部训练", {
        "exercises": ["卧推", "上斜哑铃卧推", "夹胸"],
        "sets": 12,
        "duration": 60
    })
    
    memory.add_body_metrics(weight=75.5, body_fat=18.2)
    
    memory.add_preference("喜欢的运动", "我喜欢自由重量训练，不太喜欢器械")
    
    memory.add_injury_note("左膝盖轻微不适", severity="mild")
    
    # 测试查询
    print("\n🔍 测试记忆查询...")
    
    queries = [
        "我最近做了什么训练？",
        "我的体重是多少？",
        "我有什么伤病需要注意？",
    ]
    
    for query in queries:
        print(f"\n❓ 查询: {query}")
        print("-" * 60)
        response = memory.query_memory(query)
        print(f"💬 回答: {response}\n")


def test_hybrid_memory():
    """测试混合记忆系统"""
    print("\n" + "="*60)
    print("🧪 测试混合记忆系统")
    print("="*60 + "\n")
    
    memory = HybridMemorySystem("test_hybrid_user")
    
    # 添加对话
    memory.add_conversation("我想练背部", "好的，为您推荐引体向上和划船动作...")
    memory.add_conversation("我的体重是75kg", "已记录您的体重为75kg")
    
    # 记录训练
    memory.record_workout("背部训练", exercises=["引体向上", "杠铃划船"], sets=8)
    
    # 获取完整上下文
    context = memory.get_full_context("根据我的情况推荐训练")
    print("📊 完整上下文:")
    print(context)


if __name__ == "__main__":
    # 测试 LlamaIndex 记忆
    test_llama_memory()
    
    # 测试混合记忆
    # test_hybrid_memory()

