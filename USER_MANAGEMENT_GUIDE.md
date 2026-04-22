# 用户管理系统使用说明

## 📋 功能概述

系统已完整实现用户管理功能，包括：
- ✅ 用户注册
- ✅ 用户登录/登出
- ✅ JWT Token认证
- ✅ 路由守卫（登录验证）
- ✅ 权限控制（管理员/普通用户）
- ✅ 用户查询（分页+搜索）
- ✅ 新增用户
- ✅ 编辑用户
- ✅ 删除用户
- ✅ 角色管理

---

## 🚀 快速开始

### 1. 初始化数据库

首先执行数据库更新脚本，创建用户表：

```bash
# Windows
mysql -u root -p < backend/database/init.sql

# Mac/Linux
mysql -u root -p < backend/database/init.sql
```

或者手动执行以下SQL：

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    email VARCHAR(100) NOT NULL UNIQUE COMMENT '邮箱',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    full_name VARCHAR(100) COMMENT '姓名',
    role VARCHAR(20) DEFAULT 'user' COMMENT '角色: admin/user',
    is_active TINYINT(1) DEFAULT 1 COMMENT '是否激活',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';
```

### 2. 安装新的依赖

后端需要安装JWT相关依赖：

```bash
cd backend
venv\Scripts\activate  # Windows
# 或
source venv/bin/activate  # Mac/Linux

pip install python-jose[cryptography]==3.3.0 passlib[bcrypt]==1.7.4
```

或者直接重新安装所有依赖：

```bash
pip install -r requirements.txt
```

### 3. 启动系统

```bash
# 启动后端
cd backend
start.bat

# 启动前端（新终端）
cd frontend
dev.bat
```

---

## 👤 使用流程

### 首次使用

#### 1. 注册管理员账号

访问 http://localhost:3000/login

点击"立即注册"，填写信息：
- 用户名：admin
- 邮箱：admin@example.com
- 姓名：管理员
- 密码：admin123（至少6位）

**注意**：首次注册的用户默认为普通用户角色，需要手动修改为管理员。

#### 2. 将用户提升为管理员

**方法1：通过API直接修改**

```bash
# 先登录获取token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 使用返回的token修改角色
curl -X PUT "http://localhost:8000/api/v1/users/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"role": "admin"}'
```

**方法2：通过数据库直接修改**

```sql
-- 查看用户
SELECT * FROM users WHERE username = 'admin';

-- 修改为管理员
UPDATE users SET role = 'admin' WHERE username = 'admin';
```

#### 3. 使用管理员账号登录

用刚创建的管理员账号登录系统，即可访问"用户管理"功能。

---

## 🔐 API接口说明

### 认证接口

#### 1. 用户注册
```
POST /api/v1/auth/register
```

**请求体：**
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "password123",
  "full_name": "测试用户",
  "role": "user"
}
```

**响应：**
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "full_name": "测试用户",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### 2. 用户登录
```
POST /api/v1/auth/login
```

**请求体：**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应：**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_info": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "full_name": "管理员",
    "role": "admin",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
}
```

#### 3. 获取当前用户信息
```
GET /api/v1/auth/me
Headers: Authorization: Bearer YOUR_TOKEN
```

---

### 用户管理接口（需要管理员权限）

#### 1. 获取用户列表
```
GET /api/v1/users/list?page=1&page_size=20&keyword=admin
Headers: Authorization: Bearer YOUR_TOKEN
```

**响应：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 10,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "管理员",
        "role": "admin",
        "is_active": true,
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ]
  }
}
```

#### 2. 获取用户详情
```
GET /api/v1/users/{user_id}
Headers: Authorization: Bearer YOUR_TOKEN
```

#### 3. 创建用户
```
POST /api/v1/users/
Headers: Authorization: Bearer YOUR_TOKEN
```

