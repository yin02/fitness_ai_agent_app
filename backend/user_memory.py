"""
用户记忆和档案管理系统
User Memory and Profile Management System
"""

from dotenv import load_dotenv
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

load_dotenv("secrets.env")


class UserProfile:
    """用户档案类"""
    
    def __init__(self, user_id: str = "default_user"):
        self.user_id = user_id
        self.data_dir = Path("user_data")
        self.data_dir.mkdir(exist_ok=True)
        self.profile_file = self.data_dir / f"{user_id}_profile.json"
        self.conversation_file = self.data_dir / f"{user_id}_conversations.json"
        
        # 加载或创建用户档案
        self.profile = self._load_profile()
        self.conversations = self._load_conversations()
    
    def _load_profile(self) -> Dict:
        """加载用户档案"""
        if self.profile_file.exists():
            with open(self.profile_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # 默认档案
        return {
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat(),
            "basic_info": {
                "name": "",
                "gender": "",  # male/female/other
                "age": 0,
                "height_cm": 0,
                "weight_kg": 0,
                "body_fat_percentage": 0
            },
            "fitness_info": {
                "fitness_level": "",  # beginner/intermediate/advanced
                "goals": [],  # ["减脂", "增肌", "提高耐力", "改善体态"]
                "available_equipment": [],  # ["哑铃", "杠铃", "弹力带", "自重", "健身房器械"]
                "available_days_per_week": 0,
                "preferred_workout_duration_minutes": 60,
                "injuries_or_limitations": [],
                "preferred_workout_time": ""  # morning/afternoon/evening
            },
            "progress": {
                "start_date": "",
                "current_program": "",
                "completed_workouts": 0,
                "total_workout_days": 0,
                "weight_history": [],  # [{"date": "2025-01-01", "weight_kg": 70}]
                "body_fat_history": [],
                "measurements": {},  # {"chest": 100, "waist": 80, ...}
                "achievements": []
            },
            "preferences": {
                "language": "zh",
                "units": "metric",  # metric/imperial
                "notification_enabled": True
            }
        }
    
    def _load_conversations(self) -> List[Dict]:
        """加载对话历史"""
        if self.conversation_file.exists():
            with open(self.conversation_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_profile(self):
        """保存用户档案"""
        with open(self.profile_file, 'w', encoding='utf-8') as f:
            json.dump(self.profile, f, ensure_ascii=False, indent=2)
    
    def save_conversation(self, user_message: str, ai_response: str):
        """保存对话记录"""
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "user": user_message,
            "assistant": ai_response
        }
        self.conversations.append(conversation)
        
        # 只保留最近100条对话
        if len(self.conversations) > 100:
            self.conversations = self.conversations[-100:]
        
        with open(self.conversation_file, 'w', encoding='utf-8') as f:
            json.dump(self.conversations, f, ensure_ascii=False, indent=2)
    
    def update_basic_info(self, **kwargs):
        """更新基本信息"""
        for key, value in kwargs.items():
            if key in self.profile["basic_info"]:
                self.profile["basic_info"][key] = value
        self.save_profile()
    
    def update_fitness_info(self, **kwargs):
        """更新健身信息"""
        for key, value in kwargs.items():
            if key in self.profile["fitness_info"]:
                self.profile["fitness_info"][key] = value
        self.save_profile()
    
    def add_weight_record(self, weight_kg: float):
        """添加体重记录"""
        record = {
            "date": datetime.now().isoformat().split('T')[0],
            "weight_kg": weight_kg
        }
        self.profile["progress"]["weight_history"].append(record)
        self.profile["basic_info"]["weight_kg"] = weight_kg
        self.save_profile()
    
    def add_body_fat_record(self, body_fat_percentage: float):
        """添加体脂率记录"""
        record = {
            "date": datetime.now().isoformat().split('T')[0],
            "body_fat_percentage": body_fat_percentage
        }
        self.profile["progress"]["body_fat_history"].append(record)
        self.profile["basic_info"]["body_fat_percentage"] = body_fat_percentage
        self.save_profile()
    
    def record_workout_completion(self, workout_name: str):
        """记录完成的训练"""
        self.profile["progress"]["completed_workouts"] += 1
        self.profile["progress"]["total_workout_days"] += 1
        
        achievement = {
            "date": datetime.now().isoformat().split('T')[0],
            "type": "workout_completed",
            "description": f"完成训练：{workout_name}"
        }
        self.profile["progress"]["achievements"].append(achievement)
        self.save_profile()
    
    def get_user_summary(self) -> str:
        """获取用户信息摘要"""
        basic = self.profile["basic_info"]
        fitness = self.profile["fitness_info"]
        progress = self.profile["progress"]
        
        summary = f"""
📊 **用户档案摘要**

**基本信息**:
- 姓名: {basic['name'] or '未设置'}
- 性别: {basic['gender'] or '未设置'}
- 年龄: {basic['age'] or '未设置'}
- 身高: {basic['height_cm']}cm
- 体重: {basic['weight_kg']}kg
- 体脂率: {basic['body_fat_percentage']}%

**健身信息**:
- 健身水平: {fitness['fitness_level'] or '未设置'}
- 健身目标: {', '.join(fitness['goals']) if fitness['goals'] else '未设置'}
- 可用设备: {', '.join(fitness['available_equipment']) if fitness['available_equipment'] else '未设置'}
- 每周训练天数: {fitness['available_days_per_week']}天
- 单次训练时长: {fitness['preferred_workout_duration_minutes']}分钟

**训练进展**:
- 已完成训练: {progress['completed_workouts']}次
- 总训练天数: {progress['total_workout_days']}天
"""
        
        # 计算 BMI
        if basic['height_cm'] > 0 and basic['weight_kg'] > 0:
            height_m = basic['height_cm'] / 100
            bmi = basic['weight_kg'] / (height_m ** 2)
            summary += f"- BMI: {bmi:.1f}\n"
        
        return summary.strip()
    
    def get_personalized_context(self) -> str:
        """获取用于 AI 的个性化上下文"""
        basic = self.profile["basic_info"]
        fitness = self.profile["fitness_info"]
        progress = self.profile["progress"]
        
        context = f"""
用户个性化信息：
- 性别: {basic['gender'] or '未知'}
- 年龄: {basic['age'] or '未知'}
- 身高: {basic['height_cm']}cm
- 体重: {basic['weight_kg']}kg
- 体脂率: {basic['body_fat_percentage']}%
- 健身水平: {fitness['fitness_level'] or '初学者'}
- 健身目标: {', '.join(fitness['goals']) if fitness['goals'] else '未设定'}
- 可用设备: {', '.join(fitness['available_equipment']) if fitness['available_equipment'] else '自重训练'}
- 每周可训练: {fitness['available_days_per_week']}天
- 单次时长: {fitness['preferred_workout_duration_minutes']}分钟
- 已完成训练: {progress['completed_workouts']}次
"""
        
        if fitness['injuries_or_limitations']:
            context += f"- 伤病限制: {', '.join(fitness['injuries_or_limitations'])}\n"
        
        return context.strip()
    
    def get_recent_conversations(self, n: int = 5) -> List[Dict]:
        """获取最近的对话记录"""
        return self.conversations[-n:] if self.conversations else []


class UserMemoryManager:
    """用户记忆管理器"""
    
    def __init__(self):
        self.profiles: Dict[str, UserProfile] = {}
    
    def get_user_profile(self, user_id: str = "default_user") -> UserProfile:
        """获取用户档案"""
        if user_id not in self.profiles:
            self.profiles[user_id] = UserProfile(user_id)
        return self.profiles[user_id]
    
    def create_personalized_plan(self, user_profile: UserProfile) -> str:
        """根据用户档案创建个性化训练计划"""
        basic = user_profile.profile["basic_info"]
        fitness = user_profile.profile["fitness_info"]
        
        # 确定训练强度
        if fitness['fitness_level'] == 'beginner':
            intensity = "低强度"
            sets_reps = "2-3组，每组10-12次"
        elif fitness['fitness_level'] == 'intermediate':
            intensity = "中强度"
            sets_reps = "3-4组，每组8-12次"
        else:
            intensity = "高强度"
            sets_reps = "4-5组，每组6-10次"
        
        # 根据目标定制
        goals_str = ', '.join(fitness['goals']) if fitness['goals'] else '全面健身'
        
        # 根据可用设备
        equipment_str = ', '.join(fitness['available_equipment']) if fitness['available_equipment'] else '自重训练'
        
        plan = f"""
🎯 **个性化训练计划建议**

**基于您的情况**:
- 健身水平: {fitness['fitness_level'] or '初学者'}
- 健身目标: {goals_str}
- 可用设备: {equipment_str}
- 每周训练: {fitness['available_days_per_week']}天
- 单次时长: {fitness['preferred_workout_duration_minutes']}分钟

**推荐训练强度**: {intensity}
**推荐组数次数**: {sets_reps}

**训练周期建议**: {fitness['available_days_per_week']}天/周，持续8-12周

**注意事项**:
"""
        
        if fitness['injuries_or_limitations']:
            plan += f"- ⚠️ 请注意您的伤病限制: {', '.join(fitness['injuries_or_limitations'])}\n"
        
        if basic['age'] > 50:
            plan += "- 建议增加热身和拉伸时间\n"
        
        if basic['body_fat_percentage'] > 25 and 'male' in basic['gender'].lower():
            plan += "- 建议结合有氧运动进行减脂\n"
        elif basic['body_fat_percentage'] > 32 and 'female' in basic['gender'].lower():
            plan += "- 建议结合有氧运动进行减脂\n"
        
        return plan.strip()


# 便捷函数
def quick_setup_user() -> UserProfile:
    """快速设置用户档案"""
    print("👤 欢迎设置您的健身档案！\n")
    
    profile = UserProfile()
    
    print("📝 基本信息")
    name = input("姓名 (可选): ").strip()
    gender = input("性别 (male/female): ").strip() or "male"
    age = int(input("年龄: ") or 25)
    height = float(input("身高 (cm): ") or 170)
    weight = float(input("体重 (kg): ") or 70)
    body_fat = float(input("体脂率 (%，可选): ") or 0)
    
    profile.update_basic_info(
        name=name,
        gender=gender,
        age=age,
        height_cm=height,
        weight_kg=weight,
        body_fat_percentage=body_fat
    )
    
    print("\n🏋️ 健身信息")
    level = input("健身水平 (beginner/intermediate/advanced): ").strip() or "beginner"
    goals = input("健身目标 (用逗号分隔，如: 减脂,增肌): ").strip().split(',')
    equipment = input("可用设备 (用逗号分隔，如: 哑铃,杠铃): ").strip().split(',')
    days = int(input("每周训练天数: ") or 3)
    duration = int(input("单次训练时长 (分钟): ") or 60)
    
    profile.update_fitness_info(
        fitness_level=level,
        goals=[g.strip() for g in goals if g.strip()],
        available_equipment=[e.strip() for e in equipment if e.strip()],
        available_days_per_week=days,
        preferred_workout_duration_minutes=duration
    )
    
    print("\n✅ 用户档案创建完成！")
    print(profile.get_user_summary())
    
    return profile


if __name__ == "__main__":
    # 测试
    print("🧪 测试用户记忆系统\n")
    
    # 创建用户档案
    user = UserProfile("test_user")
    
    # 更新信息
    user.update_basic_info(
        name="张三",
        gender="male",
        age=28,
        height_cm=175,
        weight_kg=75,
        body_fat_percentage=18
    )
    
    user.update_fitness_info(
        fitness_level="intermediate",
        goals=["增肌", "提高力量"],
        available_equipment=["哑铃", "杠铃", "健身房器械"],
        available_days_per_week=4,
        preferred_workout_duration_minutes=90
    )
    
    # 显示摘要
    print(user.get_user_summary())
    
    # 保存对话
    user.save_conversation(
        "我想练背部",
        "为您推荐以下背部训练动作..."
    )
    
    # 创建个性化计划
    manager = UserMemoryManager()
    plan = manager.create_personalized_plan(user)
    print("\n" + plan)
    
    print("\n✅ 测试完成！")


