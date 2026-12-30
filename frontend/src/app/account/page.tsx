"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Notice } from "@/components/Notice";
import { Reveal } from "@/components/Reveal";
import { clientApi } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";
import { rub } from "@/lib/format";
import type { Order, Paginated, User } from "@/lib/types";

type Address = { id: number; title: string; street: string; house: string; city: string };

export default function AccountPage() {
  const [user, setUser] = useState<User | null>(null);
  const [orders, setOrders] = useState<Order[]>([]);
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    clientApi<{ authenticated: boolean; user?: User }>("/auth/me/")
      .then(async (data) => {
        if (!data.authenticated || !data.user) {
          setError("Войдите, чтобы открыть кабинет, смотреть заказы и бонусы.");
          return;
        }
        setUser(data.user);
        const [orderData, addressData] = await Promise.all([
          clientApi<Paginated<Order> | Order[]>("/orders/my/"),
          clientApi<Address[]>("/auth/addresses/"),
        ]);
        setOrders(Array.isArray(orderData) ? orderData : orderData.results);
        setAddresses(addressData);
      })
      .catch((err) => setError(messageFromUnknown(err, "Не удалось загрузить кабинет")));
  }, []);

  async function logout() {
    await clientApi("/auth/logout/", { method: "POST" });
    window.location.href = "/";
  }

  async function repeat(number: string) {
    setActionError("");
    try {
      const cart = await clientApi<{ repeat_warnings?: string[] }>(`/orders/${number}/repeat/`, { method: "POST" });
      if (cart.repeat_warnings?.length) {
        setActionError(cart.repeat_warnings.join(" "));
      }
      window.dispatchEvent(new Event("sitiy-cart"));
      window.location.href = "/cart";
    } catch (err) {
      setActionError(messageFromUnknown(err, "Не удалось повторить заказ"));
    }
  }

  if (error) {
    return (
      <div className="shell py-16">
        <Notice tone="warning" title="Кабинет закрыт">{error}</Notice>
        <Link href="/login" className="btn mt-4">Войти</Link>
      </div>
    );
  }
  if (!user) return <div className="shell py-16">Загружаем кабинет…</div>;

  return (
    <div className="shell py-8">
      <div className="flex items-center justify-between gap-4">
        <h1 className="display text-4xl">Здравствуйте, {user.first_name}</h1>
        <button className="btn ghost" onClick={logout}>Выйти</button>
      </div>
      {actionError && <div className="mt-4"><Notice tone="warning" title="Часть товаров не добавилась">{actionError}</Notice></div>}
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        <div className="card p-5">
          <div className="text-sm text-[var(--muted)]">Бонусы</div>
          <div className="price mt-2 text-3xl">{rub(user.bonus_balance)}</div>
        </div>
        <div className="card p-5">
          <div className="text-sm text-[var(--muted)]">Телефон</div>
          <div className="mt-2">{user.phone}</div>
        </div>
        <div className="card p-5">
          <div className="text-sm text-[var(--muted)]">Email</div>
          <div className="mt-2">{user.email || "не указан"}</div>
        </div>
      </div>
      <h2 className="mt-10 text-2xl font-semibold">Заказы</h2>
      <div className="mt-4 grid gap-3">
        {orders.length === 0 && <Notice tone="info">Заказов пока нет. Соберите корзину — и первый заказ появится здесь.</Notice>}
        {orders.map((order) => (
          <div key={order.number} className="card flex flex-wrap items-center justify-between gap-3 p-5">
            <div>
              <Link href={`/order/${order.number}`} className="font-semibold">{order.number}</Link>
              <div className="text-sm text-[var(--muted)]">{order.status_display} · {rub(order.total)}</div>
            </div>
            <button className="btn ghost" onClick={() => repeat(order.number)}>Повторить</button>
          </div>
        ))}
      </div>
      <h2 className="mt-10 text-2xl font-semibold">Адреса</h2>
      <div className="mt-4 grid gap-3">
        {addresses.map((address) => (
          <div key={address.id} className="card p-5">{address.title}: {address.city}, {address.street}, {address.house}</div>
        ))}
        {addresses.length === 0 && <Notice tone="info">Сохранённых адресов нет. Их можно указать при оформлении заказа.</Notice>}
      </div>
    </div>
  );
}
