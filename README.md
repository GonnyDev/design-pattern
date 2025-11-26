# Clean Architecture FastAPI Project

이 프로젝트는 Clean Architecture 원칙을 따르는 FastAPI 애플리케이션의 스켈레톤입니다.

## 프로젝트 구조

```
cleanArch/
├── src/
│   ├── domain/                 # 도메인 레이어 (엔터프라이즈 비즈니스 규칙)
│   │   ├── entities/          # 엔티티
│   │   ├── repositories/      # 리포지토리 인터페이스
│   │   └── services/          # 도메인 서비스
│   ├── application/           # 애플리케이션 레이어 (애플리케이션 비즈니스 규칙)
│   │   ├── use_cases/         # 유스케이스
│   │   └── interfaces/        # 인터페이스 정의
│   ├── infrastructure/        # 인프라스트럭처 레이어 (외부 시스템)
│   │   ├── database/          # 데이터베이스 연결 및 설정
│   │   ├── repositories/      # 리포지토리 구현체
│   │   └── external_services/ # 외부 서비스
│   └── presentation/          # 프레젠테이션 레이어 (사용자 인터페이스)
│       ├── api/v1/           # API 라우터
│       ├── schemas/          # Pydantic 스키마
│       └── dependencies/     # 의존성 주입
├── config/                    # 설정 파일
├── tests/                     # 테스트
└── main.py                   # 애플리케이션 엔트리포인트
```

## Clean Architecture 레이어

### 1. Domain Layer (도메인 레이어)
- **entities/**: 핵심 비즈니스 엔티티
- **repositories/**: 리포지토리 인터페이스 (추상화)
- **services/**: 도메인 서비스 (비즈니스 로직)

### 2. Application Layer (애플리케이션 레이어)
- **use_cases/**: 애플리케이션의 유스케이스
- **interfaces/**: UnitOfWork 등 인터페이스

### 3. Infrastructure Layer (인프라스트럭처 레이어)
- **database/**: 데이터베이스 연결, 모델, UoW 구현
- **repositories/**: 리포지토리 구현체
- **external_services/**: 외부 API, 서비스 연동

### 4. Presentation Layer (프레젠테이션 레이어)
- **api/**: REST API 엔드포인트
- **schemas/**: 요청/응답 스키마
- **dependencies/**: 의존성 주입 설정

## 설치 및 실행

1. **의존성 설치**
```bash
pip install -r requirements.txt
```

2. **환경 변수 설정**
```bash
cp .env.example .env
# .env 파일을 편집하여 필요한 설정을 변경
```

3. **애플리케이션 실행**
```bash
python main.py
```

또는

```bash
uvicorn main:app --reload
```

4. **API 문서 확인**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 엔드포인트

### 사용자 관리
- `POST /api/v1/users` - 사용자 생성
- `GET /api/v1/users/{id}` - 사용자 조회
- `GET /api/v1/users` - 사용자 목록 조회 (페이징)
- `PUT /api/v1/users/{id}` - 사용자 수정
- `POST /api/v1/users/{id}/activate` - 사용자 활성화
- `POST /api/v1/users/{id}/deactivate` - 사용자 비활성화
- `DELETE /api/v1/users/{id}` - 사용자 삭제

## 개발 가이드라인

### 의존성 방향
Clean Architecture에서 의존성은 항상 안쪽 레이어를 향해야 합니다:
```
Presentation → Application → Domain
Infrastructure → Application → Domain
```

### 새로운 엔티티 추가 시
1. `domain/entities/`에 엔티티 생성
2. `domain/repositories/`에 리포지토리 인터페이스 생성
3. `application/use_cases/`에 유스케이스 생성
4. `infrastructure/repositories/`에 리포지토리 구현체 생성
5. `presentation/api/v1/`에 라우터 생성
6. `presentation/schemas/`에 스키마 생성

### 테스트
```bash
pytest tests/
```

## 주요 패턴

1. **Repository Pattern**: 데이터 액세스 로직 추상화
2. **Unit of Work Pattern**: 트랜잭션 관리
3. **Dependency Injection**: 의존성 주입을 통한 느슨한 결합
4. **CQRS**: Command와 Query 분리 (필요시 확장 가능)

## 확장 가능성

이 스켈레톤은 다음과 같이 확장할 수 있습니다:

- **인증/인가**: JWT, OAuth2 추가
- **캐싱**: Redis 연동
- **메시지 큐**: RabbitMQ, Kafka 연동
- **로깅**: 구조화된 로깅 시스템
- **모니터링**: Prometheus, Grafana 연동
- **API 버저닝**: v2, v3 API 추가