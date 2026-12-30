export function rub(value: string | number | null | undefined) {
  const amount = Number(value || 0);
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
    maximumFractionDigits: Number.isInteger(amount) ? 0 : 2,
  }).format(amount);
}

export function mediaUrl(path?: string) {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return path;
}

export function formatDate(iso: string) {
  const date = new Date(`${iso}T12:00:00`);
  if (Number.isNaN(date.getTime())) return iso;
  return new Intl.DateTimeFormat("ru-RU", {
    weekday: "short",
    day: "numeric",
    month: "long",
  }).format(date);
}

function minutesOf(value: string, fallback: number) {
  const [hours, minutes] = value.split(":").map(Number);
  if (Number.isNaN(hours) || Number.isNaN(minutes)) return fallback;
  return hours * 60 + minutes;
}

export function shopOpenNow(now = new Date(), opensAt = "08:00", closesAt = "22:00") {
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Asia/Vladivostok",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).formatToParts(now);
  const hour = Number(parts.find((part) => part.type === "hour")?.value || 0);
  const minute = Number(parts.find((part) => part.type === "minute")?.value || 0);
  const current = hour * 60 + minute;
  return current >= minutesOf(opensAt, 8 * 60) && current < minutesOf(closesAt, 22 * 60);
}

export function shopStatusLabel(now = new Date(), opensAt = "08:00", closesAt = "22:00") {
  return shopOpenNow(now, opensAt, closesAt)
    ? `Сейчас открыто до ${closesAt}`
    : `Сейчас закрыто, откроемся в ${opensAt}`;
}

export function phoneHref(phone: string) {
  const digits = phone.replace(/\D/g, "");
  return digits ? `tel:+${digits}` : "tel:";
}
