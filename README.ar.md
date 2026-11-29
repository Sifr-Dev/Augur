<div align="center">

<img src="assets/negative-mark.svg" alt="Negative" width="64">

# Augur

**نموذج أولي لتقييم احتمالية إلغاء الاشتراك (churn) بمكتبة Python القياسية فقط، ويصرّح بأنه ليس نموذجًا مدرَّبًا.**

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/PYTHON-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=05070a">
  <img alt="Runtime deps: none" src="https://img.shields.io/badge/RUNTIME_DEPS-0-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 23 passing" src="https://img.shields.io/badge/TESTS-23_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml/badge.svg">
</p>

[English](README.md) | **العربية**

</div>

<div dir="rtl">

## نظرة عامة

Augur مقياس صغير بلا اعتماديات: الخصائص `tenure` و`monthlyCharges` و
`totalCharges` ونوع عقد بترميز one-hot تمرّ عبر ستة معاملات وحد ثابت
(intercept)، ثم دالة سيجمويد آمنة عدديًا، ثم تصنيف إلى ثلاث فئات:
`HIGH` عندما يكون الاحتمال أكبر من 0.65، و`MEDIUM` عندما يكون أكبر من 0.35،
وإلا `LOW`. الدالة `predict_churn` نفسها تخدم عرضًا من سطر الأوامر ونقطة نهاية
JSON عبر `BaseHTTPRequestHandler`.

الكود يُستورد من `src/`، والمستودع `Sifr-Dev/Augur`، وخادم HTTP يعرّف نفسه
بـ `Augur/1.0`.

**هذا نموذج أولي وليس نموذجًا مدرَّبًا.** الأوزان في `model_weights.json`
توضيحية وموضوعة يدويًا. لا مجموعة بيانات مرفقة، ولا تدريب يُنفَّذ، و**لا يُدَّعى
أي رقم دقة أو AUC أو معايرة**.

## ما هو وما ليس

- **هو**: خط أنابيب تقييم كامل وقابل للاختبار — تحقق من المدخلات، وحساب
  لوجيتي، وسيجمويد مستقرة، وتصنيف بحدود صارمة، وواجهة HTTP صغيرة.
- **ليس**: نموذجًا تعلّم آليًا، ولا خدمة إنتاجية، ولا مصدرًا لأي تقدير عن عميل
  حقيقي.

## القدرات الحالية

- **تقييم حتمي** — `predict_churn` في `src/inference.py`؛ السيجمويد دقيقة عند
  الصفر وآمنة من الفائض في القيم الكبيرة (`tests/test_inference.py`).
- **حدود صارمة** — `HIGH` فوق 0.65، و`MEDIUM` فوق 0.35، مُختبرة عند الحدود
  تمامًا (`test_thresholds_are_strict_and_exact`).
- **تحقق من الميزات** — القيم غير المنتهية، والأنواع الخاطئة، ومدة الاشتراك
  السالبة، وأنواع العقود غير المعروفة تُرفض بأخطاء مصنفة
  (`InputValidationError` في `src/inference.py`).
- **عرض CLI** — `python3 src/inference.py` يطبع نتيجة ثابتة ويخرج بالرمز 0؛
  وCI يثبّت الخرج الحرفي (`Churn Probability: 0.7373` و`Risk Level: HIGH`).
- **نقطة نهاية JSON** — `POST /` مع `Content-Type: application/json`؛ و415
  لنوع وسائط آخر، و405 لبقية الأفعال، و400 للأجسام المجزأة أو JSON غير
  الصالح، وسقف جسم 16 KiB (`api/churn.py` و`tests/test_http.py`).
- **فحص الأثر** — `python3 scripts/train_model.py --check` يتحقق من تطابق
  الأوزان المرفقة مع التصدير التوضيحي ويقول صراحةً إن التدريب لم يحدث.
- **بلا حزم وقت تشغيل خارجية** — `requirements.txt` يوثّق أن التشغيل بمكتبة
  Python القياسية فقط (`json` و`math` و`os` و`http.server`).
- **23 اختبارًا** بـ `unittest` من المكتبة القياسية
  (`python3 -m unittest discover -s tests`).
