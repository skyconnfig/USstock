from sqlmodel import Session, select
from typing import Optional, List
from app.models.database import User
from app.core.security import get_password_hash, verify_password
from datetime import datetime


class UserService:
    """用户服务"""
    
    @staticmethod
    def create_user(session: Session, user_data: dict) -> User:
        """创建用户"""
        # 检查用户名是否已存在
        stmt = select(User).where(User.username == user_data['username'])
        if session.exec(stmt).first():
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        stmt = select(User).where(User.email == user_data['email'])
        if session.exec(stmt).first():
            raise ValueError("邮箱已被注册")
        
        # 创建新用户
        user = User(
            username=user_data['username'],
            email=user_data['email'],
            password_hash=get_password_hash(user_data['password']),
            full_name=user_data.get('full_name'),
            role=user_data.get('role', 'user'),
            is_active=True
        )
        
        session.add(user)
        session.commit()
        session.refresh(user)
        
        return user
    
    @staticmethod
    def get_user_by_id(session: Session, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        stmt = select(User).where(User.id == user_id)
        return session.exec(stmt).first()
    
    @staticmethod
    def get_user_by_username(session: Session, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        stmt = select(User).where(User.username == username)
        return session.exec(stmt).first()
    
    @staticmethod
    def authenticate_user(session: Session, username: str, password: str) -> Optional[User]:
        """验证用户"""
        user = UserService.get_user_by_username(session, username)
        
        if not user:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        if not user.is_active:
            return None
        
        return user
    
    @staticmethod
    def update_user(session: Session, user_id: int, update_data: dict) -> Optional[User]:
        """更新用户"""
        user = UserService.get_user_by_id(session, user_id)
        
        if not user:
            return None
        
        # 更新字段
        if 'email' in update_data and update_data['email']:
            # 检查邮箱是否被其他用户使用
            stmt = select(User).where((User.email == update_data['email']) & (User.id != user_id))
            if session.exec(stmt).first():
                raise ValueError("邮箱已被使用")
            user.email = update_data['email']
        
        if 'full_name' in update_data:
            user.full_name = update_data['full_name']
        
        if 'password' in update_data and update_data['password']:
            user.password_hash = get_password_hash(update_data['password'])
        
        if 'role' in update_data and update_data['role']:
            user.role = update_data['role']
        
        if 'is_active' in update_data:
            user.is_active = update_data['is_active']
        
        user.updated_at = datetime.utcnow()
        
        session.add(user)
        session.commit()
        session.refresh(user)
        
        return user
    
    @staticmethod
    def delete_user(session: Session, user_id: int) -> bool:
        """删除用户"""
        user = UserService.get_user_by_id(session, user_id)
        
        if not user:
            return False
        
        session.delete(user)
        session.commit()
        
        return True
    
    @staticmethod
    def get_users(session: Session, skip: int = 0, limit: int = 100, 
                  keyword: Optional[str] = None) -> tuple[List[User], int]:
        """获取用户列表"""
        # 构建查询
        stmt = select(User)
        
        # 关键词搜索
        if keyword:
            stmt = stmt.where(
                (User.username.contains(keyword)) |
                (User.email.contains(keyword)) |
                (User.full_name.contains(keyword))
            )
        
        # 获取总数
        count_stmt = select(User)
        if keyword:
            count_stmt = count_stmt.where(
                (User.username.contains(keyword)) |
                (User.email.contains(keyword)) |
                (User.full_name.contains(keyword))
            )
        total = len(session.exec(count_stmt).all())
        
        # 分页
        stmt = stmt.offset(skip).limit(limit)
        users = session.exec(stmt).all()
        
        return list(users), total


# 全局实例
user_service = UserService()
