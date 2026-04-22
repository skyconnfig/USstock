from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import Optional
from app.models.database import get_session, User
from app.schemas.user import (
    UserCreate, 
    UserUpdate, 
    UserResponse, 
    UserLogin, 
    Token,
    UserListResponse
)
from app.services.user_service import user_service
from app.core.security import create_access_token
from app.core.deps import get_current_user, get_current_active_admin
import logging

router = APIRouter(prefix="/auth", tags=["用户认证"])
logger = logging.getLogger(__name__)


@router.post("/register", response_model=UserResponse)
def register(
    user_data: UserCreate,
    session: Session = Depends(get_session)
):
    """
    用户注册
    """
    try:
        user = user_service.create_user(session, user_data.dict())
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"用户注册失败: {str(e)}")
        raise HTTPException(status_code=500, detail="注册失败")


@router.post("/login", response_model=Token)
def login(
    login_data: UserLogin,
    session: Session = Depends(get_session)
):
    """
    用户登录
    """
    # 验证用户
    user = user_service.authenticate_user(
        session, 
        login_data.username, 
        login_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 创建访问令牌
    access_token = create_access_token(data={"sub": user.username})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_info=UserResponse.from_orm(user)
    )


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    获取当前用户信息
    """
    return current_user


# ==================== 用户管理API（需要管理员权限）====================

user_router = APIRouter(prefix="/users", tags=["用户管理"])


@user_router.get("/list", response_model=UserListResponse)
def list_users(
    page: int = 1,
    page_size: int = 20,
    keyword: Optional[str] = None,
    current_user: User = Depends(get_current_active_admin),
    session: Session = Depends(get_session)
):
    """
    获取用户列表（仅管理员）
    """
    try:
        skip = (page - 1) * page_size
        users, total = user_service.get_users(
            session, 
            skip=skip, 
            limit=page_size,
            keyword=keyword
        )
        
        items = [
            {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
                'is_active': user.is_active,
                'created_at': user.created_at.isoformat(),
                'updated_at': user.updated_at.isoformat()
            }
            for user in users
        ]
        
        return UserListResponse(
            data={
                'total': total,
                'page': page,
                'page_size': page_size,
                'items': items
            }
        )
    except Exception as e:
        logger.error(f"获取用户列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取用户列表失败")


@user_router.get("/{user_id}", response_model=UserListResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    session: Session = Depends(get_session)
):
    """
    获取用户详情（仅管理员）
    """
    user = user_service.get_user_by_id(session, user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return UserListResponse(
        data={
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'role': user.role,
            'is_active': user.is_active,
            'created_at': user.created_at.isoformat(),
            'updated_at': user.updated_at.isoformat()
        }
    )


@user_router.post("/", response_model=UserListResponse)
def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_active_admin),
    session: Session = Depends(get_session)
):
    """
    创建用户（仅管理员）
    """
    try:
        user = user_service.create_user(session, user_data.dict())
        
        return UserListResponse(
            message="用户创建成功",
            data={
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
                'is_active': user.is_active
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"创建用户失败: {str(e)}")
        raise HTTPException(status_code=500, detail="创建用户失败")


@user_router.put("/{user_id}", response_model=UserListResponse)
def update_user(
    user_id: int,
    update_data: UserUpdate,
    current_user: User = Depends(get_current_active_admin),
    session: Session = Depends(get_session)
):
    """
    更新用户（仅管理员）
    """
    try:
        # 不允许修改自己的角色
        if user_id == current_user.id and update_data.role:
            raise HTTPException(
                status_code=403, 
                detail="不能修改自己的角色"
            )
        
        update_dict = update_data.dict(exclude_unset=True)
        user = user_service.update_user(session, user_id, update_dict)
        
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        return UserListResponse(
            message="用户更新成功",
            data={
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
                'is_active': user.is_active
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新用户失败: {str(e)}")
        raise HTTPException(status_code=500, detail="更新用户失败")


@user_router.delete("/{user_id}", response_model=UserListResponse)
def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    session: Session = Depends(get_session)
):
    """
    删除用户（仅管理员）
    """
    # 不能删除自己
    if user_id == current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="不能删除自己的账户"
        )
    
    success = user_service.delete_user(session, user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return UserListResponse(message="用户删除成功")
