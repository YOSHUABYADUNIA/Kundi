import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";

import { api, signOut } from "../api/kundi";
import { Button, Card, ErrorBox, Field, PageTitle, inputClass } from "../components/ui";
import { isSessionError, signOutToLogin, useRequireAuth } from "../lib/auth";

const Profil = () => {
  const navigate = useNavigate();
  useRequireAuth();

  const me = useQuery({ queryKey: ["kundi", "me"], queryFn: () => api.me() });

  useEffect(() => {
    if (me.error && isSessionError(me.error)) {
      signOutToLogin(navigate);
    }
  }, [me.error, navigate]);

  const [fullName, setFullName] = useState("");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (me.data) {
      setFullName(me.data.full_name);
    }
  }, [me.data]);

  const save = async (body: { full_name?: string; current_password?: string; new_password?: string }) => {
    setError(null);
    setSaved(false);
    try {
      await api.updateMe(body);
      setSaved(true);
      await me.refetch();
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Modification impossible.");
    }
  };

  return (
    <main className="mx-auto flex min-h-full max-w-md flex-col gap-4 p-6">
      <div className="flex items-center justify-between">
        <PageTitle title="Mon profil" />
        <Button
          variant="secondary"
          onClick={() => {
            void navigate({ to: "/orgs" });
          }}
        >
          Retour
        </Button>
      </div>

      <Card>
        <p className="text-sm text-neutral-500">Numéro de téléphone</p>
        <p className="mt-1 font-medium">{me.data?.phone ?? "…"}</p>
      </Card>

      <Card>
        <h2 className="mb-3 font-semibold">Mes informations</h2>
        <form
          className="flex flex-col gap-3"
          onSubmit={(event) => {
            event.preventDefault();
            void save({ full_name: fullName });
          }}
        >
          <Field label="Nom complet">
            <input className={inputClass} value={fullName} onChange={(event) => setFullName(event.target.value)} required />
          </Field>
          <Button type="submit" disabled={me.isPending}>
            Enregistrer
          </Button>
        </form>
      </Card>

      <Card>
        <h2 className="mb-3 font-semibold">Changer de mot de passe</h2>
        <form
          className="flex flex-col gap-3"
          onSubmit={(event) => {
            event.preventDefault();
            void save({ current_password: currentPassword, new_password: newPassword });
            setCurrentPassword("");
            setNewPassword("");
          }}
        >
          <Field label="Mot de passe actuel">
            <input
              className={inputClass}
              type="password"
              value={currentPassword}
              onChange={(event) => setCurrentPassword(event.target.value)}
              required
            />
          </Field>
          <Field label="Nouveau mot de passe (6 caractères au moins)">
            <input
              className={inputClass}
              type="password"
              value={newPassword}
              onChange={(event) => setNewPassword(event.target.value)}
              minLength={6}
              required
            />
          </Field>
          <Button type="submit">Changer le mot de passe</Button>
        </form>
      </Card>

      <ErrorBox message={error} />
      {saved ? <p className="text-sm text-green-700">Modifications enregistrées.</p> : null}

      <Button
        variant="danger"
        onClick={() => {
          signOut();
          void navigate({ to: "/login" });
        }}
      >
        Se déconnecter
      </Button>
    </main>
  );
};

export const Route = createFileRoute("/profil")({
  component: Profil,
  ssr: false,
});
