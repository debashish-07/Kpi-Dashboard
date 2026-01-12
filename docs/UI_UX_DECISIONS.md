# UI/UX Design Decisions

## Philosophy

**Signal Over Noise:** Every pixel serves a purpose. No decorative elements, emojis, or personality. Clean, professional, data-focused.

## Color System

### Primary Brand
- **#1E3A8A (Deep Slate Blue):** Trust, stability, authority
  - Used for primary buttons, active nav items, key metrics
  - Conveys enterprise professionalism

### Status Colors (Muted)
| Color | Hex | Usage |
|-------|-----|-------|
| Success | #16A34A | ✅ Green: Target exceeded, on-time, no issues |
| Warning | #F59E0B | ⚠️ Yellow: Approaching threshold, needs attention |
| Critical | #DC2626 | 🔴 Red: Below target, alert condition |
| Neutral | #64748B | ⚪ Gray: Inactive, disabled, not applicable |

### Backgrounds
| Use | Color | Hex |
|-----|-------|-----|
| App | Light | #F8FAFC |
| Cards | White | #FFFFFF |
| Hover | Light Slate | #F1F5F9 |
| Sidebar | Dark | #0F172A |
| Alerts | Tinted | #FEF9C3 (warning), #FEE2E2 (danger) |

## Typography

| Element | Font | Size | Weight | Usage |
|---------|------|------|--------|-------|
| **Logo** | Inter | 18px | Bold | "ERP System" |
| **Page Title** | Inter | 24px | Bold | "Dashboard", "Reports" |
| **Section Header** | Inter | 16px | Bold | "Quarterly KPIs", "Monthly Breakdown" |
| **Label/Row** | Inter | 14px | Regular | Card titles, table headers |
| **Body Text** | Inter | 13px | Regular | Descriptions, cell values |
| **Small Text** | Inter | 12px | Regular | Helper text, timestamps |

**Principle:** Never use default serif. Always Inter for consistency.

## Component Patterns

### KPI Cards
```
┌─────────────────────────────┐
│ On-Time Delivery     [Info] │  ← Label + Help icon
│ 85%                         │  ← Large value
│ Target: 95% • Variance: -10% │  ← Context inline
│ Last Updated: 2 mins ago    │  ← Freshness
└─────────────────────────────┘
```

**Rationale:**
- Value first (what matters most)
- Target inline (context without extra row)
- Timestamp shows data freshness
- Color bar indicates status (green/yellow/red)

### Status Indicators
```
Instead of: "Status: Offline"
Use: 🔴 Offline  (colored dot + label)

Instead of: "Alert Level: Critical"
Use: 🔴 Critical  (colored dot + label)
```

**Rationale:**
- Dot recognized instantly (color blindness: still has label)
- Label provides accessibility
- Combination is faster than text alone

### Action Buttons
```
Confirmed: ✅ Primary buttons (blue)
Destructive: 🗑️ Secondary buttons (red outline)
Disabled: ⚪ Gray (not clickable)
Loading: ⏳ Gray with spinner
```

**Sizes:**
- Large (primary): 40px tall, 16px text
- Medium (secondary): 32px tall, 14px text
- Small (inline): 28px tall, 12px text

### Data Tables
```
┌─────────────────────────────────────────┐
│ KPI Name         │ Value │ Target │ Status │
├─────────────────────────────────────────┤
│ On-Time Delivery │ 85%   │ 95%    │ ⚠️   │
│ WO Ageing        │ 2.1d  │ 2d     │ ✅   │
│ Revenue          │ $47K  │ $50K   │ ⚠️   │
└─────────────────────────────────────────┘
```

**Rationale:**
- Table always visible (not hidden in tabs)
- Status column rightmost (quick scanning)
- Numbers right-aligned (easier to compare)
- Alternating row colors every 2 rows (reduces eye strain)

## Navigation & Information Architecture

### Sidebar Structure
```
START
  └─ Overview

GOVERNANCE
  └─ Decision Readiness

MODULES
  ├─ Team Chat / AI
  ├─ HR & Employees
  └─ Reports & Files
```

**Rationale:**
- 3 sections minimize cognitive load
- Primary section visible on load
- Module naming matches user language

### Tab Strategy
```
SAME TAB (quick checks):
  └─ Dashboard updates, KPI edits

NEW TAB (detailed work):
  └─ Report downloads, PDF exports

BACKGROUND (async):
  └─ Bulk exports, scheduled reports
```

**Implementation:** `window.open('/reports/quarterly', '_blank')`

## Assistant Design

