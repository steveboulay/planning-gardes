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

/** Ce qui s'affiche sous l'infraction, selon où en est la demande d'explication. */
function ExplanationContent({ state }: { state: ViolationItemState }) {
  switch (state.status) {
    case "idle":
      return null;
    case "loading":
      return <p>Explication en cours…</p>;
    case "done":
      if (state.result.source === "ia") {
        return (
          <p>
            {state.result.explanation}{" "}
            <span className="ai-label">Explication générée par IA, à vérifier.</span>
          </p>
        );
      }
      if (state.result.reason === "non_configuree") {
        return <p>L'explication par l'IA n'est pas activée sur ce serveur.</p>;
      }
      if (state.result.reason === "ia_indisponible") {
        return <p>L'IA n'a pas donné d'explication.</p>;
      }
      return <p>Explication indisponible pour le moment.</p>;
    case "failed":
      return <p>La demande d'explication a échoué.</p>;
    default:
      return state satisfies never;
  }
}

/** Une ligne de la liste : l'infraction, puis son explication à la demande. */
function ViolationItem({ start, end, staffName, violation }: ViolationItemProps) {
  const [state, setState] = useState<ViolationItemState>({ status: "idle" });
  const retryable =
    (state.status === "done" &&
      state.result.source === "moteur" &&
      state.result.reason === "ia_indisponible") ||
    state.status === "failed";
  const canRequest = state.status === "idle" || retryable;

  async function handleExplain() {
    if (!canRequest) {
      return;
    }
    try {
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
      <button type="button" onClick={handleExplain} aria-disabled={!canRequest}>
        {retryable ? "Réessayer" : "Expliquer"}
      </button>
      <div role="status">
        <ExplanationContent state={state} />
      </div>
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
