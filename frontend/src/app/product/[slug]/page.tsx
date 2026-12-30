import { notFound } from "next/navigation";
import { Breadcrumbs } from "@/components/Breadcrumbs";
import { ProductBuy } from "@/components/ProductBuy";
import { ProductCard } from "@/components/ProductCard";
import { RecentlyViewed, RememberProduct } from "@/components/RecentlyViewed";
import { Reveal } from "@/components/Reveal";
import { serverGet } from "@/lib/api";
import { mediaUrl, rub } from "@/lib/format";
import type { Product } from "@/lib/types";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  try {
    const product = await serverGet<Product>(`/api/v1/catalog/products/${slug}/`);
    const title = (product.seo_title || product.name).replace(/\s*[—-]\s*СЫТЫЙ\s*$/i, "");
    return { title, description: product.seo_description || product.short_description };
  } catch {
    return { title: "Товар" };
  }
}

export default async function ProductPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  let product: Product;
  try {
    product = await serverGet<Product>(`/api/v1/catalog/products/${slug}/`);
  } catch {
    notFound();
  }

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.name,
    sku: product.sku,
    description: product.description,
    offers: {
      "@type": "Offer",
      priceCurrency: "RUB",
      price: product.price,
      availability: product.in_stock ? "https://schema.org/InStock" : "https://schema.org/OutOfStock",
    },
  };

  return (
    <Reveal className="shell py-8">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <RememberProduct
        product={{
          id: product.id,
          slug: product.slug,
          name: product.name,
          price: product.price,
          image: product.image,
          unit_label: product.unit_label,
        }}
      />
      <Breadcrumbs
        items={[
          { href: "/", label: "Главная" },
          { href: "/catalog", label: "Каталог" },
          { href: `/catalog/${product.category_slug}`, label: product.category_name },
          { label: product.name },
        ]}
      />
      <div className="mt-4 grid items-start gap-8 lg:grid-cols-[minmax(240px,400px)_minmax(0,1fr)]">
        <div className="card mx-auto w-full max-w-[400px] overflow-hidden bg-[#eadcc8] lg:mx-0">
          <div className="aspect-square">
            {product.image && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={mediaUrl(product.image)} alt={product.name} className="h-full w-full object-cover" />
            )}
          </div>
        </div>
        <div>
          <div className="text-sm text-[var(--muted)]">
            {product.category_name} · арт. {product.sku}
          </div>
          <h1 className="display mt-2 text-3xl md:text-4xl">{product.seo_h1 || product.name}</h1>
          <p className="mt-3 text-[var(--muted)]">{product.short_description}</p>
          <div className="mt-5 flex items-end gap-3">
            <div className="price text-3xl">{rub(product.price)}</div>
            {product.old_price && <div className="old-price">{rub(product.old_price)}</div>}
          </div>
          <div className="mt-2 text-[var(--muted)]">{product.unit_label}</div>
          <div className="mt-2">{product.in_stock ? "В наличии" : "Нет в наличии"}</div>
          <ProductBuy product={product} />
          <div className="mt-8 grid gap-3 text-sm">
            {product.composition && <p><b>Состав:</b> {product.composition}</p>}
            {product.storage_conditions && <p><b>Хранение:</b> {product.storage_conditions}</p>}
            {product.shelf_life && <p><b>Срок годности:</b> {product.shelf_life}</p>}
            {product.attributes?.map((item) => (
              <p key={item.name}><b>{item.name}:</b> {item.value}</p>
            ))}
          </div>
        </div>
      </div>
      {product.description && <p className="mt-10 max-w-3xl text-lg leading-8">{product.description}</p>}
      <RecentlyViewed excludeId={product.id} inset />
      {product.related && product.related.length > 0 && (
        <section className="mt-12">
          <h2 className="display text-3xl">Похожие товары</h2>
          <Reveal className="product-grid mt-5">
            {product.related.map((item) => (
              <ProductCard key={item.id} product={item} />
            ))}
          </Reveal>
        </section>
      )}
    </Reveal>
  );
}
