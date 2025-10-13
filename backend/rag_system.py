"""
RAG System - 知识库检索增强生成
使用 LangChain + FAISS 实现健身知识库检索
"""

from dotenv import load_dotenv
import os
from pathlib import Path
from typing import List, Optional
import pickle

load_dotenv("secrets.env")

try:
    from langchain_community.document_loaders import DirectoryLoader, TextLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain.tools.retriever import create_retriever_tool
except ImportError:
    print("⚠️  请安装依赖: pip install langchain langchain-community faiss-cpu sentence-transformers")
    raise


class FitnessKnowledgeBase:
    """健身知识库 RAG 系统"""
    
    def __init__(self, knowledge_dir: str = "data/fitness-knowledge-base"):
        self.knowledge_dir = Path(knowledge_dir)
        self.vector_store_path = Path("data/vector_store")
        self.vector_store_path.mkdir(parents=True, exist_ok=True)
        
        # 使用本地嵌入模型（免费，不需要 API key）
        print("📦 加载嵌入模型...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        
        # 初始化或加载向量存储
        self.vectorstore = self._load_or_create_vectorstore()
        
        # 创建检索器
        self.retriever = self._create_retriever()
    
    def _load_or_create_vectorstore(self) -> FAISS:
        """加载或创建向量存储"""
        vectorstore_file = self.vector_store_path / "faiss_index.pkl"
        
        if vectorstore_file.exists():
            print("📂 加载已存在的向量存储...")
            try:
                with open(vectorstore_file, 'rb') as f:
                    vectorstore = pickle.load(f)
                print(f"✅ 向量存储加载成功！")
                return vectorstore
            except Exception as e:
                print(f"⚠️  加载失败，将重新创建: {e}")
        
        # 创建新的向量存储
        print("🔨 创建新的向量存储...")
        return self._build_vectorstore()
    
    def _build_vectorstore(self) -> FAISS:
        """从文档构建向量存储"""
        # 检查知识库目录
        if not self.knowledge_dir.exists():
            print(f"📁 创建知识库目录: {self.knowledge_dir}")
            self.knowledge_dir.mkdir(parents=True, exist_ok=True)
            self._create_sample_documents()
        
        # 加载文档
        print(f"📖 从 {self.knowledge_dir} 加载文档...")
        loader = DirectoryLoader(
            str(self.knowledge_dir),
            glob="**/*.txt",
            loader_cls=TextLoader,
            show_progress=True,
            loader_kwargs={'encoding': 'utf-8'}
        )
        
        try:
            docs = loader.load()
            print(f"✅ 加载了 {len(docs)} 个文档")
        except Exception as e:
            print(f"⚠️  加载文档时出错: {e}")
            print("将创建示例文档...")
            self._create_sample_documents()
            docs = loader.load()
        
        if not docs:
            print("⚠️  没有找到文档，创建示例文档...")
            self._create_sample_documents()
            docs = loader.load()
        
        # 文本分块
        print("✂️  分割文档...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=120,
            length_function=len,
        )
        chunks = text_splitter.split_documents(docs)
        print(f"✅ 生成了 {len(chunks)} 个文本块")
        
        # 创建向量存储
        print("🔮 生成嵌入向量并构建索引...")
        vectorstore = FAISS.from_documents(chunks, self.embeddings)
        
        # 保存向量存储
        self._save_vectorstore(vectorstore)
        
        return vectorstore
    
    def _save_vectorstore(self, vectorstore: FAISS):
        """保存向量存储"""
        vectorstore_file = self.vector_store_path / "faiss_index.pkl"
        print(f"💾 保存向量存储到 {vectorstore_file}")
        with open(vectorstore_file, 'wb') as f:
            pickle.dump(vectorstore, f)
        print("✅ 向量存储保存成功！")
    
    def _create_retriever(self):
        """创建检索器"""
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5}  # 返回前5个最相关的文档
        )
    
    def search(self, query: str, k: int = 5) -> List[str]:
        """搜索知识库"""
        docs = self.vectorstore.similarity_search(query, k=k)
        results = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get('source', 'Unknown')
            results.append(f"[来源 {i}: {Path(source).name}]\n{doc.page_content}\n")
        return results
    
    def add_documents(self, file_paths: List[str]):
        """添加新文档到知识库"""
        print(f"📥 添加 {len(file_paths)} 个新文档...")
        
        # 加载新文档
        docs = []
        for file_path in file_paths:
            loader = TextLoader(file_path, encoding='utf-8')
            docs.extend(loader.load())
        
        # 分块
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=120
        )
        chunks = text_splitter.split_documents(docs)
        
        # 添加到向量存储
        self.vectorstore.add_documents(chunks)
        
        # 保存更新后的向量存储
        self._save_vectorstore(self.vectorstore)
        
        print(f"✅ 成功添加 {len(chunks)} 个文本块")
    
    def rebuild_index(self):
        """重建索引"""
        print("🔄 重建知识库索引...")
        self.vectorstore = self._build_vectorstore()
        self.retriever = self._create_retriever()
        print("✅ 索引重建完成！")
    
    def _create_sample_documents(self):
        """创建示例知识库文档"""
        print("📝 创建示例知识库文档...")
        
        # 创建目录结构
        exercises_dir = self.knowledge_dir / "exercises"
        nutrition_dir = self.knowledge_dir / "nutrition"
        recovery_dir = self.knowledge_dir / "recovery"
        
        for dir_path in [exercises_dir, nutrition_dir, recovery_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # 示例文档 1: 力量训练基础
        strength_basics = """
# 力量训练基础知识

## 什么是力量训练
力量训练是通过阻力运动增强肌肉力量和耐力的训练方式。主要包括自由重量训练（哑铃、杠铃）和器械训练。

## 力量训练的好处
1. 增加肌肉质量和力量
2. 提高基础代谢率，帮助减脂
3. 增强骨密度，预防骨质疏松
4. 改善体态和平衡性
5. 提升运动表现

## 训练原则
1. **渐进超负荷**: 逐渐增加训练强度
2. **训练频率**: 每个肌群每周训练2-3次
3. **充分休息**: 大肌群训练后休息48-72小时
4. **正确姿势**: 动作标准比重量更重要
5. **全面训练**: 平衡发展各个肌群

## 初学者建议
- 从基础复合动作开始（深蹲、卧推、硬拉）
- 使用适中的重量，确保动作标准
- 每个动作3-4组，每组8-12次
- 训练前充分热身，训练后拉伸放松
"""
        
        # 示例文档 2: 背部训练
        back_training = """
# 背部训练完全指南

## 背部肌肉解剖
背部主要肌群包括：
- 背阔肌：背部最大的肌肉，负责拉的动作
- 斜方肌：上背部，提肩和稳定肩胛骨
- 菱形肌：肩胛骨之间，后缩肩胛骨
- 竖脊肌：脊柱两侧，维持躯干稳定

## 最佳背部训练动作

### 1. 引体向上
- 目标肌群：背阔肌、大圆肌
- 技巧：肩胛骨下沉后缩，胸部贴杠
- 初学者：使用弹力带辅助或反向划船

### 2. 杠铃划船
- 目标肌群：背阔肌、菱形肌、斜方肌中下部
- 技巧：保持背部挺直，肘部贴近身体
- 组数：4组 × 8-10次

### 3. 单臂哑铃划船
- 目标肌群：背阔肌（单侧训练）
- 技巧：稳定核心，充分拉伸和收缩
- 组数：每侧3组 × 10-12次

### 4. 硬拉
- 目标肌群：竖脊肌、背阔肌、斜方肌
- 技巧：保持脊柱中立，髋部驱动
- 注意：从轻重量开始，学习正确姿势

### 5. 坐姿划船
- 目标肌群：背阔肌、菱形肌
- 技巧：肩胛骨后缩，胸部挺起
- 组数：3-4组 × 10-12次

## 训练计划示例

### 初学者（每周1-2次）
1. 反向划船 3×10
2. 单臂哑铃划船 3×10
3. 坐姿划船 3×12
4. 直臂下压 3×15

### 中级（每周2次）
1. 引体向上 4×8
2. 杠铃划船 4×8
3. 单臂哑铃划船 3×10
4. 面拉 3×15
5. 硬拉 3×5

## 常见错误
- 过度使用手臂力量，背部发力不足
- 动作幅度不够，没有充分拉伸和收缩
- 耸肩，斜方肌代偿过多
- 腰部过度弯曲，增加受伤风险
"""
        
        # 示例文档 3: 营养基础
        nutrition_basics = """
# 健身营养基础

## 三大营养素

### 蛋白质
- 功能：肌肉修复和生长
- 推荐摄入：每公斤体重1.6-2.2克
- 优质来源：鸡胸肉、牛肉、鱼类、蛋类、乳制品、豆类
- 时机：训练后30分钟内摄入20-40克

### 碳水化合物
- 功能：提供能量，补充肌糖原
- 推荐摄入：根据训练强度调整，一般3-6克/kg体重
- 优质来源：糙米、燕麦、红薯、全麦面包、水果
- 时机：训练前2-3小时和训练后

### 脂肪
- 功能：激素合成、维持细胞健康
- 推荐摄入：总热量的20-35%
- 优质来源：橄榄油、坚果、鳄梨、深海鱼
- 避免：反式脂肪和过多饱和脂肪

## 增肌期营养策略

### 热量盈余
- 每日热量：TDEE + 300-500大卡
- 蛋白质：2克/kg体重
- 碳水化合物：5-6克/kg体重
- 脂肪：0.8-1克/kg体重

### 用餐频率
- 每天5-6餐，每3-4小时进食
- 训练前后加餐尤为重要

### 补剂建议
- 乳清蛋白：训练后快速补充
- 肌酸：提升力量和肌肉增长
- 支链氨基酸：减少肌肉分解

## 减脂期营养策略

### 热量赤字
- 每日热量：TDEE - 500大卡
- 蛋白质：2.2-2.5克/kg体重（保持肌肉）
- 碳水化合物：适度减少，保持训练能量
- 脂肪：0.6-0.8克/kg体重

### 饮食技巧
- 高蛋白质饮食增加饱腹感
- 多吃蔬菜，增加膳食纤维
- 控制精制碳水和糖分
- 保持充足水分摄入

### 注意事项
- 不要过度节食（赤字不超过TDEE的25%）
- 保证营养均衡
- 定期调整热量，避免代谢适应
"""
        
        # 示例文档 4: 恢复和预防受伤
        recovery = """
# 运动恢复和伤病预防

## 恢复的重要性
肌肉在休息时生长，充分恢复对训练效果至关重要。

## 恢复策略

### 1. 充足睡眠
- 每晚7-9小时
- 深度睡眠时分泌生长激素
- 睡眠不足影响力量和肌肉恢复

### 2. 主动恢复
- 轻松有氧运动（散步、游泳）
- 促进血液循环，加速代谢废物排出
- 减轻肌肉酸痛

### 3. 拉伸和放松
- 训练后静态拉伸10-15分钟
- 使用泡沫轴筋膜放松
- 定期进行瑜伽或普拉提

### 4. 营养补充
- 训练后及时补充蛋白质和碳水
- 保持水分充足
- 补充电解质

### 5. 休息日
- 每周至少1-2天完全休息
- 大肌群训练后休息48-72小时
- 倾听身体信号，避免过度训练

## 常见运动损伤预防

### 腰部损伤
预防措施：
- 加强核心力量训练
- 保持脊柱中立位
- 避免过重负荷和不当姿势
- 热身充分，循序渐进

### 膝关节损伤
预防措施：
- 强化股四头肌和腘绳肌
- 深蹲时膝盖不要超过脚尖过多
- 避免膝盖内扣
- 控制离心阶段速度

### 肩部损伤
预防措施：
- 加强肩袖肌群训练
- 注意推拉平衡
- 避免肩部过度使用
- 动作幅度适中，不过度拉伸

### 肌肉拉伤
预防措施：
- 充分热身，提高肌肉温度
- 循序渐进增加强度
- 保持良好的柔韧性
- 避免疲劳状态下训练

## 伤病处理原则：RICE

- **R (Rest)**: 休息，停止训练
- **I (Ice)**: 冰敷，减轻肿胀
- **C (Compression)**: 加压包扎
- **E (Elevation)**: 抬高患处

如伤势严重，及时就医，不要勉强训练。
"""
        
        # 写入文件
        files = {
            exercises_dir / "strength_basics.txt": strength_basics,
            exercises_dir / "back_training.txt": back_training,
            nutrition_dir / "nutrition_basics.txt": nutrition_basics,
            recovery_dir / "recovery_and_injury_prevention.txt": recovery,
        }
        
        for file_path, content in files.items():
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✅ {file_path.name}")
        
        print(f"✅ 创建了 {len(files)} 个示例文档")


def test_knowledge_base():
    """测试知识库"""
    print("\n" + "="*60)
    print("🧪 测试健身知识库 RAG 系统")
    print("="*60 + "\n")
    
    # 创建知识库
    kb = FitnessKnowledgeBase()
    
    # 测试查询
    test_queries = [
        "如何训练背部肌肉？",
        "增肌期应该怎么吃？",
        "如何预防运动损伤？",
    ]
    
    for query in test_queries:
        print(f"\n📝 查询: {query}")
        print("-" * 60)
        results = kb.search(query, k=2)
        for result in results:
            print(result)
            print()


if __name__ == "__main__":
    test_knowledge_base()


