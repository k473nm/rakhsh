# RAKHSH (رخش)

رخش یک عامل شخصی، ماژولار و چندابزاری است. هسته اجرایی پایتون مستقل از رابط وب و مدل زبانی نگه داشته شده تا هر بخش جداگانه قابل توسعه و تعویض باشد.

## وضعیت فعلی

- رابط وب واکنش‌گرا با React و TypeScript
- گفت‌وگوی فارسی از طریق مدل محلی Ollama
- ذخیره تاریخچه مکالمه در SQLite و بازیابی آن پس از بارگذاری مجدد
- ثبت هدف و مشاهده هدف‌های اخیر
- صف تأیید عملیات حساس
- نمایش وضعیت اتصال‌های GitHub و Telegram
- API مبتنی بر FastAPI

یادگیری عصبی، یادگیری تقویتی، یادگیری ماشین کلاسیک و اتصال‌های Google هنوز در نقشه راه هستند و نباید به‌عنوان قابلیت تکمیل‌شده در نظر گرفته شوند.

## نیازمندی‌ها

- Python 3.11+
- Node.js 20+
- Ollama برای اجرای مدل مکالمه محلی

## راه‌اندازی ویندوز

### ۱. آماده‌سازی Python و مدل محلی

در PowerShell و از پوشه اصلی مخزن:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
ollama pull qwen2.5:3b
```

Ollama باید در پس‌زمینه در حال اجرا باشد.

### ۲. اجرای رابط وب در حالت توسعه

یک ترمینال برای Backend:

```powershell
python -m uvicorn rakhsh.api.main:app --reload --host 127.0.0.1 --port 8000
```

ترمینال دوم برای Frontend:

```powershell
cd frontend
npm install
npm run dev
```

سپس آدرس توسعه Vite را باز کن:

http://127.0.0.1:5173

### ۳. ساخت نسخه یکپارچه

```powershell
cd frontend
npm install
npm run build
cd ..
python -m uvicorn rakhsh.api.main:app --host 127.0.0.1 --port 8000
```

بعد از ساخت، رابط وب از این آدرس در دسترس است:

http://127.0.0.1:8000/

## پیکربندی

- `RAKHSH_CHAT_MODEL`: مدل Ollama (پیش‌فرض `qwen2.5:3b`)
- `RAKHSH_OLLAMA_URL`: نشانی Ollama (پیش‌فرض `http://127.0.0.1:11434`)
- `RAKHSH_CHAT_TIMEOUT`: مهلت پاسخ مدل برحسب ثانیه (پیش‌فرض ۹۰)
- `RAKHSH_DB`: مسیر پایگاه داده SQLite (پیش‌فرض `rakhsh.db`)
- `RAKHSH_HOST`: میزبان API (پیش‌فرض `127.0.0.1`)
- `RAKHSH_CORS_ORIGINS`: مبدأهای مجاز مرورگر، جداشده با کاما
- `GITHUB_OWNER` و `GITHUB_REPO`: مخزن هدف
- `GITHUB_TOKEN`: توکن GitHub در صورت نیاز
- `TELEGRAM_BOT_TOKEN` و `TELEGRAM_CHAT_ID`: تنظیمات تلگرام

## APIهای اصلی

- `GET /health`
- `GET /goals` و `POST /goals`
- `POST /chat/messages`
- `GET /chat/history/{session_id}`
- `GET /approvals`
- `POST /tasks/{task_id}/approve`
- `GET /connectors`
- مستندات تعاملی: `/docs`

## معماری

```text
frontend/           React + TypeScript + Vite
dashboard/          داشبورد ساده پشتیبان
rakhsh/api/         FastAPI و APIهای وب
rakhsh/conversation/موتور مکالمه محلی
rakhsh/core/        هدف، وظیفه، برنامه‌ریز و هماهنگ‌کننده
rakhsh/connectors/  اتصال‌های سرویس‌ها
rakhsh/memory/      حافظه SQLite و تاریخچه چت
rakhsh/security/    سیاست تأیید عملیات حساس
tests/              تست‌های خودکار
```

## امنیت و محدودیت‌ها

- مدل مکالمه به‌صورت پیش‌فرض روی Ollama محلی اجرا می‌شود.
- چت طبیعی در این نسخه به‌تنهایی مجاز به اجرای عملیات خارجی نیست.
- عملیات حساس از مسیر تأیید صریح عبور می‌کنند.
- API برای استفاده محلی تنظیم شده است. پیش از میزبانی عمومی، احراز هویت، مدیریت نشست امن، محدودسازی نرخ درخواست و سیاست‌های استقرار امن باید اضافه شوند.
- کلیدها و توکن‌ها را در کد یا مخزن Git قرار نده.

## تست‌ها

```powershell
pytest -q
cd frontend
npm run build
```
