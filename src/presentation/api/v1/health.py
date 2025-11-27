"""
Health Check API Routes - V1
시스템 상태 확인 API
"""

from fastapi import APIRouter, Depends
from datetime import datetime
from src.presentation.dependencies.dependencies import get_database_connection

router = APIRouter()


@router.get("/", summary="Basic Health Check")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Clean Architecture FastAPI"
    }


@router.get("/detailed", summary="Detailed Health Check")
async def detailed_health_check():
    """
    Detailed health check with system information
    """
    db_connection = get_database_connection()

    health_info = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Clean Architecture FastAPI",
        "version": "1.0.0",
        "checks": {
            "database": "healthy",  # 실제로는 DB 연결 테스트
            "memory": "healthy",    # 메모리 사용량 체크
            "disk": "healthy"       # 디스크 사용량 체크
        }
    }

    # 실제 구현에서는 각 컴포넌트의 실제 상태를 체크
    try:
        # 예시: DB 연결 테스트
        # await db_connection.test_connection()
        pass
    except Exception:
        health_info["checks"]["database"] = "unhealthy"
        health_info["status"] = "degraded"

    return health_info


@router.get("/readiness", summary="Readiness Check")
async def readiness_check():
    """
    Kubernetes readiness probe endpoint
    서비스가 요청을 받을 준비가 되었는지 확인
    """
    return {"ready": True}


@router.get("/liveness", summary="Liveness Check")
async def liveness_check():
    """
    Kubernetes liveness probe endpoint
    서비스가 살아있는지 확인
    """
    return {"alive": True}