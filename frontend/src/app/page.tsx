import Link from "next/link";
import { FaqList, type FaqItem } from "@/components/FaqList";
import { HeroCarousel, type CarouselSlide } from "@/components/HeroCarousel";
import { ProductCard } from "@/components/ProductCard";
import { RecentlyViewed } from "@/components/RecentlyViewed";
import { Reveal } from "@/components/Reveal";
import { serverGet } from "@/lib/api";
import { mediaUrl, rub, shopStatusLabel } from "@/lib/format";
import type { Category, HomeContent, Manufacturer, Paginated, Product } from "@/lib/types";

export default async function HomePage() {
  const [home, banners, categories, popular, newest, promo, faq, manufacturers] = await Promise.all([
    serverGet<HomeContent>("/api/v1/content/home/"),
    serverGet<CarouselSlide[]>("/api/v1/promotions/banners/"),
    serverGet<Category[]>("/api/v1/catalog/categories/"),
    serverGet<Paginated<Product>>("/api/v1/catalog/products/?is_popular=true&page_size=12"),
    serverGet<Paginated<Product>>("/api/v1/catalog/products/?is_new=true&page_size=12"),
    serverGet<Paginated<Product>>("/api/v1/catalog/products/?is_promo=true&page_size=12"),
    serverGet<FaqItem[]>("/api/v1/content/faq/"),
    serverGet<Manufacturer[]>("/api/v1/catalog/manufacturers/"),
  ]);

  const pickupLabel = home.pickup_points.map((point) => point.address.replace(/^Владивосток,\s*/i, "")).join(" и ");
  const cashback = Number(home.loyalty.cashback_percent || 0);
  const advantages = home.advantages.map((item) =>
    item.title.toLowerCase().includes("кешбэк") && home.loyalty.is_enabled
      ? { ...item, title: `Кешбэк ${cashback}%` }
      : item,
  );

  return (
    <div>
      <HeroCarousel
        slides={banners}
        autoplay={home.site.carousel_autoplay !== false}
        interval={home.site.carousel_interval || 5}
      />

      <Reveal className="shell grid gap-3 py-6 md:grid-cols-3">
        <div className="card p-5">
          <div className="text-sm text-[var(--muted)]">Сейчас</div>
          <div className="mt-1 font-semibold">{shopStatusLabel(new Date(), home.shop.opens_at, home.shop.closes_at)}</div>
          <div className="mt-1 text-sm text-[var(--muted)]">{home.shop.work_hours}</div>
        </div>
        <div className="card p-5">
          <div className="text-sm text-[var(--muted)]">Доставка</div>
          <div className="mt-1 font-semibold">По городу {rub(home.shop.city_delivery_price)}</div>
          <div className="mt-1 text-sm text-[var(--muted)]">Бесплатно от {rub(home.shop.free_delivery_from)}</div>
        </div>
        <div className="card p-5">
          <div className="text-sm text-[var(--muted)]">Самовывоз</div>
          <div className="mt-1 font-semibold">{pickupLabel || "Пункты самовывоза"}</div>
          <Link href="/pages/dostavka" className="mt-1 inline-block text-sm">
            Условия получения
          </Link>
        </div>
      </Reveal>

      <section className="shell py-6">
        <Reveal>
          <div className="mb-5 flex items-end justify-between">
            <h2 className="display text-3xl">{home.site.catalog_title}</h2>
            <Link href="/catalog">Весь каталог</Link>
          </div>
        </Reveal>
        <Reveal className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
          {categories.map((category) => (
            <Link key={category.id} href={`/catalog/${category.slug}`} className="card p-6">
              <div className="display text-2xl">{category.name}</div>
              <div className="mt-3 text-sm text-[var(--muted)]">
                {category.children.map((child) => child.name).join(" · ") || "Открыть раздел"}
              </div>
            </Link>
          ))}
        </Reveal>
      </section>

      <ProductRow title={home.site.hits_title} href="/catalog?is_popular=true" products={popular.results} />
      <ProductRow title={home.site.new_title} href="/catalog?is_new=true" products={newest.results} />
      <ProductRow title={home.site.promo_title} href="/catalog?is_promo=true" products={promo.results} />
      <RecentlyViewed />

      {manufacturers.length > 0 && (
        <section className="shell py-10">
          <Reveal>
            <h2 className="display max-w-3xl text-3xl md:text-4xl">{home.site.manufacturers_title}</h2>
          </Reveal>
          <Reveal className="manufacturer-row">
            {manufacturers.map((item) => (
              <div key={item.id} className="manufacturer-logo">
                <img src={mediaUrl(item.logo)} alt={item.name} />
              </div>
            ))}
          </Reveal>
        </section>
      )}

      {advantages.length > 0 && (
        <Reveal className="shell grid gap-4 py-10 md:grid-cols-3">
          {advantages.map((item) => (
            <div key={item.id} className="card p-6">
              <h3 className="text-xl font-semibold">{item.title}</h3>
              <p className="mt-2 text-[var(--muted)]">{item.text}</p>
            </div>
          ))}
        </Reveal>
      )}

      <section className="shell py-8">
        <Reveal>
          <h2 className="display mb-6 text-3xl">{home.site.faq_title}</h2>
          <FaqList items={faq} />
        </Reveal>
      </section>
    </div>
  );
}

function ProductRow({ title, href, products }: { title: string; href: string; products: Product[] }) {
  if (!products.length) return null;
  return (
    <section className="shell py-8">
      <Reveal>
        <div className="mb-5 flex items-end justify-between">
          <h2 className="display text-3xl">{title}</h2>
          <Link href={href}>Смотреть все</Link>
        </div>
      </Reveal>
      <Reveal className="product-grid">
        {products.map((product) => (
          <ProductCard key={product.id} product={product} />
        ))}
      </Reveal>
    </section>
  );
}
