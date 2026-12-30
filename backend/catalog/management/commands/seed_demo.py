import io
from datetime import time

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from PIL import Image, ImageDraw, ImageFont

from catalog.demo_data import PRODUCTS
from catalog.models import Category, Manufacturer, Product, ProductAttribute, ProductImage
from content.models import FaqItem, HomeAdvantage, MenuItem, Page, SiteSettings
from delivery.models import DeliverySlot, DeliveryZone, PickupPoint, ShopSettings
from loyalty.models import LoyaltySettings
from notifications.models import NotificationTemplate
from promotions.models import Banner, PromoCode

PALETTE = {
    "pelmeni": ((140, 46, 46), (244, 214, 176)),
    "vareniki": ((92, 107, 74), (232, 224, 196)),
    "salaty": ((70, 110, 78), (226, 236, 214)),
    "supy": ((156, 78, 42), (246, 220, 190)),
    "vtorye": ((122, 62, 48), (242, 214, 188)),
    "sendvichi": ((168, 112, 52), (248, 230, 196)),
    "zavtraki": ((176, 132, 70), (255, 244, 220)),
    "deserty": ((150, 78, 96), (250, 220, 226)),
    "pirogi": ((120, 54, 42), (244, 214, 184)),
    "vypechka": ((176, 120, 64), (255, 236, 206)),
    "drugoe": ((84, 92, 110), (226, 230, 236)),
    "myaso-ryba": ((58, 92, 122), (214, 230, 240)),
    "frambini": ((150, 40, 62), (255, 220, 228)),
    "napitki": ((70, 96, 140), (214, 228, 246)),
}


