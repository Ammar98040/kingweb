"""
أمر تعبئة الخطوط السبعة + الأصناف + عملاء الآجل من تقارير PDF.
الاستخدام: python manage.py seed_lines
"""

from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.distribution_sales.models import Client, DistributionLine, Product, UnitType


LINES = [
    {'code': 1, 'name': 'خط المنصورة', 'distributor_name': 'ردفان', 'area': 'المنصورة'},
    {'code': 2, 'name': 'خط التوزيع 2', 'distributor_name': 'منتظر', 'area': 'القاهرة الشيخ'},
    {'code': 3, 'name': 'خط التوزيع 3', 'distributor_name': 'يونس', 'area': ''},
    {'code': 4, 'name': 'خط 4', 'distributor_name': 'مامون المطوع', 'area': ''},
    {'code': 5, 'name': 'خط 5', 'distributor_name': 'عبدالفتاح', 'area': ''},
    {'code': 6, 'name': 'خط التوزيع 6', 'distributor_name': 'عبدالعزيز', 'area': 'خور مكسر'},
    {'code': 7, 'name': 'خط بير أحمد', 'distributor_name': 'أحمد الطباخ', 'area': 'بير أحمد'},
]

# (الاسم, الوحدة, حجم العبوة, السعر الافتراضي)
PRODUCTS = [
    ('رغيف', UnitType.BAG, 8, 450),
    ('رغيف أبيض كبير', UnitType.BAG, 6, 450),
    ('رغيف أبيض', UnitType.BAG, None, 370),
    ('رغيف أحمر', UnitType.BAG, 6, 450),
    ('رغيف أحمر كبير', UnitType.BAG, None, 400),
    ('روتي فرنسي', UnitType.PIECE, None, 80),
    ('روتي صندوق', UnitType.PIECE, None, 90),
    ('روتي أحمر', UnitType.PIECE, 6, 80),
    ('روتي أحمر بالحبة', UnitType.PIECE, None, 80),
    ('روتي شوفان', UnitType.PIECE, None, 300),
    ('روتي مطحون', UnitType.KILO, None, 1000),
    ('مالصق', UnitType.PIECE, None, 80),
    ('شوفان', UnitType.BAG, None, 300),
    ('فطائر دخن', UnitType.PIECE, None, 400),
    ('فطائر نخالة', UnitType.BAG, None, 300),
    ('فطائر بر', UnitType.PIECE, None, 300),
    ('فطائر سمسم', UnitType.PIECE, None, 300),
    ('فطائر جبن', UnitType.PIECE, None, 500),
    ('فطائر جبن صغير', UnitType.PIECE, None, 250),
    ('كرواسون', UnitType.PIECE, None, 300),
    ('كرواسون صغير', UnitType.PIECE, None, 300),
    ('بيتزاء', UnitType.PIECE, None, 400),
    ('سلس كبير', UnitType.PIECE, None, 800),
    ('سلس', UnitType.BAG, None, 500),
    ('سلس صغير', UnitType.BAG, None, 500),
    ('بان برجر', UnitType.BAG, 4, 700),
    ('بان أصفر', UnitType.BAG, 6, 500),
    ('بان برجر أحمر', UnitType.BAG, None, 600),
    ('بان تمر', UnitType.PIECE, None, 150),
    ('بان حبة', UnitType.PIECE, None, 150),
    ('موكا', UnitType.PIECE, None, 150),
    ('موكا صغير', UnitType.PIECE, 4, 120),
    ('موكا طلبية', UnitType.PIECE, None, 120),
    ('بيتيفورات', UnitType.PLATE, None, 500),
    ('بسبوسة كبير', UnitType.PIECE, None, 900),
    ('بسبوسة شوكولاتة', UnitType.PIECE, None, 1000),
    ('معسليات', UnitType.PLATE, None, 500),
    ('شابورا', UnitType.PLATE, None, 500),
    ('لبن', UnitType.BAG, None, 400),
    ('شمار', UnitType.BAG, None, 400),
    ('اسفنج', UnitType.PIECE, None, 900),
    ('انجلش صغير', UnitType.PIECE, None, 300),
    ('انجلش وسط', UnitType.PIECE, None, 400),
    ('انجلش كبير', UnitType.PIECE, None, 500),
    ('مدور', UnitType.PIECE, None, 400),
    ('خلية كبير', UnitType.TRAY, None, 600),
    ('خلية صغير', UnitType.PLATE, None, 400),
    ('كدم', UnitType.PIECE, None, 200),
    ('دونات', UnitType.PLATE, None, 500),
    ('ترتة 6 ألف', UnitType.PIECE, None, 6000),
    ('بر ونخالة', UnitType.PIECE, None, 300),
    ('معجنات', UnitType.PIECE, None, 400),
]

CREDIT_CLIENTS = {
    1: ['النخيل', 'حلب', 'مجان', 'شركة المفلحي', 'المصنع فواز', 'زيد'],
    2: ['القاهرة', 'سلمان', 'بباي', 'الدار', 'مجان', 'ردفان', 'عبدالوالي'],
    3: ['ميلانو', 'حلب مجان', 'الرحبي', 'نشات', 'عبدالعزيز', 'عبدالوالي'],
    4: ['الفندق', 'حمزة', 'مجان', 'الشهباء', 'هزيم', 'منتظر', 'المصنع'],
    5: ['سوبر الولي', 'اصيل السقاف', 'مطعم عدن', 'المعسكر', 'الاخوة مجان'],
    6: ['برنس', 'حلب', 'أبو عزت', 'يونس', 'مجان', 'انس', 'عبدالوالي'],
    7: ['رامز ومجان', 'بن سيناء', 'حوف', 'سوبر المفلحي', 'المفرش', 'حلب', 'المصنع'],
}


class Command(BaseCommand):
    help = 'Seed the 7 distribution lines, products, and credit clients'

    def handle(self, *args, **options):
        line_map = {}
        for data in LINES:
            line, created = DistributionLine.objects.update_or_create(
                code=data['code'],
                defaults={
                    'name': data['name'],
                    'distributor_name': data['distributor_name'],
                    'area': data['area'],
                    'is_active': True,
                },
            )
            line_map[data['code']] = line
            status = 'created' if created else 'updated'
            self.stdout.write(f'  [{status}] line code={line.code}')

        for i, (name, unit, pack, price) in enumerate(PRODUCTS):
            Product.objects.update_or_create(
                name=name,
                unit_type=unit,
                pack_size=pack,
                defaults={
                    'default_price': Decimal(str(price)),
                    'is_active': True,
                    'sort_order': i,
                },
            )
        self.stdout.write(self.style.SUCCESS(f'Products: {Product.objects.count()}'))

        client_count = 0
        for code, names in CREDIT_CLIENTS.items():
            line = line_map[code]
            for name in names:
                is_free = 'مجان' in name
                Client.objects.update_or_create(
                    name=name,
                    line=line,
                    defaults={
                        'is_credit_client': True,
                        'is_free': is_free,
                        'is_active': True,
                    },
                )
                client_count += 1

        self.stdout.write(self.style.SUCCESS(f'Credit clients: {client_count}'))
        self.stdout.write(self.style.SUCCESS('Seed completed successfully.'))
