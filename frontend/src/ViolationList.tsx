import { useState } from "react";

import { type Explanation, type StaffMember, type Violation, explainViolation } from "./api";
import { type IsoDate, formatDayHeader } from "./week";

type ViolationListProps = {
  staff: StaffMember[];
  violations: Violation[];
  start: IsoDate;
  end: IsoDate;
};

type ViolationItemProps = {
  start: IsoDate;
  end: IsoDate;
  staffName: string;
  violation: Violation;
};

/** Où en est l'explication d'une ligne ; le résultat n'existe qu'une fois la réponse reçue. */
type ViolationItemState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "done"; result: Explanation }
  | { status: "failed" };

/** Une ligne de la liste : l'infraction, puis son explication à la demande. */
function ViolationItem({ start, end, staffName, violation }: ViolationItemProps) {
  const [state, setState] = useState<ViolationItemState>({ status: "idle" });
  const canRequest = state.status === "idle";

  async function handleExplain() {
    try {
      if (!canRequest) return;
      setState({ status: "loading" });
      const result = await explainViolation(start, end, violation);
      setState({ status: "done", result });
    } catch {
      setState({ status: "failed" });
    }
  }

  return (
    <li>
      <strong>{staffName}</strong>, {formatDayHeader(violation.day)} : {violation.message}{" "}
      {state.status === "loading" && <p>Explication en cours…</p>}
      <button type="button" onClick={handleExplain} aria-disabled={!canRequest}>
        Expliquer
      </button>
      {state.status === "done" && state.result.source === "ia" && (
        <p>
          {state.result.explanation}{" "}
          <span className="ai-label">Explication générée par IA, à vérifier.</span>
        </p>
      )}
      {((state.status === "done" && state.result.source === "moteur") ||
        state.status === "failed") && <p>Explication indisponible pour le moment.</p>}
    </li>
  );
}

/** Infractions de la semaine, dans l'ordre renvoyé par l'API, avec le soignant et le jour. */
export function ViolationList({ staff, violations, start, end }: ViolationListProps) {
  const names = new Map(staff.map((member) => [member.code, member.full_name]));

  return (
    <section>
      <h2>Infractions</h2>
      {violations.length === 0 ? (
        <p>Aucune infraction cette semaine.</p>
      ) : (
        <ul>
          {/* Clé par position : deux messages peuvent être identiques */}
          {violations.map((violation, index) => (
            <ViolationItem
              key={index}
              start={start}
              end={end}
              staffName={names.get(violation.staff_id) ?? violation.staff_id}
              violation={violation}
            />
          ))}
        </ul>
      )}
    </section>
  );
}
