"""Seed categories, routes, products, and clients from the analytics PDFs."""

from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.sales_distribution.models import (
    Client,
    ClientType,
    Product,
    ProductCategory,
    Route,
)


CATEGORIES = [
    ('3010', 'مجموعة الرغيف', 1),
    ('3020', 'مجموعة الروتي', 2),
    ('3030', 'مجموعة البان ومشتقاته', 3),
    ('3040', 'مجموعة المخبوزات', 4),
    ('3050', 'مجموعة المعجنات', 5),
    ('3060', 'مجموعة الكيك', 6),
    ('3070', 'مجموعة المعسليات', 7),
    ('3080', 'مجموعة بسكويت وبيتفورات', 8),
    ('3090', 'مجموعة الترت والجاتو', 9),
    ('3200', 'مجموعة اصناف خارجيه', 10),
    ('3300', 'مجموعة التالف', 11),
]

ROUTES = [
    (1, 'خط توزيع المنصورة', 'ردفان'),
    (2, 'خط توزيع القاهرة والشيخ', 'منتظر'),
    (3, 'خط توزيع المعلا', 'يونس'),
    (4, 'خط توزيع البساتين', 'مامون المطوع'),
    (5, 'خط توزيع الكراع والفيوش', 'عبدالفتاح'),
    (6, 'خط توزيع خور مكسر', 'عبدالعزيز'),
    (7, 'خط توزيع بير احمد', 'أحمد الطباخ'),
]

# Sample products per category (name, unit, price)
PRODUCTS = [
    ('رغيف', '3010', 'كيس', 450),
    ('رغيف أبيض كبير', '3010', 'كيس', 450),
    ('روتي صندوق', '3020', 'حبة', 90),
    ('روتي فرنسي', '3020', 'حبة', 80),
    ('بان برجر', '3030', 'كيس', 700),
    ('بان أصفر', '3030', 'كيس', 500),
    ('فطائر جبن', '3040', 'حبة', 500),
    ('كرواسون', '3040', 'حبة', 300),
    ('معجنات', '3050', 'حبة', 400),
    ('انجلش وسط', '3060', 'حبة', 400),
    ('معسليات', '3070', 'صحن', 500),
    ('بيتيفورات', '3080', 'صحن', 500),
    ('ترتة', '3090', 'حبة', 6000),
]

CLIENTS = [
    ('3201', 'مبيعات خط١-المنصورة', ClientType.CASH),
    ('3202', 'مبيعات خط٢-القاهرة و الشيخ', ClientType.CASH),
    ('3203', 'مبيعات خط٣-التواهي و المعلا', ClientType.CASH),
    ('3204', 'مبيعات خط٤-البساتين', ClientType.CASH),
    ('3205', 'مبيعات خط٥-الكراع والفيوش', ClientType.CASH),
    ('3206', 'مبيعات خط٦-خور مكسر', ClientType.CASH),
    ('3207', 'مبيعات خط٧-بير احمد', ClientType.CASH),
    ('3210', 'مبيعات خط٠١-لحج', ClientType.CASH),
    ('3101', 'مبيعات مفرش الصباح', ClientType.CASH),
    ('3105', 'مبيعات مفرش المساء', ClientType.CASH),
    ('4201', 'مطعم الطويل السياحي', ClientType.CREDIT),
    ('4203', 'مطعم نكهة عدنية', ClientType.CREDIT),
    ('4102', 'مخابز حلب الشهباء', ClientType.CREDIT),
    ('4603', 'الموزع انس الغولي', ClientType.CASH),
    ('4604', 'الموزع/ سلمان الجماعي', ClientType.CASH),
]


class Command(BaseCommand):
    help = 'Seed sales_distribution master data from analytics PDFs'

    def handle(self, *args, **options):
        cat_map = {}
        for code, name, order in CATEGORIES:
            cat, _ = ProductCategory.objects.update_or_create(
                code=code,
                defaults={'name': name, 'sort_order': order, 'is_active': True},
            )
            cat_map[code] = cat
        self.stdout.write(f'Categories: {ProductCategory.objects.count()}')

        for code, name, dist in ROUTES:
            Route.objects.update_or_create(
                code=code,
                defaults={
                    'route_name': name,
                    'distributor_name': dist,
                    'is_active': True,
                },
            )
        self.stdout.write(f'Routes: {Route.objects.count()}')

        for name, cat_code, unit, price in PRODUCTS:
            Product.objects.update_or_create(
                name=name,
                category=cat_map[cat_code],
                defaults={
                    'unit': unit,
                    'default_price': Decimal(str(price)),
                    'is_active': True,
                },
            )
        self.stdout.write(f'Products: {Product.objects.count()}')

        for code, name, ctype in CLIENTS:
            Client.objects.update_or_create(
                code=code,
                defaults={'name': name, 'client_type': ctype, 'is_active': True},
            )
        self.stdout.write(f'Clients: {Client.objects.count()}')
        self.stdout.write(self.style.SUCCESS('sales_distribution seed OK'))
