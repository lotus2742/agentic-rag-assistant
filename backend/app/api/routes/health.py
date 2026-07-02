from fastapi import APIRouter

# 创建一个路由器实例，用于健康检查相关的 API 路由
router = APIRouter()

@router.get("/health")
def health_check():
    """
    健康检查接口
    返回应用及其关键依赖（如大模型服务和向量数据库）的连接状态。
    当前仅为模拟值，后续计划在 W1 Day04 (Chroma) / W2 (LLM) 实现真实检查。
    """
    return {
        "status": "ok",                # 应用本身状态
        "llm_connected": False,        # 大模型（LLM）连接状态，当前为模拟值
        "vector_db_connected": False,  # 向量数据库连接状态，当前为模拟值
    }