# Техническое задание: Сервис AI-анализа финансовых отчетов и дашбордов

## 1. Описание проекта

### 1.1. Концепция
Веб-сервис для автоматической оценки качества финансовых отчетов и дашбордов с использованием Vision Language Models (VLM). Пользователи загружают скриншоты своих отчетов и получают конкретные рекомендации по улучшению читаемости, визуальной иерархии и UX.

### 1.2. Целевая аудитория
- Финансовые аналитики
- BI-специалисты
- Продуктовые менеджеры финтех-продуктов
- CFO и финансовые директора
- Дизайнеры финансовых интерфейсов

### 1.3. Ключевая ценность
- **Экспертная оценка в секундах** вместо часов консультаций
- **Конкретные, применимые рекомендации** на основе best practices 2025
- **Непрерывное улучшение** модели через обучение на примерах

***

## 2. Функциональные требования

### 2.1. Основной функционал (MVP)

#### 2.1.1. Анализ скриншота
**Входные данные:**
- Изображения форматов: PNG, JPEG, PDF (конвертация в изображения)
- Максимальный размер: 20 МБ
- Разрешение: от 800x600 до 4096x4096

**Процесс анализа:**
1. Загрузка и предобработка изображения
2. Анализ через Vision-Language Model (GLM-4.5V или Qwen2.5-VL-72B)
3. Структурированная оценка по критериям
4. Генерация рекомендаций с приоритизацией

**Критерии оценки:**
| Критерий | Описание | Вес |
|----------|----------|-----|
| **Визуальная иерархия** | Правильность расположения ключевых метрик (правило 3-х секунд) | 25% |
| **Читаемость** | Контрастность, размер шрифтов, whitespace | 20% |
| **Выбор графиков** | Соответствие типа визуализации типу данных | 20% |
| **Контекст данных** | Наличие сравнений, бенчмарков, временных рядов | 15% |
| **Цветовая схема** | Использование цвета для передачи смысла (красный/зеленый для variance) | 10% |
| **Когнитивная нагрузка** | Количество элементов, группировка, отсутствие перегруженности | 10% |

**Выходные данные:**
```json
{
  "overall_score": 72,
  "category_scores": {
    "visual_hierarchy": 85,
    "readability": 65,
    "chart_selection": 70,
    "data_context": 60,
    "color_scheme": 90,
    "cognitive_load": 75
  },
  "recommendations": [
    {
      "priority": "high",
      "category": "visual_hierarchy",
      "issue": "Ключевые KPI не выделены",
      "suggestion": "Разместите Total Revenue и Net Profit в верхней части дашборда размером шрифта 24-30px",
      "example_image": "url_to_good_example",
      "impact": "Улучшит понимание данных за 3 секунды"
    }
  ],
  "best_practices": [
    "Используйте card-based layout для группировки метрик",
    "Добавьте сравнение с предыдущим периодом (MoM/YoY)"
  ],
  "analysis_metadata": {
    "model_used": "GLM-4.5V",
    "processing_time_ms": 2340,
    "confidence_score": 0.87
  }
}
```

#### 2.1.2. Пользовательский интерфейс

**Страница загрузки:**
- Drag & drop зона для файлов
- Предпросмотр изображения перед анализом
- Опциональное описание контекста (тип отчета, целевая аудитория)
- Индикатор прогресса анализа

**Страница результатов:**
- **Dashboard с общим score** (0-100) и визуализацией по категориям
- **Список рекомендаций** с фильтрами по приоритету и категории
- **Интерактивное выделение проблемных зон** на оригинальном скриншоте
- **Галерея примеров** good practices для каждой рекомендации
- **Export отчета** в PDF/Markdown
- **История анализов** пользователя

**Responsive дизайн:**
- Desktop-first подход
- Адаптация для планшетов (iPad)
- Упрощенный мобильный вид для просмотра результатов

### 2.2. Административная панель

#### 2.2.1. Управление обучающими данными

