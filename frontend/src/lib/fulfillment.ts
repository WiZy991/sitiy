export type FulfillmentPref = {
  mode: "delivery" | "pickup";
  address: string;
  pickupName: string;
  date: string;
  slotLabel: string;
};

const KEY = "sitiy_fulfillment";

export const defaultFulfillment: FulfillmentPref = {
  mode: "delivery",
  address: "",
  pickupName: "Калинина, 11А",
  date: "",
  slotLabel: "",
};

export function readFulfillment(): FulfillmentPref {
  if (typeof window === "undefined") return defaultFulfillment;
  try {
    return { ...defaultFulfillment, ...JSON.parse(localStorage.getItem(KEY) || "{}") };
  } catch {
    return defaultFulfillment;
  }
}

export function saveFulfillment(value: FulfillmentPref) {
  localStorage.setItem(KEY, JSON.stringify(value));
  window.dispatchEvent(new Event("sitiy-fulfillment"));
}

export function fulfillmentLabel(value: FulfillmentPref) {
  if (value.mode === "pickup") {
    return value.pickupName ? `Самовывоз: ${value.pickupName}` : "Выбрать точку самовывоза";
  }
  if (value.address) return `Доставка: ${value.address}`;
  return "Указать адрес доставки";
}
