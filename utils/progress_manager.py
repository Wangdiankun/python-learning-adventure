"""
进度管理器 - 管理学习进度和成就
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional

class ProgressManager:
    """学习进度管理器"""
    
    def __init__(self, progress_file: str):
        self.progress_file = progress_file
        self.progress_data = self.load_progress()
    
    def load_progress(self) -> Dict[str, Any]:
        """加载进度数据"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"⚠️ 加载进度文件失败: {e}")
                return self._create_default_progress()
        else:
            return self._create_default_progress()
    
    def _create_default_progress(self) -> Dict[str, Any]:
        """创建默认进度数据"""
        return {
            "user_profile": {
                "name": "Python学习者",
                "start_date": datetime.now().strftime("%Y-%m-%d"),
                "total_study_time": 0,
                "current_streak": 0,
                "last_active": datetime.now().strftime("%Y-%m-%d")
            },
            "scenarios": {
                "data_detective": {
                    "progress": 0.0,
                    "completed_challenges": [],
                    "current_challenge": 1,
                    "badges_earned": [],
                    "total_code_lines": 0,
                    "total_points": 0,
                    "start_date": None,
                    "completion_date": None
                }
            },
            "global_stats": {
                "total_challenges_completed": 0,
                "total_badges": 0,
                "total_points": 0,
                "favorite_scenario": None,
                "achievements": []
            }
        }
    
    def save_progress(self):
        """保存进度数据"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.progress_file), exist_ok=True)
            
            # 更新最后活跃时间
            self.progress_data["user_profile"]["last_active"] = datetime.now().strftime("%Y-%m-%d")
            
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(self.progress_data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"⚠️ 保存进度文件失败: {e}")
    
    def get_scenario_progress(self, scenario_id: str) -> Dict[str, Any]:
        """获取场景进度"""
        return self.progress_data["scenarios"].get(scenario_id, {})
    
    def get_current_challenge(self, scenario_id: str) -> int:
        """获取当前挑战ID"""
        scenario_data = self.get_scenario_progress(scenario_id)
        return scenario_data.get("current_challenge", 1)
    
    def complete_challenge(self, scenario_id: str, challenge_id: int, points: int, code_lines: int):
        """完成挑战"""
        scenario_data = self.progress_data["scenarios"].get(scenario_id, {})
        
        # 如果场景还没开始，设置开始时间
        if not scenario_data.get("start_date"):
            scenario_data["start_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 更新完成的挑战
        completed = scenario_data.get("completed_challenges", [])
        if challenge_id not in completed:
            completed.append(challenge_id)
            scenario_data["completed_challenges"] = completed
        
        # 更新统计
        scenario_data["total_points"] = scenario_data.get("total_points", 0) + points
        scenario_data["total_code_lines"] = scenario_data.get("total_code_lines", 0) + code_lines
        
        # 更新当前挑战
        scenario_data["current_challenge"] = challenge_id + 1
        
        # 计算进度百分比 (假设数据侦探有5个挑战)
        total_challenges = 5  # 这应该从scenario配置中获取
        progress = len(completed) / total_challenges
        scenario_data["progress"] = progress
        
        # 检查是否完成了场景
        if progress >= 1.0 and not scenario_data.get("completion_date"):
            scenario_data["completion_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.award_badge(scenario_id, "数据侦探大师")
        
        # 更新全局统计
        self.update_global_stats()
        
        # 保存进度
        self.save_progress()
        
        return self.check_achievements(scenario_id, challenge_id)
    
    def award_badge(self, scenario_id: str, badge_name: str):
        """颁发徽章"""
        scenario_data = self.progress_data["scenarios"].get(scenario_id, {})
        badges = scenario_data.get("badges_earned", [])
        
        if badge_name not in badges:
            badges.append(badge_name)
            scenario_data["badges_earned"] = badges
            
            # 更新全局徽章统计
            self.progress_data["global_stats"]["total_badges"] = len(badges)
            
            return True
        return False
    
    def check_achievements(self, scenario_id: str, challenge_id: int) -> List[Dict[str, str]]:
        """检查并颁发成就"""
        achievements = []
        
        # 挑战完成成就
        achievement_map = {
            1: {"name": "文件读取者", "description": "完成第一个文件读取挑战"},
            2: {"name": "条件判断师", "description": "掌握条件判断的使用"},
            3: {"name": "统计分析师", "description": "学会数据统计分析"},
            4: {"name": "报告生成器", "description": "能够生成格式化报告"},
            5: {"name": "数据侦探大师", "description": "完成所有数据侦探挑战"}
        }
        
        if challenge_id in achievement_map:
            achievement = achievement_map[challenge_id]
            if self.award_badge(scenario_id, achievement["name"]):
                achievements.append(achievement)
        
        # 其他成就检查
        scenario_data = self.get_scenario_progress(scenario_id)
        
        # 代码行数成就
        code_lines = scenario_data.get("total_code_lines", 0)
        if code_lines >= 100 and "代码创作者" not in scenario_data.get("badges_earned", []):
            self.award_badge(scenario_id, "代码创作者")
            achievements.append({"name": "代码创作者", "description": "编写了超过100行代码"})
        
        return achievements
    
    def update_global_stats(self):
        """更新全局统计"""
        global_stats = self.progress_data["global_stats"]
        
        # 统计所有场景的完成挑战数
        total_completed = 0
        total_points = 0
        total_badges = 0
        
        for scenario_data in self.progress_data["scenarios"].values():
            total_completed += len(scenario_data.get("completed_challenges", []))
            total_points += scenario_data.get("total_points", 0)
            total_badges += len(scenario_data.get("badges_earned", []))
        
        global_stats["total_challenges_completed"] = total_completed
        global_stats["total_points"] = total_points
        global_stats["total_badges"] = total_badges
    
    def get_user_stats(self) -> Dict[str, Any]:
        """获取用户统计信息"""
        return {
            "profile": self.progress_data["user_profile"],
            "global_stats": self.progress_data["global_stats"],
            "scenarios": self.progress_data["scenarios"]
        }
    
    def calculate_study_time(self, start_time: str, end_time: str = None):
        """计算学习时间"""
        if not end_time:
            end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            start = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
            end = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
            duration = (end - start).total_seconds()
            
            # 更新总学习时间
            self.progress_data["user_profile"]["total_study_time"] += duration
            return duration
        except ValueError:
            return 0
    
    def get_next_challenge(self, scenario_id: str) -> Optional[int]:
        """获取下一个挑战ID"""
        scenario_data = self.get_scenario_progress(scenario_id)
        current = scenario_data.get("current_challenge", 1)
        
        # 检查是否还有未完成的挑战
        total_challenges = 5  # 应该从配置中获取
        if current <= total_challenges:
            return current
        return None
    
    def reset_scenario_progress(self, scenario_id: str):
        """重置场景进度"""
        if scenario_id in self.progress_data["scenarios"]:
            self.progress_data["scenarios"][scenario_id] = {
                "progress": 0.0,
                "completed_challenges": [],
                "current_challenge": 1,
                "badges_earned": [],
                "total_code_lines": 0,
                "total_points": 0,
                "start_date": None,
                "completion_date": None
            }
            self.save_progress()