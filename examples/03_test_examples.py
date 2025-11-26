# Clean Architecture에서의 테스트 예시

"""
1. Domain Layer 테스트 - 순수 비즈니스 로직 테스트
"""

# tests/unit/domain/test_user_entity.py
import pytest
from datetime import datetime
from src.domain.entities.user import User, UserStatus

class TestUserEntity:
    def test_user_creation(self):
        """사용자 엔티티 생성 테스트"""
        user = User(
            id=None,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatus.ACTIVE
        )

        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.status == UserStatus.ACTIVE
        assert user.is_active() is True
        assert isinstance(user.created_at, datetime)

    def test_user_activation(self):
        """사용자 활성화 테스트"""
        user = User(
            id=1,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatus.INACTIVE
        )

        user.activate()

        assert user.status == UserStatus.ACTIVE
        assert user.is_active() is True

    def test_user_suspension(self):
        """사용자 정지 테스트"""
        user = User(
            id=1,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatus.ACTIVE
        )

        user.suspend()

        assert user.status == UserStatus.SUSPENDED
        assert user.is_active() is False


# tests/unit/domain/test_user_service.py
import pytest
from unittest.mock import AsyncMock
from src.domain.services.user_service import UserDomainService
from src.domain.entities.user import User, UserStatus

class TestUserDomainService:
    @pytest.fixture
    def mock_user_repository(self):
        return AsyncMock()

    @pytest.fixture
    def user_service(self, mock_user_repository):
        return UserDomainService(mock_user_repository)

    @pytest.mark.asyncio
    async def test_email_availability_check(self, user_service, mock_user_repository):
        """이메일 사용 가능 여부 확인 테스트"""
        # Given
        mock_user_repository.get_by_email.return_value = None

        # When
        is_available = await user_service.is_email_available("new@example.com")

        # Then
        assert is_available is True
        mock_user_repository.get_by_email.assert_called_once_with("new@example.com")

    @pytest.mark.asyncio
    async def test_email_not_available(self, user_service, mock_user_repository):
        """이미 사용중인 이메일 테스트"""
        # Given
        existing_user = User(
            id=1, email="existing@example.com", username="existing",
            full_name="Existing User", status=UserStatus.ACTIVE
        )
        mock_user_repository.get_by_email.return_value = existing_user

        # When
        is_available = await user_service.is_email_available("existing@example.com")

        # Then
        assert is_available is False

    def test_validate_user_creation_success(self, user_service):
        """사용자 생성 유효성 검사 성공 테스트"""
        # Given
        valid_user = User(
            id=None,
            email="valid@example.com",
            username="validuser",
            full_name="Valid User",
            status=UserStatus.ACTIVE
        )

        # When & Then
        assert user_service.validate_user_creation(valid_user) is True

    def test_validate_user_creation_invalid_email(self, user_service):
        """잘못된 이메일 형식 테스트"""
        # Given
        invalid_user = User(
            id=None,
            email="invalid-email",  # @ 없음
            username="user",
            full_name="User",
            status=UserStatus.ACTIVE
        )

        # When & Then
        with pytest.raises(ValueError, match="Invalid email format"):
            user_service.validate_user_creation(invalid_user)


"""
2. Application Layer 테스트 - 유스케이스 테스트
"""

# tests/unit/application/test_user_use_cases.py
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.application.use_cases.user_use_cases import UserUseCases, CreateUserCommand
from src.domain.entities.user import User, UserStatus

