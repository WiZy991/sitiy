"use client";

import { useEffect, useState } from "react";
import { Notice } from "@/components/Notice";
import { toast } from "@/components/ToastHost";
import { clientApi } from "@/lib/api";
import { fetchCart } from "@/lib/cart";
import { messageFromUnknown } from "@/lib/errors";
import type { Cart, CartItem, Product } from "@/lib/types";

export function ProductBuy({ product }: { product: Product }) {
  const minQty = Number(product.min_quantity) || 1;
  const step = Number(product.quantity_step || 1);
  const [quantity, setQuantity] = useState(minQty);
  const [item, setItem] = useState<CartItem | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const refresh = () => {
      fetchCart()
        .then((cart) => {
          const next = cart.items.find((row) => row.product_id === product.id) || null;
          setItem(next);
          if (next) setQuantity(Number(next.quantity));
        })
        .catch(() => setItem(null));
    };
    refresh();
    window.addEventListener("sitiy-cart", refresh);
    return () => window.removeEventListener("sitiy-cart", refresh);
  }, [product.id]);

  async function add() {
    setError("");
    try {
      const cart = await clientApi<Cart>("/cart/items/", {
        method: "POST",
        body: JSON.stringify({ product_id: product.id, quantity }),
      });
      setItem(cart.items.find((row) => row.product_id === product.id) || null);
      toast(`${product.name} — в корзине`);
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось добавить товар в корзину"));
    }
  }

  async function changeQty(next: number) {
    if (!item) {
      setQuantity(Math.max(minQty, next));
      return;
    }
    setError("");
    try {
      const cart =
        next < minQty
          ? await clientApi<Cart>("/cart/items/", { method: "DELETE", body: JSON.stringify({ item_id: item.id }) })
          : await clientApi<Cart>("/cart/items/", {
              method: "PATCH",
              body: JSON.stringify({ item_id: item.id, quantity: next }),
            });
      const updated = cart.items.find((row) => row.product_id === product.id) || null;
      setItem(updated);
      setQuantity(updated ? Number(updated.quantity) : minQty);
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось изменить количество"));
    }
  }

  return (
    <div className="mt-6 grid gap-3">
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex items-center rounded-full border border-[var(--line)] bg-white">
          <button className="px-4 py-3" onClick={() => changeQty(quantity - step)}>
            −
          </button>
          <span className="min-w-10 text-center">{quantity}</span>
          <button className="px-4 py-3" onClick={() => changeQty(quantity + step)}>
            +
          </button>
        </div>
        {!item && (
          <button className="btn" onClick={add} disabled={!product.in_stock}>
            {product.in_stock ? "Добавить в корзину" : "Нет в наличии"}
          </button>
        )}
        {item && <div className="text-sm text-[var(--muted)]">Уже в корзине — количество можно менять здесь</div>}
      </div>
      {error && <Notice tone="error" title="Товар не добавлен">{error}</Notice>}
    </div>
  );
}
