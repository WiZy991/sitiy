import { rub } from "@/lib/format";

export function FreeDelivery({
  subtotal,
  freeFrom,
  deliveryPrice,
}: {
  subtotal: string | number;
  freeFrom: string | number;
  deliveryPrice?: string | number;
}) {
  const current = Number(subtotal || 0);
  const threshold = Number(freeFrom || 0);
  if (!threshold) return null;
  const left = Math.max(threshold - current, 0);
  const progress = Math.min(100, Math.round((current / threshold) * 100));
  const reached = left <= 0 || Number(deliveryPrice || 0) === 0 && current >= threshold;

  return (
    <div className="notice notice-info">
      <strong>{reached ? "Доставка бесплатная" : `До бесплатной доставки ${rub(left)}`}</strong>
      <div className="mt-2 h-2 overflow-hidden rounded-full bg-white">
        <div className="h-full rounded-full bg-[var(--moss)]" style={{ width: `${progress}%` }} />
      </div>
      <div className="text-sm">Бесплатно от {rub(threshold)} после скидок.</div>
    </div>
  );
}