class TestUserUseCases:
    @pytest.fixture
    def mock_user_repository(self):
        return AsyncMock()

    @pytest.fixture
    def mock_user_domain_service(self):
        return AsyncMock()

    @pytest.fixture
    def mock_unit_of_work(self):
        uow = AsyncMock()
        uow.__aenter__ = AsyncMock(return_value=uow)
        uow.__aexit__ = AsyncMock(return_value=None)
        return uow

    @pytest.fixture
    def user_use_cases(self, mock_user_repository, mock_user_domain_service, mock_unit_of_work):
        return UserUseCases(mock_user_repository, mock_user_domain_service, mock_unit_of_work)

    @pytest.mark.asyncio
    async def test_create_user_success(self, user_use_cases, mock_user_repository, mock_user_domain_service, mock_unit_of_work):
        """사용자 생성 성공 테스트"""
        # Given
        command = CreateUserCommand(
            email="test@example.com",
            username="testuser",
            full_name="Test User"
        )

        mock_user_domain_service.is_email_available.return_value = True
        mock_user_domain_service.is_username_available.return_value = True
        mock_user_domain_service.validate_user_creation.return_value = True

        created_user = User(
            id=1,
            email=command.email,
            username=command.username,
            full_name=command.full_name,
            status=UserStatus.ACTIVE
        )
        mock_user_repository.create.return_value = created_user

        # When
        result = await user_use_cases.create_user(command)

        # Then
        assert result.id == 1
        assert result.email == command.email
        mock_user_domain_service.is_email_available.assert_called_once_with(command.email)
        mock_user_domain_service.is_username_available.assert_called_once_with(command.username)
        mock_user_repository.create.assert_called_once()
        mock_unit_of_work.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_user_email_already_exists(self, user_use_cases, mock_user_domain_service):
        """이미 존재하는 이메일로 사용자 생성 시도 테스트"""
        # Given
        command = CreateUserCommand(
            email="existing@example.com",
            username="testuser",
            full_name="Test User"
        )

        mock_user_domain_service.is_email_available.return_value = False

        # When & Then
        with pytest.raises(ValueError, match="Email is already in use"):
            await user_use_cases.create_user(command)

    @pytest.mark.asyncio
    async def test_get_user_by_id_found(self, user_use_cases, mock_user_repository):
        """사용자 ID로 조회 성공 테스트"""
        # Given
        user_id = 1
        expected_user = User(
            id=user_id,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatus.ACTIVE
        )
        mock_user_repository.get_by_id.return_value = expected_user

        # When
        result = await user_use_cases.get_user_by_id(user_id)

        # Then
        assert result == expected_user
        mock_user_repository.get_by_id.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found(self, user_use_cases, mock_user_repository):
        """존재하지 않는 사용자 ID로 조회 테스트"""
        # Given
        user_id = 999
        mock_user_repository.get_by_id.return_value = None

        # When
        result = await user_use_cases.get_user_by_id(user_id)

        # Then
        assert result is None
        mock_user_repository.get_by_id.assert_called_once_with(user_id)


"""
3. Infrastructure Layer 테스트 - 리포지토리 구현체 테스트
"""

# tests/integration/infrastructure/test_user_repository_impl.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from src.infrastructure.database.connection import Base
from src.infrastructure.database.models import UserModel, UserStatusEnum
from src.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from src.domain.entities.user import User, UserStatus

class TestUserRepositoryImpl:
    @pytest.fixture
    async def db_session(self):
        """테스트용 인메모리 데이터베이스 세션"""
        engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=True)

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        async_session = async_sessionmaker(engine, class_=AsyncSession)

        async with async_session() as session:
            yield session

        await engine.dispose()

    @pytest.fixture
    def user_repository(self, db_session):
        return UserRepositoryImpl(db_session)

    @pytest.mark.asyncio
    async def test_create_user(self, user_repository, db_session):
        """사용자 생성 테스트"""
        # Given
        user = User(
            id=None,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatus.ACTIVE
        )

        # When
        created_user = await user_repository.create(user)
        await db_session.commit()

        # Then
        assert created_user.id is not None
        assert created_user.email == "test@example.com"
        assert created_user.username == "testuser"

    @pytest.mark.asyncio
    async def test_get_by_id(self, user_repository, db_session):
        """ID로 사용자 조회 테스트"""
        # Given - DB에 사용자 직접 생성
        user_model = UserModel(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatusEnum.ACTIVE
        )
        db_session.add(user_model)
        await db_session.commit()
        await db_session.refresh(user_model)

        # When
        found_user = await user_repository.get_by_id(user_model.id)

        # Then
        assert found_user is not None
        assert found_user.id == user_model.id
        assert found_user.email == "test@example.com"

    @pytest.mark.asyncio
    async def test_get_by_email(self, user_repository, db_session):
        """이메일로 사용자 조회 테스트"""
        # Given
        user_model = UserModel(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatusEnum.ACTIVE
        )
        db_session.add(user_model)
        await db_session.commit()

        # When
        found_user = await user_repository.get_by_email("test@example.com")

        # Then
        assert found_user is not None
        assert found_user.email == "test@example.com"