**Библиотека примеров:**
```
/admin/examples
├── Good Examples (хорошие дашборды)
│   ├── Upload multiple images
│   ├── Tag by categories (Revenue, P&L, Cash Flow, Budget vs Actual)
│   ├── Annotate best practices
│   └── Rate quality (1-5 stars)
├── Bad Examples (плохие дашборды)
│   ├── Upload with issues highlighted
│   ├── Tag common problems
│   └── Link to improved versions
└── Comparison Pairs
    └── Before/After examples with improvements
```

**Интерфейс загрузки:**
- Batch upload (до 50 файлов)
- CSV import для метаданных
- Интеграция с Google Drive/Dropbox для массовой загрузки
- Preview галерея с quick edit

**Аннотация примеров:**
```typescript
interface TrainingExample {
  id: string;
  image_url: string;
  category: 'good' | 'bad' | 'neutral';
  dashboard_type: 'revenue' | 'p&l' | 'cash_flow' | 'budget' | 'custom';
  quality_score: 1 | 2 | 3 | 4 | 5;
  annotations: {
    visual_hierarchy: string;
    readability: string;
    chart_selection: string;
    // ... другие критерии
  };
  tags: string[];
  created_at: timestamp;
  created_by: user_id;
}
```

#### 2.2.2. Fine-tuning модели

**Интерфейс обучения:**
- **Dataset Management**: создание и версионирование датасетов
- **Training Jobs**: запуск fine-tuning с параметрами
  - Learning rate
  - Number of epochs
  - Batch size
  - Validation split
- **Experiment Tracking**: логирование метрик (accuracy, loss curves)
- **Model Comparison**: A/B тестирование версий моделей
- **Deployment**: переключение активной модели

**Workflow обучения:**
```
1. Создать датасет
   ├── Выбрать примеры из библиотеки
   ├── Установить train/val split (80/20)
   └── Генерировать synthetic negative examples

2. Запустить обучение
   ├── Выбрать базовую модель (GLM-4.5V / Qwen2.5-VL)
   ├── Настроить гиперпараметры
   └── Мониторить прогресс real-time

3. Оценить результаты
   ├── Валидация на test set
   ├── Manual review сгенерированных рекомендаций
   └── Сравнение с текущей production моделью

4. Deploy
   ├── Blue-green deployment
   ├── Canary release (10% трафика)
   └── Full rollout после проверки метрик
```

#### 2.2.3. Аналитика и мониторинг

**Dashboard метрик:**
- **Usage Analytics**:
  - Количество анализов в день/неделю/месяц
  - Средняя длительность анализа
  - Breakdown по типам дашбордов
  - User retention и engagement
  
- **Model Performance**:
  - Confidence scores distribution
  - User feedback (thumbs up/down на рекомендации)
  - Common failure cases
  - Latency p50/p95/p99

- **Quality Metrics**:
  - Average score trends
  - Most common issues detected
  - Improvement tracking (repeat uploads от тех же юзеров)

**Alerts и notifications:**
- Падение accuracy ниже threshold
- Spike в error rate
- Необычные паттерны в usage

***

## 3. Техническая архитектура

### 3.1. Stack технологий

#### Backend
```yaml
Framework: FastAPI (Python 3.11+)
Reasons:
  - Async поддержка для обработки изображений
  - Автоматическая OpenAPI документация
  - Высокая производительность
  - Отличная интеграция с ML библиотеками

Core Libraries:
  - Pydantic v2: валидация данных и настройки
  - SQLAlchemy 2.0: ORM для PostgreSQL
  - Alembic: миграции БД
  - Celery + Redis: фоновые задачи (long-running анализ)
  - Pillow / OpenCV: обработка изображений
  - LangChain: orchestration для LLM calls

Vision LLM Integration:
  Primary: GLM-4.5V (SiliconFlow API)
  Fallback: Qwen2.5-VL-72B-Instruct
  Future: DeepSeek-VL2 для cost optimization
```

#### Frontend
```yaml
Framework: React 18 + TypeScript
Reasons:
  - Rich ecosystem для complex UI
  - TypeScript для type safety
  - Отличная производительность

UI Framework: Shadcn/ui + TailwindCSS
State Management: Zustand (легковесная альтернатива Redux)
Routing: React Router v6
Forms: React Hook Form + Zod validation
Charts: Recharts / Chart.js для результатов
Image Handling: react-dropzone, react-image-crop

Build Tool: Vite (быстрее Webpack)
```

