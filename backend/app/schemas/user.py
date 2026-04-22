from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


# ==================== 用户相关Schema ====================

class UserBase(BaseModel):
    """用户基础信息"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: str = Field(..., description="邮箱")
    full_name: Optional[str] = Field(None, max_length=100, description="姓名")


class UserCreate(UserBase):
    """创建用户"""
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    role: str = Field(default="user", description="角色: admin/user")


class UserUpdate(BaseModel):
    """更新用户"""
    email: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=6, max_length=100, description="新密码")
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """用户响应"""
    id: int
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """用户登录"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class Token(BaseModel):
    """令牌响应"""
    access_token: str
    token_type: str = "bearer"
    user_info: UserResponse


class UserListResponse(BaseModel):
    """用户列表响应"""
    code: int = 200
    message: str = "success"
    data: dict
