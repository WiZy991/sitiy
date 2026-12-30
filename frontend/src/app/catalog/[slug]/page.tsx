import { notFound } from "next/navigation";
import { CatalogView } from "@/components/CatalogView";
import { serverGet } from "@/lib/api";
import type { Category, Paginated, Product } from "@/lib/types";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  try {
    const category = await serverGet<Category>(`/api/v1/catalog/categories/${slug}/`);
    return { title: category.seo_title || category.name, description: category.seo_description };
  } catch {
    return { title: "Категория" };
  }
}

export default async function CategoryPage({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const { slug } = await params;
  const queryParams = await searchParams;
  let category: Category;
  try {
    category = await serverGet<Category>(`/api/v1/catalog/categories/${slug}/`);
  } catch {
    notFound();
  }
  const query = new URLSearchParams({ category: slug, page_size: "20" });
  for (const [key, value] of Object.entries(queryParams)) {
    if (typeof value === "string") query.set(key, value);
  }
  const [categories, products] = await Promise.all([
    serverGet<Category[]>("/api/v1/catalog/categories/"),
    serverGet<Paginated<Product>>(`/api/v1/catalog/products/?${query.toString()}`),
  ]);
  return (
    <CatalogView
      title={category.seo_h1 || category.name}
      categories={categories}
      products={products}
      params={queryParams}
      currentSlug={slug}
    />
  );
}
