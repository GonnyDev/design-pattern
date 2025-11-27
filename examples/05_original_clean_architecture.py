# 원본 Clean Architecture 구조 예시

"""
Robert C. Martin의 원본 Clean Architecture 구조
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
from dataclasses import dataclass

# ============================================================================
# 1. Enterprise Business Rules (Entities) - 가장 내부 레이어
# ============================================================================

@dataclass
class User:
    """순수한 비즈니스 엔티티 - 어떤 프레임워크에도 의존하지 않음"""
    id: int
    name: str
    email: str

    def validate_email(self) -> bool:
        """순수한 비즈니스 룰"""
        return "@" in self.email and "." in self.email


# ============================================================================
# 2. Application Business Rules (Use Cases) - 애플리케이션 레이어
# ============================================================================

class UserRepository(ABC):
    """Use Case에서 정의하는 인터페이스"""
    @abstractmethod
    def save(self, user: User) -> User:
        pass

class UserPresenter(ABC):
    """Use Case에서 정의하는 출력 인터페이스"""
    @abstractmethod
    def present_user(self, user: User) -> None:
        pass

@dataclass
class CreateUserRequest:
    """입력 데이터 구조"""
    name: str
    email: str

class CreateUserUseCase:
    """핵심 애플리케이션 로직"""

    def __init__(self, user_repository: UserRepository, presenter: UserPresenter):
        self.user_repository = user_repository
        self.presenter = presenter

    def execute(self, request: CreateUserRequest) -> None:
        """Use Case 실행 - 반환값 없음! Presenter가 출력 처리"""

        # 1. 비즈니스 룰 적용
        user = User(id=0, name=request.name, email=request.email)

        if not user.validate_email():
            # 에러도 Presenter가 처리
            self.presenter.present_validation_error("Invalid email format")
            return

        # 2. 저장
        saved_user = self.user_repository.save(user)

        # 3. 출력은 Presenter에게 위임
        self.presenter.present_user(saved_user)


# ============================================================================
# 3. Interface Adapters - 인터페이스 어댑터 레이어
# ============================================================================

class UserController:
    """HTTP 요청을 Use Case 요청으로 변환"""

    def __init__(self, use_case: CreateUserUseCase):
        self.use_case = use_case

    def create_user(self, http_request: Dict[str, Any]) -> None:
        """HTTP 요청을 Use Case 입력으로 변환"""

        # HTTP 데이터를 Use Case 형식으로 변환
        request = CreateUserRequest(
            name=http_request.get("name", ""),
            email=http_request.get("email", "")
        )

        # Use Case 호출 (반환값 없음)
        self.use_case.execute(request)

class UserJsonPresenter(UserPresenter):
    """Use Case 출력을 JSON 형태로 변환"""

    def __init__(self):
        self.response = None

    def present_user(self, user: User) -> None:
        """성공 응답 포맷팅"""
        self.response = {
            "success": True,
            "data": {
                "id": user.id,
                "name": user.name,
                "email": user.email
            }
        }

    def present_validation_error(self, message: str) -> None:
        """에러 응답 포맷팅"""
        self.response = {
            "success": False,
            "error": message
        }

class DatabaseUserRepository(UserRepository):
    """데이터베이스 구현체"""

    def save(self, user: User) -> User:
        # 실제 데이터베이스 저장 로직
        # 여기서는 간단히 ID만 할당
        user.id = 123
        return user


# ============================================================================
# 4. Frameworks & Drivers - 프레임워크 레이어
# ============================================================================

# FastAPI Router (프레임워크 레벨)
from fastapi import APIRouter, Request

def create_router():
    """프레임워크별 라우터 설정"""
    router = APIRouter()

    # 의존성 조립 (실제로는 DI 컨테이너에서)
    repository = DatabaseUserRepository()
    presenter = UserJsonPresenter()
    use_case = CreateUserUseCase(repository, presenter)
    controller = UserController(use_case)

    @router.post("/users")
    async def create_user_endpoint(request: Request):
        """프레임워크 엔드포인트 - 단순히 Controller 호출"""
        http_data = await request.json()

        # Controller 호출
        controller.create_user(http_data)

        # Presenter에서 응답 가져오기
        return presenter.response

    return router


"""
원본 vs 현재 구조 비교
"""

class ArchitectureComparison:

    def original_structure(self):
        """
        원본 Clean Architecture:

        src/
        ├── entities/              # Enterprise Business Rules
        │   └── user.py
        ├── use_cases/            # Application Business Rules
        │   ├── create_user.py
        │   └── interfaces/       # Use Case가 정의하는 인터페이스
        │       ├── user_repository.py
        │       └── user_presenter.py
        ├── interface_adapters/   # Interface Adapters
        │   ├── controllers/
        │   │   └── user_controller.py
        │   ├── presenters/
        │   │   └── user_json_presenter.py
        │   └── gateways/
        │       └── database_user_repository.py
        └── frameworks_drivers/   # Frameworks & Drivers
            ├── web/
            │   └── fastapi_router.py
            └── database/
                └── sqlalchemy_setup.py
        """

    def current_structure(self):
        """
        현재 구조 (실용적 변형):

        src/
        ├── domain/               # Enterprise + Application Business Rules 합쳐짐
        │   ├── entities/
        │   ├── repositories/     # 인터페이스
        │   └── services/
        ├── application/          # Use Cases만
        │   └── use_cases/
        ├── infrastructure/       # Interface Adapters + Frameworks 합쳐짐
        │   ├── database/
        │   └── repositories/
        └── presentation/         # Controller + Presenter + Router 합쳐짐
            ├── api/
            ├── schemas/          # Presenter 역할
            └── dependencies/
        """

    def key_differences(self):
        """
        주요 차이점:

        1. Presenter 분리:
           - 원본: Use Case → Presenter → Controller → Framework
           - 현재: Use Case → Controller (직접 응답 반환)

        2. 의존성 방향:
           - 원본: Use Case가 인터페이스 정의, 외부에서 구현
           - 현재: Repository 인터페이스를 Domain에서 정의

        3. 응답 처리:
           - 원본: Presenter가 출력 포맷팅 전담
           - 현재: Pydantic 스키마로 자동 직렬화

        4. 라우터 위치:
           - 원본: 순수 프레임워크 레벨 (가장 외부)
           - 현재: Presentation 레이어에 포함
        """


"""
더 원본에 가까운 구조로 리팩토링한다면:
"""

class StricterCleanArchitecture:

    def use_case_with_presenter(self):
        """
        # src/application/use_cases/create_user_use_case.py

        class CreateUserOutputPort(ABC):
            @abstractmethod
            def present_success(self, user: User) -> None:
                pass

            @abstractmethod
            def present_error(self, error: str) -> None:
                pass

        class CreateUserUseCase:
            def __init__(self, repository: UserRepository, output_port: CreateUserOutputPort):
                self.repository = repository
                self.output_port = output_port

            def execute(self, request: CreateUserRequest) -> None:
                try:
                    user = User(name=request.name, email=request.email)

                    if not user.validate_email():
                        self.output_port.present_error("Invalid email")
                        return

                    saved_user = self.repository.save(user)
                    self.output_port.present_success(saved_user)

                except Exception as e:
                    self.output_port.present_error(str(e))
        """

    def presenter_implementation(self):
        """
        # src/presentation/presenters/user_presenter.py

        class FastAPIUserPresenter(CreateUserOutputPort):
            def __init__(self):
                self.response_data = None
                self.status_code = 200

            def present_success(self, user: User) -> None:
                self.response_data = UserResponse(
                    id=user.id,
                    name=user.name,
                    email=user.email
                )
                self.status_code = 201

            def present_error(self, error: str) -> None:
                self.response_data = ErrorResponse(message=error)
                self.status_code = 400
        """

    def controller_separation(self):
        """
        # src/presentation/controllers/user_controller.py

        class UserController:
            def __init__(self, use_case: CreateUserUseCase):
                self.use_case = use_case

            def create_user(self, request_data: dict, presenter: FastAPIUserPresenter):
                request = CreateUserRequest(
                    name=request_data.get("name"),
                    email=request_data.get("email")
                )

                self.use_case.execute(request)
                return presenter.response_data, presenter.status_code
        """


if __name__ == "__main__":
    print("Clean Architecture 구조 비교")
    print("1. 원본: 더 엄격한 레이어 분리")
    print("2. 현재: 실용적 변형 (FastAPI 친화적)")
    print("3. 프로젝트 요구사항에 따라 선택")