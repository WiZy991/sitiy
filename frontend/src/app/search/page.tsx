import { CatalogView } from "@/components/CatalogView";
import { serverGet } from "@/lib/api";
import type { Category, Paginated, Product } from "@/lib/types";

export default async function SearchPage({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const params = await searchParams;
  const q = typeof params.q === "string" ? params.q : "";
  const query = new URLSearchParams({ search: q, page_size: "20" });
  if (typeof params.ordering === "string") query.set("ordering", params.ordering);
  const [categories, products] = await Promise.all([
    serverGet<Category[]>("/api/v1/catalog/categories/"),
    serverGet<Paginated<Product>>(`/api/v1/catalog/products/?${query.toString()}`),
  ]);
  return <CatalogView title={q ? `Поиск: ${q}` : "Поиск"} categories={categories} products={products} params={{ ...params, q }} />;
}
