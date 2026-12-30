import { CatalogView } from "@/components/CatalogView";
import { serverGet } from "@/lib/api";
import type { Category, Paginated, Product } from "@/lib/types";

export const metadata = { title: "Каталог" };

export default async function CatalogPage({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const params = await searchParams;
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (typeof value === "string") query.set(key, value);
  }
  if (!query.has("page_size")) query.set("page_size", "20");
  const [categories, products] = await Promise.all([
    serverGet<Category[]>("/api/v1/catalog/categories/"),
    serverGet<Paginated<Product>>(`/api/v1/catalog/products/?${query.toString()}`),
  ]);
  return <CatalogView title="Каталог" categories={categories} products={products} params={params} />;
}
