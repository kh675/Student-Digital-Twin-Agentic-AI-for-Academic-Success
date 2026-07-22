# Student Input Form - Complete Package

## ملف شامل لصفحة نموذج إدخال الطالب

هذا المجلد يحتوي على جميع الملفات المطلوبة لتشغيل صفحة نموذج إدخال البيانات (Student Input Form) بشكل مستقل.

## البنية المجلدية

`
THIS IS THE FORM/
├── frontend/
│   └── dashboard/
│       ├── app.py                           # التطبيق الرئيسي
│       ├── auth_client.py                   # عميل المصادقة
│       ├── theme.py                         # ملف الثيم والألوان
│       ├── utils.py                         # الدوال المساعدة
│       ├── pages/
│       │   └── 1_Student_Input_Form.py     # صفحة النموذج الرئيسية
│       └── assets/
│           └── banner.png                   # صور الغلاف
│
├── backend/
│   └── api/
│       ├── main.py                          # API الرئيسي
│       ├── models/
│       │   └── student_form_model.py       # نموذج بيانات الطالب
│       ├── config/
│       │   ├── env.py                       # إعدادات البيئة
│       │   └── input_options.py            # خيارات الإدخال المتاحة
│       ├── dependencies/
│       │   └── auth.py                      # تبعيات المصادقة
│       ├── db/
│       │   ├── database.py                  # إعدادات قاعدة البيانات
│       │   └── models.py                    # نماذج قاعدة البيانات
│       └── utils/
│           ├── pdf_wrapper.py               # معالجة ملفات PDF
│           ├── profile_normalizer.py        # تطبيع البيانات
│           └── storage.py                   # إدارة التخزين
│
├── requirements.txt                        # المتطلبات الأساسية
├── requirements_streamlit.txt              # متطلبات Streamlit
├── docker-compose.yml                      # إعدادات Docker Compose
├── Dockerfile                              # صورة Docker الأساسية
├── Dockerfile.streamlit                    # صورة Docker لـ Streamlit
├── README.md                               # ملف التعليمات الأصلي
└── THIS_IS_THE_FORM_README.md             # هذا الملف

## كيفية الاستخدام

### 1. متطلبات النظام
- Python 3.9 أو أحدث
- PostgreSQL (اختياري للميزات المتقدمة)
- Docker و Docker Compose (للنشر)

### 2. التثبيت

#### الطريقة الأولى: محلياً مع Python
\\\ash
# تثبيت المتطلبات
pip install -r requirements_streamlit.txt
pip install -r requirements.txt

# تشغيل التطبيق
streamlit run frontend/dashboard/app.py
\\\

#### الطريقة الثانية: مع Docker
\\\ash
docker-compose up --build
\\\

### 3. الملفات المهمة

#### صفحة النموذج الرئيسية
- **frontend/dashboard/pages/1_Student_Input_Form.py**
  - تحتوي على واجهة المستخدم لإدخال بيانات الطالب
  - توفر خيارات متعددة للتخصصات والمستويات الأكاديمية والمهارات
  - ترسل البيانات إلى الـ Backend API

#### نموذج البيانات
- **backend/api/models/student_form_model.py**
  - يحدد هيكل بيانات النموذج
  - يحتوي على التحقق من صحة البيانات
  - يوفر التحويل الآلي للبيانات

#### خيارات الإدخال
- **backend/api/config/input_options.py**
  - يحتوي على جميع القوائم المتاحة (التخصصات، المهارات، إلخ)
  - يمكن تحديثه بسهولة لإضافة خيارات جديدة

## الميزات

✓ واجهة مستخدم سهلة الاستخدام
✓ معالجة شاملة للبيانات
✓ تكامل مع API الخلفية
✓ المصادقة والأمان
✓ دعم اللغة العربية
✓ نشر سهل مع Docker

## الملفات الإضافية

- **docker-compose.yml**: إعدادات Docker
- **Dockerfile**: صورة Docker الأساسية
- **Dockerfile.streamlit**: صورة Docker المخصصة لـ Streamlit
- **requirements.txt**: جميع متطلبات Python
- **requirements_streamlit.txt**: متطلبات Streamlit الإضافية

## ملاحظات مهمة

1. تأكد من توفر متغيرات البيئة المطلوبة قبل التشغيل
2. تحقق من الاتصال بقاعدة البيانات قبل البدء
3. تأكد من أن جميع المنافذ المطلوبة متاحة
4. استخدم ملف .env لتخزين المتغيرات الحساسة

## الدعم

للمزيد من المعلومات، راجع README.md الأصلي.

---
تم إنشاء هذا المجلد بواسطة نظام جمع الملفات
