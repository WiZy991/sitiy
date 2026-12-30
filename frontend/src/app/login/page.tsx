"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { Notice } from "@/components/Notice";
import { clientApi, guestFavorites } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";

export default function LoginPage() {
  const router = useRouter();
  const [login, setLogin] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    if (!login.trim() || !password) {
      setError("Введите телефон или email и пароль.");
      return;
    }
    try {
      await clientApi("/auth/login/", {
        method: "POST",
        body: JSON.stringify({ login, password, favorites: guestFavorites() }),
      });
      router.push("/account");
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось войти. Проверьте данные и попробуйте ещё раз."));
    }
  }

  return (
    <div className="shell py-16">
      <form onSubmit={submit} className="card mx-auto grid max-w-md gap-4 p-8">
        <h1 className="display text-3xl">Вход</h1>
        <label className="label">
          Телефон или email
          <input className="field" value={login} onChange={(e) => setLogin(e.target.value)} autoComplete="username" />
        </label>
        <label className="label">
          Пароль
          <input className="field" type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" />
        </label>
        {error && <Notice tone="error" title="Вход не выполнен">{error}</Notice>}
        <button className="btn">Войти</button>
        <Link href="/register">Создать аккаунт</Link>
      </form>
    </div>
  );
}
