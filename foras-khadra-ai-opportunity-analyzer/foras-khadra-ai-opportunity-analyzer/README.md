# Foras Khadra AI Opportunity Analyzer

ميزة ويب صغيرة مدعومة بالذكاء الاصطناعي لسياق منصة **فرص خضراء**. تستقبل وصف فرصة طويلًا، ثم تُخرج تلقائيًا: ملخصًا قصيرًا، نوع الفرصة، الوسوم المناسبة، الفئة المستهدفة، الموعد النهائي، الشروط، الفوائد، وخطوات التقديم.

> الفكرة المختارة من ملف المهمة: **الفكرة الثالثة: تصنيف/تلخيص تلقائي**.

---

## 1. لماذا هذه الفكرة؟

منصة فرص خضراء تنشر عددًا كبيرًا من الفرص والمنح، والمستخدم غالبًا يحتاج إلى فهم سريع للفرصة قبل التقديم. هذه الميزة تساعد في:

- تسريع عمل فريق المحتوى عند إدخال الفرص الجديدة.
- تحسين تجربة المستخدم عبر ملخص واضح بدل قراءة وصف طويل.
- إنشاء Tags وتصنيف موحد يساعد لاحقًا في البحث والتوصيات.
- تحويل الوصف غير المنظم إلى بيانات منظمة قابلة للاستخدام داخل المنصة.

---

## 2. الميزات

- واجهة ويب بسيطة ومتجاوبة باللغة العربية.
- Backend باستخدام FastAPI.
- API endpoint لتحليل نص الفرصة.
- دمج AI فعلي باستخدام OpenAI Responses API.
- Structured JSON output لضمان نتيجة منظمة يسهل استخدامها في الواجهة.
- بيانات تجريبية Mock Data لاختبار الفكرة.
- وضع Demo fallback عند عدم وجود API key حتى يتمكن المقيم من تجربة الواجهة محليًا.
- اختبارات بسيطة باستخدام pytest.
- Dockerfile و docker-compose للتشغيل السريع.

---

## 3. التقنيات المستخدمة

| الجزء | التقنية |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| AI | OpenAI Responses API + JSON Schema Structured Output |
| Testing | pytest + FastAPI TestClient |
| Deployment Ready | Docker, Procfile |

---

## 4. كيف يعمل النظام؟

1. المستخدم يفتح الصفحة الرئيسية.
2. يكتب أو يلصق وصف فرصة طويلة.
3. الواجهة ترسل النص إلى endpoint:

```http
POST /api/analyze
```

4. الـBackend يرسل النص إلى نموذج AI مع prompt واضح و JSON schema.
5. النموذج يعيد نتيجة منظمة تحتوي على:
   - summary
   - opportunity_type
   - tags
   - target_audience
   - country_or_region
   - deadline
   - eligibility
   - benefits
   - required_actions
   - green_relevance
   - confidence
6. الواجهة تعرض النتيجة في بطاقات واضحة.

---

## 5. طريقة التشغيل محليًا

### المتطلبات

- Python 3.11 أو أحدث
- OpenAI API Key لتفعيل التحليل الحقيقي بالذكاء الاصطناعي

### الخطوات

```bash
git clone YOUR_REPOSITORY_LINK
cd foras-khadra-ai-opportunity-analyzer

python -m venv .venv
```

على Windows:

```bash
.venv\Scripts\activate
```

على macOS / Linux:

```bash
source .venv/bin/activate
```

ثم:

```bash
pip install -r requirements.txt
cp .env.example .env
```

افتح ملف `.env` وضع مفتاح OpenAI:

```env
OPENAI_API_KEY=ضع_المفتاح_هنا
OPENAI_MODEL=gpt-4o-mini
```

شغل المشروع:

```bash
uvicorn backend.main:app --reload
```

افتح المتصفح على:

```text
http://127.0.0.1:8000
```

---

## 6. التشغيل بدون مفتاح API

إذا لم تضع `OPENAI_API_KEY` سيعمل المشروع بوضع تجريبي Offline Demo Fallback. هذا الوضع ليس بديلًا عن الذكاء الاصطناعي الحقيقي، لكنه يسمح للمقيم بفتح الواجهة وتجربة تدفق العمل.

