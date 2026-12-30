from jazzmin.menu import Group, Link, Model
from jazzmin.settings import Settings, UITweaks

JAZZMIN_SETTINGS = Settings(
    site_title="СЫТЫЙ",
    site_header="СЫТЫЙ",
    site_brand="СЫТЫЙ",
    welcome_sign="Управление магазином СЫТЫЙ",
    copyright="СЫТЫЙ",
    search_model=["orders.Order", "catalog.Product", "accounts.User"],
    show_sidebar=True,
    navigation_expanded=True,
    related_modal_active=False,
    show_ui_builder=False,
    show_theme_chooser=False,
    changeform_format="horizontal_tabs",
    changeform_format_overrides={
        "content.sitesettings": "horizontal_tabs",
        "delivery.shopsettings": "horizontal_tabs",
        "loyalty.loyaltysettings": "single",
        "auth.group": "vertical_tabs",
    },
    topmenu_links=[
        Link("Сайт", "http://localhost:3000", new_window=True),
        Model("orders.order"),
        Model("catalog.product"),
        Model("content.sitesettings"),
    ],
    usermenu_links=[
        Link("Открыть сайт", "http://localhost:3000", new_window=True),
    ],
    dashboard_counts=["orders.order", "catalog.product", "accounts.user"],
    side_menu=[
        Group(
            "Заказы",
            [
                Model("orders.order", icon="fas fa-receipt"),
                Model("orders.auditlog", icon="fas fa-clipboard-list"),
                Model("payments.payment", icon="fas fa-money-bill"),
                Model("cart.cart", icon="fas fa-cart-shopping"),
            ],
            icon="fas fa-receipt",
        ),
        Group(
            "Каталог",
            [
                Model("catalog.product", icon="fas fa-utensils"),
                Model("catalog.category", icon="fas fa-folder"),
                Model("catalog.manufacturer", icon="fas fa-industry"),
            ],
            icon="fas fa-utensils",
        ),
        Group(
            "Витрина",
            [
                Model("promotions.banner", icon="fas fa-images"),
                Model("content.homeadvantage", icon="fas fa-star"),
                Model("content.faqitem", icon="fas fa-circle-question"),
                Model("content.menuitem", icon="fas fa-bars"),
                Model("content.page", icon="fas fa-file-lines"),
                Model("content.sitesettings", icon="fas fa-globe"),
            ],
            icon="fas fa-store",
        ),
        Group(
            "Доставка",
            [
                Model("delivery.shopsettings", icon="fas fa-sliders"),
                Model("delivery.deliveryzone", icon="fas fa-map"),
                Model("delivery.pickuppoint", icon="fas fa-location-dot"),
                Model("delivery.deliveryslot", icon="fas fa-clock"),
            ],
            icon="fas fa-truck",
        ),
        Group(
            "Клиенты",
            [
                Model("accounts.user", icon="fas fa-user"),
                Model("accounts.address", icon="fas fa-house"),
                Model("accounts.favorite", icon="fas fa-heart"),
            ],
            icon="fas fa-users",
        ),
        Group(
            "Лояльность и акции",
            [
                Model("loyalty.loyaltysettings", icon="fas fa-percent"),
                Model("loyalty.bonustransaction", icon="fas fa-coins"),
                Model("promotions.promocode", icon="fas fa-ticket"),
            ],
            icon="fas fa-gift",
        ),
        Group(
            "Уведомления",
            [
                Model("notifications.notificationtemplate", icon="fas fa-envelope"),
                Model("notifications.notificationlog", icon="fas fa-inbox"),
            ],
            icon="fas fa-bell",
        ),
        Group(
            "Доступ",
            [
                Model("auth.group", icon="fas fa-user-shield"),
            ],
            icon="fas fa-lock",
        ),
    ],
)

JAZZMIN_UI_TWEAKS = UITweaks(
    primary="#8c2b28",
    navbar="text-bg-light",
    navbar_theme="light",
    sidebar="bg-body-secondary",
    sidebar_theme="dark",
    footer="bg-body-tertiary",
    footer_theme="light",
    default_theme_mode="light",
    navbar_fixed=True,
    sidebar_nav_child_indent=True,
    actions_sticky_top=True,
    border_radius="small",
    button_classes={
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
)
