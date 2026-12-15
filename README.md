# DeloCar Vehicles Library

مكتبة صور السيارات المجانية والشفافة (`WebP`) الخاصة بلانشر **DeloCar**، مرتّبة حسب **الشركة ← الموديل ← الجيل (السنوات)** وتُقدَّم مباشرة عبر GitHub + jsDelivr CDN مجانًا وبدون أي مفتاح API.

- تبدأ المكتبة بـ **113 سيارة جاهزة** مدمجة من [dobbygl/allbrands-api](https://github.com/dobbygl/allbrands-api) (رخصة `CC-BY-4.0`).
- أي سيارة أو جيل جديد تضيفه هنا وتدفعه إلى GitHub يظهر تلقائيًا في تطبيق **DeloCar** بدون الحاجة لتحديث الـ APK!

## كيف تضيف سيارة أو جيل جديد؟

### 1. تثبيت الأدوات مرة واحدة
```bash
pip install -r tools/requirements.txt
# اختياري لتفريغ الخلفية تلقائيًا:
pip install rembg
# اختياري لتحويل أي صورة حقيقية إلى نفس أسلوب المكتبة الأبيض عبر Gemini:
pip install google-genai
```

### 2. إضافة سيارة واحدة
ضع صورة السيارة في مجلد `inbox/` ثم نفّذ:
```bash
# تحويل صورة حقيقية إلى نفس أسلوب المكتبة الأبيض + تفريغ الخلفية:
set GEMINI_API_KEY=your_key_here
python tools/add_car.py inbox/accord.jpg --brand honda --model accord --years 2008-2012 --ai --remove-bg

# أو إذا الصورة جاهزة وتحتاج فقط تفريغ خلفية وتحويل WebP:
python tools/add_car.py inbox/accord.png --brand honda --model accord --years 2008-2012 --remove-bg
```

### 3. إضافة مجموعة سيارات دفعة واحدة (Batch)
سمِّ الصور داخل `inbox/` بهذا النمط:
```text
inbox/honda__accord__2008-2012.jpg
inbox/toyota__camry__2012-2017.jpg
inbox/toyota__land-cruiser__2016-2021.jpg
```
ثم نفّذ:
```bash
python tools/add_car.py --batch --ai --remove-bg
```

### 4. رفع التحديث على GitHub
```bash
git add cars index.json
git commit -m "feat: add new vehicle generations"
git push
```
بمجرد الرفع، سيتعرف تطبيق **DeloCar** على السيارات الجديدة تلقائيًا!
