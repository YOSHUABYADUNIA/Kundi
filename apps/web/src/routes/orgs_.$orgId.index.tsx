import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";

import { api } from "../api/kundi";
import { Badge, Card, PageTitle } from "../components/ui";
import { formatDate, formatDateTime, formatUSD, roleLabel } from "../lib/labels";

const Dashboard = () => {
  const { orgId } = Route.useParams();
  const { data } = useQuery({
    queryKey: ["kundi", "dashboard", orgId],
    queryFn: () => api.dashboard(orgId),
  });

  if (!data) {
    return <p className="text-sm text-neutral-500">Chargement…</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <PageTitle title="Tableau de bord" subtitle={data.org.description || undefined} />

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <Card className="sm:col-span-1">
          <p className="text-sm text-neutral-500">Solde de l'organisation</p>
          <p
            className={`mt-1 text-3xl font-semibold ${data.balance < 0 ? "text-red-600" : "text-green-700"}`}
          >
            {formatUSD(data.balance)}
          </p>
        </Card>
        <Card>
          <p className="text-sm text-neutral-500">Cotisations encaissées</p>
          <p className="mt-1 text-2xl font-semibold">{formatUSD(data.total_cotisations)}</p>
        </Card>
        <Card>
          <p className="text-sm text-neutral-500">Dépenses</p>
          <p className="mt-1 text-2xl font-semibold">{formatUSD(data.total_depenses)}</p>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <Card>
          <p className="text-sm text-neutral-500">Membres</p>
          <p className="mt-1 text-2xl font-semibold">{data.member_count}</p>
        </Card>
        <Card>
          <p className="text-sm text-neutral-500">Cotisations enregistrées</p>
          <p className="mt-1 text-2xl font-semibold">{data.cotisation_count}</p>
        </Card>
      </div>

      <section>
        <h2 className="mb-2 text-lg font-semibold">Prochaines réunions</h2>
        {data.upcoming_meetings.length === 0 ? (
          <Card>
            <p className="text-sm text-neutral-500">Aucune réunion planifiée.</p>
          </Card>
        ) : (
          <div className="flex flex-col gap-2">
            {data.upcoming_meetings.map((meeting) => (
              <Card key={meeting.id}>
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{meeting.title}</span>
                  <Badge tone="blue">{formatDateTime(meeting.scheduled_at)}</Badge>
                </div>
                {meeting.location ? <p className="mt-1 text-sm text-neutral-500">{meeting.location}</p> : null}
              </Card>
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="mb-2 text-lg font-semibold">Projets actifs</h2>
        {data.active_projects.length === 0 ? (
          <Card>
            <p className="text-sm text-neutral-500">Aucun projet en cours.</p>
          </Card>
        ) : (
          <div className="flex flex-col gap-2">
            {data.active_projects.map((project) => (
              <Card key={project.id}>
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{project.title}</span>
                  {project.due_at ? <Badge tone="amber">Pour le {formatDate(project.due_at)}</Badge> : null}
                </div>
                <p className="mt-1 text-sm text-neutral-500">
                  {project.member_ids.length} membre{project.member_ids.length > 1 ? "s" : ""} affecté
                  {project.member_ids.length > 1 ? "s" : ""}
                </p>
              </Card>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};

export const Route = createFileRoute("/orgs_/$orgId/")({
  component: Dashboard,
  ssr: false,
});
