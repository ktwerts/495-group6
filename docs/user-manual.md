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

1. Open the application and select **Log in**.
2. Enter your username and password, then select **Log in**.
3. Managers can open **Employees**, **Schedule**, and **Forecast** from
   the navigation bar.
4. Select **Log out** when finished.

If login fails, check your credentials before retrying. Repeated failures
temporarily block further attempts. Default limits are five failed attempts
per minute per IP address and twenty per hour per submitted username.
Your administrator may configure different limits. Wait for the applicable
window to expire before trying again.

Employee accounts open **My shifts** on the home page. Each account must
be linked to its employee record by an administrator.

## View your assigned shifts

1. Sign in with your individual employee account.
2. On **My shifts**, choose a **Start** date.
3. Select 7, 14, or 31 days, then **Show shifts**.
4. Read the dates, times, and required qualifications in the table.

The initial view starts today and covers seven days. Only your assigned
shifts are displayed. If none match, the page shows
**No assigned shifts in this date range**.

If asked to link your employee record, contact your administrator.
Employee accounts cannot view other employees' schedules or manage shifts.

## Manage employees

### Add an employee
1. Open **Employees**.
2. Enter the employee's **Name** and **Position**.
3. Set **Maximum weekly hours** to the employee's agreed limit. The form
   initially shows 40.
4. Select **Add employee**.
5. Confirm the employee appears in the table.

Names and positions must contain between 1 and 100 characters after
leading and trailing spaces are removed. Weekly hours must be greater
than zero and no more than 168.

Add availability before assigning shifts. The employee must have recorded
availability covering the entire shift.

### Correct an employee's name or position

1. Find the employee in the Employees table.
2. Edit their **Name** and **Position** fields.
3. Select **Save details**.
4. Confirm the success message.

Both fields must contain text and are limited to 100 characters after
trimming surrounding spaces. A rejected save restores the previous
values and displays an error.

Saved edits remain after refreshing. The availability dropdown also
updates to show the employee's new name. Changing these details preserves
their qualifications, availability, weekly-hour limit, and assignments.

### Set and update weekly-hour limits
1. Find the employee in the table.
2. Enter the new value in their **Weekly limit** field.
3. Select **Save hours**.
4. Confirm the success message. The saved value remains after refreshing.

The limit applies to total assigned hours in each Monday–Sunday week.
Fractional hours are supported.

If a proposed reduction is below assigned hours in the current week or
any future week, the application rejects it and identifies the conflicting
week. Adjust those assignments before retrying. The previous limit is
preserved. Assignments from earlier weeks do not prevent an update.

### Add weekly availability
1. Open **Employees**.
2. In the availability form, select the employee and weekday.
3. Enter the **Start time** and **End time**.
4. Select **Add availability**.
5. Confirm the success message and the saved slot in the employee's
   **Availability** column.

Availability repeats weekly on the selected weekday. It describes when
an employee can work; it does not assign them to a shift.

The end time must be later than the start time on the same day.
Overnight slots are not supported. Use separate slots for different
weekdays or separate periods on one day.

Exact duplicates and overlapping slots for the same employee and
weekday are rejected. Adjacent slots are allowed, such as 09:00–12:00
and 12:00–17:00. Currently, a shift must fit within one recorded slot;
a shift spanning both adjacent slots is not considered fully covered.

If a save is rejected, read the error message and correct the weekday
or times before retrying.

### Manage qualifications
When adding an employee, enter qualification names separated by commas,
such as `food safety, cashier`.

To update an existing employee:

1. Find their **Qualifications** field in the table.
2. Enter the complete list you want to retain.
3. Select **Save qualifications**.
4. Confirm the success message.

Names are trimmed, lowercased, sorted, and deduplicated. Saving a blank
field clears the list when no protected assignment requires a qualification.

Removing a qualification required by an assigned shift dated today or
later is rejected. The error identifies affected shifts, and the field
restores the saved list. Adjust those assignments before retrying.

### Remove availability
1. Find the employee's **Availability** column.
2. Locate the weekday and times of the slot to remove.
3. Select **Remove** beside that slot.
4. Confirm the success message and that the slot disappears.

Removal deletes that recurring weekly slot. It does not delete the
employee or their other availability slots.

If removal would leave an assigned shift dated today or later uncovered,
the request is rejected. The slot remains displayed, and the error
identifies affected shifts. Adjust those assignments before retrying.

### Resolve employee validation and scheduling conflicts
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

A rejected request displays an error message. Correct the reported issue
before retrying. If the message is unclear, note the employee, action,
date, and displayed error for your administrator. Keep passwords out of
support messages.
