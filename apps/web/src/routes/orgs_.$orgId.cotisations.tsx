import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { api } from "../api/kundi";
import { Badge, Button, Card, ErrorBox, Field, PageTitle, inputClass } from "../components/ui";
import { COTISATION_KIND_LABELS, formatDate, formatUSD } from "../lib/labels";

const FINANCE_ROLES = ["president", "tresorier", "comptable"];

const Cotisations = () => {
  const { orgId } = Route.useParams();
  const queryClient = useQueryClient();
  const [error, setError] = useState<string | null>(null);

  const dashboard = useQuery({ queryKey: ["kundi", "dashboard", orgId], queryFn: () => api.dashboard(orgId) });
  const cotisations = useQuery({
    queryKey: ["kundi", "cotisations", orgId],
    queryFn: () => api.listCotisations(orgId),
  });
  const depenses = useQuery({
    queryKey: ["kundi", "depenses", orgId],
    queryFn: () => api.listDepenses(orgId),
  });
  const members = useQuery({ queryKey: ["kundi", "members", orgId], queryFn: () => api.listMembers(orgId) });

  const canWrite = dashboard.data ? FINANCE_ROLES.includes(dashboard.data.my_role) : false;

  const [amount, setAmount] = useState("");
  const [kind, setKind] = useState("cotisation");
  const [payer, setPayer] = useState("");
  const [period, setPeriod] = useState("");

  const [depenseLabel, setDepenseLabel] = useState("");
  const [depenseAmount, setDepenseAmount] = useState("");

  const addCotisation = useMutation({
    mutationFn: () =>
      api.recordCotisation(orgId, {
        amount: Number(amount.replace(",", ".")),
        kind,
        period,
        user_id: payer || null,
      }),
    onSuccess: () => {
      setAmount("");
      setPeriod("");
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["kundi", "cotisations", orgId] });
      void queryClient.invalidateQueries({ queryKey: ["kundi", "dashboard", orgId] });
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Enregistrement impossible."),
  });

  const addDepense = useMutation({
    mutationFn: () =>
      api.recordDepense(orgId, { label: depenseLabel, amount: Number(depenseAmount.replace(",", ".")) }),
    onSuccess: () => {
      setDepenseLabel("");
      setDepenseAmount("");
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["kundi", "depenses", orgId] });
      void queryClient.invalidateQueries({ queryKey: ["kundi", "dashboard", orgId] });
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Enregistrement impossible."),
  });

  return (
    <div className="flex flex-col gap-4">
      <PageTitle
        title="Cotisations"
        subtitle={dashboard.data ? `Solde actuel : ${formatUSD(dashboard.data.balance)}` : undefined}
      />
      <ErrorBox message={error} />

      {canWrite ? (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Card>
            <h2 className="mb-3 font-semibold">Enregistrer une cotisation</h2>
            <form
              className="flex flex-col gap-3"
              onSubmit={(event) => {
                event.preventDefault();
                addCotisation.mutate();
              }}
            >
              <Field label="Montant (USD)">
                <input
                  className={inputClass}
                  value={amount}
                  onChange={(event) => setAmount(event.target.value)}
                  inputMode="decimal"
                  required
                />
              </Field>
              <Field label="Type">
                <select className={inputClass} value={kind} onChange={(event) => setKind(event.target.value)}>
                  {Object.entries(COTISATION_KIND_LABELS).map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="Membre (par défaut : moi)">
                <select className={inputClass} value={payer} onChange={(event) => setPayer(event.target.value)}>
                  <option value="">Moi</option>
                  {members.data?.map((member) => (
                    <option key={member.user_id} value={member.user_id}>
                      {member.full_name}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="Période (facultatif)">
                <input
                  className={inputClass}
                  value={period}
                  onChange={(event) => setPeriod(event.target.value)}
                  placeholder="T1 2026"
                />
              </Field>
              <Button type="submit" disabled={addCotisation.isPending}>
                {addCotisation.isPending ? "Enregistrement…" : "Enregistrer"}
              </Button>
            </form>
          </Card>

          <Card>
            <h2 className="mb-3 font-semibold">Enregistrer une dépense</h2>
            <form
              className="flex flex-col gap-3"
              onSubmit={(event) => {
                event.preventDefault();
                addDepense.mutate();
              }}
            >
              <Field label="Objet de la dépense">
                <input
                  className={inputClass}
                  value={depenseLabel}
                  onChange={(event) => setDepenseLabel(event.target.value)}
                  required
                />
              </Field>
              <Field label="Montant (USD)">
                <input
                  className={inputClass}
                  value={depenseAmount}
                  onChange={(event) => setDepenseAmount(event.target.value)}
                  inputMode="decimal"
                  required
                />
              </Field>
              <Button type="submit" disabled={addDepense.isPending}>
                {addDepense.isPending ? "Enregistrement…" : "Enregistrer"}
              </Button>
            </form>
          </Card>
        </div>
      ) : null}

      <section>
        <h2 className="mb-2 text-lg font-semibold">Historique des cotisations</h2>
        {cotisations.data?.length ? (
          <div className="flex flex-col gap-2">
            {cotisations.data.map((row) => (
              <Card key={row.id}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <p className="font-medium">{row.payer_name}</p>
                    <p className="text-sm text-neutral-500">
                      {formatDate(row.paid_at)}
                      {row.period ? ` · ${row.period}` : ""}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge tone="neutral">{COTISATION_KIND_LABELS[row.kind] ?? row.kind}</Badge>
                    <span className="font-semibold text-green-700">{formatUSD(row.amount)}</span>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        ) : (
          <Card>
            <p className="text-sm text-neutral-500">Aucune cotisation enregistrée.</p>
          </Card>
        )}
      </section>

      <section>
        <h2 className="mb-2 text-lg font-semibold">Dépenses</h2>
        {depenses.data?.length ? (
          <div className="flex flex-col gap-2">
            {depenses.data.map((row) => (
              <Card key={row.id}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <p className="font-medium">{row.label}</p>
                    <p className="text-sm text-neutral-500">{formatDate(row.spent_at)}</p>
                  </div>
                  <span className="font-semibold text-red-600">-{formatUSD(row.amount)}</span>
                </div>
              </Card>
            ))}
          </div>
        ) : (
          <Card>
            <p className="text-sm text-neutral-500">Aucune dépense enregistrée.</p>
          </Card>
        )}
      </section>
    </div>
  );
};

export const Route = createFileRoute("/orgs_/$orgId/cotisations")({
  component: Cotisations,
  ssr: false,
});
