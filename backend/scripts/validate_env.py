"""
Script to validate .env file and fix common issues
"""
import os
import re
from pathlib import Path

def validate_and_fix_env():
    """Validate and fix .env file"""
    env_path = Path(__file__).parent.parent / ".env"
    
    if not env_path.exists():
        print("❌ .env file not found!")
        return False
    
    print(f"📄 Reading .env file: {env_path}")
    
    lines = []
    fixed = False
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            original_line = line
            line = line.rstrip('\n\r')
            
            # Skip empty lines and comments
            if not line.strip() or line.strip().startswith('#'):
                lines.append(original_line)
                continue
            
            # Check CORS_ORIGINS
            if line.startswith('CORS_ORIGINS'):
                if '=' not in line:
                    print(f"⚠️  Line {line_num}: Invalid CORS_ORIGINS (no = sign), skipping")
                    lines.append(original_line)
                    continue
                
                key, value = line.split('=', 1)
                value = value.strip()
                
                # If empty or just whitespace, comment it out
                if not value or not value.strip():
                    print(f"✅ Line {line_num}: Fixed empty CORS_ORIGINS (commented out)")
                    lines.append(f"# {original_line}")
                    fixed = True
                # If it looks like it might cause JSON parsing issues, fix it
                elif value.startswith('[') and not value.endswith(']'):
                    print(f"⚠️  Line {line_num}: CORS_ORIGINS has malformed JSON, fixing...")
                    lines.append(f"# {original_line}  # Commented out - malformed\n")
                    lines.append("CORS_ORIGINS=http://localhost:3000,http://localhost:5173\n")
                    fixed = True
                else:
                    lines.append(original_line)
            else:
                lines.append(original_line)
    
    if fixed:
        # Backup original
        backup_path = env_path.with_suffix('.env.backup')
        print(f"💾 Creating backup: {backup_path}")
        with open(backup_path, 'w', encoding='utf-8') as f:
            with open(env_path, 'r', encoding='utf-8') as original:
                f.write(original.read())
        
        # Write fixed version
        with open(env_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        print("✅ .env file has been fixed!")
        print("📝 Please review the changes and run 'alembic upgrade head' again")
        return True
    else:
        print("✅ .env file looks good!")
        return True

if __name__ == "__main__":
    validate_and_fix_env()



