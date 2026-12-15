import { createFileRoute, Link } from "@tanstack/react-router";
import { useState } from "react";

import { api } from "../api/kundi";
import { Button, Card, ErrorBox, Field, inputClass } from "../components/ui";
import { setToken } from "../lib/session";

const Login = () => {
  const navigate = Route.useNavigate();
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      const result = await api.login({ phone, password });
      setToken(result.token);
      await navigate({ to: "/orgs" });
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Connexion impossible.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="mx-auto flex min-h-full max-w-md flex-col justify-center gap-4 p-6">
      <h1 className="text-center text-2xl font-semibold">Kundi</h1>
      <p className="text-center text-sm text-neutral-500">
        La gestion de votre organisation, dans votre poche.
      </p>
      <Card>
        <form
          className="flex flex-col gap-3"
          onSubmit={(event) => {
            event.preventDefault();
            void submit();
          }}
        >
          <Field label="Numéro de téléphone">
            <input
              className={inputClass}
              value={phone}
              onChange={(event) => setPhone(event.target.value)}
              placeholder="+237 6 00 00 00 00"
              required
            />
          </Field>
          <Field label="Mot de passe">
            <input
              className={inputClass}
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </Field>
          <ErrorBox message={error} />
          <Button type="submit" disabled={busy}>
            {busy ? "Connexion…" : "Se connecter"}
          </Button>
        </form>
      </Card>
      <p className="text-center text-sm text-neutral-600">
        Pas encore de compte ?{" "}
        <Link to="/register" className="font-medium underline">
          S'inscrire
        </Link>
      </p>
    </main>
  );
};

export const Route = createFileRoute("/login")({
  component: Login,
  ssr: false,
});
