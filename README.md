# داري — تشغيل وربط Supabase

## إعداد `.env`

انسخ `.env.example` إلى `.env` ثم ضع القيم التالية:

```env
VITE_SUPABASE_URL=https://<project-ref>.supabase.co
VITE_SUPABASE_ANON_KEY=<publishable-or-anon-key>
VITE_GOOGLE_MAPS_API_KEY=<restricted-browser-key>
```

- خذ رابط المشروع والمفتاح العام من إعدادات API في Supabase. لا تضع `service_role` أو أي سر خادمي في الواجهة.
- مفتاح Google Maps اختياري؛ التطبيق الحالي يفتح روابط Google Maps ولا يستخدم Maps JavaScript API. عند استخدامه، قيّده بنطاقات الموقع وواجهات Google المطلوبة.
- تُضمّن قيم Supabase العامة في نسخة الواجهة عند البناء. لا ترفع `.env` إلى Git؛ `.env.example` هو قالب القيم فقط.

## تفعيل Supabase

يتطلب التشغيل Node.js وnpm.

1. أنشئ مشروع Supabase، ثم افتح **SQL Editor** وشغّل كامل الملف `supabase/schema.sql`. ينشئ هذا جدولي `properties` و`favorites`، وسياسات RLS، وحاوية الصور العامة `property-images` وسياسات رفعها وإدارتها.
2. من **Authentication → Providers** فعّل مزود البريد الإلكتروني وكلمة المرور. اضبط Site URL وRedirect URLs على نطاق النشر، وأضف `http://localhost:5173/**` للتطوير المحلي.
3. انسخ `.env.example` إلى `.env` واملأ القيم الفعلية.
4. شغّل التطبيق:

   ```powershell
   npm.cmd install
   npm.cmd run dev
   ```

   افتح `http://localhost:5173`. يتولى `npm run dev` إنشاء نسخة الويب المهيأة من `.env` ثم تشغيلها.

للنشر الآلي على GitHub Pages، اختر **GitHub Actions** كمصدر النشر من إعدادات **Settings → Pages**. سير العمل `.github/workflows/deploy.yml` يبني الموقع ويرفع محتويات `www` إلى الرابط `https://kacireyacine21-dotcom.github.io/dari-pages/`. لإتاحة خدمات Supabase، أضف المتغيرات العامة `VITE_SUPABASE_URL` و`VITE_SUPABASE_ANON_KEY` و`VITE_GOOGLE_MAPS_API_KEY` ضمن **Settings → Secrets and variables → Actions → Variables**. لا تضع مفتاح `service_role` في المتصفح أو ضمن متغيرات البناء.

للنشر اليدوي، شغّل `npm run build` وانشر **محتويات** `www` في جذر artifact الخاص بـ Pages، وليس مجلد `www` كمسار فرعي. استخدم مفتاح Supabase العام فقط؛ RLS هو حد الصلاحيات، وليس إخفاء المفتاح.
