const FIELD_LABELS: Record<string, string> = {
  customer_name: "Имя",
  customer_phone: "Телефон",
  customer_email: "Email",
  first_name: "Имя",
  last_name: "Фамилия",
  phone: "Телефон",
  email: "Email",
  password: "Пароль",
  login: "Логин",
  street: "Улица",
  house: "Дом",
  city: "Город",
  code: "Промокод",
  amount: "Сумма",
  quantity: "Количество",
  non_field_errors: "",
  detail: "",
};

const FRIENDLY: Record<string, string> = {
  "Требуется вход": "Войдите в аккаунт, чтобы продолжить.",
  "Недостаточно прав для просмотра заказа":
    "Этот заказ можно открыть после входа или с устройства, где он был оформлен. Ниже можно подтвердить телефон.",
  "Неверный логин или пароль": "Неверный телефон, email или пароль. Проверьте данные и попробуйте ещё раз.",
  "Промокод недействителен": "Такого промокода нет или срок его действия закончился.",
  "Списание бонусов доступно после входа": "Чтобы списать бонусы, войдите в аккаунт.",
  "Не удалось выполнить запрос": "Не получилось выполнить действие. Попробуйте ещё раз.",
};

function flatten(value: unknown): string {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(flatten).filter(Boolean).join(" ");
  if (value && typeof value === "object") {
    return Object.values(value as Record<string, unknown>).map(flatten).filter(Boolean).join(" ");
  }
  return "";
}

export function friendlyMessage(text: string) {
  return FRIENDLY[text] || text;
}

export function messageFromApi(data: unknown, fallback: string) {
  if (!data || typeof data !== "object") return fallback;
  const payload = data as Record<string, unknown>;
  if (typeof payload.detail === "string" && payload.detail.trim()) {
    return friendlyMessage(payload.detail);
  }
  const parts: string[] = [];
  for (const [key, value] of Object.entries(payload)) {
    const text = flatten(value).trim();
    if (!text) continue;
    const label = FIELD_LABELS[key];
    parts.push(label ? `${label}: ${friendlyMessage(text)}` : friendlyMessage(text));
  }
  return parts.join(" ") || fallback;
}

export function messageFromUnknown(error: unknown, fallback: string) {
  if (error instanceof Error && error.message) return friendlyMessage(error.message);
  return fallback;
}
