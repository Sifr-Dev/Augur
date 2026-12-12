<div align="center">

<p align="center"><img src="assets/brand/product.svg" alt="Augur" width="64" height="64"></p>

# Augur

**عرض توضيحي لتقييم احتمال إلغاء الاشتراك في Python القياسية: ستة معاملات مضبوطة يدويًا، ودرجة واحدة، وفئة مخاطرة. ليس نموذجًا مدرَّبًا.**

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/PYTHON-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=05070a">
  <img alt="Runtime deps: none" src="https://img.shields.io/badge/RUNTIME_DEPS-0-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 34 passing" src="https://img.shields.io/badge/TESTS-34_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml/badge.svg">
</p>

[English](README.md) | **العربية**

</div>

<div dir="rtl">

## ما هو Augur

يحوّل Augur أربع قيم عن العميل إلى درجة واحدة وفئة مخاطرة من ثلاث. المشروع
مرجع لمسار التقييم كاملًا: تحقق من المدخلات، وتعبير لوجستي، وحساب آمن
عدديًا، ونتيجة مصنّفة، وقارئ ملفات، وواجهة سطر أوامر، ونقطة نهاية JSON.
وقت التشغيل هو مكتبة Python القياسية، ولا حزم خارجية. المشروع موجه للمهندسين
الذين يريدون مثالًا صغيرًا وقابلًا للتفتيش لمسار التقييم كاملًا، وللقارئ الذي
يريد أن يطابق كل ادعاء في توثيق النموذج الكود الفعلي.

</div>

```text
z = intercept
  + tenure          * w_tenure
  + monthlyCharges  * w_monthlyCharges
  + totalCharges    * w_totalCharges
  + w_contract_<selected type>

p = 1 / (1 + exp(-z))
```

<div dir="rtl">

`tenure` عدد أشهر بقاء العميل، و`monthlyCharges` قيمة الفاتورة الشهرية،
و`totalCharges` إجمالي ما دُفع، ونوع العقد واحد من `Month-to-month` أو
`One year` أو `Two year`. تُصنَّف الدرجة `HIGH` عندما تكون `p > 0.65`،
و`MEDIUM` عندما تكون `p > 0.35`، وإلا `LOW`. المقارنة تجري على اللوجيت لا على
الاحتمال المقرَّب، فتكون الحدود دقيقة عند العتبة نفسها.

المعاملات في `model_weights.json` من اختياري، ووضعتها يدويًا. مدة أطول تخفض
الدرجة، وفاتورة شهرية أعلى ترفعها، وإجمالي مدفوعات أكبر يخفضها قليلًا، والعقد
الشهري يضيف أكبر قدر، والعقد لسنتين يخصم أكبر قدر. الأرقام مستديرة، واخترتها
لينتشر ملف العينة المرفق على الفئات الثلاث. لم يُشتق أي معامل من بيانات ولم
يُعاير على نتيجة.

الملف المدخل كائن JSON يحمل مصفوفة `customers`:

</div>

```json
{
  "customers": [
    {
      "id": "c-1001",
      "tenure": 2,
      "monthlyCharges": 95.5,
      "totalCharges": 191.0,
      "contractType": "Month-to-month"
    }
  ]
}
```

<div dir="rtl">

الحقول الأربعة إلزامية. الحقل `id` اختياري، وإن غاب فتُستخدم القيمة
`record-N`. الحقول الرقمية الثلاثة يجب أن تكون منتهية وغير سالبة. نوع العقد
حساس لحالة الأحرف ويطابق أحد الأنواع الثلاثة حرفيًا.

**Augur عرض توضيحي، وليس نموذجًا تنبؤيًا.** لا مجموعة بيانات، ولا تدريب، ولا
تقسيم تحقق، ولا رقم دقة أو AUC، ولا معايرة، ولا تحليل عدالة. لا توجد علاقة
مثبتة بين هذه الدرجة وإلغاء الاشتراك الحقيقي، فلا تُستخدم للحكم على عميل.

المطلوب Python 3.10 أو أحدث. لا خطوة تثبيت.

## البدء السريع

</div>

```sh
git clone https://github.com/Sifr-Dev/Augur.git
cd Augur
python3 src/inference.py --input samples/customers.json
```

<div dir="rtl">

الخرج على Python 3.14.10:

</div>

```text
ID       TENURE   MONTHLY      TOTAL  CONTRACT          SCORE  RISK
c-1001        2     95.50     191.00  Month-to-month   0.9003  HIGH
c-1002        8     72.25     578.00  Month-to-month   0.8106  HIGH
c-1003       18     70.00    1260.00  One year         0.3684  MEDIUM
c-1004       34     55.50    1887.00  Two year         0.0515  LOW
c-1005        1    110.00     110.00  Month-to-month   0.9254  HIGH
c-1006       16     75.00    1200.00  One year         0.4134  MEDIUM
6 customers scored: 3 HIGH, 2 MEDIUM, 1 LOW
```

<div dir="rtl">

عمود `SCORE` هو الاحتمال مقرَّبًا إلى أربع خانات للعرض فقط. المكتبة تعيد القيمة
الكاملة، مثل `0.900280936592814`.