#### Admin Panel
```yaml
Option 1 (Recommended): React Admin
  - Built on React
  - Автогенерация CRUD
  - Кастомизируемые компоненты
  - Отличная интеграция с REST APIs

Option 2: Starlette Admin
  - Python-based (если хотите единый stack)
  - Легкая интеграция с FastAPI
  - Меньше гибкости чем React Admin
```

#### Database
```yaml
Primary: PostgreSQL 15+
  - Structured data (users, analyses, examples)
  - JSONB для flexibility в metadata
  - Full-text search для примеров

Vector DB: Qdrant / Pinecone
  - Embedding storage для примеров
  - Similarity search (найти похожие дашборды)

Object Storage: AWS S3 / MinIO
  - Хранение изображений
  - Versioning для training datasets
  - CDN integration для быстрой загрузки
```

#### ML Infrastructure
```yaml
Training:
  - Jupyter Notebooks для экспериментов
  - MLflow: experiment tracking
  - Weights & Biases: альтернатива для визуализации

Model Serving:
  - SiliconFlow API для inference (managed solution)
  - Fallback: собственный inference сервер (vLLM/TGI)
  - Model versioning через MLflow Model Registry

Fine-tuning:
  - LoRA/QLoRA для efficient training
  - AWS SageMaker / GCP Vertex AI для heavy training
  - Fallback: локальные GPU (A100/H100)
```

#### DevOps
```yaml
Containerization: Docker + Docker Compose
Orchestration: Kubernetes (для production scale)
CI/CD: GitHub Actions
  - Automated tests (pytest, Jest)
  - Linting (ruff, eslint)
  - Build и deploy

Monitoring:
  - Sentry: error tracking
  - Prometheus + Grafana: метрики
  - ELK Stack: централизованные логи

Infrastructure as Code: Terraform
```

### 3.2. Архитектурная схема

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Upload Page  │  │ Results Page │  │ Admin Panel  │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                  │                  │              │
└─────────┼──────────────────┼──────────────────┼──────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────┐
│                      API GATEWAY (FastAPI)                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Auth Service │  │ Upload API   │  │ Admin API    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
└─────────┼──────────────────┼──────────────────┼──────────────┘
          │                  │                  │
          │    ┌─────────────┴───────┐         │
          │    │                     │         │
          ▼    ▼                     ▼         ▼
┌──────────────────┐      ┌──────────────────────────┐
│  PostgreSQL      │      │   Celery Workers         │
│  ┌────────────┐  │      │  ┌────────────────────┐ │
│  │ Users      │  │      │  │ Image Processing   │ │
│  │ Analyses   │  │      │  │ VLM Inference      │ │
│  │ Examples   │  │      │  │ Report Generation  │ │
│  └────────────┘  │      │  └─────────┬──────────┘ │
└──────────────────┘      └────────────┼─────────────┘
                                       │
                          ┌────────────┴────────────┐
                          │                         │
                          ▼                         ▼
              ┌──────────────────┐      ┌──────────────────┐
              │  VLM API         │      │  S3 Storage      │
              │  (SiliconFlow)   │      │  ┌────────────┐  │
              │  - GLM-4.5V      │      │  │ Images     │  │
              │  - Qwen2.5-VL    │      │  │ Datasets   │  │
              └──────────────────┘      │  │ Models     │  │
                                        │  └────────────┘  │
              ┌──────────────────┐      └──────────────────┘
              │  Vector DB       │
              │  (Qdrant)        │
              │  - Embeddings    │
              │  - Similarity    │
              └──────────────────┘
```

### 3.3. Data Flow

#### Анализ дашборда (основной флоу)
```
1. User uploads image
   └─> POST /api/v1/analyze
       └─> Validate file (size, format)
           └─> Generate unique analysis_id
               └─> Upload to S3
                   └─> Create DB record (status: pending)
                       └─> Enqueue Celery task
                           └─> Return analysis_id to user

