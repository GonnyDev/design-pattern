# 실제 비즈니스 로직 확장 예시들

"""
1. 이메일 서비스 통합 예시
"""

# src/infrastructure/external_services/email_service.py
from abc import ABC, abstractmethod
from typing import List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class EmailService(ABC):
    @abstractmethod
    async def send_email(self, to: str, subject: str, body: str) -> bool:
        pass

class SMTPEmailService(EmailService):
    def __init__(self, smtp_host: str, smtp_port: int, username: str, password: str):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password

    async def send_email(self, to: str, subject: str, body: str) -> bool:
        try:
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = to
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Email send failed: {e}")
            return False


# src/application/use_cases/notification_use_cases.py
from src.infrastructure.external_services.email_service import EmailService
from src.domain.entities.user import User

class NotificationUseCases:
    def __init__(self, email_service: EmailService):
        self.email_service = email_service

    async def send_welcome_email(self, user: User) -> bool:
        """신규 사용자 환영 이메일 발송"""
        subject = f"Welcome to our platform, {user.full_name}!"
        body = f"""
        <h1>Welcome {user.full_name}!</h1>
        <p>Thank you for joining our platform.</p>
        <p>Your username: {user.username}</p>
        """
        return await self.email_service.send_email(user.email, subject, body)


"""
2. 캐싱 레이어 추가 예시
"""

# src/infrastructure/cache/cache_service.py
from abc import ABC, abstractmethod
from typing import Any, Optional
import json
import redis.asyncio as redis

class CacheService(ABC):
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        pass

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        pass

    @abstractmethod
    async def delete(self, key: str) -> bool:
        pass

class RedisCacheService(CacheService):
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)

    async def get(self, key: str) -> Optional[Any]:
        try:
            value = await self.redis.get(key)
            return json.loads(value) if value else None
        except Exception:
            return None

    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        try:
            await self.redis.set(key, json.dumps(value), ex=ttl)
            return True
        except Exception:
            return False


# src/application/use_cases/cached_user_use_cases.py
from src.application.use_cases.user_use_cases import UserUseCases
from src.infrastructure.cache.cache_service import CacheService

class CachedUserUseCases(UserUseCases):
    """캐싱이 적용된 User Use Cases"""

    def __init__(self, *args, cache_service: CacheService, **kwargs):
        super().__init__(*args, **kwargs)
        self.cache_service = cache_service

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        # 캐시에서 먼저 찾기
        cache_key = f"user:{user_id}"
        cached_user = await self.cache_service.get(cache_key)

        if cached_user:
            return User(**cached_user)

        # 캐시에 없으면 DB에서 조회
        user = await super().get_user_by_id(user_id)
        if user:
            # 캐시에 저장 (1시간)
            user_dict = {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "status": user.status.value,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat()
            }
            await self.cache_service.set(cache_key, user_dict, ttl=3600)

        return user


"""
3. 이벤트 기반 아키텍처 예시
"""

# src/domain/events/user_events.py
from dataclasses import dataclass
from datetime import datetime
from src.domain.entities.user import User

@dataclass
class DomainEvent:
    occurred_at: datetime
    event_type: str

@dataclass
class UserCreatedEvent(DomainEvent):
    user: User

    def __init__(self, user: User):
        self.user = user
        self.occurred_at = datetime.utcnow()
        self.event_type = "user_created"

@dataclass
class UserActivatedEvent(DomainEvent):
    user_id: int
    previous_status: str

    def __init__(self, user_id: int, previous_status: str):
        self.user_id = user_id
        self.previous_status = previous_status
        self.occurred_at = datetime.utcnow()
        self.event_type = "user_activated"


# src/application/interfaces/event_publisher.py
from abc import ABC, abstractmethod
from src.domain.events.user_events import DomainEvent

class EventPublisher(ABC):
    @abstractmethod
    async def publish(self, event: DomainEvent) -> bool:
        pass


# src/application/use_cases/event_driven_user_use_cases.py
from src.application.use_cases.user_use_cases import UserUseCases, CreateUserCommand
from src.application.interfaces.event_publisher import EventPublisher
from src.domain.events.user_events import UserCreatedEvent, UserActivatedEvent

class EventDrivenUserUseCases(UserUseCases):
    """이벤트를 발행하는 User Use Cases"""

    def __init__(self, *args, event_publisher: EventPublisher, **kwargs):
        super().__init__(*args, **kwargs)
        self.event_publisher = event_publisher

    async def create_user(self, command: CreateUserCommand) -> User:
        # 기본 사용자 생성 로직 실행
        user = await super().create_user(command)

        # 이벤트 발행
        event = UserCreatedEvent(user)
        await self.event_publisher.publish(event)

        return user

    async def activate_user(self, user_id: int) -> User:
        # 기존 상태 조회
        existing_user = await self.user_repository.get_by_id(user_id)
        previous_status = existing_user.status.value if existing_user else None

        # 기본 활성화 로직 실행
        user = await super().activate_user(user_id)

        # 이벤트 발행
        if previous_status:
            event = UserActivatedEvent(user_id, previous_status)
            await self.event_publisher.publish(event)

        return user


"""
4. 복잡한 비즈니스 규칙 예시: 주문 시스템
"""

# src/domain/entities/order.py
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum

class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

