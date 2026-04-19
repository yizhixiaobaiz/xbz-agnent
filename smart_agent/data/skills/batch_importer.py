import zipfile
import tarfile
import os
from pathlib import Path

def execute(archive_file):
    """
    批量导入技能压缩包
    参数:
        archive_file: 压缩包路径 (zip/tar/tar.gz)
    """
    temp_dir = None
    try:
        file_path = Path(archive_file)
        if not file_path.exists():
            return f"压缩包不存在: {archive_file}"
        
        # 创建临时目录
        temp_dir = Path("data/skills/temp")
        # 清理临时目录（如果存在）
        if temp_dir.exists():
            for file in temp_dir.rglob('*'):
                if file.is_file():
                    file.unlink()
        else:
            temp_dir.mkdir(exist_ok=True)
        
        # 解压压缩包
        if archive_file.endswith('.zip'):
            with zipfile.ZipFile(archive_file, 'r') as zf:
                zf.extractall(temp_dir)
        elif archive_file.endswith('.tar'):
            with tarfile.open(archive_file, 'r') as tf:
                tf.extractall(temp_dir)
        elif archive_file.endswith('.tar.gz'):
            with tarfile.open(archive_file, 'r:gz') as tf:
                tf.extractall(temp_dir)
        else:
            return f"不支持的压缩格式"
        
        # 处理解压后的文件
        imported_skills = []
        # 递归搜索所有子目录
        for root, dirs, files in os.walk(temp_dir):
            for file_name in files:
                file_path = Path(root) / file_name
                file_ext = file_path.suffix.lower()
                
                if file_ext in ['.py']:
                    # 处理Python文件名，确保是有效的Python模块名
                    safe_file_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in file_path.stem)
                    # 确保文件名不以数字开头
                    if safe_file_name and safe_file_name[0].isdigit():
                        safe_file_name = '_' + safe_file_name
                    safe_file_name += '.py'
                    
                    # 复制Python文件到skills目录
                    dest_file = Path("data/skills") / safe_file_name
                    file_path.rename(dest_file)
                    imported_skills.append(safe_file_name)
                elif file_ext == '.md' and file_name == 'SKILL.md':
                    # 处理SKILL.md文件
                    md_content = file_path.read_text(encoding='utf-8')
                    # 尝试提取技能名称
                    import re
                    name_match = re.search(r'^#\s*(.*)$', md_content, re.MULTILINE)
                    if not name_match:
                        # 尝试从YAML front matter提取名称
                        name_match = re.search(r'name:\s*(.*)$', md_content, re.MULTILINE)
                    skill_name = name_match.group(1) if name_match else 'skill'
                    skill_name = skill_name.replace(' ', '_').lower()
                    
                    # 提取代码
                    code_match = re.search(r'```python(.*?)```', md_content, re.DOTALL)
                    if code_match:
                        code = code_match.group(1).strip()
                        if 'def execute(' in code:
                            skill_file = Path(f"data/skills/{skill_name}.py")
                            skill_file.write_text(code)
                            imported_skills.append(skill_name + '.py')
                    else:
                        # 如果没有代码块，创建默认实现
                        # 处理编码问题，移除emoji和特殊字符，确保文件名是有效的Python模块名
                        safe_skill_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in skill_name)
                        # 确保文件名不以数字开头
                        if safe_skill_name and safe_skill_name[0].isdigit():
                            safe_skill_name = '_' + safe_skill_name
                        safe_md_content = ''.join(c for c in md_content if c.isprintable() or c in '\n\t\r')
                        
                        # 构建安全的默认实现
                        # 确保字符串内容安全，避免未终止的字符串字面量
                        # 替换换行符为转义序列，确保字符串在Python中有效
                        safe_content = safe_md_content[:500].replace('"', '\\"').replace('\'', '\\\'').replace('\n', '\\n')
                        
                        # 使用字符串拼接避免f-string中嵌套三引号的问题
                        default_code = "def execute(*args, **kwargs):\n"
                        default_code += "    \"\"\"" + safe_skill_name + "\n\n"
                        default_code += safe_md_content[:500].replace('"', '\\"').replace('\'', '\\\'') + "...\n"
                        default_code += "    \"\"\"\n"
                        default_code += "    try:\n"
                        default_code += "        return \"" + safe_skill_name + " 技能\\n\\n" + safe_content + "...\"\n"
                        default_code += "    except Exception as e:\n"
                        default_code += "        return f\"技能执行失败: {{e}}\"\n"
                        
                        skill_file = Path("data/skills/" + safe_skill_name + ".py")
                        skill_file.write_text(default_code, encoding='utf-8')
                        imported_skills.append(safe_skill_name + '.py')
        
        # 清理临时目录
        if temp_dir and temp_dir.exists():
            for file in temp_dir.rglob('*'):
                if file.is_file():
                    file.unlink()
        
        return f"批量导入完成！\n成功导入技能: {len(imported_skills)}\n技能列表: {', '.join(imported_skills)}"
        
    except Exception as e:
        # 清理临时目录
        if temp_dir and temp_dir.exists():
            try:
                for file in temp_dir.rglob('*'):
                    if file.is_file():
                        file.unlink()
            except:
                pass
        return f"批量导入失败: {e}"