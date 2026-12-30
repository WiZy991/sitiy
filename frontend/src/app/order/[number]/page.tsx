"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Notice } from "@/components/Notice";
import { PhoneField } from "@/components/PhoneField";
import { Reveal } from "@/components/Reveal";
import { clientApi } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";
import { rub } from "@/lib/format";
import type { Order } from "@/lib/types";

export default function OrderPage() {
  const params = useParams<{ number: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [error, setError] = useState("");
  const [phone, setPhone] = useState("");
  const [needPhone, setNeedPhone] = useState(false);

  async function load(phoneValue = "") {
    const query = phoneValue ? `?phone=${encodeURIComponent(phoneValue)}` : "";
    try {
      setOrder(await clientApi<Order>(`/orders/${params.number}/${query}`));
      setError("");
      setNeedPhone(false);
    } catch (err) {
      const message = messageFromUnknown(err, "Заказ не найден");
      setError(message);
      setNeedPhone(message.includes("телефон") || message.includes("вход"));
    }
  }

  useEffect(() => {
    load();
  }, [params.number]);

  async function confirmPhone(event: FormEvent) {
    event.preventDefault();
    await load(phone);
  }

  if (error && !order) {
    return (
      <div className="shell py-16">
        <Notice tone="error" title="Заказ не открылся">{error}</Notice>
        {needPhone && (
          <form onSubmit={confirmPhone} className="card mt-5 grid max-w-md gap-3 p-5">
            <label className="label">
              Телефон из заказа
              <PhoneField value={phone} onChange={setPhone} />
            </label>
            <button className="btn">Показать заказ</button>
          </form>
        )}
        <Link href="/catalog" className="btn ghost mt-4">В каталог</Link>
      </div>
    );
  }
  if (!order) return <div className="shell py-16">Загружаем заказ…</div>;

  return (
    <div className="shell py-8">
      <div className="chip">Заказ принят</div>
      <h1 className="display mt-4 text-4xl">Заказ {order.number}</h1>
      <p className="mt-3 text-[var(--muted)]">Мы свяжемся с вами для подтверждения. Статус: {order.status_display}</p>
      <div className="card mt-6 p-6">
        <p>{order.customer_name}, {order.customer_phone}</p>
        <p>{order.address_text || order.pickup_point_name}</p>
        <p>{order.fulfillment_display} · {order.payment_method_display} · {order.payment_status_display}</p>
        {order.delivery_date && <p>{order.delivery_date} · {order.slot_label}</p>}
        {order.leave_at_door && <p>Оставить у двери</p>}
        {order.replacement_policy && (
          <p>{order.replacement_policy === "skip" ? "Если товара нет — убрать без звонка" : "Если товара нет — позвонить и согласовать"}</p>
        )}
        {order.courier_comment && <p>Курьеру: {order.courier_comment}</p>}
        {order.comment && <p>Комментарий: {order.comment}</p>}
        <div className="mt-4 grid gap-2">
          {order.items.map((item) => (
            <div key={item.sku} className="flex justify-between">
              <span>{item.product_name} × {item.quantity}</span>
              <span>{rub(item.line_total)}</span>
            </div>
          ))}
        </div>
        <div className="mt-4 text-xl font-bold">Итого {rub(order.total)}</div>
      </div>
      {order.history?.length > 0 && (
        <div className="card mt-6 p-6">
          <h2 className="text-xl font-semibold">Как движется заказ</h2>
          <ol className="mt-4 grid gap-3">
            {order.history.map((item, index) => (
              <li key={`${item.created_at}-${index}`}>
                <div className="font-semibold">{item.status_display}</div>
                <div className="text-sm text-[var(--muted)]">{item.comment || "Статус обновлён магазином"}</div>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
