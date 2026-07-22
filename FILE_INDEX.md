# فهرس الملفات - File Index
## Student Input Form Package

### الملفات الأساسية / Core Files

#### صفحة النموذج الرئيسية / Main Form Page
- **frontend/dashboard/pages/1_Student_Input_Form.py**
  - الملف الرئيسي لصفحة إدخال بيانات الطالب
  - يحتوي على واجهة Streamlit كاملة
  - يرسل البيانات إلى Backend API

#### التطبيق الرئيسي / Main Application
- **frontend/dashboard/app.py**
  - نقطة البداية للتطبيق
  - إدارة الصفحات والتنقل
  - إعدادات Streamlit

#### التكامل مع الخادم / Server Integration
- **backend/api/main.py**
  - API FastAPI الرئيسي
  - معالجة طلبات النموذج
  - إرجاع النتائج والخيارات

### نماذج البيانات / Data Models

#### نموذج الطالب / Student Form Model
- **backend/api/models/student_form_model.py**
  - تعريف بنية البيانات
  - التحقق من صحة الإدخال
  - تحويل البيانات إلى JSON

### الإعدادات والتكوين / Configuration

#### خيارات الإدخال / Input Options
- **backend/api/config/input_options.py**
  - القائمة المتاحة للتخصصات
  - المستويات الأكاديمية
  - المهارات التقنية
  - الرتب الوظيفية
  - إلخ

#### متغيرات البيئة / Environment Variables
- **backend/api/config/env.py**
  - إعدادات الاتصال بالقاعدة
  - مفاتيح API
  - إعدادات الأمان

### قاعدة البيانات / Database

#### إعدادات الاتصال / Database Connection
- **backend/api/db/database.py**
  - إعدادات الاتصال بـ PostgreSQL
  - إنشاء الجلسات

#### نماذج قاعدة البيانات / Database Models
- **backend/api/db/models.py**
  - تعريف جداول قاعدة البيانات
  - العلاقات بين الجداول

### المصادقة والتبعيات / Authentication & Dependencies

#### المصادقة / Authentication
- **backend/api/dependencies/auth.py**
  - التحقق من بيانات المستخدم
  - إدارة الجلسات

#### عميل المصادقة (Frontend) / Auth Client
- **frontend/dashboard/auth_client.py**
  - إدارة المصادقة على الواجهة الأمامية
  - حفظ بيانات المستخدم
  - معالجة تسجيل الدخول

### أدوات مساعدة / Utilities

#### معالجة PDF
- **backend/api/utils/pdf_wrapper.py**
  - تحويل البيانات إلى PDF

#### تطبيع البيانات
- **backend/api/utils/profile_normalizer.py**
  - تنظيف وتطبيع بيانات المدخلات

#### التخزين
- **backend/api/utils/storage.py**
  - إدارة التخزين والملفات

#### أدوات الواجهة الأمامية
- **frontend/dashboard/utils.py**
  - دوال مساعدة للواجهة الأمامية

### التصميم والثيم / Styling & Theme

#### ملف الثيم
- **frontend/dashboard/theme.py**
  - تعريف الألوان والأنماط
  - إعدادات التصميم

#### الصور والموارد
- **frontend/dashboard/assets/banner.png**
  - صور الغلاف والبنر

### المتطلبات والنشر / Requirements & Deployment

#### متطلبات Python
- **requirements.txt**
  - جميع مكتبات Python المطلوبة

#### متطلبات Streamlit
- **requirements_streamlit.txt**
  - المكتبات الإضافية لـ Streamlit

#### ملفات Docker
- **Dockerfile**
  - صورة Docker الأساسية
  - بيئة التطوير

- **Dockerfile.streamlit**
  - صورة Docker المتخصصة لـ Streamlit
  - إعدادات التشغيل

#### Docker Compose
- **docker-compose.yml**
  - إعدادات تشغيل الخدمات
  - إدارة قاعدة البيانات والخدمات

### الوثائق / Documentation

#### ملف التعليمات الأصلي
- **README.md**
  - ملف التعليمات الأصلي من المشروع

#### دليل الاستخدام
- **THIS_IS_THE_FORM_README.md**
  - دليل شامل لاستخدام الحزمة
  - تعليمات التثبيت والتشغيل

#### فهرس الملفات (هذا الملف)
- **FILE_INDEX.md**
  - وصف مفصل لكل ملف

---

## كيفية الاستخدام في مشروع جديد / How to Use in New Project

1. انسخ المجلد **THIS IS THE FORM** كاملاً إلى مشروعك الجديد
2. ادرس ملف **THIS_IS_THE_FORM_README.md** لفهم البنية
3. ثبت المتطلبات: pip install -r requirements.txt requirements_streamlit.txt
4. قم بإعداد متغيرات البيئة في **backend/api/config/env.py**
5. شغل التطبيق: streamlit run frontend/dashboard/app.py

---

تم إنشاء هذا الملف بواسطة نظام جمع الملفات
