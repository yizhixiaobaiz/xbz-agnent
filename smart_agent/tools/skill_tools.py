from tools.skill_manager import skill_manager
from data.skills.batch_importer import execute as batch_import


def run_skill(skill_name, *args, **kwargs):
    """运行指定技能"""
    return skill_manager.execute_skill(skill_name, *args, **kwargs)


def list_skills():
    """列出所有可用技能"""
    skills = skill_manager.list_skills()
    if not skills:
        return "暂无可用技能"
    return "可用技能: " + ", ".join(skills)


def reload_skills():
    """重新加载技能"""
    skill_manager.load_skills()
    return f"已重新加载技能，当前技能数: {len(skill_manager.list_skills())}"


def import_skills_from_path(path):
    """从指定路径导入技能"""
    try:
        from pathlib import Path
        skill_path = Path(path)
        if not skill_path.exists():
            return f"路径不存在: {path}"
        
        # 检查是否为zip文件
        if skill_path.suffix == '.zip':
            # 直接导入zip文件
            result = batch_import(str(skill_path))
        else:
            # 导入目录下的所有zip文件
            zip_files = list(skill_path.glob('*.zip'))
            if not zip_files:
                return f"路径下未发现zip文件: {path}"
            
            print(f"发现 {len(zip_files)} 个zip文件:")
            for zip_file in zip_files:
                print(f"- {zip_file.name}")
            
            success_count = 0
            failed_files = []
            for zip_file in zip_files:
                try:
                    print(f"正在导入: {zip_file.name}")
                    import_result = batch_import(str(zip_file))
                    print(f"导入结果: {import_result}")
                    if "成功" in import_result:
                        success_count += 1
                except Exception as e:
                    error_msg = f"{zip_file.name}: {str(e)}"
                    failed_files.append(error_msg)
                    print(f"导入失败: {error_msg}")
            
            result = f"成功导入 {success_count} 个技能文件"
            if failed_files:
                result += f"\n失败的文件: {', '.join(failed_files)}"
        
        # 重新加载技能
        skill_manager.load_skills()
        return f"{result}\n当前技能数: {len(skill_manager.list_skills())}"
    except Exception as e:
        return f"导入技能失败: {str(e)}"