- **مصفوفة CI** — Python 3.10 و3.12 و3.14 للترجمة والفحص والاختبارات، مع مهمة
  منفصلة لعقد CLI.

## المتطلبات

- Python 3.10 أو أحدث (اختُبر بـ 3.14.10).
- لا حزم خارجية وقت التشغيل. `ruff` مطلوب فقط للفحص (وثبّته CI بإصدار
  مثبَّت: `ruff==0.17.6`).

## التثبيت

</div>

```sh
git clone https://github.com/Sifr-Dev/Augur.git
cd Augur
python3 -m unittest discover -s tests -v
```

<div dir="rtl">

لا خطوة `pip install` للتشغيل؛ الاستيراد من `src/` مباشرة. إن أردت تثبيت أداة
الفحص:

</div>

```sh
python3 -m pip install ruff==0.17.6
```

<div dir="rtl">

## البدء السريع

</div>

```sh
python3 src/inference.py
python3 -m unittest discover -s tests -v
```

<div dir="rtl">

تشغيل المعالج وتقييم طلب:

</div>

```sh
python3 -c "import sys; sys.path.insert(0,'api'); import churn; from http.server import ThreadingHTTPServer; ThreadingHTTPServer(('127.0.0.1',8899), churn.handler).serve_forever()"
```

```sh
curl -X POST localhost:8899/ \
  -H 'Content-Type: application/json' \
  -d '{"tenure":12,"monthlyCharges":60,"totalCharges":720,"contractType":"Month-to-month"}'
# {"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
```

<div dir="rtl">

ترويسة `Content-Type` إلزامية: `curl -d` وحده يرسل
`application/x-www-form-urlencoded` فيستقبل 415.

## الاستخدام

### سطر الأوامر

</div>

```text
$ python3 src/inference.py
Churn Probability: 0.7373
Risk Level: HIGH
```

<div dir="rtl">

القيم مثبتة في `demo_prediction()`: مدة 12، وفاتورة شهرية 60، وإجمالي 720،
وعقد شهري.

### الاستيراد في برنامج آخر

</div>

```python
import sys
sys.path.insert(0, "src")
from inference import load_model, predict_churn

weights, intercept = load_model()
probability, risk = predict_churn(
    tenure=12,
    monthly_charges=60,
    total_charges=720,
    contract_type="Month-to-month",
    weights=weights,
    intercept=intercept,
)
print(probability, risk)
```

<div dir="rtl">

### نقطة نهاية HTTP

`POST /` مع جسم JSON. الحقول الثلاثة الرقمية ونوع العقد اختيارية في الجسم:
القيم الناقصة تُملأ من `DEFAULT_INPUT` في `api/churn.py` (12 و60 و720 و
`Month-to-month`)، وهذه قيم مثال لا استيفاء مدرَّب.

استجابة النجاح:

</div>

```json
{"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
```

<div dir="rtl">

استجابة الخطأ:

</div>

```json
{"error": {"code": "unsupported_media_type", "message": "Content-Type must be application/json"}}
```

<div dir="rtl">

#### رموز الحالة

| الحالة | الرمز | متى |
|---|---|---|
| `200` | — | تقييم ناجح. |
| `400` | `invalid_json` | جسم ليس UTF-8 أو ليس JSON صالحًا. |
| `400` | `invalid_input` | نوع خاطئ، قيمة غير منتهية، عقد غير مدعوم، أو جسم ليس كائنًا. |
| `400` | `empty_body` | `Content-Length: 0`. |
| `400` | `invalid_content_length` | ترويسة طول غير صحيحة أو سالبة. |
| `400` | `invalid_encoding` | ترميز نقل مجزأ (`Transfer-Encoding`) غير مدعوم. |
| `405` | — | فعل غير `POST`/`OPTIONS`؛ والترويسة `Allow: POST, OPTIONS`. |
| `413` | `request_too_large` | الجسم أكبر من 16 KiB. |
| `415` | `unsupported_media_type` | نوع الوسائط ليس `application/json`. |
| `500` | `model_unavailable` | تعذّر تحميل `model_weights.json` أو فشل التحقق منه. |

