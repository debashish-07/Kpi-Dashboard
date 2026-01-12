# 🎨 Enterprise Color Palette - Quick Reference

## Primary Brand
```
Deep Slate Blue: #1E3A8A
RGB: (30, 58, 138)
Usage: Sidebar active, primary buttons, links, accents
```

## Backgrounds
```
App BG:     #F8FAFC (Very light gray)
Card BG:    #FFFFFF (White)
Hover:      #F1F5F9 (Light gray)
Sidebar:    #0F172A (Dark slate)
```

## Status Colors (MUTED)
```
Success:    #16A34A (Soft Green)
Warning:    #F59E0B (Amber)
Critical:   #DC2626 (Red)
Neutral:    #64748B (Gray)
```

## Text
```
Primary:    #0F172A (Main text)
Secondary:  #475569 (Descriptions)
Tertiary:   #64748B (Muted)
Sidebar:    #E5E7EB (Light on dark)
```

## Borders
```
Light:      #E2E8F0
Medium:     #CBD5E1
```

---

## CSS Classes

### Cards
```html
<div class="card">...</div>
```

### Buttons
```html
<button class="btn btn-primary">Primary</button>
<button class="btn btn-secondary">Secondary</button>
<button class="btn btn-tertiary">Tertiary</button>
```

### Status Indicator
```html
<span class="status-indicator status-success">
  <span class="status-dot"></span>
  Healthy
</span>
```

### AI Insight
```html
<div class="ai-insight">
  <span class="ai-insight-label">AI Insight</span>
  Your insight text here...
</div>
```

### Data Table
```html
<table class="data-table">
  <thead>...</thead>
  <tbody>...</tbody>
</table>
```

---

## Tailwind Classes Available

```
text-primary-900    → Deep slate blue
text-status-success → Soft green
text-status-warning → Amber
text-status-critical → Red
text-status-neutral → Gray

bg-primary-900     → Deep slate blue background
bg-status-success  → Soft green background
shadow-card        → Professional card shadow
shadow-hover       → Hover shadow
```

---

## Key Rules

✅ **Color only indicators, not entire cards**
✅ **One primary button per section**
✅ **Always use classes from App.css**
✅ **No inline color values**
✅ **Generous white space**
✅ **Professional, calm aesthetic**

---

**Last Updated:** January 9, 2026
**Design System Version:** 1.0