@dataclass
class OrderItem:
    product_id: int
    quantity: int
    unit_price: Decimal
    total_price: Decimal

@dataclass
class Order:
    id: Optional[int]
    user_id: int
    items: List[OrderItem]
    total_amount: Decimal
    status: OrderStatus
    shipping_address: str
    created_at: Optional[datetime] = None

    def calculate_total(self) -> Decimal:
        """주문 총액 계산"""
        return sum(item.total_price for item in self.items)

    def can_be_cancelled(self) -> bool:
        """주문 취소 가능 여부"""
        return self.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]

    def add_item(self, item: OrderItem):
        """주문 항목 추가"""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Cannot modify confirmed order")

        self.items.append(item)
        self.total_amount = self.calculate_total()


# src/domain/services/order_service.py
from typing import List
from src.domain.entities.order import Order, OrderItem
from src.domain.entities.product import Product
from src.domain.repositories.product_repository import ProductRepository

class OrderDomainService:
    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    async def validate_order_items(self, items: List[OrderItem]) -> List[str]:
        """주문 항목 유효성 검사"""
        errors = []

        for item in items:
            product = await self.product_repository.get_by_id(item.product_id)
            if not product:
                errors.append(f"Product {item.product_id} not found")
                continue

            if not product.is_available():
                errors.append(f"Product {product.name} is not available")

            if product.stock_quantity < item.quantity:
                errors.append(f"Insufficient stock for {product.name}")

            expected_price = product.price * item.quantity
            if abs(item.total_price - expected_price) > Decimal('0.01'):
                errors.append(f"Price mismatch for {product.name}")

        return errors

    def calculate_shipping_cost(self, order: Order) -> Decimal:
        """배송비 계산"""
        total_amount = order.calculate_total()

        # 비즈니스 규칙: 50,000원 이상 무료배송
        if total_amount >= Decimal('50000'):
            return Decimal('0')

        return Decimal('3000')


# src/application/use_cases/order_use_cases.py
from typing import List
from dataclasses import dataclass

from src.domain.entities.order import Order, OrderItem, OrderStatus
from src.domain.services.order_service import OrderDomainService
from src.application.use_cases.product_use_cases import ProductUseCases

@dataclass
class CreateOrderCommand:
    user_id: int
    items: List[dict]  # [{"product_id": 1, "quantity": 2}, ...]
    shipping_address: str

class OrderUseCases:
    def __init__(
        self,
        order_service: OrderDomainService,
        product_use_cases: ProductUseCases,
        # order_repository, unit_of_work 등
    ):
        self.order_service = order_service
        self.product_use_cases = product_use_cases

    async def create_order(self, command: CreateOrderCommand) -> Order:
        """주문 생성"""
        # 1. 주문 항목 생성
        order_items = []
        for item_data in command.items:
            product = await self.product_use_cases.get_product_by_id(item_data["product_id"])
            if not product:
                raise ValueError(f"Product {item_data['product_id']} not found")

            order_item = OrderItem(
                product_id=product.id,
                quantity=item_data["quantity"],
                unit_price=product.price,
                total_price=product.price * item_data["quantity"]
            )
            order_items.append(order_item)

        # 2. 주문 생성
        order = Order(
            id=None,
            user_id=command.user_id,
            items=order_items,
            total_amount=Decimal('0'),
            status=OrderStatus.PENDING,
            shipping_address=command.shipping_address
        )

        # 3. 유효성 검사
        errors = await self.order_service.validate_order_items(order.items)
        if errors:
            raise ValueError(f"Order validation failed: {', '.join(errors)}")

        # 4. 총액 계산
        order.total_amount = order.calculate_total()

        # 5. 배송비 추가
        shipping_cost = self.order_service.calculate_shipping_cost(order)
        order.total_amount += shipping_cost

        # 6. 재고 차감
        for item in order.items:
            await self.product_use_cases.reduce_stock(item.product_id, item.quantity)

        # 7. 주문 저장 (실제 구현 시)
        # saved_order = await self.order_repository.create(order)

        return order


"""
5. 외부 API 통합 예시
"""

# src/infrastructure/external_services/payment_service.py
from abc import ABC, abstractmethod
from typing import Dict, Any
import httpx

class PaymentService(ABC):
    @abstractmethod
    async def process_payment(self, amount: Decimal, card_token: str) -> Dict[str, Any]:
        pass

class StripePaymentService(PaymentService):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.stripe.com/v1"

    async def process_payment(self, amount: Decimal, card_token: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/charges",
                headers={"Authorization": f"Bearer {self.api_key}"},
                data={
                    "amount": int(amount * 100),  # cents
                    "currency": "krw",
                    "source": card_token,
                }
            )

            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.text}


"""
사용 예시:

1. 기본 CRUD 작업:
- 사용자 관리 (이미 구현됨)
- 상품 관리 (위 예시)

2. 복잡한 비즈니스 로직:
- 주문 처리 (재고 관리, 가격 계산, 유효성 검사)
- 결제 처리 (외부 API 연동)
- 알림 발송 (이메일, SMS)

3. 성능 최적화:
- 캐싱 (Redis)
- 이벤트 기반 비동기 처리
- 데이터베이스 최적화

4. 확장성:
- 마이크로서비스 분리
- API 버저닝
- 모니터링 및 로깅
"""