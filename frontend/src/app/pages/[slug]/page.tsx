import { notFound } from "next/navigation";
import { Breadcrumbs } from "@/components/Breadcrumbs";
import { Reveal } from "@/components/Reveal";
import { serverGet } from "@/lib/api";

type PageData = { title: string; body: string; seo_title: string; seo_description: string };

const PHONE_RE = /(\+7[\d\s-]{10,16}\d)/g;

function isPhone(part: string) {
  return /^\+7[\d\s-]{10,16}\d$/.test(part);
}

function PageBody({ text }: { text: string }) {
  const parts = text.split(PHONE_RE);
  return (
    <div className="page-body mt-6 whitespace-pre-wrap text-[var(--ink)]">
      {parts.map((part, index) =>
        isPhone(part) ? (
          <span key={`${part}-${index}`} className="whitespace-nowrap">
            {part}
          </span>
        ) : (
          <span key={`${part}-${index}`}>{part}</span>
        ),
      )}
    </div>
  );
}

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
    <Reveal className="shell py-10">
      <Breadcrumbs items={[{ href: "/", label: "Главная" }, { label: page.title }]} />
      <h1 className="display text-4xl">{page.title}</h1>
      <PageBody text={page.body} />
    </Reveal>
  );
}
