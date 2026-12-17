# NutriCare Design System (UI UX Pro Max)

Generated using the UI UX Pro Max design-system workflow (`nutrition health tracker clean editorial dashboard`, density `7`, variance `4`) and tailored to NutriCare's community-health requirements.

## Pattern & Layout
- **Pattern:** App Shell (Persistent Left Sidebar on desktop >= 1024px, Top Bar + Slide-over Drawer / Mobile Nav on < 1024px)
- **Content Structure:** Toolbar action buttons -> KPI / Status Strip -> Asymmetric Editorial Grid / Filterable Data Table -> Accessible Detail Modal/Panel
- **Density:** 7/10 (clean workspace density without cramped tables)

## Visual Style & Surface Palette
- **Theme Personality:** Calm, welcoming, trustworthy editorial community-health workspace
- **Background:** `#FAF8F5` (`--color-background` — warm oatmeal/linen neutral)
- **Card / Surface:** `#FFFFFF` (`--color-card`) with subtle `#E4E2DD` 1px borders (`--color-border`)
- **Muted Surface:** `#F3F0EA` (`--color-muted`)
- **Primary Brand:** `#15803D` (`--color-primary` — deep forest green, WCAG AA/AAA on white)
- **Secondary Accent:** `#0D9488` / `#059669` (`--color-secondary` — calm health teal/emerald)
- **Warning / Attention:** `#B45309` text on `#FEF3C7` surface (`--color-warning`)
- **Destructive / Danger:** `#DC2626` (`--color-destructive`)
- **Foreground Text:** `#1E293B` (`--color-foreground`), `#475569` (`--color-muted-foreground`)

## Typography
- **Headings:** `'Lora', Georgia, 'Times New Roman', serif`
- **Body & UI:** `'Source Sans 3', 'Segoe UI', system-ui, -apple-system, sans-serif` (with Google Fonts optional progressive enhancement and 100% offline system fallback)
- **Numeric Data:** `font-variant-numeric: tabular-nums` on all tables, KPIs, and measurements

## Accessibility & Interaction Rules (UI UX Pro Max §1-§10)
- Minimum 4.5:1 text contrast; never convey status by color alone (always pair icon + label)
- Visible 2px focus ring (`--color-ring`) on all interactive controls
- Touch targets >= 44px on mobile inputs/buttons; `cursor: pointer` on clickable elements
- Focusable error summary + inline `aria-describedby` field errors; preserve input on validation failure
- Modal focus trap, Escape-to-close, and focus restoration to opener
- `prefers-reduced-motion: reduce` disables transitions/animations
- SVG icons only (Lucide paths); zero emoji icons; zero AI purple/pink gradients or glassmorphism blobs
