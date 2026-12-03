import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import type { StaffMember, Violation } from "./api";
import { ViolationList } from "./ViolationList";

const STAFF: StaffMember[] = [
  { code: "nurse-1", full_name: "Alice Martin" },
  { code: "nurse-3", full_name: "Chloé Durand" },
];

/** La semaine affichée, que la liste transmet à chaque demande d'explication. */
const WEEK = { start: "2026-11-02", end: "2026-11-08" };

const TUESDAY_REST: Violation = {
  rule: "repos_quotidien",
  category: "légale",
  staff_id: "nurse-1",
  day: "2026-11-03",
  message: "Repos de 11:00 inférieur à 12:00.",
};

describe("ViolationList", () => {
  it("lists the messages of the violations, in the given order", () => {
    const violations: Violation[] = [
      {
        rule: "desiderata",
        category: "individuelle",
        staff_id: "nurse-3",
        day: "2026-11-06",
        message: "Poste un jour de repos demandé.",
      },
      {
        rule: "repos_quotidien",
        category: "légale",
        staff_id: "nurse-1",
        day: "2026-11-03",
        message: "Repos de 11:00 inférieur à 12:00.",
      },
    ];

    render(<ViolationList {...WEEK} staff={STAFF} violations={violations} />);

    const items = screen.getAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(items[0]).toHaveTextContent(
      "Chloé Durand, ven. 06/11 : Poste un jour de repos demandé.",
    );
    expect(items[1]).toHaveTextContent(
      "Alice Martin, mar. 03/11 : Repos de 11:00 inférieur à 12:00.",
    );
  });

  it("says when the week has no violation", () => {
    render(<ViolationList {...WEEK} staff={STAFF} violations={[]} />);

    expect(screen.getByText("Aucune infraction cette semaine.")).toBeInTheDocument();
    expect(screen.queryByRole("list")).not.toBeInTheDocument();
  });

  it("lists two identical messages", () => {
    const consoleError = vi.spyOn(console, "error");
    const tuesday: Violation = {
      rule: "repos_quotidien",
      category: "légale",
      staff_id: "nurse-1",
      day: "2026-11-03",
      message: "Repos de 11:00 inférieur à 12:00.",
    };
    const thursday = { ...tuesday, day: "2026-11-05" };

    render(<ViolationList {...WEEK} staff={STAFF} violations={[tuesday, thursday]} />);

    expect(screen.getAllByRole("listitem")).toHaveLength(2);
    expect(consoleError).not.toHaveBeenCalled();
  });

  it("names the staff member and the day of each violation", () => {
    const violations: Violation[] = [
      {
        rule: "repos_quotidien",
        category: "légale",
        staff_id: "nurse-1",
        day: "2026-11-03",
        message: "Repos de 11:00 inférieur à 12:00.",
      },
    ];

    render(<ViolationList {...WEEK} staff={STAFF} violations={violations} />);

    expect(screen.getByRole("listitem")).toHaveTextContent(
      "Alice Martin, mar. 03/11 : Repos de 11:00 inférieur à 12:00.",
    );
  });

  it("falls back to the code of an unknown staff member", () => {
    const violations: Violation[] = [
      {
        rule: "repos_quotidien",
        category: "légale",
        staff_id: "nurse-9",
        day: "2026-11-03",
        message: "Repos de 11:00 inférieur à 12:00.",
      },
    ];

    render(<ViolationList {...WEEK} staff={STAFF} violations={violations} />);

    expect(screen.getByRole("listitem")).toHaveTextContent(
      "nurse-9, mar. 03/11 : Repos de 11:00 inférieur à 12:00.",
    );
  });

  it("explains a violation with the AI on request", async () => {
    const explanation = "Seulement 11 heures entre les deux postes.";
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValue(Response.json({ explanation, source: "ia" }));
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(await screen.findByText(explanation, { exact: false })).toBeInTheDocument();
    expect(screen.getByText("Explication générée par IA, à vérifier.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/schedule/violations/explain/");
    expect(init?.method).toBe("POST");
    expect(new Headers(init?.headers).get("Content-Type")).toBe("application/json");
    expect(JSON.parse(String(init?.body))).toEqual({
      start: "2026-11-02",
      end: "2026-11-08",
      staff_id: "nurse-1",
      day: "2026-11-03",
      rule: "repos_quotidien",
      message: "Repos de 11:00 inférieur à 12:00.",
    });
  });

  it("says when no AI explanation is available", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      Response.json({ explanation: "Repos de 11:00 inférieur à 12:00.", source: "moteur" }),
    );
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(await screen.findByText("Explication indisponible pour le moment.")).toBeInTheDocument();
    expect(screen.queryByText("Explication générée par IA, à vérifier.")).not.toBeInTheDocument();
  });

  it.each([
    {
      failure: "a network error",
      firstResponse: () => Promise.reject(new TypeError("Failed to fetch")),
    },
    {
      failure: "an error status",
      firstResponse: () =>
        Promise.resolve(Response.json({ detail: "Introuvable." }, { status: 404 })),
    },
  ])("lets the user retry when the request fails with $failure", async ({ firstResponse }) => {
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockImplementationOnce(firstResponse)
      .mockResolvedValueOnce(Response.json({ explanation: "Repos trop court.", source: "ia" }));
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(await screen.findByText("La demande d'explication a échoué.")).toBeInTheDocument();
    const retry = screen.getByRole("button", { name: "Réessayer" });
    expect(retry).not.toHaveAttribute("aria-disabled", "true");

    await userEvent.click(retry);

    expect(await screen.findByText("Repos trop court.", { exact: false })).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("shows that the explanation is in progress until the answer arrives", async () => {
    let answer: (response: Response) => void = () => {};
    vi.spyOn(globalThis, "fetch").mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(screen.getByText("Explication en cours…")).toBeInTheDocument();

    answer(Response.json({ explanation: "Repos trop court.", source: "ia" }));

    expect(await screen.findByText("Repos trop court.", { exact: false })).toBeInTheDocument();
    expect(screen.queryByText("Explication en cours…")).not.toBeInTheDocument();
  });

  it("keeps the focused button, inactive, while the explanation loads and once shown", async () => {
    let answer: (response: Response) => void = () => {};
    const fetchMock = vi.spyOn(globalThis, "fetch").mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);
    const button = screen.getByRole("button", { name: "Expliquer" });

    await userEvent.click(button);
    await userEvent.click(button);

    expect(button).toHaveFocus();
    expect(button).toHaveAttribute("aria-disabled", "true");
    expect(fetchMock).toHaveBeenCalledTimes(1);

    answer(Response.json({ explanation: "Repos trop court.", source: "ia" }));
    await screen.findByText("Repos trop court.", { exact: false });
    await userEvent.click(button);

    expect(button).toHaveFocus();
    expect(button).toHaveAttribute("aria-disabled", "true");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("says when the AI explanation is not enabled on the server", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      Response.json({
        explanation: "Repos de 11:00 inférieur à 12:00.",
        source: "moteur",
        reason: "non_configuree",
      }),
    );
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(
      await screen.findByText("L'explication par l'IA n'est pas activée sur ce serveur."),
    ).toBeInTheDocument();
    expect(screen.queryByText("Explication générée par IA, à vérifier.")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Expliquer" })).toHaveAttribute(
      "aria-disabled",
      "true",
    );
  });

  it("lets the user retry when the AI gave no explanation", async () => {
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        Response.json({
          explanation: "Repos de 11:00 inférieur à 12:00.",
          source: "moteur",
          reason: "ia_indisponible",
        }),
      )
      .mockResolvedValueOnce(Response.json({ explanation: "Repos trop court.", source: "ia" }));
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(await screen.findByText("L'IA n'a pas donné d'explication.")).toBeInTheDocument();
    const retry = screen.getByRole("button", { name: "Réessayer" });
    expect(retry).not.toHaveAttribute("aria-disabled", "true");

    await userEvent.click(retry);

    expect(await screen.findByText("Repos trop court.", { exact: false })).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("announces the progress and the result in a status region shown from the start", async () => {
    let answer: (response: Response) => void = () => {};
    vi.spyOn(globalThis, "fetch").mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    render(<ViolationList {...WEEK} staff={STAFF} violations={[TUESDAY_REST]} />);
    const status = screen.getByRole("status");

    expect(status).toBeEmptyDOMElement();

    await userEvent.click(screen.getByRole("button", { name: "Expliquer" }));

    expect(status).toHaveTextContent("Explication en cours…");

    answer(Response.json({ explanation: "Repos trop court.", source: "ia" }));

    expect(
      await within(status).findByText("Repos trop court.", { exact: false }),
    ).toBeInTheDocument();
  });
});
