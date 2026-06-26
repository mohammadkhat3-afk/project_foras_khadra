# Deployment Guide

## Option 1: Render

1. ارفع المشروع على GitHub.
2. ادخل إلى Render.
3. اختر New Web Service.
4. اربط مستودع GitHub.
5. اجعل Runtime هو Python.
6. Build Command:

```bash
pip install -r requirements.txt
```

7. Start Command:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

8. أضف Environment Variable:

```text
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

## Option 2: Railway

1. ارفع المشروع على GitHub.
2. افتح Railway واختر Deploy from GitHub.
3. أضف المتغيرات البيئية نفسها.
4. Railway سيقرأ `Procfile` ويشغل التطبيق.

## Option 3: Docker

```bash
docker compose up --build
```

ثم افتح:

```text
http://localhost:8000
```
