import sys
import io
import os
from pathlib import Path

# 重定向输出以避免乱码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from tools.skill_manager import skill_manager
from data.skills.batch_importer import execute as batch_import

print("=== 技能导入工具 ===")

# 检查skills目录
skills_dir = Path("skills")
if not skills_dir.exists():
    print("❌ skills目录不存在")
    sys.exit(1)

# 列出所有技能压缩包
print("\n1. 发现的技能压缩包:")
skill_zips = list(skills_dir.glob('*.zip'))
for i, zip_file in enumerate(skill_zips, 1):
    print(f"  {i}. {zip_file.name}")

if not skill_zips:
    print("❌ 未发现技能压缩包")
    sys.exit(1)

# 导入所有技能
print("\n2. 开始导入技能...")
success_count = 0
fail_count = 0

for zip_file in skill_zips:
    print(f"\n导入: {zip_file.name}")
    try:
        result = batch_import(str(zip_file))
        print(f"  结果: {result}")
        success_count += 1
    except Exception as e:
        print(f"  失败: {e}")
        fail_count += 1

# 重新加载技能
print("\n3. 重新加载技能...")
skill_manager.load_skills()

# 显示可用技能
print("\n4. 可用技能:")
available_skills = skill_manager.list_skills()
for skill in available_skills:
    print(f"  - {skill}")

print(f"\n=== 导入完成 ===")
print(f"成功: {success_count}")
print(f"失败: {fail_count}")
print(f"总技能数: {len(available_skills)}")