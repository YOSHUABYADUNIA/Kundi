import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";

import { api } from "../api/kundi";
import { Badge, Button, Card, ErrorBox, Field, inputClass, PageTitle } from "../components/ui";
import { isSessionError, signOutToLogin, useRequireAuth } from "../lib/auth";
import { ORG_TYPE_LABELS, roleLabel } from "../lib/labels";

const ORGS_KEY = ["kundi", "orgs"];

const Orgs = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  useRequireAuth();

  const orgs = useQuery({
    queryKey: ORGS_KEY,
    queryFn: api.listOrgs,
  });

  useEffect(() => {
    if (orgs.error && isSessionError(orgs.error)) {
      signOutToLogin(navigate);
    }
  }, [orgs.error, navigate]);

  const [showJoin, setShowJoin] = useState(false);
  const [code, setCode] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [orgType, setOrgType] = useState("association");
  const [description, setDescription] = useState("");
  const [actionError, setActionError] = useState<string | null>(null);

  const join = useMutation({
    mutationFn: () => api.joinOrg({ code }),
    onSuccess: (org) => {
      void queryClient.invalidateQueries({ queryKey: ORGS_KEY });
      void navigate({ to: "/orgs/$orgId", params: { orgId: org.id } });
    },
    onError: (mutationError) =>
      setActionError(mutationError instanceof Error ? mutationError.message : "Adhésion impossible."),
  });

  const create = useMutation({
    mutationFn: () => api.createOrg({ name, org_type: orgType, description }),
    onSuccess: (org) => {
      void queryClient.invalidateQueries({ queryKey: ORGS_KEY });
      void navigate({ to: "/orgs/$orgId", params: { orgId: org.id } });
    },
    onError: (mutationError) =>
      setActionError(mutationError instanceof Error ? mutationError.message : "Création impossible."),
  });

  return (
    <main className="mx-auto flex min-h-full max-w-2xl flex-col gap-4 p-6">
      <div className="flex items-center justify-between">
        <PageTitle title="Mes organisations" />
        <Button
          variant="secondary"
          onClick={() => {
            void navigate({ to: "/profil" });
          }}
        >
          Mon profil
        </Button>
      </div>

      {orgs.data?.map((org) => (
        <Card key={org.id} className="cursor-pointer hover:border-neutral-400" >
          <button
            type="button"
            className="w-full text-left"
            onClick={() => void navigate({ to: "/orgs/$orgId", params: { orgId: org.id } })}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-lg font-semibold">{org.name}</span>
              <Badge tone="blue">{roleLabel(org.role)}</Badge>
            </div>
            <p className="mt-1 text-sm text-neutral-500">
              {ORG_TYPE_LABELS[org.org_type] ?? org.org_type} · {org.member_count} membre
              {org.member_count > 1 ? "s" : ""}
            </p>
            {org.description ? <p className="mt-2 text-sm text-neutral-600">{org.description}</p> : null}
          </button>
        </Card>
      ))}

      {orgs.data && orgs.data.length === 0 ? (
        <Card>
          <p className="text-sm text-neutral-600">
            Vous n'appartenez à aucune organisation encore. Créez-en une, ou rejoignez celle de votre
            groupement avec le code que le président vous a donné.
          </p>
        </Card>
      ) : null}

      <ErrorBox message={actionError} />

      <div className="flex flex-col gap-2">
        <Button variant="secondary" onClick={() => setShowJoin(!showJoin)}>
          {showJoin ? "Annuler" : "Rejoindre avec un code"}
        </Button>
        {showJoin ? (
          <Card>
            <form
              className="flex flex-col gap-3"
              onSubmit={(event) => {
                event.preventDefault();
                join.mutate();
              }}
            >
              <Field label="Code d'intégration">
                <input
                  className={inputClass}
                  value={code}
                  onChange={(event) => setCode(event.target.value)}
                  placeholder="123456"
                  inputMode="numeric"
                  required
                />
              </Field>
              <Button type="submit" disabled={join.isPending}>
                {join.isPending ? "Adhésion…" : "Rejoindre l'organisation"}
              </Button>
            </form>
          </Card>
        ) : null}

        <Button variant="secondary" onClick={() => setShowCreate(!showCreate)}>
          {showCreate ? "Annuler" : "Créer une organisation"}
        </Button>
        {showCreate ? (
          <Card>
            <form
              className="flex flex-col gap-3"
              onSubmit={(event) => {
                event.preventDefault();
                create.mutate();
              }}
            >
              <Field label="Nom">
                <input className={inputClass} value={name} onChange={(event) => setName(event.target.value)} required />
              </Field>
              <Field label="Type">
                <select className={inputClass} value={orgType} onChange={(event) => setOrgType(event.target.value)}>
                  <option value="association">Association</option>
                  <option value="cooperative">Coopérative</option>
                  <option value="entreprise">Entreprise</option>
                </select>
              </Field>
              <Field label="Description (facultatif)">
                <textarea
                  className={inputClass}
                  value={description}
                  onChange={(event) => setDescription(event.target.value)}
                  rows={3}
                />
              </Field>
              <Button type="submit" disabled={create.isPending}>
                {create.isPending ? "Création…" : "Créer et devenir président"}
              </Button>
            </form>
          </Card>
        ) : null}
      </div>
    </main>
  );
};

export const Route = createFileRoute("/orgs")({
  component: Orgs,
  ssr: false,
});
