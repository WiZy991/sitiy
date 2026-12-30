from django.db import models


class Page(models.Model):
    title = models.CharField("Заголовок", max_length=180)
    slug = models.SlugField("ЧПУ", unique=True)
    body = models.TextField("Текст")
    seo_title = models.CharField("SEO title", max_length=180, blank=True)
    seo_description = models.CharField("SEO description", max_length=300, blank=True)
    is_published = models.BooleanField("Опубликована", default=True)
    show_in_footer = models.BooleanField("Показывать в подвале", default=True)
    sort_order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Страница"
        verbose_name_plural = "Страницы"
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title


class SiteSettings(models.Model):
    site_name = models.CharField("Название сайта", max_length=80, default="СЫТЫЙ")
    tagline = models.CharField("Слоган", max_length=180, default="Доставка домашней еды")
    brand_subtitle = models.CharField("Подпись под логотипом", max_length=80, default="гастромаркет")
    about_short = models.TextField("Коротко о магазине", blank=True)
    footer_text = models.TextField(
        "Текст в подвале",
        blank=True,
        default="Домашняя еда, полуфабрикаты ручной лепки и выпечка во Владивостоке. Работаем ежедневно с 8:00 до 22:00.",
    )
    cookie_text = models.CharField(
        "Текст cookie-баннера",
        max_length=255,
        default="Мы используем cookie, чтобы сохранять корзину, вход и выбранный способ получения заказа.",
    )
    search_placeholder = models.CharField(
        "Подсказка поиска",
        max_length=120,
        default="Найти блюдо, категорию или артикул",
    )
    catalog_title = models.CharField("Заголовок каталога на главной", max_length=80, default="Каталог")
    hits_title = models.CharField("Заголовок хитов", max_length=80, default="Хиты продаж")
    new_title = models.CharField("Заголовок новинок", max_length=80, default="Новинки")
    promo_title = models.CharField("Заголовок акций", max_length=80, default="Выгодные предложения")
    faq_title = models.CharField("Заголовок FAQ", max_length=80, default="Популярные вопросы")
    manufacturers_title = models.CharField(
        "Заголовок блока производителей",
        max_length=180,
        default="Используем качественные продукты для собственного производства",
    )
    default_seo_title = models.CharField(
        "SEO title по умолчанию",
        max_length=180,
        default="СЫТЫЙ — доставка домашней еды во Владивостоке",
    )
    default_seo_description = models.CharField(
        "SEO description по умолчанию",
        max_length=300,
        default="Гастромаркет СЫТЫЙ: готовые блюда, полуфабрикаты ручной лепки, пироги и выпечка с доставкой по Владивостоку.",
    )
    carousel_autoplay = models.BooleanField("Автопрокрутка карусели", default=True)
    carousel_interval = models.PositiveIntegerField("Интервал карусели, сек", default=5)

    class Meta:
        verbose_name = "Настройки сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self):
        return self.site_name

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class FaqItem(models.Model):
    question = models.CharField("Вопрос", max_length=255)
    answer = models.TextField("Ответ")
    group = models.CharField("Группа", max_length=80, default="Общее")
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    is_published = models.BooleanField("Показывать", default=True)

    class Meta:
        verbose_name = "Вопрос FAQ"
        verbose_name_plural = "Вопросы FAQ"
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.question


class HomeAdvantage(models.Model):
    title = models.CharField("Заголовок", max_length=120)
    text = models.TextField("Текст")
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    is_published = models.BooleanField("Показывать", default=True)

    class Meta:
        verbose_name = "Преимущество на главной"
        verbose_name_plural = "Преимущества на главной"
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.title


class MenuItem(models.Model):
    class Location(models.TextChoices):
        HEADER = "header", "Шапка"
        FOOTER = "footer", "Подвал"

    label = models.CharField("Название", max_length=80)
    url = models.CharField("Ссылка", max_length=255)
    location = models.CharField("Где показывать", max_length=16, choices=Location.choices, default=Location.HEADER)
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    is_published = models.BooleanField("Показывать", default=True)

    class Meta:
        verbose_name = "Пункт меню"
        verbose_name_plural = "Меню сайта"
        ordering = ["location", "sort_order", "id"]

    def __str__(self):
        return f"{self.get_location_display()}: {self.label}"