`OPTIONS /` يعيد `204` مع ترويسات CORS
(`Access-Control-Allow-Methods: POST, OPTIONS`)، وكل الاستجابات تحمل
`Access-Control-Allow-Origin: *`.

### دلالات التصنيف

- يُحسب اللوجيت (logit) `z` ثم يُقارن بحدود لوغاريتمية:
  `HIGH_LOGIT = log(0.65/0.35)` و`MEDIUM_LOGIT = log(0.35/0.65)`.
- `HIGH` إذا `z > HIGH_LOGIT`، و`MEDIUM` إذا `z > MEDIUM_LOGIT`، وإلا `LOW`.
- التصنيف على اللوجيت لا على الاحتمال المقرّب، لتجنّب اعتماد الحدود على
  التقريب المزدوج.
- السيجمويد تُعاد صياغتها للوجيت السالب لتجنّب الفائض في الطرفين.

### مخطط أثر النموذج

</div>

```json
{
  "intercept": -0.85,
  "features": {
    "tenure": -0.045,
    "monthlyCharges": 0.018,
    "totalCharges": -0.00015,
    "contract_Month-to-month": 1.45,
    "contract_One year": 0.05,
    "contract_Two year": -1.25
  }
}
```

<div dir="rtl">

`load_model` يرفض أي ملف ناقص أو يحتوي قيمًا غير منتهية (`ModelConfigError`).
و`predict_churn` يعيد التحقق من الأوزان والحد الثابت حتى عند تمريرها مباشرةً.

## المعمارية

| الملف | الدور |
|---|---|
| `model_weights.json` | «النموذج»: حد ثابت زائد ستة معاملات موضوعة يدويًا |
| `src/inference.py` | `predict_churn`، التحقق من المدخلات، السيجمويد، عرض CLI |
| `api/churn.py` | محوّل `BaseHTTPRequestHandler` (415/405/400/413، سقف 16 KiB) |
| `scripts/train_model.py` | يكتب/يفحص الأثر التوضيحي؛ لا ينفّذ تدريبًا |
| `tests/test_inference.py` | التقييم، التحقق، الحدود، حالات السيجمويد الطرفية |
| `tests/test_http.py` | عقد HTTP على مستوى المقبس، التزامن، الحدود |
| `tests/test_cli_and_export.py` | عقد خرج CLI وتصدير الأثر |

## البناء والاختبار

</div>

```sh
python3 -m compileall -q src api scripts tests
python3 -m ruff check --select E9,F --output-format=concise .
python3 -m unittest discover -s tests -v
python3 src/inference.py
python3 scripts/train_model.py --check
```

<div dir="rtl">

### نتائج التحقق

نُفِّذت في 2026-11-29 على Linux x86-64 (7.3.6-zen1) بـ Python 3.14.10:

</div>

```text
$ python3 -m unittest discover -s tests -v
Ran 23 tests in 1.622s
OK

$ python3 -c "..."  # عرض CLI
Churn Probability: 0.7373
Risk Level: HIGH

$ python3 scripts/train_model.py --check
[OK] model_weights.json matches the illustrative export; no training performed
```

<div dir="rtl">

CI يشغّل المجموعة نفسها على Python 3.10 و3.12 و3.14، مع مهمة منفصلة تثبّت خرج
CLI وفحص الأثر.

## الأداء

دورة HTTP محلية لطلب تقييم واحد، 300 طلب متتالٍ، الخادم والعميل على المضيف
نفسه.

- **العتاد:** AMD Ryzen 7 7435HS (8C/16T)، Linux 7.3.6-zen1 x86_64.
- **الحمل:** جسم المثال الموثّق، معالج `http.server` متعدد الخيوط.
- **الطريقة:** مؤقت Python `urllib` حول الطلب والاستجابة، بلا تجاهل تسخين،
  ويشمل تحليل HTTP وترميز JSON.

</div>

```text
n=300  p50 0.553 ms  p99 0.824 ms  max 17.688 ms
```

<div dir="rtl">

