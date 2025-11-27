# 고급 라우터 구조 및 확장 예시

"""
향후 프로젝트가 커질 때의 라우터 구조 예시
"""

class AdvancedRouterStructure:
    """
    확장된 라우터 구조 예시
    """

    def directory_structure(self):
        """
        확장된 디렉토리 구조:

        src/presentation/api/
        ├── router.py                    # 메인 라우터 관리자
        ├── middleware/                  # 커스텀 미들웨어
        │   ├── __init__.py
        │   ├── auth_middleware.py
        │   ├── logging_middleware.py
        │   └── rate_limit_middleware.py
        ├── v1/                         # API V1
        │   ├── __init__.py
        │   ├── users.py
        │   ├── products.py
        │   ├── orders.py
        │   ├── payments.py
        │   └── health.py
        ├── v2/                         # API V2 (breaking changes)
        │   ├── __init__.py
        │   ├── users.py                # 새로운 user API
        │   └── analytics.py            # 새로운 기능
        ├── admin/                      # 관리자 전용 API
        │   ├── __init__.py
        │   ├── system.py
        │   └── users.py
        ├── webhooks/                   # 웹훅 엔드포인트
        │   ├── __init__.py
        │   ├── payment_webhooks.py
        │   └── notification_webhooks.py
        └── docs/                       # 커스텀 문서화
            ├── __init__.py
            └── custom_openapi.py
        """

    def advanced_router_manager(self):
        """
        # src/presentation/api/router.py (고급 버전)

        from fastapi import APIRouter, Depends
        from fastapi.security import HTTPBearer
        from src.presentation.api.v1 import users as v1_users, products as v1_products
        from src.presentation.api.v2 import users as v2_users, analytics as v2_analytics
        from src.presentation.api.admin import system as admin_system
        from src.presentation.api.webhooks import payment_webhooks

        def create_api_router() -> APIRouter:
            api_router = APIRouter()

            # V1 API
            v1_router = APIRouter(prefix="/v1", tags=["V1"])
            v1_router.include_router(v1_users.router, prefix="/users", tags=["Users V1"])
            v1_router.include_router(v1_products.router, prefix="/products", tags=["Products V1"])

            # V2 API
            v2_router = APIRouter(prefix="/v2", tags=["V2"])
            v2_router.include_router(v2_users.router, prefix="/users", tags=["Users V2"])
            v2_router.include_router(v2_analytics.router, prefix="/analytics", tags=["Analytics"])

            # Admin API (인증 필요)
            admin_router = APIRouter(
                prefix="/admin",
                tags=["Admin"],
                dependencies=[Depends(get_admin_user)]  # 관리자 권한 체크
            )
            admin_router.include_router(admin_system.router, prefix="/system")

            # Webhooks (특별 처리)
            webhook_router = APIRouter(prefix="/webhooks", tags=["Webhooks"])
            webhook_router.include_router(payment_webhooks.router, prefix="/payments")

            # 모든 라우터 등록
            api_router.include_router(v1_router)
            api_router.include_router(v2_router)
            api_router.include_router(admin_router)
            api_router.include_router(webhook_router)

            return api_router
        """

    def api_versioning_example(self):
        """
        # API 버저닝 전략 예시

        # V1 - 기존 API (deprecated)
        # src/presentation/api/v1/users.py
        @router.get("/{user_id}", deprecated=True)
        async def get_user_v1(user_id: int):
            # 기존 로직
            pass

        # V2 - 새로운 API
        # src/presentation/api/v2/users.py
        from pydantic import BaseModel

        class UserResponseV2(BaseModel):
            id: int
            email: str
            profile: dict  # 확장된 프로필 정보
            preferences: dict  # 새로 추가된 설정

        @router.get("/{user_id}")
        async def get_user_v2(user_id: int) -> UserResponseV2:
            # 새로운 로직
            pass
        """

    def middleware_integration(self):
        """
        # 미들웨어 통합 예시

        # src/presentation/api/middleware/auth_middleware.py
        from fastapi import Request, HTTPException
        from fastapi.security import HTTPBearer
        import jwt

        class AuthMiddleware:
            def __init__(self, secret_key: str):
                self.secret_key = secret_key
                self.security = HTTPBearer()

            async def __call__(self, request: Request, call_next):
                if request.url.path.startswith("/api/admin"):
                    # 관리자 API는 인증 필수
                    token = await self.security(request)
                    if not self.validate_admin_token(token.credentials):
                        raise HTTPException(401, "Admin access required")

                response = await call_next(request)
                return response

        # main.py에서 적용
        from src.presentation.api.middleware.auth_middleware import AuthMiddleware

        app.add_middleware(AuthMiddleware, secret_key=settings.secret_key)
        """

    def domain_based_routing(self):
        """
        도메인별 라우터 분리 (대규모 프로젝트용):

        src/presentation/api/
        ├── domains/
        │   ├── user_management/        # 사용자 관리 도메인
        │   │   ├── v1/
        │   │   │   ├── users.py
        │   │   │   ├── profiles.py
        │   │   │   └── preferences.py
        │   │   └── v2/
        │   ├── e_commerce/            # 전자상거래 도메인
        │   │   ├── v1/
        │   │   │   ├── products.py
        │   │   │   ├── orders.py
        │   │   │   └── payments.py
        │   │   └── v2/
        │   ├── analytics/             # 분석 도메인
        │   │   └── v1/
        │   │       ├── reports.py
        │   │       └── metrics.py
        │   └── notifications/         # 알림 도메인
        │       └── v1/
        │           ├── emails.py
        │           └── push.py
        └── router.py
        """


