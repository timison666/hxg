# Git 版本控制配置指南

## 一、初始化 Git 仓库

### 1. 在项目根目录初始化 Git

```bash
# 进入项目根目录
cd d:\QP

# 初始化 Git 仓库
git init

# 查看当前状态
git status
```

### 2. 创建 .gitignore 文件

已在项目根目录创建 `.gitignore` 文件，内容如下：

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Django
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal
/media
/static
.env

# IDE
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Node (前端项目)
node_modules/
npm-debug.log
yarn-error.log
dist/
.cache/

# 系统文件
Thumbs.db
.DS_Store
.AppleDouble
.LSOverride

# 临时文件
*.tmp
*.temp
~*
```

---

## 二、关联 GitHub 远程仓库

### 1. 添加远程仓库

```bash
# 添加远程仓库地址
git remote add origin https://github.com/timison666/hxg.git

# 验证远程仓库
git remote -v
```

### 2. 首次提交代码

```bash
# 添加所有文件到暂存区
git add .

# 或者选择性添加（推荐）
git add backend/
git add admin/
git add miniprogram/
git add README.md
git add QUICKSTART.md
git add FINAL_REPORT.md
git add .gitignore

# 提交更改
git commit -m "feat: 棋牌室预约系统初始版本

- 完成项目初始化和基础架构搭建
- 完成数据库设计（29 张表）
- 完成硬件对接（通通锁 + 涂鸦智能）
- 完成管理端核心功能开发
- 完成用户端小程序框架搭建
- 集成支付接口（微信 + 支付宝）
- 完整的 API 文档和部署文档

技术栈：
- 后端：Django 4.2 + DRF
- 前端：Vue3 + Vite + Element Plus
- 小程序：uni-app
- 数据库：MySQL 8.0 + Redis
- 硬件：通通锁 SDK + 涂鸦智能 API"

# 推送到 GitHub（如果是第一次推送）
git push -u origin main

# 如果分支名是 master
git branch -M main
git push -u origin main
```

### 3. 后续提交

```bash
# 查看变更
git status

# 添加变更
git add .

# 提交
git commit -m "fix: 修复 XXX 问题"

# 或
git commit -m "feat: 新增 XXX 功能"

# 推送
git push origin main
```

---

## 三、Git 分支管理策略

### 推荐分支模型

```
main (生产环境)
  ↑
release (预发布环境)
  ↑
develop (开发环境)
  ↑
