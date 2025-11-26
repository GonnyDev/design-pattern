# Clean Architecture 활용 시나리오별 예시

"""
시나리오 1: E-commerce 플랫폼 개발
"""

class ECommerceScenario:
    """
    전자상거래 플랫폼에 Clean Architecture 적용 예시

    주요 엔티티:
    - User (고객/판매자)
    - Product (상품)
    - Order (주문)
    - Payment (결제)
    - Inventory (재고)
    - Category (카테고리)

    주요 유스케이스:
    - 상품 등록/조회/수정
    - 장바구니 관리
    - 주문 처리
    - 결제 처리
    - 재고 관리
    """

    def domain_layer_structure(self):
        """
        Domain Layer 구조:

        src/domain/
        ├── entities/
        │   ├── user.py
        │   ├── product.py
        │   ├── order.py
        │   ├── payment.py
        │   └── inventory.py
        ├── repositories/
        │   ├── user_repository.py
        │   ├── product_repository.py
        │   ├── order_repository.py
        │   └── payment_repository.py
        ├── services/
        │   ├── order_service.py
        │   ├── payment_service.py
        │   └── inventory_service.py
        └── events/
            ├── order_events.py
            └── payment_events.py
        """

    def application_layer_structure(self):
        """
        Application Layer 구조:

        src/application/
        ├── use_cases/
        │   ├── product_use_cases.py
        │   ├── order_use_cases.py
        │   ├── cart_use_cases.py
        │   └── payment_use_cases.py
        ├── interfaces/
        │   ├── unit_of_work.py
        │   ├── email_service.py
        │   └── payment_gateway.py
        └── dto/
            ├── order_dto.py
            └── product_dto.py
        """

    def infrastructure_layer_structure(self):
        """
        Infrastructure Layer 구조:

        src/infrastructure/
        ├── database/
        │   ├── models/
        │   │   ├── user_model.py
        │   │   ├── product_model.py
        │   │   └── order_model.py
        │   └── migrations/
        ├── repositories/
        │   ├── user_repository_impl.py
        │   ├── product_repository_impl.py
        │   └── order_repository_impl.py
        ├── external_services/
        │   ├── stripe_payment_service.py
        │   ├── sendgrid_email_service.py
        │   └── aws_s3_storage.py
        └── cache/
            └── redis_cache.py
        """


"""
시나리오 2: 콘텐츠 관리 시스템 (CMS)
"""

class CMSScenario:
    """
    콘텐츠 관리 시스템에 Clean Architecture 적용

    주요 엔티티:
    - User (작성자/관리자)
    - Article (기사)
    - Category (카테고리)
    - Comment (댓글)
    - Media (미디어 파일)
    - Tag (태그)

    특징:
    - 컨텐츠 워크플로우 (초안 → 검토 → 발행)
    - 권한 관리
    - SEO 최적화
    - 다국어 지원
    """

    def workflow_example(self):
        """
        Article 워크플로우 예시:

        # Domain Layer
        class ArticleStatus(Enum):
            DRAFT = "draft"
            REVIEW = "review"
            PUBLISHED = "published"
            ARCHIVED = "archived"

        @dataclass
        class Article:
            def submit_for_review(self):
                if self.status != ArticleStatus.DRAFT:
                    raise ValueError("Only drafts can be submitted for review")
                self.status = ArticleStatus.REVIEW

            def publish(self):
                if self.status != ArticleStatus.REVIEW:
                    raise ValueError("Only reviewed articles can be published")
                self.status = ArticleStatus.PUBLISHED
                self.published_at = datetime.utcnow()

        # Application Layer
        class ArticleUseCases:
            async def publish_article(self, article_id: int, publisher_id: int):
                # 권한 확인
                # 워크플로우 실행
                # 이벤트 발행 (SEO 인덱싱, 캐시 무효화 등)
        """


"""
시나리오 3: IoT 플랫폼
"""

class IoTPlatformScenario:
    """
    IoT 디바이스 관리 플랫폼

    주요 엔티티:
    - Device (디바이스)
    - Sensor (센서)
    - SensorReading (센서 데이터)
    - Alert (알림)
    - Dashboard (대시보드)

    특징:
    - 실시간 데이터 처리
    - 대용량 시계열 데이터
    - 알림 시스템
    - 디바이스 상태 모니터링
    """

    def realtime_processing_example(self):
        """
        실시간 센서 데이터 처리:

        # Domain Layer
        @dataclass
        class SensorReading:
            device_id: str
            sensor_type: str
            value: float
            timestamp: datetime

            def is_abnormal(self, threshold: float) -> bool:
                return abs(self.value) > threshold

        class AlertService:
            def should_create_alert(self, reading: SensorReading) -> bool:
                # 비즈니스 규칙: 연속 3회 임계값 초과 시 알림
                pass

        # Application Layer
        class SensorDataUseCases:
            async def process_sensor_data(self, reading: SensorReading):
                # 1. 데이터 유효성 검사
                # 2. 임계값 확인
                # 3. 알림 필요 시 생성
                # 4. 실시간 대시보드 업데이트
                pass
        """


"""
시나리오 4: 금융 거래 시스템
"""

