## Login (`Login.html`)

Build the Login page for ShiftWise AI following the `DESIGN.md` Enterprise SaaS specification.

* Layout: Centered single-column viewport (`min-h-screen`, subtle vertical background gradient from `#FAF8FF` to `#F2F3FD/60`), no sidebar.
* Brand Header: `48x48` blue gradient icon tile (`calendar_month`), `ShiftWise AI` heading (`headline-lg`), and a `#7C3AED` pill badge (`auto_awesome` + `AI`), with subtitle `"Workforce scheduling for small businesses"`.
* Login Card (`max-w-[420px]`): White card with `#C2C6D5/60` border, `shadow-lg`, `rounded-lg`, `32px` padding. Title `"Sign in to your account"` and helper text `"Enter your manager or staff credentials to continue."`
* Error Alert State: Include an inline error banner (`bg-[#FFDAD6] text-[#93000A] border-[#BA1A1A]/25`) with `error` icon: `"Invalid username or password. Check your credentials and try again."`
* Form: Visible `<label>` inputs for `Username` (prefilled `alex.chen`) and `Password` (masked), plus a full-width primary gradient button `"Sign in"`. Wire basic client-side validation to toggle the error banner when fields are empty.

## Manager Home (`ManagerHome.html`)

Build the Manager Home dashboard for ShiftWise AI following `DESIGN.md` with the collapsed-by-default (`72px`) left sidebar (`Home` active) and interactive expand/collapse toggle.

* Header: `"Manager home"` (`headline-lg`) paired with an `#7C3AED` `"AI Operations"` badge (`auto_awesome`), subtitle `"Manage your team, fill open shifts, and review daily staffing forecasts for Dec 7 – Dec 13."`, and a right-aligned primary gradient CTA `"Review open shifts"` (`edit_calendar` icon).
* Attention Banner: Full-width error-tinted alert (`bg-[#FFDAD6] text-[#93000A]`) with `warning` icon: `"2 open shifts and 3 understaffed days need attention for Dec 7 – Dec 13."` and a white `"Fill gaps now"` action button.
* 3-Column Action Cards (`grid-cols-1 md:grid-cols-3`):
   1. Employees: `groups` icon, green pill `"4 active"`, summary copy, overlapping initials avatars (`SR`, `PP`, `JL`, `CM`) + `"132h total cap"` in mono, and secondary button `"Open Employees"`.
   2. Schedule: `calendar_today` icon, red pill `"2 open shifts"`, summary copy, `"Week coverage: 3 of 5 active shifts"` with a blue/red progress bar, and primary gradient button `"Open Schedule"`.
   3. Forecast: `#7C3AED` icon tile (`auto_awesome`), subtle purple-tinted border/gradient, red pill `"3 days understaffed"`, summary copy, 7-day mini coverage bar chart (blue for covered, red for understaffed), and secondary button `"Open Forecast"`.

## My Shifts — Employee Mobile (`MyShifts.html`)

Build the My Shifts mobile-first employee view (`390px` viewport) for ShiftWise AI following `DESIGN.md`.

* Mobile Header: Sticky `56px` white bar with `28x28` blue gradient icon, `"My Shifts"` active pill (`bg-[#D9E2FF] text-[#002D6D]`), username pill (`sam.rivera`), and `"Log out"` button.
* Page Title: `"My Shifts"` (`display-md-mobile`, `28px`) and subtitle `"Upcoming assigned shifts for Sam Rivera (Cook)."`
* Date Filter Card: `Start date` input (`44px` touch height) and `Number of days` 3-button segmented control (`7 days`, `14 days`, `31 days`).
* Shift List & Empty State Toggle: Summary line `"3 assigned shifts · 14 hrs total"` + `"Preview empty state"` button.
* Shift Cards: White cards (`rounded-md`, `border-[#C2C6D5]/50`, `shadow-sm`) for `Mon, Dec 7`, `Wed, Dec 9`, and `Fri, Dec 11`, each showing the date, green `"Assigned"` pill (`check_circle`), `schedule` icon + mono time/duration (`09:00–13:00 (4 hrs)`), and `Required qualification: food safety` pill. Include a clean empty state card when toggled.

## How it was built

- Login: leave the username blank. `alex.chen` is sample data.
- My Shifts is the employee version of the home page (`index.html`), not a new URL.
- "Preview empty state" buttons are mockup-only. Show the empty state when the API returns no shifts.
- `/api/my-shifts` doesn't return the employee's name or position, so the home route looks up the
  signed-in account's linked employee and passes it to the template. Unlinked accounts see
  "Your upcoming assigned shifts." instead.
- Manager home numbers come from `/api/employees`, `/api/shifts` and `/api/forecast`.