### Context Summary (Instant Value)
```
┌─────────────────────────────────────┐
│ System Summary                       │
│ • Current period: Q1 2026 2026       │
│ • Active alerts: 1                   │
│ • Data synced: 2 mins ago            │
└─────────────────────────────────────┘
```

**Rationale:**
- Visible before first message
- Provides context for answers
- Updates automatically with data refresh

### Suggestion Pills
```
┌─────────────────────────────────────┐
│ Quick questions:                     │
│ ┌──────────────┐ ┌──────────────┐   │
│ │ Why is OTD   │ │ Show Q1 KPI  │   │
│ │ below target?│ │ summary      │   │
│ └──────────────┘ └──────────────┘   │
│ ┌──────────────┐ ┌──────────────┐   │
│ │ Any alerts   │ │ Generate     │   │
│ │ today?       │ │ monthly report│  │
│ └──────────────┘ └──────────────┘   │
└─────────────────────────────────────┘
```

**Rationale:**
- Reduces AI cost (users click pills, not custom queries)
- Guides new users
- Shows available capabilities
- Disappears after first message (not repetitive)

### Message Bubbles with Actions
```
┌──────────────────────────────────────┐
│ 🤖 AI Assistant                      │
│ OTD dropped to 85% in April due to    │
│ increased WO ageing (2.1→2.7 days).   │
│                                       │
│ [View Alerts]  [Open Q1 Report]      │
└──────────────────────────────────────┘
```

**Rationale:**
- Every response has a "what next?" action
- Buttons navigate directly (no manual steps)
- Color (blue) consistent with primary button style

## Accessibility

### WCAG 2.1 AA Compliance

| Requirement | Implementation |
|-------------|-----------------|
| **Color Contrast** | Ratio ≥4.5:1 for text, ≥3:1 for graphics |
| **Icon + Label** | Never icon-only; always paired with text |
| **Keyboard Nav** | All interactive elements tab-accessible |
| **Form Labels** | Every input has associated `<label>` |
| **Alt Text** | Every chart/image has meaningful description |
| **Focus Indicator** | Visible outline on all focused elements |
| **Error Messages** | Specific, not just red highlighting |

### Mobile Responsiveness
- **Desktop:** Full sidebar + content
- **Tablet:** Collapsible sidebar, 2-column layout
- **Mobile:** Hamburger menu, single-column stack

## Interaction Patterns

### Loading States
```
Before:   [Calculate KPIs]
Loading:  ⏳ Calculating...
Success:  ✅ KPIs Updated (2 sec)
Error:    ❌ Failed - Retry
```

### Error Messages
```
Bad: "Error 500"
Good: "Failed to load KPIs. Check your data and try again."

Bad: "Invalid input"
Good: "Revenue must be a positive number. Example: 5000"
```

### Confirmation Flows
```
For low-risk actions:   Click button → Done
For destructive:        Click → Confirm dialog → Done
For multi-step:         Step 1 → Step 2 → Review → Confirm
```

## Performance & Visual Feedback

### First Contentful Paint
- Target: <1 second
- Mechanism: Critical CSS inline, defer non-critical JS

### Interaction Feedback
- **Hover:** Subtle background color change
- **Click:** Button depression effect (visual depth)
- **Loading:** Spinner in button, disable click
- **Success:** Toast notification (2 sec auto-dismiss)

### Skeleton Loading
- Show layout structure while data loads
- Prevents layout shift
- Reduces perceived latency

## Print/Export Design

### PDF Report
- **Orientation:** Portrait (narrower tables fit better)
- **Margins:** 1 inch (25.4mm) on all sides
- **Fonts:** Embedded (ensure PDF independence)
- **Headers:** Page number + date + "CONFIDENTIAL" if needed
- **Tables:** Page break friendly (no row spans across pages)

### Power BI Export
- **Format:** CSV (easy to import)
- **Encoding:** UTF-8 BOM for Excel compatibility
- **Headers:** Match Power BI naming conventions
- **Numbers:** No thousands separator (import as numbers, not text)

## Dark Mode Consideration

**Decision:** Not implementing dark mode (yet)

**Rationale:**
- Enterprise dashboards typically used in office lighting
- Mobile use case is monitoring, not primary work
- Can add later if user demand emerges

**If adding:**
- Use `prefers-color-scheme` CSS media query
- Maintain WCAG contrast in both modes
- Test carefully (not all colors invert well)

## Design System Governance

### Component Library Location
- `src/components/` — Reusable components
- `src/styles/globals.css` — Tailwind config + custom variables
- `docs/UI_UX_DECISIONS.md` — This file (source of truth)

### Extending Design System
1. Check if component exists in library
2. If not, add to `/src/components/`
3. Document pattern in this file
4. Request design review if it's new pattern

---

Last updated: January 12, 2026
