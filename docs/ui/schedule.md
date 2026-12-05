## Schedule (`Schedule.html`)

Build the Schedule page for ShiftWise AI following `DESIGN.md` with the collapsed-by-default (`72px`) left sidebar (`Schedule` active) and interactive expand/collapse toggle.

* Header & Controls: `"Schedule"` (`headline-lg`) with subtitle, paired with `From` (`2026-12-07`) and `To` (`2026-12-13`) mono date inputs and a primary gradient `"Add shift"` button (`add` icon).
* 4-Column KPI & Alert Strip:
   * `md:col-span-2`: Error alert banner `"2 open shifts require coverage"` with `"Select 'Find replacement' to assign an eligible staff member."`
   * Card 3: `"Assigned shifts"` → `3` (`headline-lg`) + `"covered"` in green.
   * Card 4: `"Total shifts"` → `6` (`headline-lg`) + `"1 cancelled"`.
* Schedule Table: Columns `Date`, `Time` (`Source Code Pro` `tabular-nums`), `Required qualification` (pill), `Assigned employee`, `Status` (semantic pill with icon: `Assigned` green, `Open` red, `Cancelled` neutral), and `Actions` (`Find replacement` link/button on Open rows, `Report absence` / `Unassign` on Assigned rows).
* Interactive Modals/Drawers (hidden by default): Include a `"Add shift"` modal and a `"Report absence"` confirmation modal wired with vanilla JS.

## Find Replacement (`FindReplacement.html`)

Build the Find Replacement slide-over workflow for ShiftWise AI following `DESIGN.md` with the collapsed-by-default (`72px`) left sidebar (`Schedule` active) behind a muted schedule background.

* Background Context: Dimmed (`pointer-events-none`, `aria-hidden="true"`) schedule list behind a `bg-[#000000]/30` scrim.
* Right Slide-Over Panel (`max-w-[460px]`, white surface, `shadow-2xl`):
   * Header: `"Find replacement"` (`headline-md`), subtitle `"Nothing changes on the schedule until you approve."`, and close `×` button.
   * Shift Summary Card: Rose-tinted (`bg-[#FFDAD6]/50 border-[#BA1A1A]/25`) card showing `"Tue, Dec 8 · 09:00–13:00"`, `"Open"` red badge, and `"Required qualification: food safety"`.
   * Eligible Employees List: Header `"Eligible employees"` + `"Preview empty state"` toggle link. Radio-selectable cards for `Priya Patel` (`24 / 36 hrs` with mini utilization bar) and `Sam Rivera` (`32 / 40 hrs` with mini utilization bar), showing position and matching qualification. Include a clean empty state (`"No eligible replacements"`) toggled by the preview link.
   * Sticky Footer: `Cancel` secondary button and `Approve replacement` primary gradient button (disabled until a candidate is selected; shows an inline green confirmation banner on click).

## Notes for building it

![Schedule mockup](schedule.png)

- Keep a way to assign a chosen employee directly. The mockup only has "Find replacement", which
  hides ineligible people, but the demo script shows a blocked assignment (409).
- "Preview empty state" is mockup-only. Show it when the API returns no candidates.
- `/api/shifts/<id>/recommendations` returns name and scheduled hours. Position, qualifications and
  the hour limit come from `/api/employees`. The default is 3 candidates; pass `limit=50` for all.
- Shifts can have the status `cancelled`, but no endpoint cancels one.
