---
name: "ShiftWise AI"
description: "Enterprise SaaS design system for ShiftWise AI, a responsive workforce scheduling web app for small businesses."
---

## Overview

ShiftWise AI is a workforce scheduling and staffing-forecast platform for small-business managers (desktop) and hourly staff (mobile). Inspired by Linear, Stripe, and Ramp, the UI pairs calm light-neutral surfaces with crisp structural borders, subtle surface gradients, elevated KPI cards, and clear semantic status coding.

## Colors

- **Primary & Primary Container:** `#0055C1` (`primary`) for high-contrast links/text and `#2F6FDE` (`primary-container`) for vivid brand buttons and active indicators, often styled as a subtle vertical gradient (`from-[#2F6FDE] to-[#0055C1]`) with `#FCFAFF` text.
- **Tertiary (AI Accent):** `#7C3AED` (`tertiary`) with `#FFFFFF` text (`on-tertiary`), reserved strictly for AI-powered features (AI badge, AI Demand Model card, Forecast icon).
- **Success (Covered):** `#156E37` (`success`), `#D3F4DC` (`success-container`), `#0B4D24` (`on-success-container`).
- **Error (Open / Understaffed):** `#BA1A1A` (`error`), `#FFDAD6` (`error-container`), `#93000A` (`on-error-container`).
- **Neutrals (Light Mode):**
  - `background`: `#FAF8FF`
  - `surface`: `#FFFFFF`
  - `surface-container-low`: `#F2F3FD`
  - `surface-container`: `#EDEDF7`
  - `on-surface`: `#191B22`
  - `on-surface-variant`: `#424753`
  - `outline`: `#737785`
  - `outline-variant`: `#C2C6D5`
  - `secondary-container`: `#D9E2FF`, `on-secondary-container`: `#002D6D`

## Typography

- **Headlines:** `Libre Franklin` (600, 700)
  - `display-md-mobile`: 28px / 34px, bold
  - `headline-lg`: 28px / 36px, semibold, `-0.25px`
  - `headline-md`: 22px / 28px, semibold, `-0.15px`
  - `headline-sm`: 18px / 24px, semibold
- **Body & UI Labels:** `Source Sans 3` (400, 600)
  - `body-md`: 14px / 20px, regular
  - `label-lg`: 14px / 20px, semibold
  - `label-md`: 12px / 16px, semibold
- **Monospace / Data:** `Source Code Pro` (500), `13px / 18px` (`mono-md`), always with `tabular-nums` for shift times, hour limits, and forecast metrics.
- **Icons:** Material Symbols Outlined (`18px`–`24px`).

## Layout, Navigation Shell & Spacing

- **Spacing Scale:** `4px` (`xs`), `8px` (`sm`), `16px` (`md`), `24px` (`lg`), `32px` (`xl`).
- **Desktop Manager Shell:**
  - Persistent sticky left sidebar (`<aside id="sidebar">`) on `md:` and up (`hidden md:flex`), **collapsed by default** at `72px` wide (`w-[72px]`) and expandable to `240px` (`w-[240px]`) via a toggle button (`left_panel_open` / `left_panel_close`, `aria-expanded="false"` by default).
  - Collapsed header stacks the brand icon (`32x32` blue gradient rounded square with `calendar_month`) above the toggle button.
  - Navigation tabs (`Home`, `Employees`, `Schedule`, `Forecast`) show centered icons with `title` tooltips when collapsed, and reveal labels (`.nav-label`) when expanded. Active tab uses `bg-[#D9E2FF] text-[#002D6D]`.
  - Bottom footer shows the user badge (`alex.chen`, `Manager`) and `Log out` secondary button.
  - Main content area: `flex-1 min-w-0 max-w-7xl mx-auto px-6 py-8`.
- **Mobile Employee Shell (`My Shifts`):**
  - Sticky `56px` top header with brand icon, `My Shifts` pill, username pill (`sam.rivera`), and `Log out` button. Single-column fluid layout with `16px` horizontal padding and `44px` minimum touch targets.

## Elevation, Shapes & Motion

- **Cards & Panels:** `#FFFFFF` or subtle gradient (`from-[#FFFFFF] to-[#F2F3FD]/40`), `1px solid #C2C6D5/60` border, `12px` radius (`rounded-md`), subtle `shadow-sm`.
- **Buttons & Inputs:** `8px` radius (`rounded`) or `12px` (`rounded-md`), `40px` min-height, `100ms ease-out` hover/focus transitions.
- **Drawers & Modals:** `1px` border + `shadow-lg` + `200ms` enter transition over a subtle dark scrim (`#000000/30`).
- **Accessibility:** Every input has a visible `<label>`; every status pairs color with text and a Material Symbols icon.
