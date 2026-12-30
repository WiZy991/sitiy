from django.db import models
from django.utils.text import slugify


class SeoFields(models.Model):
    seo_title = models.CharField("SEO title", max_length=180, blank=True)
    seo_description = models.CharField("SEO description", max_length=300, blank=True)
    seo_h1 = models.CharField("H1", max_length=180, blank=True)

    class Meta:
        abstract = True


class Category(SeoFields):
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )
    name = models.CharField("Название", max_length=120)
    slug = models.SlugField("ЧПУ", max_length=140, unique=True)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Изображение", upload_to="categories/", blank=True)
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    is_active = models.BooleanField("Активна", default=True)
    show_in_header = models.BooleanField("Показывать в шапке", default=False)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)


class Manufacturer(models.Model):
    name = models.CharField("Название", max_length=120, unique=True)
    slug = models.SlugField("ЧПУ", max_length=140, unique=True)
    logo = models.ImageField("Логотип", upload_to="manufacturers/", blank=True)
    show_on_home = models.BooleanField("Показывать на главной", default=False)
    sort_order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Производитель"
        verbose_name_plural = "Производители"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Product(SeoFields):
    class Unit(models.TextChoices):
        PCS = "pcs", "шт"
        G = "g", "г"
        KG = "kg", "кг"
        PACK = "pack", "упак."
        PORTION = "portion", "порция"

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    manufacturer = models.ForeignKey(
        Manufacturer, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    name = models.CharField("Название", max_length=180)
    slug = models.SlugField("ЧПУ", max_length=200, unique=True)
    sku = models.CharField("Артикул", max_length=40, unique=True)
    short_description = models.CharField("Краткое описание", max_length=255, blank=True)
    description = models.TextField("Описание", blank=True)
    composition = models.TextField("Состав", blank=True)
    storage_conditions = models.CharField("Условия хранения", max_length=255, blank=True)
    shelf_life = models.CharField("Срок годности", max_length=120, blank=True)
    unit = models.CharField("Единица", max_length=16, choices=Unit.choices, default=Unit.PCS)
    unit_label = models.CharField("Подпись единицы", max_length=40, blank=True)
    weight_grams = models.PositiveIntegerField("Вес, г", null=True, blank=True)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    old_price = models.DecimalField("Старая цена", max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.DecimalField("Остаток", max_digits=10, decimal_places=2, default=0)
    min_quantity = models.DecimalField("Мин. количество", max_digits=8, decimal_places=2, default=1)
    quantity_step = models.DecimalField("Шаг количества", max_digits=8, decimal_places=2, default=1)
    is_available = models.BooleanField("Доступен", default=True)
    is_active = models.BooleanField("Активен", default=True)
    is_new = models.BooleanField("Новинка", default=False)
    is_popular = models.BooleanField("Популярный", default=False)
    is_recommended = models.BooleanField("Рекомендуемый", default=False)
    is_promo = models.BooleanField("Акция", default=False)
    bonus_excluded = models.BooleanField("Исключён из бонусов", default=False)
    popularity = models.PositiveIntegerField("Популярность", default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    related_products = models.ManyToManyField("self", blank=True, symmetrical=False)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["-is_popular", "name"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["sku"]),
            models.Index(fields=["is_active", "is_available"]),
            models.Index(fields=["price"]),
        ]

    def __str__(self):
        return self.name

    @property
    def in_stock(self):
        return self.is_active and self.is_available and self.stock > 0

    @property
    def display_unit(self):
        return self.unit_label or self.get_unit_display()


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("Изображение", upload_to="products/")
    alt = models.CharField("Alt", max_length=180, blank=True)
    is_main = models.BooleanField("Основное", default=False)
    sort_order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Изображение товара"
        verbose_name_plural = "Изображения товаров"
        ordering = ["-is_main", "sort_order", "id"]


class ProductAttribute(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="attributes")
    name = models.CharField("Характеристика", max_length=80)
    value = models.CharField("Значение", max_length=180)

    class Meta:
        verbose_name = "Характеристика"
        verbose_name_plural = "Характеристики"
