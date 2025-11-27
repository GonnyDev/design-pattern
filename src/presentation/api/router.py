"""
Central Router Manager
모든 API 라우터를 중앙에서 관리
"""

from fastapi import APIRouter
from src.presentation.api.v1 import users, health
from config.settings import get_settings

def create_api_router() -> APIRouter:
    """
    모든 API 라우터를 통합하여 반환
    """
    settings = get_settings()

    # 메인 API 라우터 생성
    api_router = APIRouter()

    # V1 API 라우터 생성
    v1_router = APIRouter()

    # V1 라우터들 등록
    v1_router.include_router(
        users.router,
        prefix="/users",
        tags=["Users"]
    )

    v1_router.include_router(
        health.router,
        prefix="/health",
        tags=["Health Check"]
    )

    # V1을 메인 API 라우터에 등록
    api_router.include_router(
        v1_router,
        prefix="/v1"
    )

    return api_router


def create_public_router() -> APIRouter:
    """
    공개 API (버전 없음) 라우터
    """
    router = APIRouter()

    @router.get("/")
    async def root():
        settings = get_settings()
        return {
            "message": f"Welcome to {settings.app_name}",
            "version": settings.app_version,
            "docs": "/docs",
            "health": "/api/v1/health"
        }

    @router.get("/ping")
    async def ping():
        return {"status": "pong"}

    return router