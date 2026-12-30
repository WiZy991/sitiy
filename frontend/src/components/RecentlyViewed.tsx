"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { mediaUrl, rub } from "@/lib/format";
import { readRecent, rememberProduct, type RecentProduct } from "@/lib/recent";

export function RememberProduct({ product }: { product: RecentProduct }) {
  useEffect(() => {
    rememberProduct(product);
  }, [product]);
  return null;
}

export function RecentlyViewed({ excludeId, inset = false }: { excludeId?: number; inset?: boolean }) {
  const [items, setItems] = useState<RecentProduct[]>([]);

  useEffect(() => {
    setItems(readRecent().filter((item) => item.id !== excludeId));
  }, [excludeId]);

  if (!items.length) return null;

  return (
    <section className={inset ? "py-8" : "shell py-8"}>
      <h2 className="display text-3xl">Вы смотрели</h2>
      <div className="product-grid mt-5">
        {items.map((item) => (
          <Link key={item.id} href={`/product/${item.slug}`} className="product-card card overflow-hidden">
            <div className="aspect-square bg-[#eadcc8]">
              {item.image ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img src={mediaUrl(item.image)} alt="" className="h-full w-full object-cover" />
              ) : null}
            </div>
            <div className="p-3">
              <div className="line-clamp-2 text-[15px] font-semibold leading-snug">{item.name}</div>
              <div className="mt-1 text-xs text-[var(--muted)]">{item.unit_label}</div>
              <div className="price mt-1">{rub(item.price)}</div>
            </div>
          </Link>
        ))}
      </div>
    </section>
  );
}
