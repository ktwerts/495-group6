# UI design

The Google Stitch design for ShiftWise AI, split by page, with notes on how each page was built
against the real API. The whole design was built in `feature/ui-design`.

| Pages | Plan | Files |
|-------|------|-------|
| Shared layout and styles | [foundation.md](foundation.md) | `base.html`, `css/style.css`, `js/app.js` |
| Login, Manager home, My Shifts | [home-login.md](home-login.md) | `login.html`, `index.html`, `css/login.css`, `css/home.css` |
| Employees | [employees.md](employees.md) | `employees.html`, `css/employees.css` |
| Schedule, Find replacement | [schedule.md](schedule.md) | `schedule.html`, `css/schedule.css` |
| Forecast | [forecast.md](forecast.md) | `forecast.html`, `css/forecast.css` |

Names and numbers in the designs are sample data. Pages must show real data from the API.

## Shared styles

The plans use Tailwind class names, but the app uses plain CSS. Shared classes live in
`app/static/css/style.css`; styles used by only one page live in that page's own stylesheet, linked
from its template. The sidebar and mobile header come from `base.html`. Spacing, text and card sizes
grow with the window through the `--space` and `--gap` variables.

| Need | Use |
|------|-----|
| Page title with controls on the right | `.page-header` |
| Card, grid of cards | `.card`, `.cards` |
| Number card, row of them | `.stat`, `.stats`; `.stat-top` for its label row, `.value` for the big number |
| Title with a badge beside it | `.title-with-badge` |
| Label above a control, or a fieldset | `.field` |
| Text only screen readers should hear | `.visually-hidden` |
| Buttons at the bottom of a pop-up | `.dialog-actions` |
| Button | `.btn`, plus `.secondary`, `.danger`, `.ai` or `.small` |
| Text-only button | `.link-btn`, plus `.danger` |
| Status or tag | `.pill`, plus `.success`, `.error`, `.info` or `.ai` |
| Alert across the page | `.banner`, plus `.error` or `.success` |
| Table that scrolls on small screens | wrap it in `.table-wrap`; `tr.alert` tints a row |
| Times, hours and other numbers | `.mono` |
| 7/14/31-day switch | `<fieldset class="segmented">` with a radio input inside each label |
| Progress bar | `<div class="bar"><span style="width: 60%"></span></div>` |
| Initials circle | `.avatar` |
| Pop-up, slide-over panel | `<dialog>`, `<dialog class="drawer">`, opened with `showModal()` |
| Icon | `<span class="icon" aria-hidden="true">add</span>` ([names](https://fonts.google.com/icons)) |

`showMessage()` and `showError()` appear behind an open `<dialog>`, so close it first or show the
message inside it.
