import Link from "next/link";
import { Breadcrumbs } from "@/components/Breadcrumbs";
import { ProductCard } from "@/components/ProductCard";
import { Reveal } from "@/components/Reveal";
import { SelectField } from "@/components/SelectField";
import type { Category, Paginated, Product } from "@/lib/types";

export function CatalogView({
  title,
  categories,
  products,
  params,
  currentSlug,
}: {
  title: string;
  categories: Category[];
  products: Paginated<Product>;
  params: Record<string, string | string[] | undefined>;
  currentSlug?: string;
}) {
  const page = Number(params.page || 1);
  const pageSize = Number(params.page_size || 20);
  const totalPages = Math.max(1, Math.ceil(products.count / pageSize));
  const base = currentSlug ? `/catalog/${currentSlug}` : "/catalog";
  const current = categories.find((category) => category.slug === currentSlug);
  const pageHref = (item: number) => {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(params)) {
      if (typeof value === "string" && key !== "page") query.set(key, value);
    }
    query.set("page", String(item));
    return `${base}?${query.toString()}`;
  };
  const flagHref = (key: string) => {
    const query = new URLSearchParams();
    for (const [name, value] of Object.entries(params)) {
      if (typeof value === "string" && name !== "page" && name !== key) query.set(name, value);
    }
    if (params[key] !== "true") query.set(key, "true");
    const suffix = query.toString();
    return suffix ? `${base}?${suffix}` : base;
  };

  return (
    <Reveal className="shell py-8">
      <Breadcrumbs items={[{ href: "/", label: "Главная" }, { href: "/catalog", label: "Каталог" }, ...(currentSlug ? [{ label: title }] : [])]} />
      <h1 className="display text-3xl md:text-4xl">{title}</h1>
      <div className="mt-6 grid gap-6 lg:grid-cols-[240px_1fr]">
        <aside className="card h-fit p-4">
          <div className="mb-3 font-semibold">Разделы</div>
          <div className="grid gap-1">
            <Link href="/catalog" className={`rounded-xl px-3 py-2 ${!currentSlug ? "bg-[var(--paper)] font-semibold" : ""}`}>
              Все товары
            </Link>
            {categories.map((category) => (
              <div key={category.id}>
                <Link
                  href={`/catalog/${category.slug}`}
                  className={`block rounded-xl px-3 py-2 ${currentSlug === category.slug ? "bg-[var(--paper)] font-semibold" : ""}`}
                >
                  {category.name}
                </Link>
                {currentSlug === category.slug &&
                  category.children.map((child) => (
                    <Link key={child.id} href={`/catalog/${child.slug}`} className="block rounded-xl px-6 py-1 text-sm text-[var(--muted)]">
                      {child.name}
                    </Link>
                  ))}
              </div>
            ))}
          </div>
        </aside>
        <div>
          <div className="flex flex-wrap gap-2">
            <Link href={flagHref("in_stock")} className={`chip ${params.in_stock === "true" ? "active" : ""}`}>
              В наличии
            </Link>
            <Link href={flagHref("is_new")} className={`chip ${params.is_new === "true" ? "active" : ""}`}>
              Новинки
            </Link>
            <Link href={flagHref("is_popular")} className={`chip ${params.is_popular === "true" ? "active" : ""}`}>
              Хиты
            </Link>
            <Link href={flagHref("is_promo")} className={`chip ${params.is_promo === "true" ? "active" : ""}`}>
              Акции
            </Link>
          </div>
          {current?.children.map((child) => (
            <Link key={child.id} href={`/catalog/${child.slug}`} className="chip mt-3 mr-2 inline-flex">
              {child.name}
            </Link>
          ))}
          <form className="mt-6 grid gap-3 md:grid-cols-4">
            {params.in_stock === "true" && <input type="hidden" name="in_stock" value="true" />}
            {params.is_new === "true" && <input type="hidden" name="is_new" value="true" />}
            {params.is_popular === "true" && <input type="hidden" name="is_popular" value="true" />}
            {params.is_promo === "true" && <input type="hidden" name="is_promo" value="true" />}
            <input className="field" name="search" placeholder="Поиск в каталоге" defaultValue={String(params.search || "")} />
            <input className="field" name="min_price" placeholder="Цена от" defaultValue={String(params.min_price || "")} />
            <input className="field" name="max_price" placeholder="Цена до" defaultValue={String(params.max_price || "")} />
            <SelectField
              name="ordering"
              defaultValue={String(params.ordering || "")}
              options={[
                { value: "", label: "По популярности" },
                { value: "price", label: "Сначала дешевле" },
                { value: "-price", label: "Сначала дороже" },
                { value: "name", label: "По алфавиту" },
                { value: "-created_at", label: "Сначала новые" },
              ]}
            />
            <button className="btn md:col-span-4 md:w-fit">Показать</button>
          </form>
          {products.results.length === 0 ? (
            <div className="card mt-8 p-10">
              <div className="notice notice-info">
                <strong>Ничего не нашлось</strong>
                <div>Попробуйте другой запрос, категорию или сбросьте фильтры цены.</div>
              </div>
            </div>
          ) : (
            <Reveal className="product-grid-catalog mt-6">
              {products.results.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </Reveal>
          )}
          <div className="mt-8 flex gap-2">
            {Array.from({ length: totalPages }, (_, index) => index + 1).map((item) => (
              <Link key={item} href={pageHref(item)} className={`chip ${page === item ? "active" : ""}`}>
                {item}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </Reveal>
  );
}
