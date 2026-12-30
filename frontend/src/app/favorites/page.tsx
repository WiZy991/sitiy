"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Notice } from "@/components/Notice";
import { ProductCard } from "@/components/ProductCard";
import { Reveal } from "@/components/Reveal";
import { clientApi, guestFavorites } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";
import type { Product } from "@/lib/types";

export default function FavoritesPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const me = await clientApi<{ authenticated: boolean }>("/auth/me/");
      if (me.authenticated) {
        const data = await clientApi<{ product: Product }[]>("/auth/favorites/");
        setProducts(data.map((item) => item.product));
        return;
      }
      const ids = guestFavorites();
      const loaded = await Promise.all(
        ids.map(async (id) => {
          const list = await clientApi<{ results: Product[] }>(`/catalog/products/?page_size=48`);
          return list.results.find((item) => item.id === id);
        }),
      );
      setProducts(loaded.filter(Boolean) as Product[]);
    }
    load()
      .catch((err) => setError(messageFromUnknown(err, "Не удалось загрузить избранное")))
      .finally(() => setLoading(false));
  }, []);

  return (
    <Reveal className="shell py-8">
      <h1 className="display text-4xl">Избранное</h1>
      {error && <div className="mt-4"><Notice tone="error" title="Избранное недоступно">{error}</Notice></div>}
      {loading && <p className="mt-6">Загружаем избранное…</p>}
      {!loading && !error && products.length === 0 ? (
        <div className="card mt-6 p-8">
          <Notice tone="info" title="Пока пусто">Нажмите сердечко на карточке блюда — оно сохранится здесь.</Notice>
          <Link href="/catalog" className="btn mt-5">В каталог</Link>
        </div>
      ) : (
        <Reveal className="product-grid mt-6">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </Reveal>
      )}
    </Reveal>
  );
}