تشغيل الاختبارات:

</div>

```sh
python3 -m unittest discover -s tests -v
```

```text
Ran 34 tests in 1.832s

OK
```

<div dir="rtl">

## تقييم ملف آخر

مرّر أي ملف بالبنية نفسها:

</div>

```sh
python3 src/inference.py --input path/to/customers.json
```

<div dir="rtl">

يفشل الأمر برسالة واحدة على الخطأ القياسي ورمز خروج 2 عند غياب الملف، أو
JSON غير صالح، أو مصفوفة `customers` فارغة، أو حقل ناقص، أو قيمة سالبة، أو نوع
عقد غير معروف:

</div>

```text
error: record 1 tenure must not be negative
```

<div dir="rtl">

الأمر `python3 src/inference.py` بلا `--input` يقيّم عميل العرض الثابت ويطبع
`Churn Probability: 0.7373` و`Risk Level: HIGH`. ولمعاملات مختلفة بنفس الأسماء
استخدم `--weights path/to/model.json`.

## نقطة نهاية HTTP

الخادم يغلّف الدالة نفسها:

</div>

```sh
python3 -c "import sys; sys.path.insert(0,'api'); import churn; from http.server import ThreadingHTTPServer; ThreadingHTTPServer(('127.0.0.1',8900), churn.handler).serve_forever()"
```

```sh
curl -X POST localhost:8900/ \
  -H 'Content-Type: application/json' \
  -d '{"tenure":12,"monthlyCharges":60,"totalCharges":720,"contractType":"Month-to-month"}'
```

```json
{"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
```

<div dir="rtl">

ترويسة `Content-Type` إلزامية. الأمر `curl -d` وحده يرسل
`application/x-www-form-urlencoded` فيستقبل 415. الحقل الناقص يأخذ قيمة المثال
من `DEFAULT_INPUT` وهي `12` و`60` و`720` و`Month-to-month`، وهذه قيم مثال لطلب
جزئي ولا تمثل استيفاءً مدرَّبًا.

نقطة النهاية بلا مصادقة ولا حدّ معدل ولا TLS، فشغّلها على localhost.

## التحقق

</div>

```sh
python3 -m compileall -q src api scripts tests
python3 -m ruff check --select E9,F --output-format=concise .
python3 -m unittest discover -s tests -v
python3 src/inference.py --input samples/customers.json
python3 scripts/train_model.py --check
```

<div dir="rtl">

الخرج الفعلي من الإصدار الذي يصفه هذا الملف:

</div>

```text
$ python3 -m ruff check --select E9,F --output-format=concise .
All checks passed!

$ python3 -m unittest discover -s tests -v
Ran 34 tests in 1.832s

OK

$ python3 scripts/train_model.py --check
[OK] model_weights.json matches the illustrative export; no training performed
```

<div dir="rtl">

تغطي الاختبارات الـ 34 ملف المعاملات، ودالة التقييم، وحدود الفئات الصارمة،
وأطراف السيجمويد، والتحقق من السجلات والملفات، وعقد HTTP على مستوى المقبس،
وخرج سطر الأوامر. يشغّل CI المجموعة نفسها على Python 3.10 و3.12 و3.14، ومهمة
منفصلة تثبّت جدول العينة وفحص ملف المعاملات.

قياس الأداء الوحيد الموجود هو دورة HTTP محلية من 300 طلب متتالٍ: الوسيط 0.537
مللي ثانية، والمئين 99 عند 0.802 مللي ثانية، والأقصى 11.985 مللي ثانية على
AMD Ryzen 7 7435HS. القياس يخص خادم HTTP القياسي، ولا يقول شيئًا عن جودة
التنبؤ.

## التوثيق

- [docs/architecture.md](docs/architecture.md): المدخلات والتقييم والخرج ومعالجة
  الأخطاء بالتفصيل.
- [docs/limits.md](docs/limits.md): المعاملات اليدوية، وانعدام التحقق
  والمعايرة وتحليل العدالة.
- [docs/ar/](docs/ar/): المستندان نفسهما بالعربية.

## الحدود

- المعاملات توضيحية، وأي خرج عرض لمسار الحساب لا تنبؤ عن عميل حقيقي.
- لا بيانات ولا تدريب ولا تقييم ولا معايرة ولا مراقبة انحراف.
- أربعة مدخلات فقط، فالدرجة لا تصف سلوك الحساب.
- عتبات ثابتة عند 0.35 و0.65، وليست اختيارًا حساسًا للتكلفة.
- محوّل HTTP نموذج محلي بلا مصادقة ولا حدّ معدل ولا TLS.

<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="assets/brand/lockup-horizontal-light.svg"><img src="assets/brand/lockup-horizontal-dark.svg" alt="Sifr" width="240"></picture><br><sub><a href="https://sifr.is-a.dev/p/augur/">Augur</a> · part of <a href="https://sifr.is-a.dev">Sifr</a> · <a href="assets/brand/README.md">Brand assets</a></sub></p>

## الترخيص

MIT. حقوق النشر (c) 2026 Mohamed Salahy. راجع [LICENSE](LICENSE).

</div>
