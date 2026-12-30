export type RecentProduct = {
  id: number;
  slug: string;
  name: string;
  price: string | number;
  image: string;
  unit_label: string;
};

const KEY = "sitiy_recent";

export function readRecent(): RecentProduct[] {
  if (typeof window === "undefined") return [];
  try {
    return JSON.parse(localStorage.getItem(KEY) || "[]");
  } catch {
    return [];
  }
}

export function rememberProduct(product: RecentProduct) {
  const next = [product, ...readRecent().filter((item) => item.id !== product.id)].slice(0, 8);
  localStorage.setItem(KEY, JSON.stringify(next));
}
