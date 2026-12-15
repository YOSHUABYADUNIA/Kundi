import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { api } from "../api/kundi";
import { Badge, Button, Card, ErrorBox, Field, PageTitle, inputClass } from "../components/ui";
import { PROJECT_STATUS_LABELS, formatDate } from "../lib/labels";

const PROJECT_ROLES = ["president", "vice_president", "secretaire"];
const STATUSES = ["planifie", "en_cours", "termine", "suspendu"] as const;

const Projets = () => {
  const { orgId } = Route.useParams();
  const queryClient = useQueryClient();
  const [error, setError] = useState<string | null>(null);

  const dashboard = useQuery({ queryKey: ["kundi", "dashboard", orgId], queryFn: () => api.dashboard(orgId) });
  const projects = useQuery({ queryKey: ["kundi", "projects", orgId], queryFn: () => api.listProjects(orgId) });
  const members = useQuery({ queryKey: ["kundi", "members", orgId], queryFn: () => api.listMembers(orgId) });

  const canWrite = dashboard.data ? PROJECT_ROLES.includes(dashboard.data.my_role) : false;

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [dueAt, setDueAt] = useState("");
  const [assignee, setAssignee] = useState("");

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ["kundi", "projects", orgId] });
    void queryClient.invalidateQueries({ queryKey: ["kundi", "dashboard", orgId] });
  };

  const create = useMutation({
    mutationFn: () =>
      api.createProject(orgId, {
        title,
        description,
        due_at: dueAt || null,
      }),
    onSuccess: () => {
      setTitle("");
      setDescription("");
      setDueAt("");
      setError(null);
      invalidate();
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Création impossible."),
  });

  const setStatus = useMutation({
    mutationFn: (input: { projectId: string; status: string }) =>
      api.updateProject(orgId, input.projectId, { status: input.status }),
    onSuccess: () => {
      setError(null);
      invalidate();
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Modification impossible."),
  });

  const addMember = useMutation({
    mutationFn: (projectId: string) => api.addProjectMember(orgId, projectId, assignee),
    onSuccess: () => {
      setError(null);
      invalidate();
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Affectation impossible."),
  });

  const removeMember = useMutation({
    mutationFn: (input: { projectId: string; userId: string }) =>
      api.removeProjectMember(orgId, input.projectId, input.userId),
    onSuccess: () => {
      setError(null);
      invalidate();
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Retrait impossible."),
  });

  return (
    <div className="flex flex-col gap-4">
      <PageTitle title="Projets" />
      <ErrorBox message={error} />

      {canWrite ? (
        <Card>
          <h2 className="mb-3 font-semibold">Ouvrir un projet</h2>
          <form
            className="flex flex-col gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              create.mutate();
            }}
          >
            <Field label="Titre">
              <input className={inputClass} value={title} onChange={(event) => setTitle(event.target.value)} required />
            </Field>
            <Field label="Description">
              <textarea
                className={inputClass}
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                rows={3}
              />
            </Field>
            <Field label="Échéance (facultatif)">
              <input
                className={inputClass}
                type="date"
                value={dueAt}
                onChange={(event) => setDueAt(event.target.value)}
              />
            </Field>
            <Button type="submit" disabled={create.isPending}>
              {create.isPending ? "Création…" : "Créer le projet"}
            </Button>
          </form>
        </Card>
      ) : null}

      {projects.data?.length ? (
        <div className="flex flex-col gap-3">
          {projects.data.map((project) => (
            <Card key={project.id}>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="font-semibold">{project.title}</span>
                <div className="flex items-center gap-2">
                  {project.due_at ? <Badge tone="amber">Pour le {formatDate(project.due_at)}</Badge> : null}
                  <Badge tone={project.status === "termine" ? "green" : "blue"}>
                    {PROJECT_STATUS_LABELS[project.status] ?? project.status}
                  </Badge>
                </div>
              </div>
              {project.description ? (
                <p className="mt-2 whitespace-pre-line text-sm text-neutral-700">{project.description}</p>
              ) : null}

              <div className="mt-3">
                <p className="text-sm text-neutral-500">Membres affectés :</p>
                <ul className="mt-1 flex flex-wrap gap-2 text-sm">
                  {project.member_ids.map((userId) => {
                    const member = members.data?.find((row) => row.user_id === userId);
                    return (
                      <li key={userId} className="flex items-center gap-1 rounded-lg bg-neutral-100 px-2 py-1">
                        {member?.full_name ?? "?"}
                        {canWrite ? (
                          <button
                            type="button"
                            aria-label={`Retirer ${member?.full_name ?? "ce membre"}`}
                            className="text-neutral-400 hover:text-red-600"
                            onClick={() => removeMember.mutate({ projectId: project.id, userId })}
                          >
                            ×
                          </button>
                        ) : null}
                      </li>
                    );
                  })}
                </ul>
              </div>

              {canWrite ? (
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <select
                    className="rounded-lg border border-neutral-300 px-2 py-1.5 text-sm"
                    value={assignee}
                    onChange={(event) => setAssignee(event.target.value)}
                  >
                    <option value="">Affecter un membre…</option>
                    {members.data?.map((member) => (
                      <option key={member.user_id} value={member.user_id}>
                        {member.full_name}
                      </option>
                    ))}
                  </select>
                  <Button
                    variant="secondary"
                    disabled={!assignee || addMember.isPending}
                    onClick={() => addMember.mutate(project.id)}
                  >
                    Affecter
                  </Button>
                  <select
                    className="rounded-lg border border-neutral-300 px-2 py-1.5 text-sm"
                    value={project.status}
                    onChange={(event) => setStatus.mutate({ projectId: project.id, status: event.target.value })}
                    disabled={setStatus.isPending}
                  >
                    {STATUSES.map((status) => (
                      <option key={status} value={status}>
                        {PROJECT_STATUS_LABELS[status]}
                      </option>
                    ))}
                  </select>
                </div>
              ) : null}
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <p className="text-sm text-neutral-500">Aucun projet pour le moment.</p>
        </Card>
      )}
    </div>
  );
};

export const Route = createFileRoute("/orgs_/$orgId/projets")({
  component: Projets,
  ssr: false,
});
