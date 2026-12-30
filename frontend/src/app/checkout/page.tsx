"use client";

import Link from "next/link";
import { FormEvent, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import FoldSend from "@/components/FoldSend";
import { Notice } from "@/components/Notice";
import { PhoneField } from "@/components/PhoneField";
import { Reveal } from "@/components/Reveal";
import { SelectField } from "@/components/SelectField";
import { clientApi } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";
import { formatDate, rub } from "@/lib/format";
import { readFulfillment } from "@/lib/fulfillment";
import { formatPhone } from "@/lib/phone";
import type { Cart, Order, User } from "@/lib/types";

type Options = {
  settings: { delivery_enabled: boolean; pickup_enabled: boolean; min_order_amount: string | number };
  pickup_points: { id: number; name: string; address: string }[];
  dates: string[];
  slots: { id: number; label: string; available: boolean; remaining?: number; reason?: string }[];
};

function checkoutDateLabel(iso: string) {
  const todayIso = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Vladivostok" }).format(new Date());
  if (iso === todayIso) return "Сегодня";
  const [year, month, day] = todayIso.split("-").map(Number);
  const tomorrow = new Date(Date.UTC(year, month - 1, day + 1));
  const tomorrowIso = tomorrow.toISOString().slice(0, 10);
  if (iso === tomorrowIso) return "Завтра";
  return formatDate(iso);
}

export default function CheckoutPage() {
  const router = useRouter();
  const formRef = useRef<HTMLFormElement>(null);
  const sendRef = useRef<HTMLButtonElement>(null);
  const sendWrapRef = useRef<HTMLDivElement>(null);
  const placedOrder = useRef("");
  const [sendWidth, setSendWidth] = useState(320);
  const [cart, setCart] = useState<Cart | null>(null);
  const [options, setOptions] = useState<Options | null>(null);
  const [error, setError] = useState("");
  const [loadError, setLoadError] = useState("");
  const [agreed, setAgreed] = useState(false);
  const [form, setForm] = useState({
    customer_name: "",
    customer_phone: "",
    customer_email: "",
    fulfillment: "delivery",
    payment_method: "cash",
    city: "Владивосток",
    street: "",
    house: "",
    building: "",
    apartment: "",
    entrance: "",
    floor: "",
    intercom: "",
    pickup_point_id: 0,
    delivery_date: "",
    delivery_slot_id: 0,
    comment: "",
    courier_comment: "",
    leave_at_door: false,
    replacement_policy: "call",
    change_from: "",
    contact_channel: "phone",
    privacy_accepted: false,
    offer_accepted: false,
  });

  useEffect(() => {
    Promise.all([
      clientApi<Cart>("/cart/"),
      clientApi<{ authenticated: boolean; user?: User }>("/auth/me/"),
      clientApi<Options>("/delivery/options/"),
    ])
      .then(([nextCart, me, data]) => {
        setCart(nextCart);
        setOptions(data);
        const pref = readFulfillment();
        const firstDate = pref.date || data.dates[0] || "";
        const preferredSlot = data.slots.find((slot) => slot.label === pref.slotLabel && slot.available);
        const pickup = data.pickup_points.find((point) => point.name === pref.pickupName) || data.pickup_points[0];
        setForm((current) => ({
          ...current,
          fulfillment: pref.mode,
          street: pref.address || current.street,
          pickup_point_id: pickup?.id || 0,
          delivery_date: firstDate,
          delivery_slot_id: preferredSlot?.id || data.slots.find((slot) => slot.available)?.id || 0,
          customer_name: me.user ? [me.user.first_name, me.user.last_name].filter(Boolean).join(" ") : current.customer_name,
          customer_phone: formatPhone(me.user?.phone || current.customer_phone),
          customer_email: me.user?.email || current.customer_email,
        }));
      })
      .catch((err) => setLoadError(messageFromUnknown(err, "Не удалось открыть оформление. Обновите страницу.")));
  }, []);

  useEffect(() => {
    if (!form.delivery_date) return;
    clientApi<Options>(`/delivery/options/?date=${form.delivery_date}`)
      .then((data) => {
        setOptions(data);
        setForm((current) => {
          if (!data.slots.some((slot) => slot.available) && current.delivery_date === data.dates[0] && data.dates[1]) {
            return { ...current, delivery_date: data.dates[1], delivery_slot_id: 0 };
          }
          const stillAvailable = data.slots.some((slot) => slot.id === current.delivery_slot_id && slot.available);
          return {
            ...current,
            delivery_slot_id: stillAvailable ? current.delivery_slot_id : data.slots.find((slot) => slot.available)?.id || 0,
          };
        });
      })
      .catch((err) => setError(messageFromUnknown(err, "Не удалось обновить интервалы доставки")));
  }, [form.delivery_date]);

  async function preview(next = form) {
    const data = await clientApi<Cart>("/orders/preview/", {
      method: "POST",
      body: JSON.stringify({
        fulfillment: next.fulfillment,
        city: next.city,
        address: `${next.city} ${next.street} ${next.house}`,
      }),
    });
    setCart(data);
  }

  function update<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    const next = { ...form, [key]: value };
    setForm(next);
    if (key === "fulfillment" || key === "street" || key === "house" || key === "city") {
      preview(next).catch((err) => setError(messageFromUnknown(err, "Не удалось пересчитать доставку")));
    }
  }

  useEffect(() => {
    const wrap = sendWrapRef.current;
    if (!wrap) return;
    const update = () => setSendWidth(Math.max(220, Math.round(wrap.clientWidth)));
    update();
    const observer = new ResizeObserver(update);
    observer.observe(wrap);
    return () => observer.disconnect();
  }, [cart, options]);

  function submit(event: FormEvent) {
    event.preventDefault();
    sendRef.current?.click();
  }

  async function placeOrder() {
    setError("");
    if (!agreed) {
      throw new Error("Нужно согласие на обработку данных и условия заказа.");
    }
    if (!formRef.current?.reportValidity()) {
      throw new Error("Заполните обязательные поля.");
    }
    const order = await clientApi<Order>("/orders/checkout/", {
      method: "POST",
      headers: { "Idempotency-Key": crypto.randomUUID() },
      body: JSON.stringify({ ...form, privacy_accepted: true, offer_accepted: true }),
    });
    placedOrder.current = order.number;
  }

  if (loadError) {
    return (
      <div className="shell py-16">
        <Notice tone="error" title="Оформление недоступно">{loadError}</Notice>
      </div>
    );
  }
  if (!cart || !options) return <div className="shell py-16">Готовим оформление…</div>;

  return (
    <div className="shell py-8">
      <h1 className="display text-4xl">Оформление заказа</h1>
      <form ref={formRef} onSubmit={submit} className="checkout-layout mt-6">
        <div className="card checkout-form">
          <label className="label">Имя
            <input className="field" required value={form.customer_name} onChange={(e) => update("customer_name", e.target.value)} />
          </label>
          <label className="label">Телефон
            <PhoneField required value={form.customer_phone} onChange={(value) => update("customer_phone", value)} />
          </label>

          <div className="checkout-choice">
            <div className="font-semibold">Оплата</div>
            <label><input type="radio" name="payment" checked={form.payment_method === "cash"} onChange={() => update("payment_method", "cash")} /> Наличными при получении</label>
            <label><input type="radio" name="payment" checked={form.payment_method === "card"} onChange={() => update("payment_method", "card")} /> Картой при получении</label>
            <label><input type="radio" name="payment" checked={form.payment_method === "qr"} onChange={() => update("payment_method", "qr")} /> QR при получении</label>
          </div>
          {form.payment_method === "cash" && (
            <label className="label">С какой суммы нужна сдача
              <input className="field" value={form.change_from} onChange={(e) => update("change_from", e.target.value)} />
            </label>
          )}

          <div className="flex flex-wrap gap-2">
            {options.settings.delivery_enabled && (
              <button type="button" className={`chip ${form.fulfillment === "delivery" ? "active" : ""}`} onClick={() => update("fulfillment", "delivery")}>Доставка</button>
            )}
            {options.settings.pickup_enabled && (
              <button type="button" className={`chip ${form.fulfillment === "pickup" ? "active" : ""}`} onClick={() => update("fulfillment", "pickup")}>Самовывоз</button>
            )}
          </div>

          {form.fulfillment === "delivery" ? (
            <>
              <div className="grid gap-3 md:grid-cols-[1.4fr_.6fr_.6fr]">
                <label className="label">Улица
                  <input className="field" required value={form.street} onChange={(e) => update("street", e.target.value)} />
                </label>
                <label className="label">Дом
                  <input className="field" required value={form.house} onChange={(e) => update("house", e.target.value)} />
                </label>
                <label className="label">Квартира
                  <input className="field" value={form.apartment} onChange={(e) => update("apartment", e.target.value)} />
                </label>
              </div>
              <details className="checkout-details">
                <summary>Подъезд, этаж, домофон</summary>
                <div className="grid gap-3 md:grid-cols-4">
                  <label className="label">Корпус<input className="field" value={form.building} onChange={(e) => update("building", e.target.value)} /></label>
                  <label className="label">Подъезд<input className="field" value={form.entrance} onChange={(e) => update("entrance", e.target.value)} /></label>
                  <label className="label">Этаж<input className="field" value={form.floor} onChange={(e) => update("floor", e.target.value)} /></label>
                  <label className="label">Домофон<input className="field" value={form.intercom} onChange={(e) => update("intercom", e.target.value)} /></label>
                </div>
              </details>
              <label className="checkout-check">
                <input type="checkbox" checked={form.leave_at_door} onChange={(e) => update("leave_at_door", e.target.checked)} />
                Оставить у двери
              </label>
            </>
          ) : (
            <label className="label">Точка самовывоза
              <SelectField
                value={String(form.pickup_point_id)}
                onChange={(value) => update("pickup_point_id", Number(value))}
                options={options.pickup_points.map((point) => ({
                  value: String(point.id),
                  label: `${point.name}: ${point.address}`,
                }))}
              />
            </label>
          )}

          <div className="grid gap-3 md:grid-cols-2">
            <label className="label">День
              <SelectField
                value={form.delivery_date}
                onChange={(value) => update("delivery_date", value)}
                options={options.dates.map((date) => ({ value: date, label: checkoutDateLabel(date) }))}
              />
            </label>
            <label className="label">Время
              <SelectField
                value={String(form.delivery_slot_id)}
                onChange={(value) => update("delivery_slot_id", Number(value))}
                options={options.slots.map((slot) => ({
                  value: String(slot.id),
                  label: `${slot.label}${slot.available ? "" : " — нет мест"}`,
                  disabled: !slot.available,
                }))}
              />
            </label>
          </div>

          <div className="checkout-choice">
            <div className="font-semibold">Как подтвердить заказ</div>
            <label><input type="radio" name="contact" checked={form.contact_channel === "phone"} onChange={() => update("contact_channel", "phone")} /> Звонок</label>
            <label><input type="radio" name="contact" checked={form.contact_channel === "whatsapp"} onChange={() => update("contact_channel", "whatsapp")} /> WhatsApp</label>
            <label><input type="radio" name="contact" checked={form.contact_channel === "telegram"} onChange={() => update("contact_channel", "telegram")} /> Telegram</label>
          </div>

          <label className="label">Комментарий
            <textarea className="field min-h-20" value={form.comment} onChange={(e) => update("comment", e.target.value)} />
          </label>

          <label className="checkout-check">
            <input type="checkbox" checked={agreed} onChange={(e) => setAgreed(e.target.checked)} />
            <span>
              Согласен с{" "}
              <Link href="/pages/privacy" onClick={(event) => event.stopPropagation()}>
                политикой конфиденциальности
              </Link>
              ,{" "}
              <Link href="/pages/offer" onClick={(event) => event.stopPropagation()}>
                условиями заказа
              </Link>{" "}
              и даю{" "}
              <Link href="/pages/consent" onClick={(event) => event.stopPropagation()}>
                согласие на обработку персональных данных
              </Link>
            </span>
          </label>

          {error && <Notice tone="error" title="Заказ не оформлен">{error}</Notice>}
          {!cart.can_checkout && (
            <Notice tone="warning" title="Пока нельзя подтвердить заказ">
              Проверьте корзину: возможно, не набрана минимальная сумма или часть товаров недоступна.
            </Notice>
          )}
          <div ref={sendWrapRef} className="checkout-send">
            <FoldSend
              ref={sendRef}
              onSend={placeOrder}
              onError={(err) => setError(messageFromUnknown(err, "Не удалось оформить заказ. Проверьте поля и попробуйте ещё раз."))}
              onSuccess={() => {
                if (placedOrder.current) router.push(`/order/${placedOrder.current}`);
              }}
              label="Оформить заказ"
              pendingLabel="Оформляем"
              successLabel="Заказ оформлен"
              retryLabel="Попробовать снова"
              background="#8c2b28"
              color="#fffaf3"
              successColor="#8cd8b6"
              errorColor="#f29b91"
              width={sendWidth}
              height={50}
              radius={15}
              foldDuration={480}
              flightDuration={570}
              resetDelay={1700}
              disabled={!cart.can_checkout || !agreed}
            />
          </div>
        </div>

        <aside className="card checkout-summary">
          <div className="font-semibold">Ваш заказ</div>
          {cart.items.map((item) => (
            <div key={item.id} className="flex justify-between gap-3 text-sm">
              <span>{item.name} × {item.quantity}</span>
              <span>{rub(item.line_total)}</span>
            </div>
          ))}
          {Number(cart.discount_amount) > 0 && (
            <div className="flex justify-between text-sm"><span>Скидка</span><span>{rub(cart.discount_amount)}</span></div>
          )}
          <div className="flex justify-between text-sm"><span>Доставка</span><span>{rub(cart.delivery_price)}</span></div>
          <div className="flex justify-between text-xl font-bold"><span>Итого</span><span>{rub(cart.total)}</span></div>
        </aside>
      </form>
    </div>
  );
}
