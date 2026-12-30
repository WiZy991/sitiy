import { notFound } from "next/navigation";
import { Breadcrumbs } from "@/components/Breadcrumbs";
import { serverGet } from "@/lib/api";

type PageData = { title: string; body: string; seo_title: string; seo_description: string };

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  try {
    const page = await serverGet<PageData>(`/api/v1/content/pages/${slug}/`);
    return { title: page.seo_title || page.title, description: page.seo_description };
  } catch {
    return { title: "Страница" };
  }
}

export default async function ContentPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  let page: PageData;
  try {
    page = await serverGet<PageData>(`/api/v1/content/pages/${slug}/`);
  } catch {
    notFound();
  }
  return (
    <div className="shell py-10">
      <Breadcrumbs items={[{ href: "/", label: "Главная" }, { label: page.title }]} />
      <h1 className="display text-4xl">{page.title}</h1>
      <div className="mt-6 max-w-4xl whitespace-pre-wrap text-lg leading-8 text-[var(--ink)]">{page.body}</div>
    </div>
  );
}