"""
4. Presentation Layer 테스트 - API 엔드포인트 테스트
"""

# tests/integration/presentation/test_user_router.py
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from src.main import create_app
from src.domain.entities.user import User, UserStatus

class TestUserRouter:
    @pytest.fixture
    def app(self):
        return create_app()

    @pytest.mark.asyncio
    async def test_create_user_success(self, app):
        """사용자 생성 API 테스트"""
        # Given
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User"
        }

        created_user = User(
            id=1,
            email=user_data["email"],
            username=user_data["username"],
            full_name=user_data["full_name"],
            status=UserStatus.ACTIVE
        )

        # Mock the use case
        with patch('src.presentation.dependencies.dependencies.get_user_use_cases') as mock_get_use_cases:
            mock_use_cases = AsyncMock()
            mock_use_cases.create_user.return_value = created_user
            mock_get_use_cases.return_value = mock_use_cases

            async with AsyncClient(app=app, base_url="http://test") as client:
                # When
                response = await client.post("/api/v1/users", json=user_data)

                # Then
                assert response.status_code == 201
                response_data = response.json()
                assert response_data["id"] == 1
                assert response_data["email"] == user_data["email"]
                assert response_data["username"] == user_data["username"]

    @pytest.mark.asyncio
    async def test_create_user_invalid_email(self, app):
        """잘못된 이메일 형식으로 사용자 생성 테스트"""
        # Given
        invalid_user_data = {
            "email": "invalid-email",  # 잘못된 형식
            "username": "testuser",
            "full_name": "Test User"
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            # When
            response = await client.post("/api/v1/users", json=invalid_user_data)

            # Then
            assert response.status_code == 422  # Validation Error

    @pytest.mark.asyncio
    async def test_get_user_success(self, app):
        """사용자 조회 API 테스트"""
        # Given
        user_id = 1
        user = User(
            id=user_id,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            status=UserStatus.ACTIVE
        )

        with patch('src.presentation.dependencies.dependencies.get_user_use_cases') as mock_get_use_cases:
            mock_use_cases = AsyncMock()
            mock_use_cases.get_user_by_id.return_value = user
            mock_get_use_cases.return_value = mock_use_cases

            async with AsyncClient(app=app, base_url="http://test") as client:
                # When
                response = await client.get(f"/api/v1/users/{user_id}")

                # Then
                assert response.status_code == 200
                response_data = response.json()
                assert response_data["id"] == user_id
                assert response_data["email"] == "test@example.com"

    @pytest.mark.asyncio
    async def test_get_user_not_found(self, app):
        """존재하지 않는 사용자 조회 테스트"""
        # Given
        user_id = 999

        with patch('src.presentation.dependencies.dependencies.get_user_use_cases') as mock_get_use_cases:
            mock_use_cases = AsyncMock()
            mock_use_cases.get_user_by_id.return_value = None
            mock_get_use_cases.return_value = mock_use_cases

            async with AsyncClient(app=app, base_url="http://test") as client:
                # When
                response = await client.get(f"/api/v1/users/{user_id}")

                # Then
                assert response.status_code == 404


"""
5. 테스트 실행을 위한 conftest.py
"""

# tests/conftest.py
import pytest
import asyncio
from typing import Generator

@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


"""
테스트 실행 방법:

1. 모든 테스트 실행:
pytest

2. 특정 레이어만 테스트:
pytest tests/unit/domain/  # Domain layer tests
pytest tests/unit/application/  # Application layer tests
pytest tests/integration/  # Integration tests

3. 커버리지와 함께 실행:
pytest --cov=src --cov-report=html

4. 특정 테스트만 실행:
pytest tests/unit/domain/test_user_entity.py::TestUserEntity::test_user_creation

5. 병렬 실행 (pytest-xdist 설치 후):
pytest -n auto
"""