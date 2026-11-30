import type { StaffMember, Violation } from "./api";
import { formatDayHeader } from "./week";

type ViolationListProps = {
  staff: StaffMember[];
  violations: Violation[];
};

/** Infractions de la semaine, dans l'ordre renvoyé par l'API, avec le soignant et le jour. */
export function ViolationList({ staff, violations }: ViolationListProps) {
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
            <li key={index}>
              <strong>{names.get(violation.staff_id) ?? violation.staff_id}</strong>,{" "}
              {formatDayHeader(violation.day)} : {violation.message}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
