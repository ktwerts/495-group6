## Employees (`Employees.html`)

Build the Employees management page for ShiftWise AI following `DESIGN.md` with the collapsed-by-default (`72px`) left sidebar (`Employees` active) and interactive expand/collapse toggle.

* Header: `"Employees"` (`headline-lg`), helper subtitle, and right-aligned primary gradient button `"Add employee"` (`person_add`). Include a dismissible green success banner (hidden by default).
* 12-Column Split Workspace:
   * Left (`lg:col-span-7`): Clean white data table with columns: `Name` (`min-w-[164px]`, circular initials + name), `Position`, `Qualifications` (pill tags like `food safety`, `cashier`), `Weekly availability` (compact day/time chips in `Source Code Pro`), `Hour limit` (tabular mono e.g. `40 hrs`), and `Action` (`Edit`). Include 4 rows (`Sam Rivera`, `Priya Patel`, `Jordan Lee`, `Casey Morgan`) with the first row selected (`bg-[#D9E2FF]/35`).
   * Right (`lg:col-span-5`): Sticky edit inspector card (`"Edit employee — Sam Rivera"` with `"Active"` green badge) containing inputs for `Full name`, `Position`, `Max weekly hours`, `Qualifications` checkboxes/chips, `Weekly availability` slot editor (`Add slot` + removable day/time rows), and footer actions (`Deactivate` outline button + `Save changes` primary button).

## Notes for building it

- "Save changes" has no single endpoint. Details, qualifications, weekly hours and availability each
  save separately, so one can fail after another succeeds. Show which part failed.
- Qualifications are free text in the backend. A fixed set of checkboxes would stop managers adding
  new ones.
- Keep everything the current page does: add an employee, add and remove availability, deactivate.
