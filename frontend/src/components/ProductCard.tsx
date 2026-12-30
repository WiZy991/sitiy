"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Notice } from "@/components/Notice";
import { toast } from "@/components/ToastHost";
import { clientApi, guestFavorites, setGuestFavorites } from "@/lib/api";
import { fetchCart } from "@/lib/cart";
import { messageFromUnknown } from "@/lib/errors";
import { mediaUrl, rub } from "@/lib/format";
import type { Cart, CartItem, Product } from "@/lib/types";

export function ProductCard({ product }: { product: Product }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [item, setItem] = useState<CartItem | null>(null);
  const step = Number(product.quantity_step) || 1;
  const minQty = Number(product.min_quantity) || 1;

  useEffect(() => {
    const refresh = () => {
      fetchCart()
        .then((cart) => setItem(cart.items.find((row) => row.product_id === product.id) || null))
        .catch(() => setItem(null));
    };
    refresh();
    window.addEventListener("sitiy-cart", refresh);
    return () => window.removeEventListener("sitiy-cart", refresh);
  }, [product.id]);

  async function add() {
    setBusy(true);
    setError("");
    try {
      const cart = await clientApi<Cart>("/cart/items/", {
        method: "POST",
        body: JSON.stringify({ product_id: product.id, quantity: minQty }),
      });
      setItem(cart.items.find((row) => row.product_id === product.id) || null);
      toast(`${product.name} — в корзине`);
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось добавить товар в корзину"));
    } finally {
      setBusy(false);
    }
  }

  async function changeQty(quantity: number) {
    if (!item) return;
    setBusy(true);
    setError("");
    try {
      const cart =
        quantity < minQty
          ? await clientApi<Cart>("/cart/items/", { method: "DELETE", body: JSON.stringify({ item_id: item.id }) })
          : await clientApi<Cart>("/cart/items/", {
              method: "PATCH",
              body: JSON.stringify({ item_id: item.id, quantity }),
            });
      setItem(cart.items.find((row) => row.product_id === product.id) || null);
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось изменить количество"));
    } finally {
      setBusy(false);
    }
  }

  async function toggleFavorite() {
    setError("");
    try {
      const me = await clientApi<{ authenticated: boolean }>("/auth/me/");
      if (me.authenticated) {
        await clientApi("/auth/favorites/", {
          method: "POST",
          body: JSON.stringify({ product_id: product.id }),
        });
      } else {
        const ids = new Set(guestFavorites());
        ids.add(product.id);
        setGuestFavorites([...ids]);
      }
      toast(`${product.name} — в избранном`);
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось добавить в избранное"));
    }
  }

  return (
    <article className="product-card card flex h-full flex-col">
      <div className="relative">
        <Link href={`/product/${product.slug}`} className="block aspect-square bg-[#eadcc8]">
          {product.image ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={mediaUrl(product.image)} alt={product.name} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-sm text-[var(--muted)]">СЫТЫЙ</div>
          )}
        </Link>
        <button className="product-fav" type="button" onClick={toggleFavorite} aria-label="В избранное">
          ♥
        </button>
        <div className="product-badges">
          {product.is_new && <span className="chip">Новинка</span>}
          {product.is_promo && <span className="chip">Акция</span>}
          {product.is_popular && <span className="chip">Хит</span>}
          {!product.in_stock && <span className="chip">Нет в наличии</span>}
        </div>
      </div>
      <div className="flex flex-1 flex-col gap-1 p-3">
        <Link href={`/product/${product.slug}`} className="line-clamp-2 min-h-[2.5em] text-[15px] font-semibold leading-snug">
          {product.name}
        </Link>
        <div className="text-xs text-[var(--muted)]">{product.unit_label}</div>
        <div className="mt-auto flex items-end justify-between gap-2 pt-2">
          <div>
            <div className="price text-lg">{rub(product.price)}</div>
            {product.old_price && <div className="old-price text-xs">{rub(product.old_price)}</div>}
          </div>
          {item ? (
            <div className="qty-box qty-box-sm">
              <button type="button" onClick={() => changeQty(Number(item.quantity) - step)} disabled={busy} aria-label="Уменьшить">
                −
              </button>
              <span>{item.quantity}</span>
              <button type="button" onClick={() => changeQty(Number(item.quantity) + step)} disabled={busy} aria-label="Увеличить">
                +
              </button>
            </div>
          ) : (
            <button className="btn" onClick={add} disabled={!product.in_stock || busy}>
              В корзину
            </button>
          )}
        </div>
        {error && <Notice tone="error">{error}</Notice>}
      </div>
    </article>
  );
}