class FinancialSystemScenario:
    """
    금융 거래 시스템

    주요 엔티티:
    - Account (계좌)
    - Transaction (거래)
    - User (사용자)
    - AuditLog (감사로그)

    특징:
    - ACID 트랜잭션
    - 이중 기입
    - 감사 로그
    - 규정 준수
    """

    def transaction_example(self):
        """
        안전한 송금 처리:

        # Domain Layer
        @dataclass
        class Account:
            def withdraw(self, amount: Decimal):
                if self.balance < amount:
                    raise InsufficientFundsError()
                self.balance -= amount

            def deposit(self, amount: Decimal):
                if amount <= 0:
                    raise InvalidAmountError()
                self.balance += amount

        class TransferService:
            def validate_transfer(self, from_account: Account, to_account: Account, amount: Decimal):
                # 비즈니스 규칙 검증
                pass

        # Application Layer
        class TransferUseCases:
            async def transfer_money(self, from_account_id: str, to_account_id: str, amount: Decimal):
                async with self.unit_of_work:
                    from_account = await self.account_repo.get_by_id(from_account_id)
                    to_account = await self.account_repo.get_by_id(to_account_id)

                    # 비즈니스 규칙 검증
                    self.transfer_service.validate_transfer(from_account, to_account, amount)

                    # 거래 실행
                    from_account.withdraw(amount)
                    to_account.deposit(amount)

                    # 거래 기록 생성
                    transaction = Transaction(...)

                    # 저장
                    await self.account_repo.update(from_account)
                    await self.account_repo.update(to_account)
                    await self.transaction_repo.create(transaction)

                    await self.unit_of_work.commit()
        """


"""
실제 프로젝트 개발 단계별 가이드
"""

class DevelopmentPhases:
    """
    Clean Architecture 프로젝트 개발 단계
    """

    def phase_1_domain_modeling(self):
        """
        1단계: 도메인 모델링

        1. 비즈니스 요구사항 분석
        2. 핵심 엔티티 식별
        3. 엔티티 간 관계 정의
        4. 비즈니스 규칙 추출
        5. 도메인 서비스 설계

        도구:
        - Event Storming
        - Domain Modeling Workshop
        - Use Case 분석
        """

    def phase_2_application_design(self):
        """
        2단계: 애플리케이션 설계

        1. Use Case 정의
        2. Command/Query 분리
        3. 인터페이스 정의
        4. 플로우 설계

        산출물:
        - Use Case 명세서
        - 인터페이스 정의
        - 시퀀스 다이어그램
        """

    def phase_3_infrastructure_setup(self):
        """
        3단계: 인프라 설정

        1. 데이터베이스 설계
        2. 외부 서비스 연동 설계
        3. 캐시 전략
        4. 메시징 시스템 설계

        고려사항:
        - 성능 요구사항
        - 확장성
        - 보안
        - 모니터링
        """

    def phase_4_implementation(self):
        """
        4단계: 구현

        1. Domain Layer부터 시작
        2. 단위 테스트 작성
        3. Application Layer 구현
        4. Infrastructure Layer 구현
        5. Presentation Layer 구현

        원칙:
        - TDD (Test Driven Development)
        - 의존성 방향 준수
        - 인터페이스 우선 설계
        """

    def phase_5_testing_deployment(self):
        """
        5단계: 테스트 및 배포

        1. 통합 테스트
        2. E2E 테스트
        3. 성능 테스트
        4. 보안 테스트
        5. 배포 파이프라인 구축

        도구:
        - pytest (단위/통합 테스트)
        - locust (성능 테스트)
        - Docker (컨테이너화)
        - CI/CD 파이프라인
        """


"""
실제 사용 팁
"""

class PracticalTips:
    """
    실제 개발 시 유용한 팁들
    """

    def tip_1_start_simple(self):
        """
        팁 1: 간단하게 시작하기

        - 처음부터 완벽한 아키텍처를 만들려 하지 마세요
        - 핵심 엔티티 1-2개부터 시작
        - 점진적으로 확장
        - 리팩토링을 두려워하지 마세요
        """

    def tip_2_test_first(self):
        """
        팁 2: 테스트 우선 개발

        - Domain Layer부터 테스트 작성
        - Mock을 활용한 단위 테스트
        - 비즈니스 로직에 집중
        - 커버리지보다 의미있는 테스트
        """

    def tip_3_dependency_management(self):
        """
        팁 3: 의존성 관리

        - 의존성 주입 컨테이너 활용
        - 인터페이스 기반 설계
        - 순환 의존성 주의
        - 레이어 간 의존성 방향 준수
        """

    def tip_4_error_handling(self):
        """
        팁 4: 에러 처리

        - 도메인 예외 정의
        - 레이어별 적절한 에러 처리
        - 사용자 친화적 에러 메시지
        - 로깅 및 모니터링
        """

    def tip_5_performance_considerations(self):
        """
        팁 5: 성능 고려사항

        - 필요한 곳에만 캐싱 적용
        - N+1 문제 주의
        - 적절한 인덱싱
        - 비동기 처리 활용
        """


"""
마이그레이션 전략
"""

class MigrationStrategy:
    """
    기존 프로젝트를 Clean Architecture로 마이그레이션
    """

    def strangler_fig_pattern(self):
        """
        Strangler Fig 패턴

        1. 새로운 기능은 Clean Architecture로 개발
        2. 기존 기능을 점진적으로 리팩토링
        3. 레거시 코드와 새 코드 공존
        4. 단계적 마이그레이션
        """

    def branch_by_abstraction(self):
        """
        Branch by Abstraction

        1. 기존 코드에 추상화 레이어 도입
        2. 새로운 구현체 개발
        3. Feature Toggle로 전환
        4. 기존 구현체 제거
        """


if __name__ == "__main__":
    print("Clean Architecture 활용 가이드")
    print("1. 비즈니스 요구사항에 맞는 시나리오 선택")
    print("2. 단계별 개발 진행")
    print("3. 실제 팁 활용")
    print("4. 필요시 마이그레이션 전략 적용")