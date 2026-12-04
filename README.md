# SequreDCS

پژوهش دربارهٔ عامل دفاعی سبک برای پایش آفلاین رخدادهای RTU و دیسپاچینگ در پست برق، با تمرکز بر IEC 60870-5-101 و IEC 60870-5-104.

- [راهنمای ادامه و بازاجرای نتایج](docs/resume.md)
- [دفتر پیشرفت و تصمیم‌ها](docs/progress.md)
- [مراحل اجرا و معیار پذیرش](docs/roadmap.md)
- [معیار انتخاب دیتاست و ثبت مقالات](docs/research/evidence.md)
- [پرامپت‌های پژوهش و پیاده‌سازی](prompts/workflows.md)
- [قواعد کار در مخزن](AGENTS.md)

وضعیت فعلی: ثبت طرح پژوهش و آغاز بررسی قابلیت مقایسهٔ داده‌ها. آزمون دریافت و خواندن فایل نامزد IEC 104 با `python code/check_dataset.py` اجرا می‌شود. مسیر `paper/` هنگام تدوین مقاله ایجاد می‌شود.

[باز کردن آزمون ورودی در Google Colab](https://colab.research.google.com/github/mydeveloper2023/SequreDCS/blob/main/code/notebooks/01_dataset_check.ipynb)

اجرای پیش‌فرض فقط گزارش را نمایش می‌دهد. گزینهٔ `SAVE_TO_DRIVE` گزارش JSON را پس از مجوز Google در `MyDrive/SequreDCS/dataset-checks` ذخیره می‌کند.

[اولین ارزیابی نرخ هشدار روی ترافیک عادی IEC 104](docs/runs/normal-baseline.md)

[اجرای مدل آزمایشی یادگیری ماشین IEC 104 در Colab](https://colab.research.google.com/github/mydeveloper2023/SequreDCS/blob/main/code/notebooks/02_isolation_forest_pilot.ipynb) · [روش و نتیجهٔ آزمایش](docs/runs/isolation-forest-pilot.md)
