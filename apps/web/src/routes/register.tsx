import { createFileRoute, Link } from "@tanstack/react-router";
import { useState } from "react";

import { api } from "../api/kundi";
import { Button, Card, ErrorBox, Field, inputClass } from "../components/ui";
import { setToken } from "../lib/session";

const Register = () => {
  const navigate = Route.useNavigate();
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      const result = await api.register({ phone, password, full_name: fullName });
      setToken(result.token);
      await navigate({ to: "/orgs" });
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Inscription impossible.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="mx-auto flex min-h-full max-w-md flex-col justify-center gap-4 p-6">
      <h1 className="text-center text-2xl font-semibold">Créer un compte</h1>
      <p className="text-center text-sm text-neutral-500">
        Inscrivez-vous avec votre numéro, puis rejoignez votre organisation avec le code du président.
      </p>
      <Card>
        <form
          className="flex flex-col gap-3"
          onSubmit={(event) => {
            event.preventDefault();
            void submit();
          }}
        >
          <Field label="Nom complet">
            <input
              className={inputClass}
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              required
            />
          </Field>
          <Field label="Numéro de téléphone">
            <input
              className={inputClass}
              value={phone}
              onChange={(event) => setPhone(event.target.value)}
              placeholder="+237 6 00 00 00 00"
              required
            />
          </Field>
          <Field label="Mot de passe (6 caractères au moins)">
            <input
              className={inputClass}
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={6}
              required
            />
          </Field>
          <ErrorBox message={error} />
          <Button type="submit" disabled={busy}>
            {busy ? "Inscription…" : "S'inscrire"}
          </Button>
        </form>
      </Card>
      <p className="text-center text-sm text-neutral-600">
        Déjà inscrit ?{" "}
        <Link to="/login" className="font-medium underline">
          Se connecter
        </Link>
      </p>
    </main>
  );
};

export const Route = createFileRoute("/register")({
  component: Register,
  ssr: false,
});