2. Celery Worker processes
   └─> Download image from S3
       └─> Preprocess (resize, enhance)
           └─> Generate image embeddings
               └─> Find similar examples in Vector DB (top 5)
                   └─> Call VLM API with:
                       - Original image
                       - Similar good examples (context)
                       - Structured prompt (JSON schema)
                           └─> Parse VLM response
                               └─> Post-process recommendations
                                   └─> Calculate scores
                                       └─> Update DB (status: completed)
                                           └─> Notify user (WebSocket/SSE)

3. User views results
   └─> GET /api/v1/analyze/{analysis_id}
       └─> Return structured results + cached similar examples
```

#### Fine-tuning workflow
```
1. Admin creates dataset
   └─> Select examples from library
       └─> Generate training pairs
           └─> Export to JSONL format
               └─> Upload to S3

2. Start training job
   └─> POST /api/v1/admin/training/start
       └─> Validate dataset
           └─> Launch training (AWS SageMaker / local GPU)
               └─> Stream logs to admin panel
                   └─> Save checkpoints to S3
                       └─> Track metrics in MLflow

3. Evaluate model
   └─> Run validation set
       └─> Generate comparison report
           └─> Manual review interface

4. Deploy model
   └─> Create new model version
       └─> Update config (canary release)
           └─> Monitor performance
```

***

## 4. API Спецификация

### 4.1. Core Endpoints

#### Анализ дашборда
```http
POST /api/v1/analyze
Content-Type: multipart/form-data

Request Body:
- image: file (required)
- dashboard_type: string (optional) [revenue, p&l, cash_flow, budget, custom]
- context: string (optional) - описание от пользователя
- target_audience: string (optional) [executive, analyst, stakeholder]

Response 201:
{
  "analysis_id": "uuid",
  "status": "processing",
  "estimated_time_seconds": 15
}

---

GET /api/v1/analyze/{analysis_id}

Response 200:
{
  "analysis_id": "uuid",
  "status": "completed",
  "image_url": "https://cdn.../original.png",
  "results": {
    "overall_score": 72,
    "category_scores": {...},
    "recommendations": [...],
    "similar_examples": [...]
  },
  "created_at": "timestamp",
  "processing_time_ms": 2340
}
```

#### История анализов
```http
GET /api/v1/analyses?page=1&limit=20

