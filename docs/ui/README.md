# UI redesign plan

The Google Stitch design, split by branch. Merge `feature/ui-foundation` first; the page branches can
then be built at the same time.

| Branch | Plan | Files to change |
|--------|------|-----------------|
| `feature/ui-foundation` | [foundation.md](foundation.md) | `base.html`, `style.css`, `app.js` |
| `feature/ui-home-login` | [home-login.md](home-login.md) | `login.html`, `index.html` |
| `feature/ui-employees` | [employees.md](employees.md) | `employees.html` |
| `feature/ui-schedule` | [schedule.md](schedule.md) | `schedule.html` |
| `feature/ui-forecast` | [forecast.md](forecast.md) | `forecast.html` |

Names and numbers in the designs are sample data. Pages must show real data from the API.

## Shared styles

The plans use Tailwind class names, but the app uses plain CSS. Use these classes from
`app/static/css/style.css`. The sidebar and mobile header come from `base.html`.

| Need | Use |
|------|-----|
| Page title with controls on the right | `.page-header` |
| Card, grid of cards | `.card`, `.cards` |
| Number card, row of them | `.stat`, `.stats` |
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
