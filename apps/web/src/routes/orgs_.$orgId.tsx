import { Link, Outlet, createFileRoute, useNavigate } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useEffect } from "react";

import { api } from "../api/kundi";
import { Badge } from "../components/ui";
import { isSessionError, signOutToLogin, useRequireAuth } from "../lib/auth";
import { roleLabel } from "../lib/labels";

const TABS = [
  { to: "/orgs/$orgId", label: "Tableau de bord" },
  { to: "/orgs/$orgId/membres", label: "Membres" },
  { to: "/orgs/$orgId/cotisations", label: "Cotisations" },
  { to: "/orgs/$orgId/reunions", label: "Réunions" },
  { to: "/orgs/$orgId/projets", label: "Projets" },
] as const;

const OrgLayout = () => {
  const { orgId } = Route.useParams();
  const navigate = useNavigate();
  useRequireAuth();

  const dashboard = useQuery({
    queryKey: ["kundi", "dashboard", orgId],
    queryFn: () => api.dashboard(orgId),
  });

  useEffect(() => {
    if (dashboard.error && isSessionError(dashboard.error)) {
      signOutToLogin(navigate);
    }
  }, [dashboard.error, navigate]);

  return (
    <main className="mx-auto min-h-full max-w-3xl p-4 sm:p-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold">{dashboard.data?.org.name ?? "…"}</h1>
          {dashboard.data ? <Badge tone="blue">{roleLabel(dashboard.data.my_role)}</Badge> : null}
        </div>
        <div className="flex gap-2 text-sm">
          <Link to="/orgs" className="rounded-lg border border-neutral-300 px-3 py-1.5 hover:bg-neutral-100">
            Mes organisations
          </Link>
          <Link to="/profil" className="rounded-lg border border-neutral-300 px-3 py-1.5 hover:bg-neutral-100">
            Profil
          </Link>
        </div>
      </div>

      <nav className="mb-6 flex flex-wrap gap-1 border-b border-neutral-200 pb-2 text-sm">
        {TABS.map((tab) => (
          <Link
            key={tab.to}
            to={tab.to}
            params={{ orgId }}
            className="rounded-lg px-3 py-1.5 text-neutral-600 hover:bg-neutral-100 hover:text-neutral-900"
            activeProps={{ className: "rounded-lg px-3 py-1.5 font-semibold text-neutral-900 bg-neutral-100" }}
          >
            {tab.label}
          </Link>
        ))}
      </nav>

      <Outlet />
    </main>
  );
};

export const Route = createFileRoute("/orgs_/$orgId")({
  component: OrgLayout,
  ssr: false,
});
