/** Typed calls to Kundi's API, with the session token attached and refusals as Errors. */

import {
  addProjectMember,
  createJoinCode,
  createMeeting,
  createOrg,
  createProject,
  joinOrg,
  listAttendance,
  listCotisations,
  listDepenses,
  listJoinCodes,
  listMeetings,
  listMembers,
  listOrgs,
  listProjects,
  login,
  me,
  getOrgDashboard,
  recordCotisation,
  recordDepense,
  register,
  removeProjectMember,
  setAttendance,
  setMemberRole,
  updateMeeting,
  updateMe,
  updateOrg,
  updateProject,
} from "./generated/sdk.gen";
import { unwrap } from "./unwrap";
import { authHeaders, clearToken } from "../lib/session";

export type RegisterInput = {
  phone: string;
  password: string;
  full_name: string;
};

export const api = {
  register: (body: RegisterInput) =>
    unwrap(register({ body, headers: authHeaders(), throwOnError: true })),
  login: (body: { phone: string; password: string }) =>
    unwrap(login({ body, headers: authHeaders(), throwOnError: true })),
  me: () => unwrap(me({ headers: authHeaders(), throwOnError: true })),
  updateMe: (body: { full_name?: string; current_password?: string; new_password?: string }) =>
    unwrap(updateMe({ body, headers: authHeaders(), throwOnError: true })),
  listOrgs: () => unwrap(listOrgs({ headers: authHeaders(), throwOnError: true })),
  createOrg: (body: { name: string; org_type: string; description?: string }) =>
    unwrap(createOrg({ body, headers: authHeaders(), throwOnError: true })),
  joinOrg: (body: { code: string }) =>
    unwrap(joinOrg({ body, headers: authHeaders(), throwOnError: true })),
  dashboard: (orgId: string) =>
    unwrap(getOrgDashboard({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  updateOrg: (orgId: string, body: { name?: string; org_type?: string; description?: string }) =>
    unwrap(updateOrg({ path: { org_id: orgId }, body, headers: authHeaders(), throwOnError: true })),
  listMembers: (orgId: string) =>
    unwrap(listMembers({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  setMemberRole: (orgId: string, body: { user_id: string; role: string }) =>
    unwrap(setMemberRole({ path: { org_id: orgId }, body, headers: authHeaders(), throwOnError: true })),
  listJoinCodes: (orgId: string) =>
    unwrap(listJoinCodes({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  createJoinCode: (orgId: string, daysValid: number) =>
    unwrap(
      createJoinCode({
        path: { org_id: orgId },
        body: { days_valid: daysValid },
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
  listCotisations: (orgId: string) =>
    unwrap(listCotisations({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  recordCotisation: (
    orgId: string,
    body: { user_id?: string | null; amount: number; kind?: string; period?: string; note?: string }
  ) => unwrap(recordCotisation({ path: { org_id: orgId }, body, headers: authHeaders(), throwOnError: true })),
  listDepenses: (orgId: string) =>
    unwrap(listDepenses({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  recordDepense: (orgId: string, body: { label: string; amount: number; note?: string }) =>
    unwrap(recordDepense({ path: { org_id: orgId }, body, headers: authHeaders(), throwOnError: true })),
  listMeetings: (orgId: string) =>
    unwrap(listMeetings({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  createMeeting: (orgId: string, body: { title: string; scheduled_at: string; location?: string; agenda?: string }) =>
    unwrap(createMeeting({ path: { org_id: orgId }, body, headers: authHeaders(), throwOnError: true })),
  updateMeeting: (orgId: string, meetingId: string, body: { minutes?: string }) =>
    unwrap(
      updateMeeting({
        path: { org_id: orgId, meeting_id: meetingId },
        body,
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
  listAttendance: (orgId: string, meetingId: string) =>
    unwrap(
      listAttendance({
        path: { org_id: orgId, meeting_id: meetingId },
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
  setAttendance: (orgId: string, meetingId: string, status: string) =>
    unwrap(
      setAttendance({
        path: { org_id: orgId, meeting_id: meetingId },
        body: { status },
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
  listProjects: (orgId: string) =>
    unwrap(listProjects({ path: { org_id: orgId }, headers: authHeaders(), throwOnError: true })),
  createProject: (orgId: string, body: { title: string; description?: string; due_at?: string | null }) =>
    unwrap(createProject({ path: { org_id: orgId }, body, headers: authHeaders(), throwOnError: true })),
  updateProject: (orgId: string, projectId: string, body: { status?: string }) =>
    unwrap(
      updateProject({
        path: { org_id: orgId, project_id: projectId },
        body,
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
  addProjectMember: (orgId: string, projectId: string, userId: string) =>
    unwrap(
      addProjectMember({
        path: { org_id: orgId, project_id: projectId },
        body: { user_id: userId },
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
  removeProjectMember: (orgId: string, projectId: string, userId: string) =>
    unwrap(
      removeProjectMember({
        path: { org_id: orgId, project_id: projectId },
        body: { user_id: userId },
        headers: authHeaders(),
        throwOnError: true,
      })
    ),
};

/** Signs the member out locally; the page takes them to the login. */
export const signOut = (): void => clearToken();