class RouterBestPractices:
    """
    라우터 설계 모범 사례
    """

    def naming_conventions(self):
        """
        네이밍 컨벤션:

        1. 파일명: 단수형 사용 (users.py, products.py)
        2. 엔드포인트: RESTful 원칙 따르기
           - GET /api/v1/users (목록)
           - GET /api/v1/users/{id} (단일 조회)
           - POST /api/v1/users (생성)
           - PUT /api/v1/users/{id} (전체 수정)
           - PATCH /api/v1/users/{id} (부분 수정)
           - DELETE /api/v1/users/{id} (삭제)
        3. 태그: 명확하고 일관성 있게
        """

    def error_handling(self):
        """
        라우터 레벨 에러 처리:

        # src/presentation/api/common/error_handlers.py
        from fastapi import Request, HTTPException
        from fastapi.responses import JSONResponse

        async def validation_exception_handler(request: Request, exc: ValidationError):
            return JSONResponse(
                status_code=422,
                content={
                    "error": "Validation Error",
                    "details": exc.errors(),
                    "path": request.url.path
                }
            )

        # 각 라우터에서 공통 에러 처리 적용
        router.add_exception_handler(ValidationError, validation_exception_handler)
        """

    def dependency_optimization(self):
        """
        의존성 최적화:

        # 공통 의존성 모듈
        # src/presentation/api/common/dependencies.py
        from fastapi import Depends

        # 캐시된 의존성 (한 번만 실행)
        @lru_cache()
        def get_cached_settings():
            return Settings()

        # 라우터별 의존성
        def get_user_dependencies():
            return [
                Depends(get_current_user),
                Depends(get_user_permissions)
            ]

        # 라우터에서 사용
        @router.get("/", dependencies=get_user_dependencies())
        async def protected_endpoint():
            pass
        """

    def testing_strategies(self):
        """
        라우터 테스트 전략:

        # tests/presentation/api/v1/test_users.py
        import pytest
        from httpx import AsyncClient
        from unittest.mock import patch

        class TestUsersRouter:
            @pytest.mark.asyncio
            async def test_create_user(self, client: AsyncClient):
                # 모든 의존성 모킹
                with patch('src.presentation.dependencies.get_user_use_cases') as mock:
                    mock_use_cases = Mock()
                    mock_use_cases.create_user.return_value = sample_user
                    mock.return_value = mock_use_cases

                    response = await client.post("/api/v1/users", json=user_data)
                    assert response.status_code == 201
        """


if __name__ == "__main__":
    print("Advanced Router Structure Examples")
    print("1. 중앙 집중식 라우터 관리")
    print("2. API 버저닝")
    print("3. 도메인별 분리")
    print("4. 미들웨어 통합")
    print("5. 모범 사례")