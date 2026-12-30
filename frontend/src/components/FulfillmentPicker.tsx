"use client";

import { FormEvent, useEffect, useState } from "react";
import { SelectField } from "@/components/SelectField";
import { clientApi } from "@/lib/api";
import { formatDate } from "@/lib/format";
import {
  defaultFulfillment,
  fulfillmentLabel,
  readFulfillment,
  saveFulfillment,
  type FulfillmentPref,
} from "@/lib/fulfillment";

type Options = {
  pickup_points: { id: number; name: string; address: string }[];
  dates: string[];
  slots: { id: number; label: string; available: boolean }[];
};

export function FulfillmentPicker({ inline = false }: { inline?: boolean }) {
  const [open, setOpen] = useState(false);
  const [pref, setPref] = useState<FulfillmentPref>(defaultFulfillment);
  const [options, setOptions] = useState<Options | null>(null);

  useEffect(() => {
    const sync = () => setPref(readFulfillment());
    sync();
    window.addEventListener("sitiy-fulfillment", sync);
    return () => window.removeEventListener("sitiy-fulfillment", sync);
  }, []);

  useEffect(() => {
    if (!open) return;
    clientApi<Options>(`/delivery/options/${pref.date ? `?date=${pref.date}` : ""}`)
      .then((data) => {
        setOptions(data);
        setPref((current) => ({
          ...current,
          date: current.date || data.dates[0] || "",
          slotLabel: current.slotLabel || data.slots.find((slot) => slot.available)?.label || "",
          pickupName: data.pickup_points.some((point) => point.name === current.pickupName)
            ? current.pickupName
            : data.pickup_points[0]?.name || current.pickupName,
        }));
      })
      .catch(() => setOptions(null));
  }, [open, pref.date]);

  function submit(event: FormEvent) {
    event.preventDefault();
    saveFulfillment(pref);
    setOpen(false);
  }

  return (
    <div className="relative">
      <button
        className="fulfillment-trigger"
        type="button"
        aria-expanded={open}
        aria-haspopup="dialog"
        title="Выбрать доставку или самовывоз"
        onClick={() => setOpen((value) => !value)}
      >
        <span className="min-w-0">
          <span className="fulfillment-trigger-caption">Способ получения</span>
          <span className="fulfillment-trigger-value">{fulfillmentLabel(pref)}</span>
        </span>
        <span className={`select-chevron ${open ? "is-open" : ""}`} aria-hidden="true" />
      </button>
      {open && (
        <form
          onSubmit={submit}
          className={`grid gap-3 rounded-2xl border border-[var(--line)] bg-white p-4 ${
            inline ? "mt-2 w-full max-w-[360px]" : "absolute top-full left-0 z-50 mt-2 w-[360px] shadow-xl"
          }`}
        >
          <div>
            <div className="font-semibold">Как получить заказ</div>
            <div className="text-sm text-[var(--muted)]">Выберите доставку или самовывоз, дату и время</div>
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" className={`chip ${pref.mode === "delivery" ? "active" : ""}`} onClick={() => setPref({ ...pref, mode: "delivery" })}>
              Доставка
            </button>
            <button type="button" className={`chip ${pref.mode === "pickup" ? "active" : ""}`} onClick={() => setPref({ ...pref, mode: "pickup" })}>
              Самовывоз
            </button>
          </div>
          {pref.mode === "delivery" ? (
            <label className="label">
              Адрес
              <input
                className="field"
                placeholder="Улица и дом"
                value={pref.address}
                onChange={(event) => setPref({ ...pref, address: event.target.value })}
              />
            </label>
          ) : (
            <label className="label">
              Точка самовывоза
              <SelectField
                value={pref.pickupName}
                onChange={(value) => setPref({ ...pref, pickupName: value })}
                options={(options?.pickup_points || []).map((point) => ({
                  value: point.name,
                  label: `${point.name}: ${point.address}`,
                }))}
              />
            </label>
          )}
          <label className="label">
            Дата
            <SelectField
              value={pref.date}
              onChange={(value) => setPref({ ...pref, date: value, slotLabel: "" })}
              options={(options?.dates || []).map((date) => ({ value: date, label: formatDate(date) }))}
            />
          </label>
          <label className="label">
            Время
            <SelectField
              value={pref.slotLabel}
              onChange={(value) => setPref({ ...pref, slotLabel: value })}
              options={(options?.slots || []).map((slot) => ({
                value: slot.label,
                label: slot.available ? slot.label : `${slot.label} — нет мест`,
                disabled: !slot.available,
              }))}
            />
          </label>
          <button className="btn" type="submit">
            Сохранить
          </button>
        </form>
      )}
    </div>
  );
}
