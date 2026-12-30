"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { FreeDelivery } from "@/components/FreeDelivery";
import { Notice } from "@/components/Notice";
import { Reveal } from "@/components/Reveal";
import { clientApi } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";
import { mediaUrl, rub } from "@/lib/format";
import type { Cart, User } from "@/lib/types";

export default function CartPage() {
  const [cart, setCart] = useState<Cart | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [promo, setPromo] = useState("");
  const [bonus, setBonus] = useState("");
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");

  async function load() {
    try {
      const [nextCart, me] = await Promise.all([
        clientApi<Cart>("/cart/"),
        clientApi<{ authenticated: boolean; user?: User }>("/auth/me/"),
      ]);
      setCart(nextCart);
      setUser(me.authenticated ? me.user || null : null);
      setError("");
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось загрузить корзину. Обновите страницу."));
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function changeQty(itemId: number, quantity: number) {
    try {
      setCart(await clientApi<Cart>("/cart/items/", { method: "PATCH", body: JSON.stringify({ item_id: itemId, quantity }) }));
      setError("");
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось изменить количество"));
    }
  }

  async function remove(itemId: number) {
    try {
      setCart(await clientApi<Cart>("/cart/items/", { method: "DELETE", body: JSON.stringify({ item_id: itemId }) }));
      window.dispatchEvent(new Event("sitiy-cart"));
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось удалить товар"));
    }
  }

  async function applyPromo() {
    try {
      const next = await clientApi<Cart>("/cart/promo/", { method: "POST", body: JSON.stringify({ code: promo }) });
      setCart(next);
      setError("");
      setOk(next.promo_applied ? `Промокод ${next.promo_code} применён` : "Промокод сохранён, но скидка пока не сработала");
    } catch (err) {
      setOk("");
      setError(messageFromUnknown(err, "Промокод не принят"));
    }
  }

  async function applyBonus() {
    try {
      setCart(await clientApi<Cart>("/cart/bonus/", { method: "POST", body: JSON.stringify({ amount: bonus || 0 }) }));
      setError("");
      setOk("Бонусы учтены в сумме заказа");
    } catch (err) {
      setOk("");
      setError(messageFromUnknown(err, "Не удалось списать бонусы"));
    }
  }

  if (!cart && error) {
    return (
      <div className="shell py-16">
        <Notice tone="error" title="Корзина недоступна">{error}</Notice>
      </div>
    );
  }
  if (!cart) return <div className="shell py-16">Загружаем корзину…</div>;

  const checkoutHint = !cart.can_checkout
    ? Number(cart.subtotal) < Number(cart.min_order_amount)
      ? `Минимальный заказ ${rub(cart.min_order_amount)}. Добавьте ещё товаров.`
      : "Проверьте наличие товаров в корзине — часть позиций сейчас нельзя оформить."
    : "";

  return (
    <Reveal className="shell py-8">
      <h1 className="display text-4xl">Корзина</h1>
      <div className="mt-4 grid gap-3">
        {error && <Notice tone="error" title="Не получилось">{error}</Notice>}
        {ok && <Notice tone="success">{ok}</Notice>}
        {cart.warnings.length > 0 && (
          <Notice tone="warning" title="Проверьте корзину">
            {cart.warnings.map((warning, index) => (
              <div key={index}>{warning.name ? `${warning.name}: ` : ""}{warning.message}</div>
            ))}
          </Notice>
        )}
      </div>
      {cart.items.length === 0 ? (
        <div className="card mt-8 p-10">
          <Notice tone="info" title="Корзина пуста">Добавьте блюда из каталога — и можно оформлять доставку или самовывоз.</Notice>
          <Link href="/catalog" className="btn mt-5">Перейти в каталог</Link>
        </div>
      ) : (
        <div className="mt-6 grid gap-6 lg:grid-cols-[1.4fr_.8fr]">
          <div className="grid gap-3">
            {cart.items.map((item) => (
              <div key={item.id} className="card flex gap-4 p-4">
                {item.image && (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={mediaUrl(item.image)} alt="" className="h-20 w-20 rounded-xl bg-[#eadcc8] object-cover" />
                )}
                <div className="flex-1">
                  <Link href={`/product/${item.slug}`} className="font-semibold">{item.name}</Link>
                  <div className="text-sm text-[var(--muted)]">{item.unit_label} · {rub(item.price)}</div>
                  {item.message && <div className="mt-2"><Notice tone="warning">{item.message}</Notice></div>}
                  <div className="mt-3 flex items-center gap-3">
                    <button className="btn ghost px-3" onClick={() => changeQty(item.id, Number(item.quantity) - 1)}>−</button>
                    <span>{item.quantity}</span>
                    <button className="btn ghost px-3" onClick={() => changeQty(item.id, Number(item.quantity) + 1)}>+</button>
                    <button className="text-sm font-semibold text-[var(--burgundy)]" onClick={() => remove(item.id)}>Удалить</button>
                  </div>
                </div>
                <div className="price">{rub(item.line_total)}</div>
              </div>
            ))}
          </div>
          <aside className="card grid h-fit gap-4 p-6">
            <FreeDelivery subtotal={Number(cart.subtotal) - Number(cart.discount_amount) - Number(cart.bonus_spent)} freeFrom={cart.free_delivery_from} deliveryPrice={cart.delivery_price} />
            <div className="flex justify-between"><span>Товары</span><span>{rub(cart.subtotal)}</span></div>
            <div className="flex justify-between"><span>Скидка</span><span>{rub(cart.discount_amount)}</span></div>
            <div className="flex justify-between"><span>Бонусы</span><span>{rub(cart.bonus_spent)}</span></div>
            <div className="flex justify-between"><span>Доставка</span><span>{rub(cart.delivery_price)}</span></div>
            <div className="flex justify-between text-xl font-bold"><span>Итого</span><span>{rub(cart.total)}</span></div>
            <p className="text-sm text-[var(--muted)]">Итоговую сумму считает магазин, её нельзя изменить в браузере.</p>
            <div className="flex gap-2">
              <input className="field" placeholder="Промокод" value={promo} onChange={(event) => setPromo(event.target.value)} />
              <button className="btn ghost" onClick={applyPromo}>Применить</button>
            </div>
            {user ? (
              <div className="grid gap-2">
                <div className="text-sm">Доступно бонусов: {rub(user.bonus_balance)}. Можно списать до {rub(cart.bonus_available)}.</div>
                <div className="flex gap-2">
                  <input className="field" placeholder="Списать бонусы" value={bonus} onChange={(event) => setBonus(event.target.value)} />
                  <button className="btn ghost" onClick={applyBonus}>Списать</button>
                </div>
              </div>
            ) : (
              <Notice tone="info">Войдите, чтобы копить и списывать бонусы.</Notice>
            )}
            {checkoutHint && <Notice tone="warning">{checkoutHint}</Notice>}
            <Link href="/checkout" className={`btn w-full ${cart.can_checkout ? "" : "pointer-events-none opacity-60"}`}>
              Оформить заказ
            </Link>
          </aside>
        </div>
      )}
    </Reveal>
  );
}
