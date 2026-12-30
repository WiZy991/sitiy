import Link from "next/link";

export function Breadcrumbs({ items }: { items: { href?: string; label: string }[] }) {
  return (
    <nav aria-label="Навигация" className="mb-4 flex flex-wrap items-center gap-2 text-sm text-[var(--muted)]">
      {items.map((item, index) => (
        <span key={`${item.label}-${index}`} className="flex items-center gap-2">
          {index > 0 && <span aria-hidden="true">/</span>}
          {item.href ? <Link href={item.href}>{item.label}</Link> : <span className="text-[var(--ink)]">{item.label}</span>}
        </span>
      ))}
    </nav>
  );
}