feature/* (功能分支)
```

### 常用命令

```bash
# 查看所有分支
git branch -a

# 创建开发分支
git checkout -b develop

# 创建功能分支
git checkout -b feature/user-auth

# 切换分支
git checkout develop

# 合并分支
git checkout develop
git merge feature/user-auth

# 删除分支
git branch -d feature/user-auth

# 拉取远程代码
git pull origin main

# 查看提交历史
git log --oneline --graph --all
```

---

## 四、GitHub 访问凭证管理

### 方式 1: 使用 Personal Access Token（推荐）

1. 访问 GitHub → Settings → Developer settings → Personal access tokens
2. 点击 "Generate new token"
3. 选择权限：repo, workflow, write:packages
4. 生成后复制 Token
5. 推送时使用：
   ```bash
   git push https://<your-username>:<your-token>@github.com/timison666/hxg.git
   ```

### 方式 2: 配置 SSH Key

```bash
# 生成 SSH Key
ssh-keygen -t ed25519 -C "your_email@example.com"

# 查看公钥
cat ~/.ssh/id_ed25519.pub

# 复制公钥内容到 GitHub
# GitHub → Settings → SSH and GPG keys → New SSH key

# 测试连接
ssh -T git@github.com

# 修改远程仓库为 SSH 地址
git remote set-url origin git@github.com:timison666/hxg.git
```

---

## 五、Git 提交规范

### Commit Message 格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type 类型

- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 重构代码
- `test`: 测试相关
- `chore`: 构建/工具链相关

### 示例

```bash
# 新功能
git commit -m "feat(users): 实现用户注册和登录功能"

# 修复 bug
git commit -m "fix(orders): 修复订单金额计算错误"

# 文档更新
git commit -m "docs: 更新部署文档"

# 重构
git commit -m "refactor(devices): 优化设备控制逻辑"
```

---

## 六、批量操作脚本

### Windows PowerShell 脚本

创建 `git-push.ps1`：

```powershell
# git-push.ps1
param(
    [string]$message = "chore: 自动提交"
)

Write-Host "开始提交代码..." -ForegroundColor Green

# 查看状态
git status

# 添加所有文件
git add .

# 提交
git commit -m $message

# 推送
git push origin main

Write-Host "提交完成！" -ForegroundColor Green
```

使用方法：
```powershell
.\git-push.ps1 -message "feat: 新增会员管理功能"
```

### Bash 脚本（Linux/Mac）

创建 `git-push.sh`：

```bash
#!/bin/bash

MESSAGE=${1:-"chore: 自动提交"}

echo "开始提交代码..."

git status
git add .
git commit -m "$MESSAGE"
git push origin main

echo "提交完成！"
```

使用方法：
```bash
chmod +x git-push.sh
./git-push.sh "feat: 新增订单管理功能"
```

---

## 七、GitHub Actions 自动化

### 创建 CI/CD 工作流

在项目根目录创建 `.github/workflows/ci.yml`：

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      mysql:
        image: mysql:8.0
        env:
          MYSQL_ROOT_PASSWORD: test123
          MYSQL_DATABASE: chess_card_room_test
        options: --health-cmd="mysqladmin ping" --health-interval=10s --health-timeout=5s --health-retries=3
      
      redis:
        image: redis:7.0
        options: --health-cmd="redis-cli ping" --health-interval=10s --health-timeout=5s --health-retries=3
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      working-directory: ./backend
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      working-directory: ./backend
      env:
        DB_NAME: chess_card_room_test
        DB_USER: root
        DB_PASSWORD: test123
        DB_HOST: localhost
        REDIS_HOST: localhost
      run: |
        python manage.py test
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

---

## 八、常见问题解决

### Q1: 推送失败 - 认证错误

**解决**:
```bash
# 清除缓存的凭证
git credential-cache exit

# 或使用 Token 推送
git push https://<username>:<token>@github.com/timison666/hxg.git
```

### Q2: 冲突解决

```bash
# 拉取远程代码
git pull origin main

# 如果有冲突，编辑冲突文件
# 解决后标记为已解决
git add <file>

# 继续合并
git commit
```

### Q3: 撤销提交

```bash
# 撤销最后一次提交（保留更改）
git reset HEAD~1

# 撤销多次提交
git reset HEAD~3

# 强制推送（谨慎使用）
git push -f origin main
```

### Q4: 回滚到指定版本

```bash
# 查看提交历史
git log --oneline

# 回滚到指定 commit
git reset --hard <commit-hash>

# 强制推送
git push -f origin main
```

---

## 九、快速开始命令汇总

```bash
# 1. 初始化
cd d:\QP
git init

# 2. 添加远程仓库
git remote add origin https://github.com/timison666/hxg.git

# 3. 首次提交
git add .
git commit -m "feat: 初始版本 - 棋牌室预约系统"
git branch -M main
git push -u origin main

# 4. 日常提交
git add .
git commit -m "feat: 新增 XXX 功能"
git push origin main

# 5. 同步远程代码
git pull origin main
```

---

## 十、GitHub 仓库页面设置

### 1. 完善 README

确保根目录有 `README.md`，GitHub 会自动显示

### 2. 添加主题标签

在 GitHub 仓库页面右侧添加 topics：
- `django`
- `vue3`
- `chess-room`
- `booking-system`
- `iot`
- `tongtong`
- `tuya`

### 3. 设置仓库可见性

Settings → General → Danger Zone → Change visibility

### 4. 添加协作者

Settings → Collaborators → Add people

### 5. 开启 Issues

Settings → Features → Issues → ✓ Enabled

---

## 十一、项目结构说明

推送到 GitHub 后的目录结构：

```
hxg/
├── backend/                    # 后端服务
│   ├── apps/                  # 应用模块
│   ├── common/                # 公共模块
│   ├── sql/                   # SQL 脚本
│   ├── manage.py              # Django 管理脚本
│   └── requirements.txt       # Python 依赖
├── admin/                      # 管理端 Web
│   └── src/                   # 源代码
├── miniprogram/               # 用户端小程序
├── README.md                  # 项目说明
├── QUICKSTART.md              # 快速开始
├── FINAL_REPORT.md            # 完整报告
├── .gitignore                 # Git 忽略文件
└── .github/                   # GitHub 配置
    └── workflows/             # CI/CD 配置
```

---

**现在您可以执行以下命令完成 Git 配置：**

```bash
cd d:\QP
git init
git remote add origin https://github.com/timison666/hxg.git
git add .
git commit -m "feat: 棋牌室预约系统 - 完整版本（阶段 1-8 全部完成）"
git branch -M main
git push -u origin main
```

**注意事项：**
1. 首次推送可能需要 GitHub 账号密码或 Personal Access Token
2. 建议先在小分支测试推送流程
3. 确保 `.gitignore` 已排除敏感文件（.env、数据库文件等）
4. 推送前检查是否有敏感信息（密码、密钥等）

所有 Git 配置文件已创建完成，您只需执行上述命令即可！