class Command(BaseCommand):
    help = "Наполняет магазин демо-каталогом СЫТЫЙ"

    def add_arguments(self, parser):
        parser.add_argument("--refresh-images", action="store_true", help="Перерисовать изображения товаров")

    def handle(self, *args, **options):
        self.refresh_images = options.get("refresh_images", False)
        self.seed_settings()
        categories = self.seed_categories()
        manufacturer = Manufacturer.objects.get_or_create(slug="sytyy", defaults={"name": "Собственное производство"})[0]
        self.seed_home_manufacturers()
        self.seed_products(categories, manufacturer)
        self.seed_users()
        self.stdout.write(self.style.SUCCESS("Демо-данные загружены"))

    def seed_settings(self):
        ShopSettings.objects.update_or_create(
            pk=1,
            defaults={
                "min_order_amount": 100,
                "city_delivery_price": 400,
                "free_delivery_from": 3000,
                "pickup_enabled": True,
                "delivery_enabled": True,
                "work_hours": "ежедневно с 8:00 до 22:00",
                "opens_at": time(8, 0),
                "closes_at": time(22, 0),
                "phone": "+7 994 000-08-18",
                "email": "hello@sitiy.local",
            },
        )
        LoyaltySettings.objects.update_or_create(
            pk=1,
            defaults={
                "is_enabled": True,
                "cashback_percent": 3,
                "max_spend_percent": 100,
                "bonus_ttl_days": 180,
                "welcome_bonus": 0,
            },
        )
        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                "site_name": "СЫТЫЙ",
                "tagline": "Доставка домашней еды",
                "brand_subtitle": "гастромаркет",
                "about_short": (
                    "Гастромаркет во Владивостоке: домашние блюда, выпечка, полуфабрикаты ручной лепки "
                    "и фермерские продукты. Готовим без усилителей вкуса и консервантов."
                ),
                "footer_text": (
                    "Домашняя еда, полуфабрикаты ручной лепки и выпечка во Владивостоке. "
                    "Работаем ежедневно с 8:00 до 22:00."
                ),
                "cookie_text": "Мы используем cookie, чтобы сохранять корзину, вход и выбранный способ получения заказа.",
                "search_placeholder": "Найти блюдо, категорию или артикул",
                "catalog_title": "Каталог",
                "hits_title": "Хиты продаж",
                "new_title": "Новинки",
                "promo_title": "Выгодные предложения",
                "faq_title": "Популярные вопросы",
                "manufacturers_title": "Используем качественные продукты для собственного производства",
            },
        )
        PickupPoint.objects.get_or_create(
            name="Чуркин",
            defaults={"address": "Владивосток, ул. Калинина, 11А", "work_hours": "8:00–22:00"},
        )
        PickupPoint.objects.get_or_create(
            name="Красного Знамени",
            defaults={"address": "Владивосток, проспект Красного Знамени, 160А", "work_hours": "8:00–22:00"},
        )
        DeliveryZone.objects.get_or_create(
            name="Владивосток",
            defaults={"price": 400, "free_from": 3000, "is_default": True, "extra_keywords": ""},
        )
        DeliveryZone.objects.get_or_create(
            name="ЖК Золотой Рог",
            defaults={"price": 100, "free_from": 3000, "extra_keywords": "золотой рог"},
        )
        DeliveryZone.objects.get_or_create(
            name="За городом",
            defaults={"price": 800, "free_from": None, "extra_keywords": "трудовое, де-фриз, русская, загород"},
        )
        slots = []
        for hour in range(10, 22):
            slots.append((hour, 0, hour, 30))
            if hour < 21:
                slots.append((hour, 30, hour + 1, 0))
        slots.append((21, 30, 22, 0))
        for start_h, start_m, end_h, end_m in slots:
            DeliverySlot.objects.get_or_create(
                start_time=time(start_h, start_m),
                end_time=time(end_h, end_m),
                defaults={"capacity": 20, "is_active": True},
            )
        PromoCode.objects.get_or_create(
            code="SYTYY10",
            defaults={"discount_type": "percent", "discount_value": 10, "min_order_amount": 1500, "max_uses": 500},
        )
        slides = [
            ("Пельмени из Хогвартса", "Новинка", "Соберите коллекцию карточек и получите приз", "/product/pelmeni-iz-hogvartsa", "Смотреть", "#8c2b28", 1),
            ("Новогоднее меню", "Праздник", "Готовые блюда и пироги к семейному столу", "/catalog/gotovaya-eda", "Заказать", "#6b2a24", 2),
            ("Доставка до двери", "Владивосток", "По городу 400 ₽, бесплатно от 3 000 ₽", "/pages/dostavka", "Условия", "#3d5342", 3),
            ("Пироги как дома", "Выпекаем каждый день", "Большие пироги с мясом, ягодами и рыбой", "/catalog/pirogi", "Выбрать пирог", "#7a3b24", 4),
            ("Карта лояльности", "Кешбэк 3%", "Копите бонусы и оплачивайте ими покупки", "/pages/loyalnost", "Подробнее", "#8a6230", 5),
            ("Полуфабрикаты ручной лепки", "Из морозилки на сковороду", "Пельмени, вареники и домашние заготовки", "/catalog/polufabrikaty", "В каталог", "#4d3a32", 6),
        ]
        for title, kicker, subtitle, link, button, color, order in slides:
            banner, _ = Banner.objects.update_or_create(
                title=title,
                defaults={
                    "kicker": kicker,
                    "subtitle": subtitle,
                    "link": link,
                    "button_text": button,
                    "bg_color": color,
                    "theme": "light",
                    "sort_order": order,
                    "is_active": True,
                },
            )
            banner.image.save(f"slide-{order}.jpg", self.make_banner(title, subtitle, color), save=True)
        Banner.objects.exclude(title__in=[item[0] for item in slides]).update(is_active=False)
        faqs = [
            ("Готовая еда", "Вы готовите блюдо после заказа?", "Да. Блюдо готовится после заказа, но на полках всегда есть свежие обеды, пироги и десерты."),
            ("Готовая еда", "Порции не маленькие? Сколько грамм?", "Порции сытные, обычно 250–350 г — чтобы наесться и не переесть."),
            ("Готовая еда", "Супы густые?", "Да, супы густые и сытные."),
            ("Готовая еда", "Выпечка только с утра?", "Нет, сдобу выпекаем в течение дня, когда полки начинают пустеть."),
            ("Готовая еда", "В составе есть усилители вкуса или консерванты?", "Нет. Состав натуральный, без усилителей вкуса и консервантов."),
            ("Полуфабрикаты", "Можно заказать на развес?", "Большую часть полуфабрикатов можно взять от 100 г, если это указано в карточке товара."),
            ("Полуфабрикаты", "Сколько хранятся в морозилке?", "До 180 дней при соблюдении условий хранения."),
            ("Доставка", "Есть ли бесплатная доставка?", "Да, по городу бесплатно от 3 000 ₽. Иначе доставка 400 ₽."),
            ("Доставка", "Можно выбрать время?", "Да, доступны интервалы по 30 минут с 10:00 до 22:00."),
            ("Доставка", "Доставляете за город?", "Да, цена зависит от района. Точный тариф считается при оформлении."),
        ]
        for index, (group, question, answer) in enumerate(faqs, start=1):
            FaqItem.objects.update_or_create(
                question=question,
                defaults={"group": group, "answer": answer, "sort_order": index, "is_published": True},
            )
        pages = [
            ("Доставка и оплата", "dostavka", "Курьером по городу — 400 ₽, бесплатно при заказе от 3000 ₽. Самовывоз: ул. Калинина, 11А и пр. Красного Знамени, 160А. Оплата при получении: наличные, карта или QR. Тарифы можно изменить в админ-панели."),
            ("О нас", "o-nas", "СЫТЫЙ — семейный гастромаркет во Владивостоке. Готовим по домашним рецептам, без усилителей вкуса и консервантов. Можно забрать заказ самостоятельно или получить доставку до двери."),
            ("Система лояльности", "loyalnost", "1 бонус = 1 ₽. Кешбэк 3% после выполнения заказа. Бонусами можно оплатить до 100% покупки. Правила настраиваются в разделе лояльности."),
            ("Политика конфиденциальности", "privacy", "Мы обрабатываем имя, телефон, email и адрес доставки только для исполнения заказа. Данные не передаются третьим лицам, кроме случаев, необходимых для доставки и оплаты."),
            ("Публичная оферта", "offer", "Оформляя заказ, покупатель подтверждает состав, стоимость и способ получения. Итоговая сумма рассчитывается на сервере и фиксируется в заказе."),
            ("Согласие на обработку персональных данных", "consent", "Покупатель даёт согласие на обработку персональных данных, указанных при оформлении заказа, для связи и доставки."),
        ]
        for index, (title, slug, body) in enumerate(pages):
            Page.objects.update_or_create(
                slug=slug,
                defaults={"title": title, "body": body, "seo_title": title, "sort_order": index, "is_published": True},
            )
        advantages = [
            ("Готовим после заказа", "Блюдо собирают, когда вы уже оформили заказ. На полках всегда есть свежие обеды и пироги."),
            ("Честный состав", "Без усилителей вкуса и консервантов. Порции 250–350 г — чтобы наесться."),
            ("Кешбэк 3%", "Копите бонусы и оплачивайте ими покупки. 1 бонус = 1 ₽."),
        ]
        for index, (title, text) in enumerate(advantages, start=1):
            HomeAdvantage.objects.update_or_create(
                title=title,
                defaults={"text": text, "sort_order": index, "is_published": True},
            )
        menu_items = [
            ("Доставка", "/pages/dostavka", MenuItem.Location.HEADER, 10),
            ("Каталог", "/catalog", MenuItem.Location.FOOTER, 10),
        ]
        for label, url, location, order in menu_items:
            MenuItem.objects.update_or_create(
                label=label,
                location=location,
                defaults={"url": url, "sort_order": order, "is_published": True},
            )
        templates = [
            (
                NotificationTemplate.Event.ORDER_CREATED_CUSTOMER,
                "Заказ {number} принят",
                "Здравствуйте, {name}! Заказ {number} на сумму {total} ₽ принят. Мы свяжемся с вами для подтверждения.",
            ),
            (
                NotificationTemplate.Event.ORDER_CREATED_STAFF,
                "Новый заказ {number}",
                "Поступил заказ {number} от {name}, {phone}. Сумма {total} ₽. Адрес: {address}",
            ),
            (
                NotificationTemplate.Event.ORDER_STATUS,
                "Статус заказа {number}: {status}",
                "{name}, статус заказа {number} изменён: {status}.",
            ),
            (
                NotificationTemplate.Event.ORDER_CANCELLED,
                "Заказ {number} отменён",
                "{name}, заказ {number} отменён. Если оплата уже прошла, возврат оформит менеджер.",
            ),
        ]
        for event, subject, body in templates:
            NotificationTemplate.objects.update_or_create(
                event=event, defaults={"subject": subject, "body": body, "is_active": True}
            )

    def seed_categories(self):
        tree = [
            ("Готовая еда", "gotovaya-eda", [
                ("Завтраки", "zavtraki"),
                ("Салаты", "salaty"),
                ("Супы", "supy"),
                ("Вторые блюда", "vtorye"),
                ("Сэндвичи и роллы", "sendvichi"),
                ("Десерты", "deserty"),
            ]),
            ("Полуфабрикаты", "polufabrikaty", [
                ("Пельмени", "pelmeni"),
                ("Вареники", "vareniki"),
                ("Мясо и рыба", "myaso-ryba"),
                ("Другое", "drugoe"),
            ]),
            ("Пироги", "pirogi", []),
            ("Выпечка", "vypechka", []),
            ("Frambini", "frambini", []),
            ("Напитки", "napitki", []),
        ]
        result = {}
        for order, (name, slug, children) in enumerate(tree):
            parent, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "sort_order": order,
                    "is_active": True,
                    "show_in_header": True,
                    "seo_title": name,
                    "seo_h1": name,
                },
            )
            result[slug] = parent
            for child_order, (child_name, child_slug) in enumerate(children):
                child, _ = Category.objects.update_or_create(
                    slug=child_slug,
                    defaults={
                        "name": child_name,
                        "parent": parent,
                        "sort_order": child_order,
                        "is_active": True,
                        "show_in_header": False,
                        "seo_title": child_name,
                        "seo_h1": child_name,
                    },
                )
                result[child_slug] = child
        return result

    def seed_home_manufacturers(self):
        from pathlib import Path

        from django.conf import settings
        from django.core.files import File

        items = [
            ("Гурман-М", "gurman-m", "gurman-m.jpg", 1),
            ("Prodinvest", "prodinvest", "prodinvest.jpg", 2),
            ("Компания Викинг", "viking", "vlmk.jpg", 3),
            ("Pacific", "pacific", "pacific.jpg", 4),
            ("ВРК", "vrk", "evraz.jpg", 5),
            ("Леко", "leko", "leko.jpg", 6),
        ]
        media_root = Path(settings.MEDIA_ROOT)
        for name, slug, filename, order in items:
            manufacturer, _ = Manufacturer.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "show_on_home": True, "sort_order": order},
            )
            source = media_root / "manufacturers" / filename
            if source.exists() and (self.refresh_images or not manufacturer.logo):
                with source.open("rb") as handle:
                    manufacturer.logo.save(filename, File(handle), save=True)

    def seed_products(self, categories, manufacturer):
        for index, row in enumerate(PRODUCTS):
            slug, name, sku, category_slug, price, old_price, unit_label, weight, flags, stock, description, composition = row
            flags = set(flags.split(",")) if flags else set()
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    "category": categories[category_slug],
                    "manufacturer": manufacturer,
                    "name": name,
                    "slug": slug,
                    "short_description": description[:240],
                    "description": description,
                    "composition": composition,
                    "storage_conditions": "Хранить согласно этикетке. Полуфабрикаты — в морозильной камере до 180 дней.",
                    "shelf_life": "180 дней в заморозке" if category_slug in {"pelmeni", "vareniki", "drugoe", "myaso-ryba"} else "Указан на упаковке",
                    "unit": "pack",
                    "unit_label": unit_label,
                    "weight_grams": weight,
                    "price": price,
                    "old_price": old_price,
                    "stock": stock,
                    "min_quantity": 1,
                    "quantity_step": 1,
                    "is_available": True,
                    "is_active": True,
                    "is_new": "new" in flags,
                    "is_popular": "popular" in flags,
                    "is_recommended": "recommended" in flags,
                    "is_promo": "promo" in flags or old_price is not None,
                    "popularity": 100 - index,
                    "seo_title": name,
                    "seo_h1": name,
                    "seo_description": description[:280],
                },
            )
            ProductAttribute.objects.get_or_create(product=product, name="Вес", defaults={"value": unit_label})
            ProductAttribute.objects.get_or_create(product=product, name="Производитель", defaults={"value": manufacturer.name})
            if self.refresh_images or not product.images.exists():
                for old in product.images.all():
                    old.image.delete(save=False)
                    old.delete()
                image = self.make_image(name, category_slug)
                ProductImage.objects.create(product=product, image=image, alt=name, is_main=True)

    def make_banner(self, title, subtitle, color):
        hex_color = color.lstrip("#")
        rgb = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
        image = Image.new("RGB", (2400, 900), rgb)
        draw = ImageDraw.Draw(image)
        lighter = tuple(min(255, c + 42) for c in rgb)
        deeper = tuple(max(0, c - 28) for c in rgb)
        draw.ellipse((1470, -220, 2580, 860), fill=lighter)
        draw.ellipse((-260, 500, 760, 1280), fill=deeper)
        draw.rounded_rectangle((1680, 120, 2220, 760), radius=64, fill=deeper)
        # title and subtitle are rendered by the storefront overlay, not baked into the image.
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88)
        return ContentFile(buffer.getvalue(), name=f"{slugify(title) or 'slide'}.jpg")

    def make_image(self, name, category_slug):
        primary, secondary = PALETTE.get(category_slug, ((90, 50, 40), (245, 232, 214)))
        image = Image.new("RGB", (800, 800), secondary)
        draw = ImageDraw.Draw(image)
        plate = tuple(min(255, c + 16) for c in secondary)
        shade = tuple(max(0, c - 16) for c in secondary)
        draw.ellipse((126, 156, 690, 720), fill=shade)
        draw.ellipse((110, 128, 690, 708), fill=plate)
        self.draw_food(draw, category_slug, primary, secondary)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88)
        return ContentFile(buffer.getvalue(), name=f"{slugify(name) or 'product'}.jpg")

    def draw_food(self, draw, category_slug, primary, secondary):
        cream = (255, 246, 232)
        dough = (244, 226, 196)
        if category_slug in {"pelmeni", "vareniki"}:
            positions = [(250, 250), (360, 230), (470, 255), (230, 360), (345, 345), (460, 365), (300, 455), (415, 460)]
            fill = dough if category_slug == "pelmeni" else (236, 214, 168)
            for x, y in positions:
                draw.ellipse((x, y, x + 92, y + 70), fill=fill, outline=primary, width=3)
                draw.arc((x + 18, y + 16, x + 74, y + 52), 200, 340, fill=primary, width=3)
            return
        if category_slug == "salaty":
            draw.ellipse((210, 250, 590, 560), fill=cream, outline=primary, width=6)
            draw.ellipse((250, 290, 550, 500), fill=(120, 156, 92))
            draw.ellipse((300, 320, 390, 400), fill=(196, 72, 64))
            draw.ellipse((400, 340, 500, 430), fill=(232, 196, 92))
            return
        if category_slug == "supy":
            draw.ellipse((200, 250, 600, 570), fill=cream, outline=primary, width=6)
            draw.ellipse((245, 300, 555, 520), fill=primary)
            draw.ellipse((300, 340, 370, 390), fill=secondary)
            draw.ellipse((410, 360, 490, 420), fill=(232, 196, 92))
            return
        if category_slug == "vtorye":
            draw.ellipse((230, 280, 570, 540), fill=primary)
            draw.ellipse((280, 320, 430, 450), fill=(214, 164, 96))
            draw.rounded_rectangle((430, 340, 540, 470), radius=18, fill=(120, 156, 92))
            return
        if category_slug == "sendvichi":
            draw.rounded_rectangle((220, 280, 580, 360), radius=28, fill=(214, 164, 96))
            draw.rectangle((240, 350, 560, 400), fill=(120, 156, 92))
            draw.rectangle((240, 400, 560, 440), fill=(196, 72, 64))
            draw.rounded_rectangle((220, 430, 580, 520), radius=28, fill=(196, 142, 78))
            return
        if category_slug == "zavtraki":
            draw.ellipse((250, 430, 550, 530), fill=(214, 164, 96))
            draw.ellipse((260, 360, 540, 470), fill=(232, 196, 120))
            draw.ellipse((270, 290, 530, 410), fill=(244, 214, 150))
            draw.ellipse((360, 250, 440, 310), fill=cream)
            return
        if category_slug == "deserty":
            draw.polygon([(250, 500), (400, 250), (550, 500)], fill=primary)
            draw.polygon([(290, 500), (400, 310), (510, 500)], fill=secondary)
            draw.ellipse((370, 230, 430, 290), fill=(196, 72, 64))
            return
        if category_slug == "pirogi":
            draw.ellipse((200, 220, 600, 620), fill=(196, 142, 78))
            draw.ellipse((250, 270, 550, 570), fill=primary)
            draw.line((280, 420, 520, 420), fill=(196, 142, 78), width=10)
            draw.line((400, 300, 400, 540), fill=(196, 142, 78), width=10)
            return
        if category_slug == "vypechka":
            draw.ellipse((230, 280, 570, 540), fill=(214, 164, 96))
            draw.ellipse((300, 330, 500, 490), fill=(232, 196, 120))
            return
        if category_slug == "frambini":
            draw.rounded_rectangle((280, 220, 520, 580), radius=40, fill=cream, outline=primary, width=8)
            draw.rectangle((300, 250, 500, 310), fill=primary)
            draw.ellipse((330, 360, 410, 440), fill=(196, 72, 64))
            draw.ellipse((400, 400, 480, 480), fill=(120, 54, 42))
            return
        if category_slug == "napitki":
            draw.rounded_rectangle((320, 210, 480, 580), radius=36, fill=cream, outline=primary, width=8)
            draw.rectangle((340, 300, 460, 540), fill=primary)
            draw.ellipse((340, 280, 460, 330), fill=secondary)
            return
        if category_slug == "myaso-ryba":
            draw.ellipse((210, 300, 590, 520), fill=primary)
            draw.polygon([(560, 410), (640, 340), (640, 480)], fill=primary)
            draw.ellipse((280, 370, 330, 420), fill=cream)
            return
        draw.rounded_rectangle((250, 250, 550, 560), radius=36, fill=primary)
        draw.ellipse((320, 320, 480, 480), fill=secondary)

    def font(self, size):
        for path in (
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
        return ImageFont.load_default()

    def seed_users(self):
        User = get_user_model()
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@sitiy.local", "role": "owner", "is_staff": True, "is_superuser": True, "first_name": "Владелец"},
        )
        if created:
            admin.set_password("SitiyAdmin2026!")
            admin.save()
        manager, created = User.objects.get_or_create(
            username="manager",
            defaults={
                "email": "manager@sitiy.local",
                "role": "order_manager",
                "is_staff": True,
                "first_name": "Мария",
                "last_name": "Менеджер",
            },
        )
        if created:
            manager.set_password("SitiyManager2026!")
            manager.save()
        group, _ = Group.objects.get_or_create(name="Менеджер заказов")
        codenames = ["view_order", "change_order", "view_orderitem", "add_ordernote", "view_ordernote", "view_auditlog"]
        group.permissions.set(Permission.objects.filter(codename__in=codenames))
        manager.groups.add(group)
        customer, created = User.objects.get_or_create(
            username="+79940000001",
            defaults={
                "phone": "+79940000001",
                "email": "anna@example.com",
                "first_name": "Анна",
                "last_name": "Покупатель",
                "bonus_balance": 150,
            },
        )
        if created:
            customer.set_password("Customer2026!")
            customer.save()
