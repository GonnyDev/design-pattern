# 예시: Product 엔티티 추가하는 방법

"""
1. Domain Layer 먼저 작성
"""

# src/domain/entities/product.py
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum

class ProductStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"

@dataclass
class Product:
    id: Optional[int]
    name: str
    description: str
    price: Decimal
    stock_quantity: int
    category_id: int
    user_id: int  # 상품을 등록한 사용자
    status: ProductStatus
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()

    def is_available(self) -> bool:
        """상품이 구매 가능한지 확인"""
        return self.status == ProductStatus.ACTIVE and self.stock_quantity > 0

    def reduce_stock(self, quantity: int):
        """재고 감소"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        if self.stock_quantity < quantity:
            raise ValueError("Insufficient stock")

        self.stock_quantity -= quantity
        if self.stock_quantity == 0:
            self.status = ProductStatus.OUT_OF_STOCK

        self.updated_at = datetime.utcnow()

    def add_stock(self, quantity: int):
        """재고 추가"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        self.stock_quantity += quantity
        if self.status == ProductStatus.OUT_OF_STOCK:
            self.status = ProductStatus.ACTIVE

        self.updated_at = datetime.utcnow()


# src/domain/repositories/product_repository.py
from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.product import Product

class ProductRepository(ABC):
    """Product Repository Interface"""

    @abstractmethod
    async def create(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: int) -> Optional[Product]:
        pass

    @abstractmethod
    async def get_by_user_id(self, user_id: int, limit: int = 10, offset: int = 0) -> List[Product]:
        pass

    @abstractmethod
    async def get_by_category(self, category_id: int, limit: int = 10, offset: int = 0) -> List[Product]:
        pass

    @abstractmethod
    async def search_by_name(self, name: str, limit: int = 10, offset: int = 0) -> List[Product]:
        pass

    @abstractmethod
    async def update(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def delete(self, product_id: int) -> bool:
        pass


# src/domain/services/product_service.py
from typing import List
from src.domain.entities.product import Product, ProductStatus
from src.domain.repositories.product_repository import ProductRepository

class ProductDomainService:
    """Product Domain Service"""

    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    async def is_name_unique_for_user(self, name: str, user_id: int, exclude_product_id: Optional[int] = None) -> bool:
        """사용자별로 상품명이 유니크한지 확인"""
        user_products = await self.product_repository.get_by_user_id(user_id, limit=1000)

        for product in user_products:
            if product.name.lower() == name.lower():
                if exclude_product_id and product.id == exclude_product_id:
                    continue
                return False
        return True

    def validate_product_creation(self, product: Product) -> bool:
        """상품 생성 시 유효성 검사"""
        if not product.name or len(product.name.strip()) == 0:
            raise ValueError("Product name is required")

        if product.price <= 0:
            raise ValueError("Product price must be positive")

        if product.stock_quantity < 0:
            raise ValueError("Stock quantity cannot be negative")

        return True

    def can_product_be_deleted(self, product: Product) -> bool:
        """상품 삭제 가능 여부 확인"""
        # 실제 비즈니스 로직: 주문이 있는 상품은 삭제 불가 등
        return product.status == ProductStatus.INACTIVE


"""
2. Application Layer 작성
"""

# src/application/use_cases/product_use_cases.py
from typing import List, Optional
from dataclasses import dataclass
from decimal import Decimal

from src.domain.entities.product import Product, ProductStatus
from src.domain.repositories.product_repository import ProductRepository
from src.domain.services.product_service import ProductDomainService
from src.application.interfaces.unit_of_work import UnitOfWork

@dataclass
class CreateProductCommand:
    name: str
    description: str
    price: Decimal
    stock_quantity: int
    category_id: int
    user_id: int

@dataclass
class UpdateProductCommand:
    product_id: int
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    stock_quantity: Optional[int] = None
    category_id: Optional[int] = None

class ProductUseCases:
    """Product Use Cases"""

    def __init__(
        self,
        product_repository: ProductRepository,
        product_domain_service: ProductDomainService,
        unit_of_work: UnitOfWork
    ):
        self.product_repository = product_repository
        self.product_domain_service = product_domain_service
        self.unit_of_work = unit_of_work

    async def create_product(self, command: CreateProductCommand) -> Product:
        """상품 생성"""
        async with self.unit_of_work:
            # 비즈니스 규칙 검증
            if not await self.product_domain_service.is_name_unique_for_user(
                command.name, command.user_id
            ):
                raise ValueError("Product name already exists for this user")

            # 상품 엔티티 생성
            product = Product(
                id=None,
                name=command.name,
                description=command.description,
                price=command.price,
                stock_quantity=command.stock_quantity,
                category_id=command.category_id,
                user_id=command.user_id,
                status=ProductStatus.ACTIVE
            )

            # 유효성 검사
            self.product_domain_service.validate_product_creation(product)

            # 저장
            created_product = await self.product_repository.create(product)
            await self.unit_of_work.commit()

            return created_product

    async def reduce_stock(self, product_id: int, quantity: int) -> Product:
        """재고 차감 (주문 시 사용)"""
        async with self.unit_of_work:
            product = await self.product_repository.get_by_id(product_id)
            if not product:
                raise ValueError("Product not found")

            if not product.is_available():
                raise ValueError("Product is not available")

            product.reduce_stock(quantity)
            updated_product = await self.product_repository.update(product)
            await self.unit_of_work.commit()

            return updated_product


"""
3. Infrastructure Layer 작성
"""

# src/infrastructure/database/models.py에 추가
from sqlalchemy import Column, Integer, String, Text, DECIMAL, ForeignKey, Enum
from decimal import Decimal
import enum

class ProductStatusEnum(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"

class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    price = Column(DECIMAL(10, 2), nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)
    category_id = Column(Integer, nullable=False, index=True)  # 실제로는 ForeignKey
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    status = Column(Enum(ProductStatusEnum), nullable=False, default=ProductStatusEnum.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# src/infrastructure/repositories/product_repository_impl.py
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, or_
from decimal import Decimal

from src.domain.entities.product import Product, ProductStatus
from src.domain.repositories.product_repository import ProductRepository
from src.infrastructure.database.models import ProductModel, ProductStatusEnum

class ProductRepositoryImpl(ProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _model_to_entity(self, model: ProductModel) -> Product:
        return Product(
            id=model.id,
            name=model.name,
            description=model.description,
            price=Decimal(str(model.price)),
            stock_quantity=model.stock_quantity,
            category_id=model.category_id,
            user_id=model.user_id,
            status=ProductStatus(model.status.value),
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    async def create(self, product: Product) -> Product:
        model = ProductModel(
            name=product.name,
            description=product.description,
            price=float(product.price),
            stock_quantity=product.stock_quantity,
            category_id=product.category_id,
            user_id=product.user_id,
            status=ProductStatusEnum(product.status.value)
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        return self._model_to_entity(model)


"""
4. Presentation Layer 작성
"""

# src/presentation/schemas/product_schemas.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum

class ProductStatusResponse(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"

class ProductCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., max_length=1000)
    price: Decimal = Field(..., gt=0)
    stock_quantity: int = Field(..., ge=0)
    category_id: int = Field(..., gt=0)

class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    price: Decimal
    stock_quantity: int
    category_id: int
    user_id: int
    status: ProductStatusResponse
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# src/presentation/api/v1/product_router.py
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List

from src.presentation.schemas.product_schemas import ProductCreateRequest, ProductResponse
from src.application.use_cases.product_use_cases import ProductUseCases, CreateProductCommand

router = APIRouter(prefix="/products", tags=["products"])

@router.post("/", response_model=ProductResponse, status_code=201)
async def create_product(
    product_data: ProductCreateRequest,
    current_user_id: int = 1,  # 실제로는 인증에서 가져옴
    product_use_cases: ProductUseCases = Depends(get_product_use_cases)
):
    command = CreateProductCommand(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock_quantity=product_data.stock_quantity,
        category_id=product_data.category_id,
        user_id=current_user_id
    )

    product = await product_use_cases.create_product(command)
    return product