Response 200:
{
  "items": [
    {
      "analysis_id": "uuid",
      "thumbnail_url": "...",
      "overall_score": 72,
      "created_at": "timestamp"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

### 4.2. Admin Endpoints

#### Управление примерами
```http
POST /api/v1/admin/examples
Content-Type: multipart/form-data

Request Body:
- images: file[] (multiple)
- category: 'good' | 'bad'
- metadata: json

---

GET /api/v1/admin/examples?category=good&dashboard_type=revenue

Response 200:
{
  "items": [...],
  "total": 450
}

---

PATCH /api/v1/admin/examples/{example_id}
{
  "quality_score": 5,
  "annotations": {...}
}
```

#### Training Jobs
```http
POST /api/v1/admin/training/jobs
{
  "dataset_id": "uuid",
  "base_model": "glm-4.5v",
  "hyperparameters": {
    "learning_rate": 2e-5,
    "epochs": 3,
    "batch_size": 4
  }
}

Response 201:
{
  "job_id": "uuid",
  "status": "starting"
}

---

GET /api/v1/admin/training/jobs/{job_id}

Response 200:
{
  "job_id": "uuid",
  "status": "training",
  "progress": 0.45,
  "current_epoch": 2,
  "metrics": {
    "train_loss": 0.234,
    "val_accuracy": 0.87
  }
}
```

***

## 5. Схема базы данных

```sql
-- Users
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password VARCHAR(255),
  full_name VARCHAR(255),
  role VARCHAR(50) DEFAULT 'user', -- user, admin
  created_at TIMESTAMP DEFAULT NOW(),
  last_login TIMESTAMP
);

-- Analyses
CREATE TABLE analyses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  image_url TEXT NOT NULL,
  thumbnail_url TEXT,
  dashboard_type VARCHAR(50),
  context TEXT,
  target_audience VARCHAR(50),
  status VARCHAR(50) DEFAULT 'pending', -- pending, processing, completed, failed
  overall_score INTEGER,
  category_scores JSONB,
  recommendations JSONB,
  processing_time_ms INTEGER,
  model_version VARCHAR(50),
  created_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP
);

CREATE INDEX idx_analyses_user_id ON analyses(user_id);
CREATE INDEX idx_analyses_created_at ON analyses(created_at DESC);

-- Training Examples
CREATE TABLE training_examples (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  image_url TEXT NOT NULL,
  thumbnail_url TEXT,
  category VARCHAR(50) NOT NULL, -- good, bad, neutral
  dashboard_type VARCHAR(50),
  quality_score INTEGER CHECK (quality_score >= 1 AND quality_score <= 5),
  annotations JSONB,
  tags TEXT[],
  embedding VECTOR(1536), -- для similarity search
  created_by UUID REFERENCES users(id),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_examples_category ON training_examples(category);
CREATE INDEX idx_examples_dashboard_type ON training_examples(dashboard_type);

-- Training Datasets
CREATE TABLE training_datasets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  example_ids UUID[],
  train_split FLOAT DEFAULT 0.8,
  val_split FLOAT DEFAULT 0.2,
  total_examples INTEGER,
  created_by UUID REFERENCES users(id),
  created_at TIMESTAMP DEFAULT NOW()
);

-- Training Jobs
CREATE TABLE training_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  dataset_id UUID REFERENCES training_datasets(id),
  base_model VARCHAR(100),
  hyperparameters JSONB,
  status VARCHAR(50) DEFAULT 'pending',
  progress FLOAT DEFAULT 0.0,
  metrics JSONB,
  output_model_path TEXT,
  error_message TEXT,
  started_at TIMESTAMP,
  completed_at TIMESTAMP,
  created_by UUID REFERENCES users(id)
);

-- User Feedback
CREATE TABLE feedback (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  analysis_id UUID REFERENCES analyses(id),
  recommendation_index INTEGER,
  rating VARCHAR(50), -- helpful, not_helpful
  comment TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);
```

***

## 6. Промпт для VLM

### 6.1. System Prompt
```
You are an expert financial dashboard analyst with 10+ years of experience in BI design and fintech UX. 
Your role is to evaluate financial dashboards and reports based on industry best practices for 2025.

Analyze the provided dashboard image and evaluate it across these dimensions:
1. Visual Hierarchy - Are key metrics prominently displayed? (3-second rule)
2. Readability - Font sizes, contrast, whitespace usage
3. Chart Selection - Are visualization types appropriate for data?
4. Data Context - Presence of comparisons, benchmarks, trends
5. Color Scheme - Meaningful use of color (green=positive, red=negative)
6. Cognitive Load - Is information grouped and not overwhelming?

Provide:
- Numeric scores (0-100) for each dimension
- 3-5 prioritized, actionable recommendations
- References to specific best practices
- Expected impact of each recommendation

Be specific, constructive, and focus on improvements that will materially improve user understanding.
```

### 6.2. User Prompt Template
```
Analyze this financial dashboard image and provide detailed feedback.

Dashboard Type: {dashboard_type}
Target Audience: {target_audience}
User Context: {context}

Here are examples of well-designed dashboards for reference:
{similar_good_examples}

Return your analysis in this JSON structure:
{
  "visual_hierarchy": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "readability": {...},
  "chart_selection": {...},
  "data_context": {...},
  "color_scheme": {...},
  "cognitive_load": {...},
  "recommendations": [
    {
      "priority": "high|medium|low",
      "category": "visual_hierarchy|readability|...",
      "issue": "Brief description of the problem",
      "suggestion": "Specific, actionable improvement",
      "reasoning": "Why this matters",
      "impact": "Expected benefit"
    }
  ],
  "overall_assessment": "1-2 sentence summary"
}
```

***

## 7. Non-Functional Requirements

### 7.1. Performance
- **Image upload**: < 500ms для файлов до 10MB
- **Analysis latency**: < 15 секунд (p95)
- **API response time**: < 200ms для GET endpoints
- **Admin panel load time**: < 2 секунды
- **Concurrent users**: поддержка 100+ одновременных анализов

### 7.2. Scalability
- Horizontal scaling через Kubernetes
- Асинхронная обработка через Celery (масштабируемые workers)
- CDN для статических ресурсов
- Database connection pooling (pgBouncer)
- Rate limiting: 10 анализов/час на free tier, unlimited на paid

### 7.3. Security
- **Authentication**: JWT tokens с refresh mechanism
- **Authorization**: RBAC (role-based access control)
- **File Upload**: 
  - Validation типов файлов (whitelist)
  - Antivirus scanning (ClamAV)
  - Размер лимиты
- **API Security**:
  - Rate limiting (по IP и по user)
  - CORS policy
  - HTTPS only
- **Data Privacy**:
  - Encryption at rest (S3, DB)
  - Encryption in transit (TLS 1.3)
  - GDPR compliance (data deletion requests)
  - Изображения автоматически удаляются через 30 дней (опционально)

### 7.4. Reliability
- **Uptime SLA**: 99.5%
- **Backup**: 
  - Database: automated daily backups, retention 30 days
  - S3: versioning enabled
- **Error Handling**:
  - Graceful degradation (fallback модели)
  - Retry logic с exponential backoff
  - Dead letter queue для failed jobs
- **Monitoring**:
  - Health checks каждые 30 секунд
  - Alerting на критичные метрики

***

## 8. Roadmap & Phases

### Phase 1: MVP (2-3 месяца)
**Цель**: Proof of concept с базовым функционалом

- ✅ Backend API (FastAPI)
- ✅ Базовая аналитика через GLM-4.5V (SiliconFlow API)
- ✅ Upload + результаты анализа
- ✅ PostgreSQL + S3 storage
- ✅ Simple React UI
- ✅ Admin panel для загрузки примеров
- ✅ Authentication (JWT)
- ⚠️ Без fine-tuning (используем pre-trained модель)

**Метрики успеха:**
- 50+ beta users
- 80%+ user satisfaction с рекомендациями
- < 20 секунд latency

### Phase 2: Enhanced Training (1-2 месяца)
**Цель**: Улучшение качества через fine-tuning

- ✅ Fine-tuning workflow в admin panel
- ✅ Dataset management
- ✅ MLflow integration
- ✅ A/B testing моделей
- ✅ User feedback loop

**Метрики успеха:**
- +15% accuracy над baseline
- 200+ training examples
- 3+ model versions deployed

### Phase 3: Advanced Features (2 месяца)
**Цель**: Product-market fit

- ✅ Similarity search (найти похожие дашборды)
- ✅ Export recommendations to Figma/PDF
- ✅ Сравнение версий (before/after)
- ✅ Team workspaces
- ✅ Subscription plans (Free/Pro/Enterprise)
- ✅ API access для enterprise

**Метрики успеха:**
- 500+ active users
- 10+ paying customers
- < 10 секунд latency

### Phase 4: Scale & Monetization (ongoing)
- Multi-language support
- Industry-specific models (banking, fintech, healthcare)
- Integration с BI tools (Tableau, Power BI, Looker)
- White-label solution
- Mobile app

***

## 10. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| **VLM API reliability** | Сервис недоступен | Fallback на вторую модель (Qwen2.5-VL), retry logic, circuit breaker |
| **Model accuracy** | Плохие рекомендации → churn | Собрать feedback loop, A/B testing, continuous fine-tuning |
| **Cost overrun** | VLM API дорого масштабируется | Rate limiting, caching результатов, self-hosted inference для high volume |
| **Data privacy** | Утечка финансовых данных | Encryption, compliance audit, optional on-premise deployment |
| **Competition** | Existing BI tools добавят AI | First-mover advantage, niche focus, superior UX |

***

## 11. Success Metrics (KPIs)

### Product Metrics
- **Daily Active Users (DAU)**
- **Analysis completion rate** (% uploads → successful analysis)
- **Average recommendation rating** (user feedback)
- **Repeat usage rate** (users who upload >1 dashboard)

### Technical Metrics
- **API latency** (p50, p95, p99)
- **Error rate** (< 1%)
- **Model confidence** (average score)
- **Infrastructure costs per analysis**

### Business Metrics
- **User acquisition cost (CAC)**
- **Monthly Recurring Revenue (MRR)**
- **Conversion rate** (free → paid)
- **Net Promoter Score (NPS)**

***

## 12. Open Questions

1. **Monetization strategy**:
   - Freemium (5 анализов/месяц бесплатно)?
   - Flat subscription ($19/mo)?
   - Pay-per-analysis ($2/analysis)?

2. **Fine-tuning ownership**:
   - Кто будет делать аннотацию примеров? (internal team vs crowdsourcing)
   - Как часто переобучать модель? (weekly, monthly, on-demand)

3. **Data retention**:
   - Сколько хранить изображения? (30 days default, опция купить extended storage?)
   - Можем ли использовать uploaded images для тренировки? (opt-in/opt-out)

4. **Target market**:
   - B2C (individual analysts) vs B2B (enterprise teams)?
   - Geographic focus (US, EU, global)?

***

## Заключение

Этот проект имеет сильный product-market fit потенциал, так как:
1. **Четкая ценность**: автоматизация экспертной оценки дашбордов
2. **Технологическая осуществимость**: современные VLM модели достаточно зрелые
3. **Масштабируемость**: архитектура позволяет расти от MVP до enterprise
4. **Defensibility**: fine-tuning на proprietary dataset создает конкурентное преимущество

**Рекомендации для начала:**
1. Запустить MVP с SiliconFlow API (без fine-tuning)
2. Собрать 50-100 beta users для feedback
3. Параллельно собирать библиотеку good/bad примеров
4. После валидации - инвестировать в fine-tuning

Готов обсудить любой раздел подробнее или помочь с имплементацией! 🚀

[1](https://rguk.ru/upload/medialibrary/fa5/13zq8n80hu2njsjmqsp6q16u0ze99lru/%D0%98%D0%9D%D0%A2%D0%95%D0%9A%D0%A1-2025%20%D0%A7%D0%B0%D1%81%D1%82%D1%8C%204.pdf)
[2](https://publish.sutd.ru/docs/content/sb_digital_trans_2024.pdf)
[3](https://www.sgu.ru/sites/default/files/page/files/sbornik-ito-2024_0.pdf)
[4](https://testengineer.ru/page/6/?m=Order&a=pay&item_id=31&order_no)
[5](https://valueworks.ai/enhancing-financial-insights-with-modern-dashboards-in-2025/)
[6](https://dev.to/tensorlake/new-vision-language-models-for-document-processing-3fdm)
[7](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/azure-machine-learning-studio---a-web-interface-for-managing-the-machine-learnin/1521780)
[8](https://www.blacklabel.net/blog/business-insights/how-to-create-stunning-financial-dashboard-design/)
[9](https://bestarion.com/vision-llms-for-image-understanding-and-text-extraction/)
[10](https://jowilf.github.io/starlette-admin/tutorials/basic/)
[11](https://www.resolution.de/post/dashboard-design-best-practices/)
[12](https://www.siliconflow.com/articles/en/best-open-source-LLM-for-Document-screening)
[13](https://www.geeksforgeeks.org/python/render-model-in-django-admin-interface/)
[14](https://chartswatcher.com/pages/blog/7-top-financial-dashboard-examples-for-2025-success)
[15](https://airparser.com/blog/vision-vs-text-in-llm-document-parsing/)
[16](https://docs.blueprism.com/en-US/bundle/decipher-idp-1-2/page/user-guide/capture-models.htm)
[17](https://pdf.ai/resources/financial-dashboard-examples)
[18](https://nanonets.com/blog/vision-language-model-vlm-for-data-extraction/)
[19](https://docs.oracle.com/en/database/oracle/machine-learning/oml-notebooks/omlug/oracle-machine-learning-homepage.html)
[20](https://www.wildnetedge.com/blogs/fintech-ux-design-best-practices-for-financial-dashboards)