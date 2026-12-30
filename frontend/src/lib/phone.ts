export function phoneDigits(value: string) {
  let digits = value.replace(/\D/g, "");
  if (!digits) return "";
  if (digits.startsWith("8")) digits = `7${digits.slice(1)}`;
  if (!digits.startsWith("7")) digits = `7${digits}`;
  return digits.slice(0, 11);
}

export function formatPhone(value: string) {
  const digits = phoneDigits(value);
  if (!digits) return "";
  const national = digits.slice(1);
  let next = "+7";
  if (!national) return next;
  next += ` (${national.slice(0, 3)}`;
  if (national.length >= 3) next += ")";
  if (national.length > 3) next += ` ${national.slice(3, 6)}`;
  if (national.length > 6) next += `-${national.slice(6, 8)}`;
  if (national.length > 8) next += `-${national.slice(8, 10)}`;
  return next;
}

export function looksLikePhone(value: string) {
  const trimmed = value.trim();
  if (!trimmed) return false;
  if (/[a-zA-Zа-яА-Я@.]/.test(trimmed)) return false;
  return /^[+\d\s()-]+$/.test(trimmed);
}
