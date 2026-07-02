from fastapi import FastAPI

from app.config import settings
from app.api.routes.health import router as health_router
from fastapi.middleware.cors import CORSMiddleware

# 创建 FastAPI 应用实例，并设置标题和调试模式
app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
)

# 添加 CORS 中间件，允许所有来源的跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有 headers
)

# 注册健康检查的路由，前缀为 "/api/v1"，归为 "system" 标签
app.include_router(health_router, prefix="/api/v1", tags=["system"])

# 根路由，返回 API 的欢迎信息和文档地址
@app.get("/")
def root():
    return {
        "message": "Agentic RAG API",  # 欢迎信息
        "docs": "/docs"                # 文档地址
    }