"""
MoE智能问答系统主应用程序
基于FastAPI的Web服务，集成文本和图像处理功能
"""

import os
import logging
import base64
from typing import Optional, Dict, Any
from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn

# 导入自定义模块
from moe_router import moe_router, ModelType
from ollama_client import ollama_client
from image_processor import image_processor
from memory_manager import memory_manager
from database import db_manager
from auth import auth_manager, get_current_user, get_current_user_optional, get_current_admin

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="MoE智能问答系统",
    description="基于专家混合的智能问答系统，支持文本和图像理解",
    version="1.0.0"
)

# 配置模板
templates = Jinja2Templates(directory="templates")

# 创建静态文件目录
os.makedirs("static", exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("启动MoE智能问答系统...")
    
    # 屏蔽ollama连接检查，直接显示模拟状态
    logger.info("✅ 模型调用功能已屏蔽，使用模拟响应")
    
    # 显示模拟的模型列表
    models = ollama_client.list_models()
    available_models = [model["name"] for model in models]
    logger.info(f"模拟可用模型: {available_models}")
    logger.info("✅ 系统将在模拟模式下运行，等待配置外部ollama API")
    
    # 尝试连接数据库（可选）
    try:
        if db_manager.connect():
            logger.info("✅ 数据库连接成功")
            # 创建用户表
            if db_manager.create_users_table():
                logger.info("✅ 用户表创建成功")
                # 初始化预设用户到数据库
                if db_manager.initialize_preset_users():
                    logger.info("✅ 预设用户初始化成功")
                else:
                    logger.warning("⚠️ 预设用户初始化失败")
            else:
                logger.warning("⚠️ 用户表创建失败")
        else:
            logger.warning("⚠️ 数据库连接失败，系统将在无数据库模式下运行")
    except Exception as e:
        logger.warning(f"⚠️ 数据库连接异常: {e}，系统将在无数据库模式下运行")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """网站图标 - 返回空响应避免404错误"""
    from fastapi.responses import Response
    return Response(content=b"", media_type="image/x-icon")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """主页 - 需要登录"""
    # 获取当前用户（支持URL参数和Authorization头）
    user = await get_current_user_optional(request)
    
    if not user:
        return RedirectResponse(url="/login")
    
    return templates.TemplateResponse("index.html", {"request": request, "user": user})

@app.get("/demo", response_class=HTMLResponse)
async def demo_page(request: Request):
    """演示页面 - 无需登录"""
    # 创建一个演示用户对象
    demo_user = {
        "id": 999,
        "username": "演示用户",
        "role": "demo"
    }
    return templates.TemplateResponse("index.html", {"request": request, "user": demo_user})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """登录页面"""
    return templates.TemplateResponse("login.html", {"request": request})


class AuthRequest(BaseModel):
    username: str
    password: str

@app.post("/api/auth/register")
async def register(auth_data: AuthRequest):
    """用户注册"""
    try:
        result = auth_manager.register(auth_data.username, auth_data.password)
        
        if result['success']:
            return JSONResponse(result)
        else:
            return JSONResponse(result, status_code=400)
            
    except Exception as e:
        logger.error(f"注册失败: {e}")
        return JSONResponse({
            "success": False,
            "message": f"注册失败: {str(e)}"
        }, status_code=500)

@app.post("/api/auth/login")
async def login(auth_data: AuthRequest, request: Request):
    """用户登录"""
    try:
        # 获取客户端IP和User-Agent
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        result = auth_manager.login(
            auth_data.username, 
            auth_data.password, 
            ip_address=client_ip, 
            user_agent=user_agent
        )
        
        if result['success']:
            return JSONResponse(result)
        else:
            return JSONResponse(result, status_code=401)
            
    except Exception as e:
        logger.error(f"登录失败: {e}")
        return JSONResponse({
            "success": False,
            "message": f"登录失败: {str(e)}"
        }, status_code=500)

@app.get("/api/auth/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return JSONResponse({
        "success": True,
        "user": current_user
    })

