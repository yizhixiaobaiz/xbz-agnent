import sys
import io
import re
from pathlib import Path

# 重定向输出以避免乱码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

print("=== 技能转换工具 ===")

# 检查技能目录
skills_dir = Path("data/skills")
if not skills_dir.exists():
    print("❌ data/skills目录不存在")
    sys.exit(1)

# 找到所有SKILL.md文件
print("\n1. 寻找SKILL.md文件...")
skill_md_files = list(skills_dir.rglob('SKILL.md'))

if not skill_md_files:
    print("❌ 未发现SKILL.md文件")
    sys.exit(1)

print(f"找到 {len(skill_md_files)} 个SKILL.md文件")

# 转换每个SKILL.md为Python技能
print("\n2. 转换SKILL.md为Python技能...")
converted_count = 0

for md_file in skill_md_files:
    try:
        print(f"\n转换: {md_file.relative_to(skills_dir)}")
        
        # 读取MD文件内容
        content = md_file.read_text(encoding='utf-8', errors='replace')
        
        # 提取技能名称
        name_match = re.search(r'^#\s*(.*)$', content, re.MULTILINE)
        if not name_match:
            print("  ⚠️ 未找到技能名称")
            continue
        
        skill_name = name_match.group(1).strip()
        print(f"  技能名称: {skill_name}")
        
        # 生成Python技能文件
        skill_file_name = skill_name.lower().replace(' ', '_').replace('-', '_') + '.py'
        skill_file = skills_dir / skill_file_name
        
        # 生成简单的技能代码
        skill_code = '''def execute(*args, **kwargs):
    """%s
    
    描述: 从SKILL.md转换而来
    工具信息: 从SKILL.md转换而来
    """
    try:
        return "技能 '%s' 已加载，从SKILL.md转换而来"
    except Exception:
        return "技能执行失败"
'''
        
        # 替换占位符
        skill_code = skill_code % (skill_name, skill_name)
        
        # 写入技能文件
        skill_file.write_text(skill_code, encoding='utf-8')
        print(f"  生成文件: {skill_file_name}")
        converted_count += 1
        
    except Exception as e:
        print(f"  转换失败: {e}")

# 重新加载技能
print("\n3. 重新加载技能...")
from tools.skill_manager import skill_manager
skill_manager.load_skills()

# 显示可用技能
print("\n4. 可用技能:")
available_skills = skill_manager.list_skills()
for skill in available_skills:
    print(f"  - {skill}")

print(f"\n=== 转换完成 ===")
print(f"转换成功: {converted_count}")
print(f"总技能数: {len(available_skills)}")