**请求体：**
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "full_name": "新用户",
  "role": "user"
}
```

#### 4. 更新用户
```
PUT /api/v1/users/{user_id}
Headers: Authorization: Bearer YOUR_TOKEN
```

**请求体：**
```json
{
  "email": "newemail@example.com",
  "full_name": "新名字",
  "password": "newpassword123",
  "role": "admin",
  "is_active": true
}
```

**注意：** 
- 所有字段都是可选的
- 密码留空则不修改
- 不能修改自己的角色

#### 5. 删除用户
```
DELETE /api/v1/users/{user_id}
Headers: Authorization: Bearer YOUR_TOKEN
```

**注意：** 不能删除自己的账户

---

## 🎨 前端页面说明

### 1. 登录页面 (/login)

**功能：**
- 用户登录
- 用户注册
- 表单验证
- 自动跳转

**特性：**
- 美观的渐变背景
- 响应式设计
- 实时表单验证
- 错误提示

### 2. 用户管理页面 (/users)

**功能：**
- 用户列表展示（分页）
- 搜索用户（用户名、邮箱、姓名）
- 新增用户
- 编辑用户
- 删除用户
- 角色管理
- 状态管理（激活/禁用）

**权限：**
- 仅管理员可访问
- 普通用户访问会自动重定向到首页

### 3. 主布局改进

**新增功能：**
- 右上角显示当前用户
- 下拉菜单：
  - 用户管理（仅管理员可见）
  - 退出登录
- 自动Token管理

---

## 🔒 安全特性

### 1. 密码加密
- 使用bcrypt算法加密存储
- 密码永远不会明文存储

### 2. JWT Token
- 24小时有效期
- 基于HS256算法签名
- 存储在localStorage

### 3. 路由守卫
- 未登录用户自动跳转到登录页
- 非管理员无法访问用户管理页面
- Token过期自动登出

### 4. API保护
- 敏感接口需要Bearer Token
- 管理员接口额外验证角色
- 防止越权操作（不能删除自己、不能修改自己的角色）

---

## 💡 使用技巧

### 1. 创建默认管理员账号

在数据库中直接插入：

```sql
-- 注意：需要先使用Python生成密码哈希
INSERT INTO users (username, email, password_hash, full_name, role, is_active) 
VALUES ('admin', 'admin@example.com', '$2b$12$...', '系统管理员', 'admin', 1);
```

或使用Python脚本生成密码哈希：

```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
print(pwd_context.hash("admin123"))
```

### 2. 批量导入用户

可以编写脚本批量导入用户：

```python
from app.models.database import User, SessionLocal
from app.core.security import get_password_hash

session = SessionLocal()

users = [
    {"username": "user1", "email": "user1@example.com", "password": "pass123"},
    {"username": "user2", "email": "user2@example.com", "password": "pass123"},
]

for user_data in users:
    user = User(
        username=user_data["username"],
        email=user_data["email"],
        password_hash=get_password_hash(user_data["password"]),
        role="user",
        is_active=True
    )
    session.add(user)

session.commit()
```

### 3. Token刷新策略

当前Token有效期为24小时，可以实现自动刷新：

```typescript
// 在request.ts中添加
if (token即将过期) {
  // 调用刷新接口
  const newToken = await refreshToken()
  localStorage.setItem('token', newToken)
}
```

---

## 🐛 常见问题

### 1. 登录后仍然跳转到登录页

**原因：** Token未正确保存或路由守卫问题

**解决：**
1. 检查浏览器控制台是否有错误
2. 确认localStorage中有token
3. 清除缓存后重新登录

### 2. 访问用户管理页面提示权限不足

**原因：** 当前用户不是管理员角色

**解决：**
1. 检查用户的role字段是否为'admin'
2. 通过数据库或API修改角色

### 3. 注册时提示用户名已存在

**原因：** 用户名已被注册

**解决：** 更换用户名或删除已有用户

### 4. Token过期如何处理

**现象：** 操作时提示"登录已过期"

**解决：** 系统会自动跳转到登录页，重新登录即可

### 5. 如何修改Token有效期

修改 `backend/app/core/security.py`：

```python
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 改为想要的分钟数
```

---

## 📊 数据库表结构

### users表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| username | VARCHAR(50) | 用户名，唯一 |
| email | VARCHAR(100) | 邮箱，唯一 |
| password_hash | VARCHAR(255) | 密码哈希 |
| full_name | VARCHAR(100) | 姓名 |
| role | VARCHAR(20) | 角色：admin/user |
| is_active | TINYINT(1) | 是否激活 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

---

## 🎯 下一步优化建议

1. **添加邮箱验证**
   - 注册时发送验证邮件
   - 验证通过后才激活账号

2. **添加密码找回功能**
   - 通过邮箱重置密码
   - 安全问题验证

3. **添加登录日志**
   - 记录登录IP
   - 记录登录时间
   - 异常登录提醒

4. **实现Token刷新机制**
   - Refresh Token
   - 自动续期

5. **添加双因素认证（2FA）**
   - Google Authenticator
   - 短信验证码

6. **添加用户头像**
   - 上传头像
   - Gravatar集成

7. **添加操作审计**
   - 记录用户操作
   - 管理员操作日志

---

## ✨ 总结

用户管理系统已完整实现，包含：
- ✅ 完整的认证流程
- ✅ 权限控制系统
- ✅ 用户CRUD操作
- ✅ 安全的密码存储
- ✅ JWT Token认证
- ✅ 路由守卫
- ✅ 美观的UI界面

**现在可以开始使用了！** 🎉