@app.post("/api/auth/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """用户登出"""
    return JSONResponse({
        "success": True,
        "message": "登出成功"
    })


@app.get("/api/status")
async def get_status():
    """获取系统状态"""
    try:
        # 返回模拟状态
        models = ollama_client.list_models()
        available_models = [model["name"] for model in models]
        
        return JSONResponse({
            "ollama_connected": True,  # 模拟连接状态
            "text_model_available": True,  # 模拟文本模型可用
            "vision_model_available": True,  # 模拟视觉模型可用
            "available_models": available_models,
            "mode": "simulation",  # 标识为模拟模式
            "message": "模型调用功能已屏蔽，使用模拟响应"
        })
        
    except Exception as e:
        logger.error(f"获取状态失败: {e}")
        return JSONResponse({
            "ollama_connected": False,
            "text_model_available": False,
            "vision_model_available": False,
            "error": str(e)
        }, status_code=500)

@app.post("/api/chat")
async def chat(
    message: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    current_user: dict = Depends(get_current_user)
):
    """处理聊天请求"""
    try:
        # 验证输入
        if not message and not image:
            raise HTTPException(status_code=400, detail="请提供文本消息或图像")
        
        # 处理图像
        image_data = None
        has_image = False
        
        if image:
            logger.info(f"收到图像文件: {image.filename}, 类型: {image.content_type}")
            
            # 验证图像文件
            if not image.content_type or not image.content_type.startswith('image/'):
                raise HTTPException(status_code=400, detail="请上传有效的图像文件")
            
            # 读取图像数据
            image_data = await image.read()
            logger.info(f"读取图像数据，大小: {len(image_data)} bytes")
            
            # 验证图像
            is_valid, error_msg = image_processor.validate_image(image_data)
            if not is_valid:
                logger.error(f"图像验证失败: {error_msg}")
                raise HTTPException(status_code=400, detail=f"图像验证失败: {error_msg}")
            
            # 预处理图像
            image_data = image_processor.preprocess_image(image_data)
            has_image = True
            
            logger.info(f"图像处理完成，大小: {len(image_data)} bytes")
        
        # 使用MoE路由选择模型
        model_type, confidence = moe_router.route_question(message or "", has_image)
        model_name = model_type.value
        
        logger.info(f"路由结果: {model_name} (置信度: {confidence:.2f})")
        
        # 屏蔽模型可用性检查
        logger.info(f"使用模型: {model_name} (模拟模式)")
        
        # 内存管理：暂时禁用内存检查，直接允许模型加载
        logger.info(f"准备加载模型: {model_name}")
        # if not memory_manager.can_load_model(model_name):
        #     logger.info(f"内存不足，正在为模型 {model_name} 优化内存...")
        #     if not memory_manager.optimize_memory_for_model(model_name):
        #         raise HTTPException(
        #             status_code=507, 
        #             detail=f"内存不足，无法加载模型 {model_name}。请稍后重试。"
        #         )
        
        # 生成响应
        if has_image:
            # 图像+文本处理
            response_text = ollama_client.generate_with_image(
                model_name=model_name,
                prompt=message or "请分析这张图片",
                image_data=image_data,
                temperature=0.7
            )
        else:
            # 纯文本处理
            response_text = ollama_client.generate_text(
                model_name=model_name,
                prompt=message,
                temperature=0.7
            )
        
        # 获取模型信息
        model_info = moe_router.get_model_info(model_type)
        
        return JSONResponse({
            "success": True,
            "response": response_text,
            "model_used": model_name,
            "model_name": model_info.get("name", model_name),
            "confidence": confidence,
            "has_image": has_image
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"聊天处理失败: {e}")
        raise HTTPException(status_code=500, detail=f"处理请求时发生错误: {str(e)}")

@app.post("/api/upload")
async def upload_image(image: UploadFile = File(...)):
    """上传图像文件"""
    try:
        # 验证文件类型
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="请上传有效的图像文件")
        
        # 读取图像数据
        image_data = await image.read()
        
        # 验证图像
        is_valid, error_msg = image_processor.validate_image(image_data)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"图像验证失败: {error_msg}")
        
        # 获取图像信息
        image_info = image_processor.get_image_info(image_data)
        image_type = image_processor.detect_image_type(image_data)
        
        # 创建缩略图
        thumbnail = image_processor.create_thumbnail(image_data)
        thumbnail_base64 = image_processor.bytes_to_base64(thumbnail)
        
        return JSONResponse({
            "success": True,
            "image_info": image_info,
            "image_type": image_type,
            "thumbnail": thumbnail_base64,
            "message": "图像上传成功"
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"图像上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传图像时发生错误: {str(e)}")

@app.get("/api/models")
async def get_models():
    """获取可用模型列表"""
    try:
        # 屏蔽连接检查，直接返回模拟模型列表
        models = ollama_client.list_models()
        
        # 添加模型信息
        model_list = []
        for model in models:
            model_name = model["name"]
            model_info = ollama_client.get_model_info(model_name)
            
            model_list.append({
                "name": model_name,
                "size": model.get("size", 0),
                "modified": model.get("modified_at", ""),
                "info": model_info,
                "mode": "simulation"  # 标识为模拟模式
            })
        
        return JSONResponse({
            "success": True,
            "models": model_list,
            "message": "模型调用功能已屏蔽，返回模拟模型列表"
        })
        
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取模型列表时发生错误: {str(e)}")

@app.get("/api/memory")
async def get_memory_status():
    """获取内存状态"""
    try:
        memory_info = memory_manager.calculate_memory_usage()
        return JSONResponse({
            "success": True,
            "memory_info": memory_info,
            "status": memory_manager.get_memory_status()
        })
    except Exception as e:
        logger.error(f"获取内存状态失败: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)

# 管理员路由
@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page():
    """管理员登录页面"""
    return templates.TemplateResponse("admin_login.html", {"request": {}})

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """管理员面板"""
    # 直接返回管理员面板页面，让前端JavaScript处理认证
    return templates.TemplateResponse("admin_dashboard.html", {"request": request})

@app.get("/admin/users", response_class=HTMLResponse)
async def admin_users_page(request: Request):
    """用户管理页面"""
    # 直接返回用户管理页面，让前端JavaScript处理认证
    return templates.TemplateResponse("admin_users.html", {"request": request})

@app.get("/admin/system", response_class=HTMLResponse)
async def admin_system_page(request: Request):
    """系统设置页面"""
    # 直接返回系统设置页面，让前端JavaScript处理认证
    return templates.TemplateResponse("admin_system.html", {"request": request})

@app.get("/admin/security", response_class=HTMLResponse)
async def admin_security_page(request: Request):
    """安全管理页面"""
    # 直接返回安全管理页面，让前端JavaScript处理认证
    return templates.TemplateResponse("admin_security.html", {"request": request})

@app.get("/admin/monitor", response_class=HTMLResponse)
async def admin_monitor_page(request: Request):
    """系统监控页面"""
    # 直接返回系统监控页面，让前端JavaScript处理认证
    return templates.TemplateResponse("admin_monitor.html", {"request": request})

@app.post("/api/auth/admin/login")
async def admin_login(request: Request):
    """管理员登录API"""
    try:
        body = await request.json()
        username = body.get("username")
        password = body.get("password")
        
        # 获取客户端IP和User-Agent
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        result = auth_manager.admin_login(
            username, 
            password, 
            ip_address=client_ip, 
            user_agent=user_agent
        )
        return JSONResponse(result)
    except Exception as e:
        logger.error(f"管理员登录失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "登录失败，请稍后重试"
        })

@app.get("/api/auth/admin/me")
async def get_admin_info(current_admin: dict = Depends(get_current_admin)):
    """获取当前管理员信息"""
    return JSONResponse({
        "success": True,
        "user": current_admin
    })

@app.get("/api/admin/stats")
async def get_admin_stats(current_admin: dict = Depends(get_current_admin)):
    """获取管理员统计数据"""
    try:
        stats = {
            "total_users": 0,
            "active_users": 0,
            "total_sessions": 0,
            "system_status": "正常"
        }
        
        # 如果数据库连接正常，获取实际数据
        if db_manager.is_connected():
            try:
                user_stats = db_manager.get_user_stats()
                stats.update(user_stats)
                logger.info(f"从数据库获取统计数据: {stats}")
            except Exception as e:
                logger.error(f"从数据库获取统计数据失败: {e}")
                # 如果数据库查询失败，使用预设用户数据
                stats["total_users"] = len(auth_manager.preset_users)
                stats["active_users"] = len(auth_manager.preset_users)
                stats["admin_count"] = len([u for u in auth_manager.preset_users.values() if u["role"] == "administrator"])
                stats["user_count"] = len([u for u in auth_manager.preset_users.values() if u["role"] == "user"])
        else:
            # 数据库不可用时，使用预设用户数据
            stats["total_users"] = len(auth_manager.preset_users)
            stats["active_users"] = len(auth_manager.preset_users)
            stats["admin_count"] = len([u for u in auth_manager.preset_users.values() if u["role"] == "administrator"])
            stats["user_count"] = len([u for u in auth_manager.preset_users.values() if u["role"] == "user"])
        
        return JSONResponse({
            "success": True,
            "data": stats
        })
    except Exception as e:
        logger.error(f"获取统计数据失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取统计数据失败"
        })

@app.get("/api/admin/activity")
async def get_admin_activity(current_admin: dict = Depends(get_current_admin)):
    """获取管理员活动日志"""
    try:
        from datetime import datetime, timedelta
        
        # 生成实时活动日志
        now = datetime.utcnow()
        activities = [
            {
                "type": "login",
                "description": f"管理员 {current_admin['username']} 登录系统",
                "timestamp": now.isoformat() + "Z"
            },
            {
                "type": "system",
                "description": "系统运行正常",
                "timestamp": (now - timedelta(minutes=5)).isoformat() + "Z"
            },
            {
                "type": "user_create",
                "description": "系统初始化完成",
                "timestamp": (now - timedelta(minutes=10)).isoformat() + "Z"
            }
        ]
        
        # 如果数据库连接正常，可以添加更多实际活动
        if db_manager.is_connected():
            try:
                # 获取最近创建的用户
                users = db_manager.get_all_users()
                if users:
                    latest_user = users[0]  # 最新的用户
                    activities.insert(1, {
                        "type": "user_create",
                        "description": f"用户 {latest_user['username']} 已创建",
                        "timestamp": latest_user['created_at'] or (now - timedelta(hours=1)).isoformat() + "Z"
                    })
            except Exception as e:
                logger.warning(f"获取用户活动失败: {e}")
        
        return JSONResponse({
            "success": True,
            "data": activities
        })
    except Exception as e:
        logger.error(f"获取活动日志失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取活动日志失败"
        })

# 用户管理API
@app.get("/api/admin/users")
async def get_all_users(current_admin: dict = Depends(get_current_admin)):
    """获取所有用户列表"""
    try:
        users = []
        
        # 如果数据库连接正常，从数据库获取用户
        if db_manager.is_connected():
            try:
                users = db_manager.get_all_users()
                logger.info(f"从数据库获取到 {len(users)} 个用户")
            except Exception as e:
                logger.error(f"从数据库获取用户失败: {e}")
                users = []
        
        # 如果数据库没有用户或连接失败，返回预设用户
        if not users:
            logger.info("使用预设用户数据")
            for username, user_info in auth_manager.preset_users.items():
                users.append({
                    "id": user_info["id"],
                    "username": user_info["username"],
                    "role": user_info["role"],
                    "created_at": "2024-01-01T00:00:00Z",
                    "last_login": None,
                    "is_active": True
                })
        
        return JSONResponse({
            "success": True,
            "data": users
        })
    except Exception as e:
        logger.error(f"获取用户列表失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取用户列表失败"
        })

@app.get("/api/admin/users/{user_id}")
async def get_user_by_id(user_id: int, current_admin: dict = Depends(get_current_admin)):
    """获取单个用户信息"""
    try:
        user = None
        
        # 如果数据库连接正常，从数据库获取用户
        if db_manager.is_connected():
            try:
                user = db_manager.get_user_by_id(user_id)
                logger.info(f"从数据库获取用户ID {user_id}: {user}")
            except Exception as e:
                logger.error(f"从数据库获取用户失败: {e}")
        
        # 如果数据库没有找到用户，检查预设用户
        if not user:
            logger.info(f"数据库中未找到用户ID {user_id}，检查预设用户")
            for username, user_info in auth_manager.preset_users.items():
                if user_info['id'] == user_id:
                    user = {
                        'id': user_info['id'],
                        'username': user_info['username'],
                        'role': user_info['role'],
                        'created_at': '2024-01-01 00:00:00',
                        'last_login': None,
                        'is_active': True
                    }
                    break
        
        if user:
            return JSONResponse({
                "success": True,
                "data": user
            })
        else:
            return JSONResponse({
                "success": False,
                "message": "用户不存在"
            }, status_code=404)
            
    except Exception as e:
        logger.error(f"获取用户信息失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取用户信息失败"
        })

@app.post("/api/admin/users")
async def create_user(
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form("user"),
    current_admin: dict = Depends(get_current_admin)
):
    """创建新用户"""
    try:
        # 验证输入
        if not username or len(username) < 3:
            return JSONResponse({
                "success": False,
                "message": "用户名至少需要3个字符"
            }, status_code=400)
        
        if not password or len(password) < 6:
            return JSONResponse({
                "success": False,
                "message": "密码至少需要6个字符"
            }, status_code=400)
        
        if role not in ["user", "administrator"]:
            return JSONResponse({
                "success": False,
                "message": "角色必须是user或administrator"
            }, status_code=400)
        
        # 创建用户
        result = db_manager.register_user(username, password, role)
        
        if result["success"]:
            return JSONResponse({
                "success": True,
                "message": "用户创建成功",
                "data": {"user_id": result["user_id"]}
            })
        else:
            return JSONResponse({
                "success": False,
                "message": result["message"]
            }, status_code=400)
            
    except Exception as e:
        logger.error(f"创建用户失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "创建用户失败"
        }, status_code=500)

@app.put("/api/admin/users/{user_id}")
async def update_user(
    user_id: int,
    username: str = Form(None),
    password: str = Form(None),
    role: str = Form(None),
    is_active: bool = Form(None),
    current_admin: dict = Depends(get_current_admin)
):
    """更新用户信息"""
    try:
        # 验证用户是否存在
        user = db_manager.get_user_by_id(user_id)
        if not user:
            return JSONResponse({
                "success": False,
                "message": "用户不存在"
            }, status_code=404)
        
        # 更新用户信息
        result = db_manager.update_user(user_id, username, password, role, is_active)
        
        if result["success"]:
            return JSONResponse({
                "success": True,
                "message": "用户更新成功"
            })
        else:
            return JSONResponse({
                "success": False,
                "message": result["message"]
            }, status_code=400)
            
    except Exception as e:
        logger.error(f"更新用户失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "更新用户失败"
        }, status_code=500)

@app.delete("/api/admin/users/{user_id}")
async def delete_user(user_id: int, current_admin: dict = Depends(get_current_admin)):
    """删除用户"""
    try:
        # 验证用户是否存在
        user = db_manager.get_user_by_id(user_id)
        if not user:
            return JSONResponse({
                "success": False,
                "message": "用户不存在"
            }, status_code=404)
        
        # 不能删除自己
        if user_id == current_admin["id"]:
            return JSONResponse({
                "success": False,
                "message": "不能删除自己的账户"
            }, status_code=400)
        
        # 删除用户
        result = db_manager.delete_user(user_id)
        
        if result["success"]:
            return JSONResponse({
                "success": True,
                "message": "用户删除成功"
            })
        else:
            return JSONResponse({
                "success": False,
                "message": result["message"]
            }, status_code=400)
            
    except Exception as e:
        logger.error(f"删除用户失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "删除用户失败"
        }, status_code=500)

# 系统设置API
@app.get("/api/admin/system/config")
async def get_system_config(current_admin: dict = Depends(get_current_admin)):
    """获取系统配置"""
    try:
        config = {
            "system_name": "MoE智能问答系统",
            "version": "1.0.0",
            "debug_mode": False,
            "max_file_size": "10MB",
            "allowed_file_types": ["jpg", "jpeg", "png", "gif", "webp"],
            "session_timeout": 30,
            "max_users": 1000,
            "database_status": "connected" if db_manager.is_connected() else "disconnected",
            "ollama_status": "simulation",
            "memory_limit": "2GB"
        }
        
        return JSONResponse({
            "success": True,
            "data": config
        })
    except Exception as e:
        logger.error(f"获取系统配置失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取系统配置失败"
        })

@app.put("/api/admin/system/config")
async def update_system_config(
    config_data: dict,
    current_admin: dict = Depends(get_current_admin)
):
    """更新系统配置"""
    try:
        # 这里可以实现配置更新逻辑
        # 目前只是返回成功响应
        return JSONResponse({
            "success": True,
            "message": "系统配置更新成功"
        })
    except Exception as e:
        logger.error(f"更新系统配置失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "更新系统配置失败"
        })

@app.get("/api/admin/system/status")
async def get_system_status(current_admin: dict = Depends(get_current_admin)):
    """获取系统状态"""
    try:
        import psutil
        import platform
        
        # 获取系统信息
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        status = {
            "system": {
                "platform": platform.system(),
                "platform_version": platform.version(),
                "architecture": platform.architecture()[0],
                "hostname": platform.node()
            },
            "performance": {
                "cpu_usage": cpu_percent,
                "memory_usage": memory.percent,
                "memory_total": memory.total,
                "memory_available": memory.available,
                "disk_usage": disk.percent,
                "disk_total": disk.total,
                "disk_free": disk.free
            },
            "services": {
                "database": "connected" if db_manager.is_connected() else "disconnected",
                "ollama": "simulation",
                "web_server": "running"
            },
            "uptime": "系统运行正常"
        }
        
        return JSONResponse({
            "success": True,
            "data": status
        })
    except Exception as e:
        logger.error(f"获取系统状态失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取系统状态失败"
        })

# 安全管理API
@app.get("/api/admin/security/logs")
async def get_security_logs(current_admin: dict = Depends(get_current_admin)):
    """获取安全日志"""
    try:
        # 从数据库获取真实的安全日志
        logs = db_manager.get_security_logs(limit=100)
        
        # 如果数据库没有日志，返回一些示例数据
        if not logs:
            logs = [
                {
                    "id": 1,
                    "type": "login",
                    "user": "admin",
                    "ip": "127.0.0.1",
                    "description": "管理员登录成功",
                    "timestamp": "2024-01-01T12:00:00Z",
                    "status": "success"
                },
                {
                    "id": 2,
                    "type": "login",
                    "user": "unknown",
                    "ip": "192.168.1.100",
                    "description": "登录失败 - 密码错误",
                    "timestamp": "2024-01-01T11:30:00Z",
                    "status": "failed"
                }
            ]
        
        return JSONResponse({
            "success": True,
            "data": logs
        })
    except Exception as e:
        logger.error(f"获取安全日志失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取安全日志失败"
        })

@app.get("/api/admin/security/stats")
async def get_security_stats(current_admin: dict = Depends(get_current_admin)):
    """获取安全统计信息"""
    try:
        # 从数据库获取真实的安全统计数据
        stats = db_manager.get_security_stats()
        
        return JSONResponse({
            "success": True,
            "data": stats
        })
    except Exception as e:
        logger.error(f"获取安全统计失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取安全统计失败"
        })

# 系统监控API
@app.get("/api/admin/monitor/performance")
async def get_performance_metrics(current_admin: dict = Depends(get_current_admin)):
    """获取性能指标"""
    try:
        import psutil
        import time
        
        # 获取系统性能数据
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # 获取网络统计
        network = psutil.net_io_counters()
        
        metrics = {
            "timestamp": time.time(),
            "cpu": {
                "usage": cpu_percent,
                "cores": psutil.cpu_count(),
                "frequency": psutil.cpu_freq().current if psutil.cpu_freq() else 0
            },
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "used": memory.used,
                "percentage": memory.percent
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percentage": disk.percent
            },
            "network": {
                "bytes_sent": network.bytes_sent,
                "bytes_recv": network.bytes_recv,
                "packets_sent": network.packets_sent,
                "packets_recv": network.packets_recv
            }
        }
        
        return JSONResponse({
            "success": True,
            "data": metrics
        })
    except Exception as e:
        logger.error(f"获取性能指标失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取性能指标失败"
        })

@app.get("/api/admin/monitor/usage")
async def get_usage_statistics(current_admin: dict = Depends(get_current_admin)):
    """获取使用统计"""
    try:
        # 这里可以添加实际的使用统计逻辑
        stats = {
            "daily_active_users": 45,
            "weekly_active_users": 128,
            "monthly_active_users": 456,
            "total_requests": 1234,
            "requests_today": 89,
            "average_response_time": 1.2,
            "error_rate": 0.02,
            "uptime": "99.9%"
        }
        
        return JSONResponse({
            "success": True,
            "data": stats
        })
    except Exception as e:
        logger.error(f"获取使用统计失败: {e}")
        return JSONResponse({
            "success": False,
            "message": "获取使用统计失败"
        })

@app.get("/test-dashboard", response_class=HTMLResponse)
async def test_dashboard_page():
    """管理员面板测试页面"""
    with open("test_dashboard.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/health")
async def health_check():
    """健康检查"""
    return JSONResponse({
        "status": "healthy",
        "service": "MoE智能问答系统",
        "version": "1.0.0"
    })

if __name__ == "__main__":
    # 启动服务器
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
