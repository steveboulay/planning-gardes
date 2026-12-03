import { type IsoDate, weekDays } from "./week";

/** Soignant, tel que le renvoie /api/staff/. */
export type StaffMember = {
  code: string;
  full_name: string;
};

/** Poste enregistré, tel que le renvoie /api/shifts/ : heures locales, sans fuseau. */
export type StoredShift = {
  id: number;
  staff: string;
  start: string;
  end: string;
  kind: "jour" | "nuit";
};

/** Infraction, telle que la renvoie /api/schedule/violations/. */
export type Violation = {
  rule: string;
  category: string;
  staff_id: string;
  day: IsoDate;
  message: string;
};

/** Tout ce qu'affiche la page pour une semaine. */
export type WeekSchedule = {
  staff: StaffMember[];
  shifts: StoredShift[];
  violations: Violation[];
};

/**
 * Explication d'une infraction. Avec la source « moteur », le message du moteur remplace celui de
 * l'IA, et reason dit pourquoi : clé absente (non_configuree), ou appel échoué ou réponse écartée
 * (ia_indisponible).
 */
export type Explanation =
  | { source: "ia"; explanation: string }
  | {
      source: "moteur";
      explanation: string;
      reason: "ia_indisponible" | "non_configuree";
    };

/** Corps JSON d'une réponse ; fetch ne lève rien sur un 404 ou un 500, d'où le contrôle. */
async function jsonOf<T>(url: string, response: Response): Promise<T> {
  if (!response.ok) {
    throw new Error(`${url} : ${response.status}`);
  }
  return (await response.json()) as T;
}

async function getJson<T>(url: string): Promise<T> {
  return jsonOf<T>(url, await fetch(url));
}

async function postJson<T>(url: string, body: unknown): Promise<T> {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return jsonOf<T>(url, response);
}

/** Soignants, postes et infractions de la semaine qui commence ce lundi. */
export async function fetchWeekSchedule(monday: IsoDate): Promise<WeekSchedule> {
  const days = weekDays(monday);
  const period = new URLSearchParams({ start: days[0], end: days[6] }).toString();
  const [staff, shifts, report] = await Promise.all([
    getJson<StaffMember[]>("/api/staff/"),
    getJson<StoredShift[]>(`/api/shifts/?${period}`),
    getJson<{ violations: Violation[] }>(`/api/schedule/violations/?${period}`),
  ]);
  return { staff, shifts, violations: report.violations };
}

/** Explication d'une infraction, retrouvée par le serveur dans le planning enregistré. */
export function explainViolation(
  start: IsoDate,
  end: IsoDate,
  violation: Violation,
): Promise<Explanation> {
  return postJson<Explanation>("/api/schedule/violations/explain/", {
    start,
    end,
    staff_id: violation.staff_id,
    day: violation.day,
    rule: violation.rule,
    message: violation.message,
  });
}
