/** French labels and formatting for Kundi's screens. */

export const ROLE_LABELS: Record<string, string> = {
  president: "Président",
  vice_president: "Vice-président",
  tresorier: "Trésorier",
  secretaire: "Secrétaire",
  secretaire_adjoint: "Secrétaire adjoint",
  comptable: "Comptable",
  conseiller: "Conseiller",
  membre: "Membre",
  suivi: "Suivi",
};

export const ORG_TYPE_LABELS: Record<string, string> = {
  entreprise: "Entreprise",
  association: "Association",
  cooperative: "Coopérative",
};

export const COTISATION_KIND_LABELS: Record<string, string> = {
  cotisation: "Cotisation",
  don: "Don",
  droit_entree: "Droit d'entrée",
};

export const PROJECT_STATUS_LABELS: Record<string, string> = {
  planifie: "Planifié",
  en_cours: "En cours",
  termine: "Terminé",
  suspendu: "Suspendu",
};

export const ATTENDANCE_LABELS: Record<string, string> = {
  present: "Présent",
  absent: "Absent",
  excuse: "Excusé",
};

export const roleLabel = (role: string): string => ROLE_LABELS[role] ?? role;

export const formatUSD = (amount: number): string =>
  new Intl.NumberFormat("fr-FR", { style: "currency", currency: "USD" }).format(amount);

export const formatDate = (iso: string | Date): string =>
  new Intl.DateTimeFormat("fr-FR", { dateStyle: "long" }).format(new Date(iso));

export const formatDateTime = (iso: string | Date): string =>
  new Intl.DateTimeFormat("fr-FR", { dateStyle: "long", timeStyle: "short" }).format(new Date(iso));
