@echo off
chcp 65001 >nul
echo ================================================
echo   棋牌室预约管理系统 - 本地开发环境启动
echo ================================================
echo.

echo [1/3] 启动后端 Django 服务...
echo.
start "Django Backend" cmd /k "cd /d d:\QP\backend && venv\Scripts\activate && python manage.py runserver 0.0.0.0:8000"

timeout /t 3 /nobreak >nul

echo [2/3] 启动管理端 Web 服务...
echo.
start "Admin Frontend" cmd /k "cd /d d:\QP\admin && npm run dev"

timeout /t 3 /nobreak >nul

echo [3/3] 启动 Celery 任务队列...
echo.
start "Celery Worker" cmd /k "cd /d d:\QP\backend && venv\Scripts\activate && celery -A chess_card_room worker -l info"

timeout /t 2 /nobreak >nul

echo.
echo ================================================
echo   服务启动完成！
echo ================================================
echo.
echo 访问地址:
echo   后端 API:    http://localhost:8000
echo   API 文档：http://localhost:8000/api/docs/
echo   管理后台：http://localhost:5173/admin
echo   Django Admin: http://localhost:8000/admin
echo.
echo 按任意键退出启动脚本...
pause >nul