المقياس نفسه بضع عمليات ضرب؛ ما قيس هو خادم HTTP القياسي، لا نموذج. ولا يوجد
قياس دقة لأن النموذج غير مدرَّب.

## القيود

- **المعاملات توضيحية وغير مُتحقَّق منها.** أي خرج عرض لخط الأنابيب، وليس
  تنبؤًا عن عميل حقيقي.
- لا بيانات، ولا خط تدريب، ولا تقييم، ولا معايرة، ولا مراقبة انحراف.
- ثلاث ميزات رقمية فقط ونوع عقد one-hot؛ لا شرائح مدة، ولا إضافات خدمة، ولا
  تاريخ حساب.
- حدود مخاطر ثابتة في الكود، بلا اختيار عتبات حساسة للتكلفة.
- `api/churn.py` يرسل `Access-Control-Allow-Origin: *` وبلا مصادقة أو تحديد
  معدل أو TLS؛ نقطة نهاية نموذج أولي محلي.
- المعالج يقرأ الجسم في الذاكرة بسقف 16 KiB ويرفض ترميز النقل المجزأ.
- `requirements.txt` خالٍ عمدًا من حزم وقت التشغيل؛ أي نموذج حقيقي سيحتاج
  اعتماديات تدريب غير موجودة في المستودع.

## خارطة الطريق (غير مُنفَّذة)

- التدريب على مجموعة بيانات churn حقيقية مرخّصة، والإبلاغ عن الدقة/AUC مع
  تقسيم قابل للتكرار.
- توثيق أصل المعاملات: كود التدريب وهاش البيانات وتقرير التقييم في المستودع.
- معايرة الاحتمالات وعتبات مبنية على التكلفة.
- ميزات إضافية والتحقق من ترميز one-hot.
- سطح خدمة محصَّن (مصادقة، تحديد معدل، TLS) إن غادر هذا النطاق المحلي.
- حزمة تشغيل (المستودع مكتبة/معالج وليس خدمة منشورة).

## استكشاف الأخطاء

**`curl -d` يعيد 415.** أضف `-H 'Content-Type: application/json'`؛ `curl`
وحده يرسل نوع وسائط النماذج.

**`400 invalid_json`.** تأكد أن الجسم UTF-8 وكائن JSON صالح. القيم `NaN` و
`Infinity` مرفوضة صراحةً حتى لو قبلها مفكك JSON في Python.

**`400 invalid_input` مع `contractType`.** القيم المسموحة فقط:
`Month-to-month` و`One year` و`Two year`، بحساسية حالة الأحرف.

**`400 invalid_encoding`.** أرسل `Content-Length` بدل `Transfer-Encoding:
chunked`؛ المعالج لا يفك الترميز المجزأ.

**`413 request_too_large`.** الجسم يتجاوز 16 KiB. أرسل الحقول الأربعة فقط.

**`500 model_unavailable`.** `model_weights.json` مفقود أو غير صالح. شغّل
`python3 scripts/train_model.py --check`؛ فإن فشل فأعد التصدير بـ
`python3 scripts/train_model.py` (يكتب القيم التوضيحية نفسها، ولا يدرّب).

**`405` على `GET /`.** نقطة النهاية تقبل `POST` و`OPTIONS` فقط؛ راجع ترويسة
`Allow`.

**النتيجة `LOW` رغم مدة اشتراك طويلة.** طبيعي: المعامل `tenure` سالب صغير
(-0.045)، والأثر الأكبر لنوع العقد. الأوزان توضيحية ولا تعبّر عن بيانات.

**`Address already in use`.** المنفذ 8899 مستخدم؛ غيّره في أمر التشغيل، وليس
في الكود.

**`ruff` يبلّغ عن قواعد خارج `E9,F`.** CI يفحص `E9` و`F` فقط عمدًا؛ المجموعة
الأوسع ليست نظيفة في هذه الشجرة ولا يُدَّعى خلاف ذلك.

## روابط

- [README بالإنجليزية](README.md)
- [الترخيص MIT](LICENSE)

## الترخيص

MIT. راجع [LICENSE](LICENSE).


</div>
