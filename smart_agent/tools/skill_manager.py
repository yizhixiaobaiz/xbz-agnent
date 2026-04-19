import importlib
import os
from pathlib import Path
from config import DATA_DIR

SKILLS_DIR = DATA_DIR / "skills"

class SkillManager:
    """技能管理器"""
    
    def __init__(self):
        self.skills = {}
        self.load_skills()
    
    def load_skills(self):
        """加载所有技能"""
        self.skills.clear()
        if not SKILLS_DIR.exists():
            return
        
        for skill_file in SKILLS_DIR.glob("*.py"):
            if skill_file.name.startswith("_"):
                continue
            try:
                module_name = f"data.skills.{skill_file.stem}"
                module = importlib.import_module(module_name)
                if hasattr(module, "execute"):
                    self.skills[skill_file.stem] = module.execute
                    print(f"加载技能: {skill_file.stem}")
            except Exception as e:
                print(f"加载技能失败 {skill_file.stem}: {e}")
    
    def get_skill(self, skill_name):
        """获取技能"""
        return self.skills.get(skill_name)
    
    def list_skills(self):
        """列出所有技能"""
        return list(self.skills.keys())
    
    def execute_skill(self, skill_name, *args, **kwargs):
        """执行技能"""
        skill = self.get_skill(skill_name)
        if skill:
            try:
                return skill(*args, **kwargs)
            except Exception as e:
                return f"技能执行失败: {e}"
        return f"技能 {skill_name} 不存在"

skill_manager = SkillManager()