# ShiftWise AI User Manual

ShiftWise AI helps managers maintain employee information, schedule shifts,
respond to absences, and compare scheduled staffing with predicted demand.

## Getting started

Follow the [installation instructions](../README.md#getting-started) to
start the application, or use the application address supplied by your
administrator.

Your administrator provides your username and password. For a seeded demo,
the setup command prints generated credentials unless passwords were
configured in the environment.

## Sign in and navigate

1. Open the application. If you see the welcome page, select
   **Sign in to get started**.
2. Enter your username and password, then select **Sign in**.
3. Managers start on **Manager home** and can open **Home**, **Employees**,
   **Schedule**, and **Forecast** from the sidebar on the left. Hover over
   the sidebar to show its labels, or select **Keep sidebar open** to pin
   them. On a phone, the same icons appear in a bar across the top.
4. Select **Log out** at the bottom of the sidebar, or at the top right on
   an employee account, when finished.

If login fails, check your credentials before retrying. Repeated failures
temporarily block further attempts. Default limits are five failed attempts
per minute per IP address and twenty per hour per submitted username.
Your administrator may configure different limits. Wait for the applicable
window to expire before trying again.

Employee accounts open **My Shifts** on the home page. Each account must
be linked to its employee record. A manager can create a linked login from
the **Employees** page (see [Create a login for an employee](#create-a-login-for-an-employee)).

## View your assigned shifts

1. Sign in with your individual employee account.
2. On **My Shifts**, choose a **Start date**.
3. Under **Number of days**, select **7 days**, **14 days**, or **31 days**.
   The list updates as soon as you change either setting.
4. Each shift card shows the date, time, length, and any required
   qualification. The line above the cards totals your shifts and hours.

The initial view starts today and covers seven days. Only your assigned
shifts are displayed. If none match, the page shows
**No shifts in this range**.

If asked to link your employee record, contact your administrator.
Employee accounts cannot view other employees' schedules or manage shifts.

## Manage employees

The **Employees** page lists active employees on the left. The panel on the
right edits one employee at a time. Select **Edit** on a row to load that
employee into the panel. Changes in the panel are saved only when you select
**Save changes**. If you switch to another employee with unsaved changes,
the page asks whether to discard them.

### Add an employee
1. Open **Employees** and select **Add employee** at the top right.
2. Enter the employee's **Full name** and **Position**.
3. Set **Max weekly hours** to the employee's agreed limit. The form
   initially shows 40.
4. Optionally add qualifications and availability slots (see below).
5. Select **Add employee** at the bottom of the panel.
6. Confirm the success message and that the employee appears in the table.

Select **Cancel** to stop adding and return to the employee you were viewing.

Names and positions must contain between 1 and 100 characters after
leading and trailing spaces are removed. Weekly hours must be greater
than zero and no more than 168.

Add availability before assigning shifts. The employee must have recorded
availability covering the entire shift.

### Correct an employee's name or position

1. Select **Edit** on the employee's row.
2. Change **Full name** or **Position** in the panel.
3. Select **Save changes**.
4. Confirm the success message.

Both fields must contain text and are limited to 100 characters after
trimming surrounding spaces. A rejected save keeps your edits in the panel
and displays an error.

Saved edits remain after refreshing. Changing these details preserves
their qualifications, availability, weekly-hour limit, and assignments.

### How saving works

**Save changes** saves each changed part in turn: name and position,
qualifications, weekly hours, then availability. If one part is rejected,
the parts before it stay saved, and the error names the part that failed,
for example **Couldn't save availability (Sun 09:00–17:00)**. Correct the
problem and select **Save changes** again; only the parts that are still
different are sent.

### Set and update weekly-hour limits
1. Select **Edit** on the employee's row.
2. Enter the new value in **Max weekly hours**.
3. Select **Save changes**.
4. Confirm the success message. The table's **Hour limit** column shows the
   saved value, which remains after refreshing.

The limit applies to total assigned hours in each Monday–Sunday week.
Fractional hours are supported.

If a proposed reduction is below assigned hours in the current week or
any future week, the application rejects it and identifies the conflicting
week. Adjust those assignments before retrying. The previous limit is
preserved. Assignments from earlier weeks do not prevent an update.

### Add weekly availability
1. Select **Edit** on the employee's row.
2. Under **Weekly availability**, choose the weekday, start time, and end
   time.
3. Select **Add slot** (or press Enter). The slot appears in the list.
4. Select **Save changes**.
5. Confirm the success message and the saved slot in the employee's
   **Weekly availability** column.

Availability repeats weekly on the selected weekday. It describes when
an employee can work; it does not assign them to a shift.

The end time must be later than the start time on the same day.
Overnight slots are not supported. Use separate slots for different
weekdays or separate periods on one day.

Exact duplicates and overlapping slots for the same employee and
weekday are rejected. Adjacent slots are allowed, such as 09:00–12:00
and 12:00–17:00. Currently, a shift must fit within one recorded slot;
a shift spanning both adjacent slots is not considered fully covered.

**Add slot** catches end times before start times and overlapping slots
before anything is saved. If a save is rejected, read the error message and
correct the weekday or times before retrying.

### Manage qualifications
1. Select **Edit** on the employee's row, or start adding a new employee.
2. Under **Qualifications**, type a name such as `food safety` and select
   **Add** (or press Enter). You can add several at once by separating
   them with commas, such as `food safety, cashier`.
3. To remove one, select the **×** on its tag.
4. Select **Save changes** and confirm the success message.

Names are trimmed, lowercased, sorted, and deduplicated. Removing every tag
clears the list when no protected assignment requires a qualification.

Removing a qualification required by an assigned shift dated today or
later is rejected. The error identifies affected shifts, and the tags you
chose stay in the panel. Adjust those assignments before retrying.

### Remove availability
1. Select **Edit** on the employee's row.
2. Under **Weekly availability**, find the slot to remove.
3. Select **Remove** beside that slot.
4. Select **Save changes**, then confirm the success message and that the
   slot disappears from the table.

Removal deletes that recurring weekly slot. It does not delete the
employee or their other availability slots.

If removal would leave an assigned shift dated today or later uncovered,
the request is rejected. The slot stays saved, and the error identifies
affected shifts. Adjust those assignments before retrying.

### Create a login for an employee

1. Select **Edit** on the employee's row.
2. Open **Create a login for this employee** below the panel.
3. Enter a username and a password of at least 8 characters, then select
   **Create login**.
4. Give the employee their username and password. They sign in and see
   **My Shifts** for their own record.

A username that is already taken returns an error; choose another. This
section does not appear while adding a new employee. Save the employee first.

### Deactivate an employee

1. Select **Edit** on the employee's row.
2. Select **Deactivate** at the bottom of the panel.
3. Check the employee's name in the confirmation and select **Deactivate**.
4. Look for the deactivation success message. The employee disappears
   from the active employee table.

If the employee has assigned shifts dated today or later, deactivation is
blocked and the confirmation lists the affected shifts. Open **Schedule**,
find each listed shift, and select **Unassign**. Use **Find replacement**
where coverage is needed. Then return to **Employees** and try again.

Deactivation preserves the employee's record and past assignments. To view
a past assignment, open **Schedule** and set the **From** and **To** dates;
the table updates as soon as you change them. The employee's name appears on their
historical shifts. Inactive employees are unavailable for new assignments
and replacement recommendations.

Deactivation also prevents linked accounts from signing in. Existing
sessions lose access on their next request.

## Manage the schedule

The **Schedule** page lists shifts between the **From** and **To** dates, which start
by covering the seven days from today. The table updates as soon as you change either date.
Open shifts are highlighted, and the summary above the table counts open, assigned and
total shifts.

### Add a shift

1. Select **Add shift**.
2. Enter the **Date**, **Start** and **End** times. The end must be after the start.
3. Optionally enter a **Required qualification**, such as `food safety`. Leave it
   blank if anyone can work the shift.
4. Select **Add shift**. The new shift appears as **Open**.

### Fill an open shift

1. Select **Find replacement** on an open shift.
2. The panel lists **Eligible employees**: active staff who hold the required
   qualification, are available for the whole shift, have no overlapping shift or
   absence that day, and stay within their weekly-hour limit. Those with the fewest
   hours that week are listed first.
3. Select an employee and then **Approve replacement**.

To choose someone who is not in the list, open **Assign someone directly**, pick the
employee and select **Assign**. The same rules apply: if the employee is not eligible,
the panel lists the reasons and nothing is saved. If nobody is eligible, the panel says
so. Add availability on the **Employees** page or adjust other shifts, then try again.

### Unassign a shift

Select **Unassign** on an assigned shift. The shift becomes **Open** and can be filled
again.

### Report an absence

1. Select **Report absence** on one of the employee's assigned shifts.
2. Optionally enter a reason, then select **Report absence**.

The absence covers the whole day. Every shift that employee had that day becomes
**Open**, and they cannot be assigned again on that date until the absence is cancelled.
Use **Find replacement** to cover the reopened shifts.

### Cancel an absence

1. Set **From** and **To** so they include the absence date.
2. Under **Absences in this range**, find the employee and date.
3. Select **Cancel absence** and confirm.

The employee can be assigned on that date again. Shifts that were reopened
by the absence stay open until you assign them.

## Review the staffing forecast

The **Forecast** page compares how many staff the AI model predicts each day needs with
how many employees are scheduled.

1. Open **Forecast** from the sidebar.
2. Choose a **Start date** and a **Horizon** of **7 days**, **14 days** or
   **31 days**. The page updates as soon as you change either setting.
3. Read the summary cards:
   - **Coverage gaps**: how many days are understaffed, and which ones.
   - **Schedule coverage**: scheduled staff as a share of predicted need.
   - **Predicted demand**: total staff-days and expected workload for the period.
   - **Model accuracy**: the model's average error compared with a simple
     weekday-average guess.
4. Each day shows the predicted and scheduled counts with a status:
   **Short by** a number, **Covered**, or a number **extra**. The chart shows the same
   comparison.

To close a gap, select **Manage schedule**, fill or add shifts for that day, then return
to **Forecast**. The scheduled counts update straight away. A day counts each scheduled
employee once, so assigning a second shift to someone already working that day does not
change its count.

The bar at the bottom shows the method, days of history, and the model's and baseline's
error, in staff per day. Select **Retrain model** after loading new staffing history.
The model also retrains by itself when the history changes. With fewer than 28 days of
history, the page uses the weekday average instead of the model and says so.

The demo history is synthetic, so the accuracy figures show the model works, not how
accurate it would be for a real workplace.

## Resolve validation and scheduling conflicts

| Message or situation | What to do |
|----------------------|------------|
| Name or position is required | Enter text containing more than spaces. |
| Name or position exceeds 100 characters | Shorten the value and save again. |
| Weekly hours are invalid | Enter a number greater than 0 and no more than 168. |
| Weekly limit conflicts with assigned shifts | Review the identified week and adjust assignments before lowering the limit. |
| Availability overlaps an existing slot | Check the employee's saved slots and choose a different period. Exact duplicates are also rejected. |
| Availability end time must be after start time | Correct the times. Each slot must start and end on the same day. |
| Employee is unavailable for a shift | Check the shift's weekday and ensure one availability slot covers its entire duration. |
| Employee lacks a required qualification | Check that the recorded qualification matches the shift requirement. Names are compared without regard to capitalization. |
| Employee already has an overlapping shift | Choose another employee or adjust the conflicting assignment. |
| Employee has a reported absence | Choose another employee for that date. |
| Reassign or unassign upcoming shifts before deactivating this employee | Resolve each listed shift dated today or later in **Schedule**, then retry **Deactivate**. |

A rejected request displays an error message. Correct the reported issue
before retrying. If the message is unclear, note the employee, action,
date, and displayed error for your administrator. Keep passwords out of
support messages.
