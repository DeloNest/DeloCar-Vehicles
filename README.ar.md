<div dir="rtl">

<p align="left"><a href="README.md">English</a> | <strong>العربية</strong></p>

# مكتبة صور سيارات DeloCar

مكتبة صور سيارات موحدة وشفافة الخلفية (`WebP`) مخصصة لمشغّل السيارات **DeloCar**، مرتّبة حسب **الشركة ← الموديل ← الجيل (السنوات)** وتُقدَّم مباشرة عبر GitHub وjsDelivr CDN دون الحاجة إلى مفتاح API.

- تتضمن المكتبة **113 سيارة أساسية** مأخوذة من [dobbygl/allbrands-api](https://github.com/dobbygl/allbrands-api) بترخيص `CC-BY-4.0`.
- أي سيارة أو جيل جديد يُضاف ويُرفع إلى هذا المستودع يظهر تلقائيًا في تطبيق **DeloCar** دون الحاجة لتحديث ملف APK.

## إضافة سيارة أو جيل جديد

### 1. تثبيت الأدوات (مرة واحدة)
```bash
pip install -r tools/requirements.txt
# اختياري لتفريغ الخلفية تلقائيًا:
pip install rembg
# اختياري لتحويل صورة حقيقية إلى نفس أسلوب الاستوديو الأبيض عبر Gemini:
pip install google-genai
```

### 2. إضافة سيارة واحدة
ضع صورة السيارة في مجلد `inbox/` ثم نفّذ:
```bash
# تحويل صورة حقيقية إلى نفس أسلوب المكتبة الأبيض مع تفريغ الخلفية:
set GEMINI_API_KEY=your_key_here
python tools/add_car.py inbox/accord.jpg --brand honda --model accord --years 2008-2012 --ai --remove-bg

# أو إذا كانت الصورة جاهزة وتحتاج فقط إلى تفريغ الخلفية والتحويل إلى WebP:
python tools/add_car.py inbox/accord.png --brand honda --model accord --years 2008-2012 --remove-bg
```

### 3. إضافة مجموعة سيارات دفعة واحدة (Batch)
سمِّ الصور داخل `inbox/` وفق هذا النمط:
```text
inbox/honda__accord__2008-2012.jpg
inbox/toyota__camry__2012-2017.jpg
inbox/toyota__land-cruiser__2016-2021.jpg
```
ثم نفّذ:
```bash
python tools/add_car.py --batch --ai --remove-bg
```

### 4. رفع التحديث إلى GitHub
```bash
git add cars index.json
git commit -m "feat: add new vehicle generations"
git push
```
بمجرد الرفع، سيتعرف تطبيق **DeloCar** على السيارات الجديدة تلقائيًا.

## الترخيص

الصور الأساسية مرخّصة بموجب [CC BY 4.0](LICENSE).

</div>
