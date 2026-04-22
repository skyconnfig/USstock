"""
创建默认管理员用户脚本
使用方法: python create_admin.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import Session, select
from app.models.database import engine, User
from app.core.security import get_password_hash


def create_default_admin():
    """创建默认管理员账号"""
    
    username = "admin"
    email = "admin@example.com"
    password = "admin123"
    full_name = "系统管理员"
    
    with Session(engine) as session:
        # 检查是否已存在
        stmt = select(User).where(User.username == username)
        existing_user = session.exec(stmt).first()
        
        if existing_user:
            print(f"⚠️  用户 '{username}' 已存在")
            
            # 如果不是管理员，提升为管理员
            if existing_user.role != "admin":
                existing_user.role = "admin"
                session.add(existing_user)
                session.commit()
                print(f"✓ 已将用户 '{username}' 提升为管理员")
            else:
                print(f"✓ 用户 '{username}' 已是管理员")
            
            return
        
        # 创建新管理员
        admin_user = User(
            username=username,
            email=email,
            password_hash=get_password_hash(password),
            full_name=full_name,
            role="admin",
            is_active=True
        )
        
        session.add(admin_user)
        session.commit()
        
        print("="*60)
        print("✓ 默认管理员账号创建成功！")
        print("="*60)
        print(f"用户名: {username}")
        print(f"密码: {password}")
        print(f"邮箱: {email}")
        print("="*60)
        print("\n请使用此账号登录系统")
        print("登录后请立即修改密码！")


if __name__ == "__main__":
    try:
        create_default_admin()
    except Exception as e:
        print(f"✗ 创建失败: {str(e)}")
        import traceback
        traceback.print_exc()
