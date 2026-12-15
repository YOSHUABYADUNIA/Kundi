import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { api } from "../api/kundi";
import { Badge, Button, Card, ErrorBox, Field, PageTitle, inputClass } from "../components/ui";
import { ATTENDANCE_LABELS, formatDateTime } from "../lib/labels";

const MEETING_ROLES = ["president", "secretaire", "secretaire_adjoint"];

const Reunions = () => {
  const { orgId } = Route.useParams();
  const queryClient = useQueryClient();
  const [error, setError] = useState<string | null>(null);

  const dashboard = useQuery({ queryKey: ["kundi", "dashboard", orgId], queryFn: () => api.dashboard(orgId) });
  const meetings = useQuery({ queryKey: ["kundi", "meetings", orgId], queryFn: () => api.listMeetings(orgId) });

  const canWrite = dashboard.data ? MEETING_ROLES.includes(dashboard.data.my_role) : false;

  const [title, setTitle] = useState("");
  const [scheduledAt, setScheduledAt] = useState("");
  const [location, setLocation] = useState("");
  const [agenda, setAgenda] = useState("");
  const [openMinutes, setOpenMinutes] = useState<string | null>(null);
  const [minutesDraft, setMinutesDraft] = useState("");

  const create = useMutation({
    mutationFn: () =>
      api.createMeeting(orgId, {
        title,
        scheduled_at: new Date(scheduledAt).toISOString(),
        location,
        agenda,
      }),
    onSuccess: () => {
      setTitle("");
      setScheduledAt("");
      setLocation("");
      setAgenda("");
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["kundi", "meetings", orgId] });
      void queryClient.invalidateQueries({ queryKey: ["kundi", "dashboard", orgId] });
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Planification impossible."),
  });

  const saveMinutes = useMutation({
    mutationFn: (meetingId: string) => api.updateMeeting(orgId, meetingId, { minutes: minutesDraft }),
    onSuccess: () => {
      setOpenMinutes(null);
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["kundi", "meetings", orgId] });
    },
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Enregistrement impossible."),
  });

  const setPresence = useMutation({
    mutationFn: (input: { meetingId: string; status: string }) =>
      api.setAttendance(orgId, input.meetingId, input.status),
    onSuccess: () => setError(null),
    onError: (mutationError) =>
      setError(mutationError instanceof Error ? mutationError.message : "Déclaration impossible."),
  });

  return (
    <div className="flex flex-col gap-4">
      <PageTitle title="Réunions" />
      <ErrorBox message={error} />

      {canWrite ? (
        <Card>
          <h2 className="mb-3 font-semibold">Planifier une réunion</h2>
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
            <Field label="Date et heure">
              <input
                className={inputClass}
                type="datetime-local"
                value={scheduledAt}
                onChange={(event) => setScheduledAt(event.target.value)}
                required
              />
            </Field>
            <Field label="Lieu">
              <input className={inputClass} value={location} onChange={(event) => setLocation(event.target.value)} />
            </Field>
            <Field label="Ordre du jour">
              <textarea
                className={inputClass}
                value={agenda}
                onChange={(event) => setAgenda(event.target.value)}
                rows={3}
              />
            </Field>
            <Button type="submit" disabled={create.isPending}>
              {create.isPending ? "Planification…" : "Planifier"}
            </Button>
          </form>
        </Card>
      ) : null}

      {meetings.data?.length ? (
        <div className="flex flex-col gap-3">
          {meetings.data.map((meeting) => (
            <Card key={meeting.id}>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="font-semibold">{meeting.title}</span>
                <Badge tone="blue">{formatDateTime(meeting.scheduled_at)}</Badge>
              </div>
              {meeting.location ? <p className="mt-1 text-sm text-neutral-500">Lieu : {meeting.location}</p> : null}
              {meeting.agenda ? (
                <p className="mt-2 whitespace-pre-line text-sm text-neutral-700">Ordre du jour : {meeting.agenda}</p>
              ) : null}
              {meeting.minutes ? (
                <p className="mt-2 whitespace-pre-line rounded-lg bg-neutral-50 p-2 text-sm text-neutral-700">
                  Compte-rendu : {meeting.minutes}
                </p>
              ) : null}

              <div className="mt-3 flex flex-wrap items-center gap-2">
                <span className="text-sm text-neutral-500">Ma présence :</span>
                {Object.entries(ATTENDANCE_LABELS).map(([value, label]) => (
                  <Button
                    key={value}
                    variant="secondary"
                    onClick={() => setPresence.mutate({ meetingId: meeting.id, status: value })}
                    disabled={setPresence.isPending}
                  >
                    {label}
                  </Button>
                ))}
              </div>

              {canWrite ? (
                openMinutes === meeting.id ? (
                  <form
                    className="mt-3 flex flex-col gap-2"
                    onSubmit={(event) => {
                      event.preventDefault();
                      saveMinutes.mutate(meeting.id);
                    }}
                  >
                    <textarea
                      className={inputClass}
                      value={minutesDraft}
                      onChange={(event) => setMinutesDraft(event.target.value)}
                      rows={4}
                      placeholder="Compte-rendu de la réunion"
                    />
                    <div className="flex gap-2">
                      <Button type="submit" disabled={saveMinutes.isPending}>
                        Enregistrer le compte-rendu
                      </Button>
                      <Button variant="secondary" onClick={() => setOpenMinutes(null)}>
                        Annuler
                      </Button>
                    </div>
                  </form>
                ) : (
                  <Button
                    variant="secondary"
                    className="mt-3"
                    onClick={() => {
                      setOpenMinutes(meeting.id);
                      setMinutesDraft(meeting.minutes);
                    }}
                  >
                    {meeting.minutes ? "Modifier le compte-rendu" : "Écrire le compte-rendu"}
                  </Button>
                )
              ) : null}
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <p className="text-sm text-neutral-500">Aucune réunion pour le moment.</p>
        </Card>
      )}
    </div>
  );
};

export const Route = createFileRoute("/orgs_/$orgId/reunions")({
  component: Reunions,
  ssr: false,
});