عند وضع المفتاح الحقيقي، يتم استخدام OpenAI مباشرة.

---

## 7. التشغيل باستخدام Docker

```bash
cp .env.example .env
# أضف OPENAI_API_KEY داخل .env

docker compose up --build
```

ثم افتح:

```text
http://localhost:8000
```

---

## 8. Endpoints

### Health Check

```http
GET /api/health
```

يعيد حالة النظام وهل مفتاح AI مفعّل أم لا.

### Examples

```http
GET /api/examples
```

يعيد فرصًا تجريبية لاختبار الواجهة.

### Analyze Opportunity

```http
POST /api/analyze
Content-Type: application/json
```

Body:

```json
{
  "text": "وصف الفرصة الطويل هنا...",
  "language": "ar"
}
```

Response example:

```json
{
  "summary": "ملخص قصير للفرصة...",
  "opportunity_type": "منحة",
  "tags": ["الطاقة المتجددة", "الاستدامة", "شباب"],
  "target_audience": "طلاب وخريجون...",
  "country_or_region": "أوروبا",
  "deadline": "30 سبتمبر 2026",
  "eligibility": ["سيرة ذاتية", "رسالة دافع"],
  "benefits": ["تغطية جزئية للرسوم", "إرشاد مهني"],
  "required_actions": ["تجهيز المستندات", "إرسال الطلب قبل الموعد"],
  "green_relevance": "تدعم مهارات الطاقة النظيفة...",
  "confidence": 0.91,
  "ai_provider": "OpenAI Responses API / gpt-4o-mini"
}
```

---

## 9. بنية المشروع

```text
foras-khadra-ai-opportunity-analyzer/
├── backend/
│   ├── main.py             # FastAPI app and endpoints
│   ├── ai_service.py       # AI integration and fallback logic
│   ├── models.py           # Pydantic request/response models
│   └── sample_data.py      # Mock opportunities
├── frontend/
│   ├── index.html          # Web interface
│   ├── styles.css          # UI styling
│   └── app.js              # Fetch API and rendering logic
├── tests/
│   └── test_api.py         # Basic API tests
├── docs/
│   ├── شرح-تقني-للمقابلة.md
│   ├── demo-script-ar.md
│   └── deployment-guide.md
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── Procfile
├── requirements.txt
└── README.md
```

---

## 10. الاختبارات

```bash
pytest -q
```

الاختبارات تغطي:

- Health endpoint
- Examples endpoint
- Analyze endpoint في وضع Demo fallback

---

## 11. كيف يحقق المشروع معايير التقييم؟

| معيار التقييم | كيف تمت تلبيته |
|---|---|
| التوظيف الذكي لـAI | استخدام AI لتحويل وصف طويل إلى بيانات منظمة قابلة للبحث والتصفية |
| القيمة العملية | يساعد فريق فرص خضراء على نشر فرص مفهومة بسرعة ويساعد المستخدم على القرار |
| جودة الكود | فصل واضح بين Backend وFrontend وخدمة AI وModels |
| التكامل | الواجهة تتصل مع FastAPI عبر fetch وتعرض النتائج مباشرة |
| الإبداع | إضافة green_relevance و confidence وخطوات تقديم عملية وليس فقط ملخص بسيط |
| التوثيق | README + شرح تقني + سكربت عرض Demo |

---

## 12. أفكار تطوير مستقبلية

- حفظ التحليلات داخل قاعدة بيانات.
- ربط التصنيفات بمحرك بحث دلالي Semantic Search.
- إضافة لوحة تحكم لفريق المحتوى لمراجعة واعتماد نتائج AI.
- بناء نظام توصيات بناءً على Tags واهتمامات المستخدم.
- إضافة دعم للغات متعددة.

---

## 13. ملاحظة مهمة للمقيم

تم استخدام AI في المشروع بطريقة قابلة للفهم والمراجعة: الـPrompt واضح، الـJSON Schema محدد، والنتيجة تمر عبر Pydantic models. هذا يجعل الميزة قابلة للدمج داخل منصة حقيقية لاحقًا، وليس مجرد تجربة منفصلة.
