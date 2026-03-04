# Pipeline Test Prompt

Use this prompt to validate the full pipeline is working correctly.
Copy and paste into your IDE's AI chat after setup is complete.

---

## Test Prompt — SaaS Fintech Dashboard

```
/ui-ux-pro-max Build a SaaS analytics dashboard for a fintech platform.

Requirements:
- Dark mode
- Glassmorphism card style
- Real-time data visualizations (line charts, pie charts, stat cards)
- Navigation sidebar with icons
- User profile section in header
- Responsive layout (mobile + desktop)
- Stack: Next.js + Tailwind CSS + shadcn/ui
```

---

## What Good Output Looks Like

The pipeline should produce:

- [ ] A complete design system selected (dark palette, glassmorphism style)
- [ ] Font pairing chosen (e.g. Inter / JetBrains Mono for fintech)
- [ ] Anti-patterns excluded (no neon gradients, no harsh animations)
- [ ] Real components pulled from 21st.dev (sidebar, charts, cards)
- [ ] Production-ready React/Next.js code — not placeholder content
- [ ] Proper Tailwind classes — not inline styles
- [ ] Accessibility considered (contrast ratios, focus states)

---

## Quick Test (Simpler)

If you want a faster validation first:

```
/ui-ux-pro-max Build a simple landing page for a SaaS product. Light mode. Modern minimal style. Next.js + Tailwind.
```

---

## Expected Time to Output

Full pipeline: ~60–90 seconds
Simple prompt: ~30–45 seconds
