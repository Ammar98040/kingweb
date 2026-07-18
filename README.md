# مخابز الملك — نظام التوزيع والمبيعات

## النشر الموصى به: Render (مجاني للتجربة)
اتبع الخطوات في [DEPLOY_RENDER.md](DEPLOY_RENDER.md)  
الملف الأساسي: [render.yaml](render.yaml)  
توثيق رسمي: https://render.com/docs/deploy-django

## تشغيل محلي
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_lines
python manage.py seed_sales_distribution
python manage.py runserver
```

## دخول تجريبي
- الموقع مفتوح بدون تسجيل
- `/admin/` → المستخدم `admin` / كلمة المرور `admin123`
- التحليلات: `/sales/`
- لوحة الإدارة: `/panel/`
