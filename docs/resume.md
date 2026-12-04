# راهنمای ادامهٔ پژوهش

آخرین نسخهٔ کد و نتایج آزمایشی پیش از توقف در Commit `2f4a7f7` ثبت شده‌اند. این صفحه برای شروع دوباره از یک checkout تازه نوشته شده است.

## دامنه و وضعیت

موضوع مقالهٔ دوم دکتری، عامل سبک و توضیح‌پذیر برای پایش آفلاین ارتباط RTU پست برق با دیسپاچینگ در IEC 60870-5-101 و IEC 60870-5-104 است. حفاظت ارتباط و احراز هویت در معماری بررسی می‌شوند. نتیجهٔ مقاله باید از پروژهٔ آزموده‌شده تولید شود. GitHub مرجع کد و مستندات است، Colab برای اجرای آزمایش‌ها و Drive برای خروجی‌های مجاز پیش‌بینی شده است. مسیر ساده و قابل‌بازتولید در اولویت است.

- [نقشهٔ راه و معیار پذیرش](roadmap.md)، [قواعد مخزن](../AGENTS.md) و [پرامپت‌ها](../prompts/workflows.md).
- [دفتر پیشرفت](progress.md) و [شواهد منابع و دیتاست](research/evidence.md).
- سه بستهٔ پژوهشی مرور و ۱۰۱ مسیر نمایه شدند. [فهرست موضوعی در دفتر پیشرفت](progress.md) مسیر بازیابی کار را نشان می‌دهد. نمایهٔ کامل در فایل محلی `dcs-source-index.md` در فضای کاری Cloud ایجاد شد. پیوست‌های خام و نمایهٔ دارای نام فایل‌های شخصی در مخزن ذخیره نشده‌اند.
- خانوادهٔ BUT-IEC104-I در بازنشر بررسی شد. فایل عادی ۵۸٬۹۳۰ ردیف و ۱۶ ستون داشت. انتخاب دیتاست اصلی به منشأ مستند شبکهٔ برق، نسخه و مجوز روشن و دو مطالعهٔ مستقل قابل تطبیق وابسته است.
- [نوت‌بوک ورودی](../code/notebooks/01_dataset_check.ipynb) اسکریپت را از Commit ثابت GitHub می‌گیرد. سلول پیش‌فرض در Python محیط Cloud آزموده شد. مجوز و ذخیره در Drive شخصی و اجرای مستقیم Colab هنوز تأیید نشده‌اند.
- عامل قابل نصب روی RTU، ارزیابی IEC 101، مقایسهٔ نهایی مدل‌ها و بازنویسی LaTeX هنوز انجام نشده‌اند.

## بازاجرای نتیجه‌های ثبت‌شده

از ریشهٔ checkout، با Python 3 و curl اجرا کنید. فایل‌های داده در پوشهٔ موقت می‌مانند.

```bash
set -euo pipefail
run_dir=$(mktemp -d)
source_url='https://raw.githubusercontent.com/bodapatisaikrishna/Resilient-Cybersecurity-in-Smart-Grid-ICS-Communication/725110c90b3be28e738938ab37b4c2a31edbf187'
curl -fsS "${source_url}/normal-traffic.csv" -o "${run_dir}/normal.csv"
curl -fsS "${source_url}/connection-loss.csv" -o "${run_dir}/connection-loss.csv"
python code/check_dataset.py --file "${run_dir}/normal.csv"
python code/normal_baseline.py "${run_dir}/normal.csv" > "${run_dir}/normal.json"
python code/normal_baseline.py "${run_dir}/normal.csv" --scenario "${run_dir}/connection-loss.csv" > "${run_dir}/scenario.json"
diff -u docs/runs/normal-baseline.json "${run_dir}/normal.json"
diff -u docs/runs/connection-loss.json "${run_dir}/scenario.json"
```

[خط مبنا](runs/normal-baseline.md) روی پنجره‌های پایانی فایل عادی ۳۸٫۱۴٪ و ۴۰٫۶۸٪ هشدار داد. برای [فایل سناریوی قطع ارتباط](runs/connection-loss.md) با همان آستانه‌ها مقدارها ۲۱٫۸۰٪ و ۲۳٫۳۶٪ بودند. این مقادیر نرخ هشدار پنجره‌ای هستند. بازهٔ وقوع رخداد در فایل بررسی‌شده مشخص نیست.

## نقطهٔ شروع بعدی

اول زمان‌مهرها و دسترسی به برچسب شروع و پایان رخداد را بررسی کن. اگر بازه‌های معتبر پیدا شدند، یک خط مبنای سادهٔ فاصله از آخرین پیام روی دادهٔ آفلاین بسنج و نتیجه را در دفتر پیشرفت ثبت کن. بررسی انتشار اصلی و مقالات را طبق جدول شواهد ادامه بده. مقایسهٔ نهایی و بازنویسی مقاله پس از تثبیت داده و اجرای مستقل انجام شوند.
