"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { BrandLogo } from "@/components/BrandLogo";
import { FreeDelivery } from "@/components/FreeDelivery";
import { FulfillmentPicker } from "@/components/FulfillmentPicker";
import { Notice } from "@/components/Notice";
import { clientApi } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";
import { mediaUrl, phoneHref, rub, shopStatusLabel } from "@/lib/format";
import type { Cart, Category, HomeContent, Product, User } from "@/lib/types";

type Suggest = {
  products: Product[];
  categories: { name: string; slug: string }[];
  queries: string[];
};

const emptySuggest: Suggest = { products: [], categories: [], queries: [] };

export function Header() {
  const pathname = usePathname();
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [suggest, setSuggest] = useState<Suggest>(emptySuggest);
  const [suggestOpen, setSuggestOpen] = useState(false);
  const [count, setCount] = useState(0);
  const [user, setUser] = useState<User | null>(null);
  const [open, setOpen] = useState(false);
  const [catalogOpen, setCatalogOpen] = useState(false);
  const [categories, setCategories] = useState<Category[]>([]);
  const [cartOpen, setCartOpen] = useState(false);
  const [cart, setCart] = useState<Cart | null>(null);
  const [cartError, setCartError] = useState("");
  const [status, setStatus] = useState("Часы работы: 8:00–22:00");
  const [mounted, setMounted] = useState(false);
  const [home, setHome] = useState<HomeContent | null>(null);
  const nav = [
    ...categories
      .filter((category) => category.show_in_header)
      .map((category) => ({ href: `/catalog/${category.slug}`, label: category.name })),
    ...(home?.menu
      .filter((item) => item.location === "header" && item.url !== "/pages/dostavka" && item.label !== "Доставка")
      .map((item) => ({ href: item.url, label: item.label })) || []),
  ];
  const deliveryItem = home?.menu.find(
    (item) => item.location === "header" && (item.url === "/pages/dostavka" || item.label === "Доставка"),
  );
  const deliveryLink = {
    href: deliveryItem?.url || "/pages/dostavka",
    label: deliveryItem?.label || "Доставка",
  };

  useEffect(() => {
    setMounted(true);
    Promise.all([
      clientApi<Category[]>("/catalog/categories/"),
      clientApi<HomeContent>("/content/home/"),
    ])
      .then(([nextCategories, nextHome]) => {
        setCategories(nextCategories);
        setHome(nextHome);
        setStatus(shopStatusLabel(new Date(), nextHome.shop.opens_at, nextHome.shop.closes_at));
      })
      .catch(() => setCategories([]));
  }, []);

  useEffect(() => {
    if (!cartOpen) return;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setCartOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = previous;
      window.removeEventListener("keydown", onKey);
    };
  }, [cartOpen]);

  useEffect(() => {
    const refresh = () => {
      clientApi<Cart>("/cart/")
        .then((data) => {
          setCount(data.items_count);
          setCart(data);
        })
        .catch(() => setCount(0));
      clientApi<{ authenticated: boolean; user?: User }>("/auth/me/")
        .then((data) => setUser(data.authenticated ? data.user || null : null))
        .catch(() => setUser(null));
    };
    refresh();
    window.addEventListener("sitiy-cart", refresh);
    const timer = window.setInterval(() => {
      setStatus(shopStatusLabel(new Date(), home?.shop.opens_at, home?.shop.closes_at));
    }, 60_000);
    return () => {
      window.removeEventListener("sitiy-cart", refresh);
      window.clearInterval(timer);
    };
  }, [pathname, home?.shop.opens_at, home?.shop.closes_at]);

  useEffect(() => {
    setCartOpen(false);
    setOpen(false);
    setCatalogOpen(false);
    setSuggestOpen(false);
  }, [pathname]);

  useEffect(() => {
    if (!suggestOpen) return;
    const close = (event: MouseEvent) => {
      const target = event.target as HTMLElement | null;
      if (!target?.closest("form")) setSuggestOpen(false);
    };
    window.addEventListener("mousedown", close);
    const timer = setTimeout(() => {
      clientApi<Suggest>(`/catalog/search/suggest/?q=${encodeURIComponent(query)}`)
        .then(setSuggest)
        .catch(() => setSuggest(emptySuggest));
    }, 200);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("mousedown", close);
    };
  }, [query, suggestOpen]);

  function onSearch(event: FormEvent) {
    event.preventDefault();
    if (!query.trim()) return;
    setSuggestOpen(false);
    setOpen(false);
    router.push(`/search?q=${encodeURIComponent(query.trim())}`);
  }

  async function openCart() {
    setCartOpen(true);
    setCartError("");
    try {
      const data = await clientApi<Cart>("/cart/");
      setCart(data);
      setCount(data.items_count);
    } catch (error) {
      setCartError(messageFromUnknown(error, "Не удалось загрузить корзину"));
    }
  }

  async function changeQty(itemId: number, quantity: number) {
    try {
      const data =
        quantity <= 0
          ? await clientApi<Cart>("/cart/items/", { method: "DELETE", body: JSON.stringify({ item_id: itemId }) })
          : await clientApi<Cart>("/cart/items/", {
              method: "PATCH",
              body: JSON.stringify({ item_id: itemId, quantity }),
            });
      setCart(data);
      setCount(data.items_count);
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (error) {
      setCartError(messageFromUnknown(error, "Не удалось изменить количество"));
    }
  }

  const hasSuggest = suggest.products.length + suggest.categories.length + suggest.queries.length > 0;

  const accountLabel = user ? user.first_name || "Кабинет" : "Войти";
  const cartLabel = count ? `Корзина · ${count}` : "Корзина";

  const stickyHeader = (
    <header className={`sticky top-0 border-b border-[var(--line)] bg-[rgba(244,236,223,.94)] backdrop-blur ${open ? "z-[60] xl:z-40" : "z-40"}`}>
      <div className="shell flex flex-wrap items-center gap-2 py-3 sm:gap-3">
        <Link href="/" className="shrink-0" aria-label={home?.site.name || "СЫТЫЙ"}>
          <BrandLogo
            name={home?.site.name || "СЫТЫЙ"}
            subtitle={home?.site.brand_subtitle || "гастромаркет"}
          />
        </Link>
        <button className="btn hidden shrink-0 px-4 xl:inline-flex" type="button" aria-expanded={catalogOpen} onClick={() => setCatalogOpen((value) => !value)}>
          Каталог
        </button>
        <nav className="hidden shrink-0 items-center gap-3 text-sm xl:flex" aria-label="Доставка и самовывоз">
          <Link
            href={deliveryLink.href}
            className={`max-w-36 [overflow-wrap:anywhere] ${pathname.startsWith(deliveryLink.href) ? "text-[var(--burgundy)]" : ""}`}
          >
            {deliveryLink.label}
          </Link>
          <FulfillmentPicker />
        </nav>
        <form onSubmit={onSearch} className="relative hidden min-w-40 max-w-[420px] flex-1 md:block">
          <input
            className="field"
            placeholder={home?.site.search_placeholder || "Найти блюдо, категорию или артикул"}
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
              setSuggestOpen(true);
            }}
            onFocus={() => setSuggestOpen(true)}
          />
          {suggestOpen && hasSuggest && (
            <div className="absolute top-[54px] z-50 w-full rounded-2xl border border-[var(--line)] bg-white p-2 shadow-xl">
              {suggest.queries.length > 0 && (
                <div className="px-3 py-2">
                  <div className="mb-2 text-xs uppercase tracking-[0.14em] text-[var(--muted)]">Часто ищут</div>
                  <div className="flex flex-wrap gap-2">
                    {suggest.queries.map((item) => (
                      <button
                        key={item}
                        type="button"
                        className="chip"
                        onClick={() => {
                          setQuery(item);
                          setSuggestOpen(false);
                          router.push(`/search?q=${encodeURIComponent(item)}`);
                        }}
                      >
                        {item}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              {suggest.categories.map((item) => (
                <Link
                  key={item.slug}
                  href={`/catalog/${item.slug}`}
                  className="flex items-center justify-between rounded-xl px-3 py-2 hover:bg-[var(--paper)]"
                  onClick={() => setSuggestOpen(false)}
                >
                  <span>{item.name}</span>
                  <span className="text-sm text-[var(--muted)]">Раздел</span>
                </Link>
              ))}
              {suggest.products.map((item) => (
                <Link
                  key={item.id}
                  href={`/product/${item.slug}`}
                  className="flex items-center justify-between rounded-xl px-3 py-2 hover:bg-[var(--paper)]"
                  onClick={() => setSuggestOpen(false)}
                >
                  <span>{item.name}</span>
                  <span className="text-sm text-[var(--muted)]">{rub(item.price)}</span>
                </Link>
              ))}
            </div>
          )}
        </form>
        <div className="ml-auto flex shrink-0 items-center gap-1 sm:gap-2">
          <span className="chip hidden whitespace-nowrap 2xl:inline-flex">{status}</span>
          <a className="hidden max-w-36 truncate text-sm 2xl:block" href={phoneHref(home?.shop.phone || "+7 994 000-08-18")}>
            {home?.shop.phone || "+7 994 000-08-18"}
          </a>
          <Link href={user ? "/account" : "/login"} className="btn ghost w-11 px-0 sm:w-auto sm:px-3" aria-label={accountLabel}>
            <svg className="size-5 sm:hidden" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" aria-hidden="true">
              <circle cx="12" cy="8" r="3.25" />
              <path d="M5 21v-2a7 7 0 0 1 14 0v2" strokeLinecap="round" />
            </svg>
            <span className="hidden max-w-24 truncate sm:inline-block">{accountLabel}</span>
          </Link>
          <Link href="/favorites" className="btn ghost hidden px-3 sm:inline-flex" aria-label="Избранное">
            ♥
          </Link>
          <button className="btn w-11 px-0 sm:w-auto sm:px-4" onClick={openCart} type="button" aria-label={cartLabel}>
            <svg className="size-5 sm:hidden" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" aria-hidden="true">
              <path d="M3 4h2l2.5 11h11l2-8H6" strokeLinecap="round" strokeLinejoin="round" />
              <circle cx="9" cy="19" r="1" />
              <circle cx="18" cy="19" r="1" />
            </svg>
            <span className="hidden whitespace-nowrap sm:inline">{cartLabel}</span>
          </button>
          <button
            className="btn ghost w-11 px-0 xl:hidden"
            type="button"
            onClick={() => setOpen((value) => !value)}
            aria-label="Меню"
            aria-expanded={open}
            aria-controls={open ? "site-compact-menu" : undefined}
          >
            ☰
          </button>
        </div>
      </div>
      {catalogOpen && (
        <div className="hidden border-t border-[var(--line)] bg-[var(--paper-2)] xl:block">
          <div className="shell grid grid-cols-6 gap-4 py-5">
            {categories.map((category) => (
              <div key={category.id}>
                <Link href={`/catalog/${category.slug}`} className="font-semibold" onClick={() => setCatalogOpen(false)}>
                  {category.name}
                </Link>
                <div className="mt-2 grid gap-1 text-sm text-[var(--muted)]">
                  {category.children.map((child) => (
                    <Link key={child.id} href={`/catalog/${child.slug}`} onClick={() => setCatalogOpen(false)}>
                      {child.name}
                    </Link>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
      {open && (
        <nav id="site-compact-menu" className="shell grid max-h-[calc(100dvh-8rem)] gap-2 overflow-y-auto pb-4 md:max-h-[calc(100dvh-5rem)] xl:hidden" aria-label="Меню магазина">
          <form onSubmit={onSearch} className="md:hidden">
            <input className="field" placeholder="Поиск" value={query} onChange={(event) => setQuery(event.target.value)} />
          </form>
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
            <span className="chip">{status}</span>
            <a className="text-sm" href={phoneHref(home?.shop.phone || "+7 994 000-08-18")}>
              {home?.shop.phone || "+7 994 000-08-18"}
            </a>
          </div>
          <Link href="/catalog" className="font-semibold" onClick={() => setOpen(false)}>
            Каталог
          </Link>
          {nav.map((item) => (
            <Link key={item.href} href={item.href} className="[overflow-wrap:anywhere]" onClick={() => setOpen(false)}>
              {item.label}
            </Link>
          ))}
          <Link href={deliveryLink.href} onClick={() => setOpen(false)}>
            {deliveryLink.label}
          </Link>
          <FulfillmentPicker inline />
          <Link href="/favorites" onClick={() => setOpen(false)}>
            Избранное
          </Link>
        </nav>
      )}
      {mounted && cartOpen && createPortal(
        <div className="fixed inset-0 z-[80] bg-[rgba(36,24,18,.45)]" onClick={() => setCartOpen(false)}>
          <aside
            className="absolute top-0 right-0 flex h-full w-[min(100%,420px)] flex-col bg-[var(--paper-2)] shadow-2xl"
            onClick={(event) => event.stopPropagation()}
            role="dialog"
            aria-modal="true"
            aria-label="Корзина"
          >
            <div className="flex items-center justify-between border-b border-[var(--line)] px-5 py-4">
              <h2 className="display text-2xl">Корзина</h2>
              <button className="btn ghost px-3" type="button" onClick={() => setCartOpen(false)}>
                Закрыть
              </button>
            </div>
            <div className="flex-1 overflow-auto p-5">
              {cartError && <Notice tone="error" title="Корзина не обновилась">{cartError}</Notice>}
              {!cart && !cartError && <p>Загружаем корзину…</p>}
              {cart && cart.items.length === 0 && (
                <Notice tone="info" title="Пока пусто">
                  Добавьте блюда из каталога — здесь появится сумма и доставка.
                </Notice>
              )}
              {cart && cart.items.length > 0 && (
                <div className="grid gap-4">
                  <FreeDelivery subtotal={cart.subtotal} freeFrom={cart.free_delivery_from} deliveryPrice={cart.delivery_price} />
                  {cart.items.map((item) => (
                    <div key={item.id} className="flex gap-3">
                      {item.image && (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img src={mediaUrl(item.image)} alt="" className="h-16 w-16 rounded-xl bg-[#eadcc8] object-cover" />
                      )}
                      <div className="min-w-0 flex-1">
                        <Link href={`/product/${item.slug}`} className="font-semibold">{item.name}</Link>
                        <div className="text-sm text-[var(--muted)]">{rub(item.price)}</div>
                        {item.message && <div className="mt-1 text-sm text-[var(--danger)]">{item.message}</div>}
                        <div className="mt-2 flex items-center gap-2">
                          <button className="btn ghost px-3" type="button" onClick={() => changeQty(item.id, Number(item.quantity) - 1)}>−</button>
                          <span>{item.quantity}</span>
                          <button className="btn ghost px-3" type="button" onClick={() => changeQty(item.id, Number(item.quantity) + 1)}>+</button>
                        </div>
                      </div>
                      <div className="price">{rub(item.line_total)}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
            {cart && cart.items.length > 0 && (
              <div className="border-t border-[var(--line)] p-5">
                <div className="flex justify-between text-lg font-bold">
                  <span>Итого</span>
                  <span>{rub(cart.total)}</span>
                </div>
                <div className="mt-4 grid gap-2">
                  <Link href="/checkout" className={`btn ${cart.can_checkout ? "" : "pointer-events-none opacity-60"}`}>
                    Оформить заказ
                  </Link>
                  <Link href="/cart" className="btn ghost">Открыть корзину</Link>
                </div>
              </div>
            )}
          </aside>
        </div>,
        document.body,
      )}
    </header>
  );

  return (
    <>
      {stickyHeader}
      {nav.length > 0 && (
        <nav
          className="hidden border-b border-[var(--line)] bg-[rgba(244,236,223,.94)] xl:block"
          aria-label="Категории и разделы"
        >
          <div className="shell flex flex-wrap items-center gap-x-4 gap-y-2 py-2 text-sm">
            {nav.map((item) => (
              <Link key={item.href} href={item.href} className={`max-w-full [overflow-wrap:anywhere] ${pathname.startsWith(item.href) ? "text-[var(--burgundy)]" : ""}`}>
                {item.label}
              </Link>
            ))}
            <a className="ml-auto max-w-full [overflow-wrap:anywhere] 2xl:hidden" href={phoneHref(home?.shop.phone || "+7 994 000-08-18")}>
              {home?.shop.phone || "+7 994 000-08-18"}
            </a>
          </div>
        </nav>
      )}
    </>
  );
}
