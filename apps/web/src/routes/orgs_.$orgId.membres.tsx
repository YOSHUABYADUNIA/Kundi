import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { api } from "../api/kundi";
import { Badge, Button, Card, ErrorBox, PageTitle } from "../components/ui";
import { formatDate, roleLabel } from "../lib/labels";

const ROLES = [
  "president",
  "vice_president",
  "tresorier",
  "secretaire",
  "secretaire_adjoint",
  "comptable",
  "conseiller",
  "membre",
  "suivi",
] as const;

const Membres = () => {
  const { orgId } = Route.useParams();
  const queryClient = useQueryClient();
  const [error, setError] = useState<string | null>(null);
  const [lastCode, setLastCode] = useState<string | null>(null);

  const dashboard = useQuery({ queryKey: ["kundi", "dashboard", orgId], queryFn: () => api.dashboard(orgId) });
  const members = useQuery({ queryKey: ["kundi", "members", orgId], queryFn: () => api.listMembers(orgId) });
  const codes = useQuery({
    queryKey: ["kundi", "join-codes", orgId],
    queryFn: () => api.listJoinCodes(orgId),
    enabled: dashboard.data?.my_role === "president",
  });

  const isPresident = dashboard.data?.my_role === "president";

  const setRole = useMutation({
    mutationFn: (input: { user_id: string; role: string }) => api.setMemberRole(orgId, input),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["kundi", "members", orgId] });
      void queryClient.invalidateQueries({ queryKey: ["kundi", "dashboard", orgId] });
      setError(null);
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Modification impossible."),
  });

  const generateCode = useMutation({
    mutationFn: () => api.createJoinCode(orgId, 7),
    onSuccess: (row) => {
      setLastCode(row.code);
      void queryClient.invalidateQueries({ queryKey: ["kundi", "join-codes", orgId] });
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Génération impossible."),
  });

  return (
    <div className="flex flex-col gap-4">
      <PageTitle title="Membres" subtitle={`${members.data?.length ?? 0} membre(s)`} />
      <ErrorBox message={error} />

      {isPresident ? (
        <Card>
          <h2 className="font-semibold">Codes d'intégration</h2>
          <p className="mt-1 text-sm text-neutral-500">
            Générez un code et partagez-le avec la personne qui veut rejoindre l'organisation. Un code
            sert une seule fois et expire au bout de 7 jours.
          </p>
          <div className="mt-3 flex items-center gap-3">
            <Button onClick={() => generateCode.mutate()} disabled={generateCode.isPending}>
              {generateCode.isPending ? "Génération…" : "Générer un code"}
            </Button>
            {lastCode ? (
              <span className="rounded-lg bg-neutral-900 px-4 py-2 font-mono text-lg tracking-widest text-white">
                {lastCode}
              </span>
            ) : null}
          </div>
          {codes.data && codes.data.length > 0 ? (
            <ul className="mt-3 flex flex-wrap gap-2 text-sm">
              {codes.data.map((row) => (
                <li key={row.code} className="rounded-lg bg-neutral-100 px-3 py-1 font-mono">
                  {row.code}
                </li>
              ))}
            </ul>
          ) : null}
        </Card>
      ) : null}

      <div className="flex flex-col gap-2">
        {members.data?.map((member) => (
          <Card key={member.user_id}>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-medium">{member.full_name}</p>
                <p className="text-sm text-neutral-500">
                  {member.phone} · membre depuis le {formatDate(member.joined_at)}
                </p>
              </div>
              {isPresident ? (
                <select
                  className="rounded-lg border border-neutral-300 px-2 py-1.5 text-sm"
                  value={member.role}
                  onChange={(event) =>
                    setRole.mutate({ user_id: member.user_id, role: event.target.value })
                  }
                  disabled={setRole.isPending}
                >
                  {ROLES.map((role) => (
                    <option key={role} value={role}>
                      {roleLabel(role)}
                    </option>
                  ))}
                </select>
              ) : (
                <Badge tone={member.role === "president" ? "green" : "neutral"}>{roleLabel(member.role)}</Badge>
              )}
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
};

export const Route = createFileRoute("/orgs_/$orgId/membres")({
  component: Membres,
  ssr: false,
});
