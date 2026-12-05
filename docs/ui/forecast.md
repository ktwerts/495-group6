## Staffing Forecast (`Forecast.html`)

Build the Staffing Forecast analytics page for ShiftWise AI following `DESIGN.md` with the collapsed-by-default (`72px`) left sidebar (`Forecast` active) and interactive expand/collapse toggle.

* Header & Controls: `"Staffing forecast"` (`headline-lg`) + `#7C3AED` `"AI Demand Model"` badge (`auto_awesome`), subtitle, `Start date` input, `Horizon` segmented toggle (`7 days` active, `14 days`, `31 days`), and `"Manage schedule"` primary gradient button.
* 4-Column KPI Strip:
   1. `Coverage gaps`: `"3 of 7 days"` + `"Understaffed (Tue, Fri, Sat)"` (error-tinted card).
   2. `Schedule coverage`: `"89.2%"` + `"-4 staff"` red pill + horizontal gradient progress bar.
   3. `Predicted demand`: `"37 staff-days"` + `"1,295 projected covers"` (`#7C3AED` AI accent icon).
   4. `Model accuracy`: `"0.42 MAE"` + `"64% vs base"` green pill + `"Baseline: 1.18 staff error"`.
* Main Visual Workspace (12-col grid):
   * Left (`lg:col-span-8`): `"Daily staffing vs. predicted demand"` interactive stacked/grouped bar chart comparing `Scheduled` vs `Predicted` headcount for Mon–Sun, highlighting understaffed days (`Tue`, `Fri`, `Sat`) in red with shortfall badges (`-1`, `-2`, `-1`).
   * Right (`lg:col-span-4`): `"AI Model & Retrain"` card with model version/training metrics (`MAE`, `Last trained`, `Training window`) and a `#7C3AED` `"Retrain model"` button that simulates retraining feedback.
* Daily Breakdown Table: 7-day table (`Day`, `Predicted covers`, `Scheduled`, `Required`, `Variance`, `Status`, `Action` -> `"Fix gap"` linking to Schedule).

## Notes for building it

![Forecast mockup](forecast.png)

- The mockup and the text above differ. Follow the mockup: week cards, then chart and table, then the
  model details bar.
- The model is a random forest, not gradient boosting. Show `metrics.method` from the API.
- The API has no model version, training date or "covers". `expected_workload` is in workload units.
- With too little history the API returns no `mae` or `baseline_mae`, so the accuracy card needs a
  fallback.
- For schedule coverage, don't let extra staff on one day cancel out a shortage on another.
- `tests/test_forecast_api.py` checks for the current element IDs and `<option>` values. Update it if
  the horizon becomes buttons.
