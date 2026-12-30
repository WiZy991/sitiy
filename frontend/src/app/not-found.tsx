import Link from "next/link";
import { Notice } from "@/components/Notice";

export default function NotFound() {
  return (
    <div className="shell py-16">
      <Notice tone="warning" title="Такой страницы нет">
        Возможно, блюдо сняли с витрины или ссылка устарела. Откройте каталог или вернитесь на главную.
      </Notice>
      <div className="mt-5 flex flex-wrap gap-3">
        <Link href="/catalog" className="btn">В каталог</Link>
        <Link href="/" className="btn ghost">На главную</Link>
      </div>
    </div>
  );
}
