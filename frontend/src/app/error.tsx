"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Notice } from "@/components/Notice";
import { clientApi } from "@/lib/api";
import type { HomeContent } from "@/lib/types";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const [phone, setPhone] = useState("+7 994 000-08-18");

  useEffect(() => {
    clientApi<HomeContent>("/content/home/")
      .then((home) => {
        if (home.shop.phone) setPhone(home.shop.phone);
      })
      .catch(() => undefined);
  }, []);

  return (
    <div className="shell py-16">
      <Notice tone="error" title="Страница не загрузилась">
        Обновите её или зайдите чуть позже. Если ошибка повторится, позвоните нам: {phone}.
      </Notice>
      <div className="mt-5 flex flex-wrap gap-3">
        <button className="btn" type="button" onClick={reset}>Попробовать снова</button>
        <Link href="/catalog" className="btn ghost">В каталог</Link>
      </div>
    </div>
  );
}
