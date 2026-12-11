# DESIGN SYSTEM SPECIFICATION (`DESIGN.md`)
**Project:** ForgeMCP & Modern Cyber-Minimalist Web Applications  
**Version:** 1.0.0  
**Status:** Production Standard  

---

## 1. Design Philosophy & Aesthetic Identity

The design system embodies **Technical Cyber-Minimalism** and **Architectural Precision**:
- **Monolithic & Grid-Bound:** Interfaces feel engineered rather than merely drawn. Subtle geometric guidelines frame every section, creating an architect's blueprint or technical terminal feel.
- **Extreme Contrast & High Legibility:** Content stands out sharply against the canvas. Deep obsidian blacks in dark mode, balanced by a sophisticated light-grey/off-white in light mode—avoiding pure sterile `#ffffff` and avoiding muddy beige/yellow tints.
- **Tactile Micro-Details:** Precision 1px borders, subtle dot matrix patterns, glowing neon pulse indicators, terminal window bars, and high-tech badge telemetry.
- **Zero AI-Slop Discipline:** No generic gradient soup, no washed-out pastel pills, no floaty formless cards. Every card has clear containment, crisp borders, and purposeful hierarchy.

---

## 2. Typography System

### 2.1 Font Families

| Role | Font Family | Import Source / Fallback |
| :--- | :--- | :--- |
| **Primary Sans / Display** | **Cabinet Grotesk** | [Fontshare CDN](https://www.fontshare.com/fonts/cabinet-grotesk) <br>`ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` |
| **Code / Data / Monospace** | **System Monospace** | `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace` |

#### Fontshare CDN Import
```html
<link rel="preconnect" href="https://api.fontshare.com">
<link href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@800,500,700,400,900,300&display=swap" rel="stylesheet">
```
Or in CSS:
```css
@import url('https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@800,500,700,400,900,300&display=swap');
```

### 2.2 Font Weights
- `300` (Light): Secondary details, micro-captions, delicate technical labels.
- `400` (Regular): Standard body copy, descriptions, input placeholders.
- `500` (Medium): Interactive nav links, badges, table cell values, UI chips.
- `700` (Bold): Card titles, modal headers, primary button labels, section subtitles.
- `800` (Extra Bold): Main section headlines, numeric metrics, hero sub-headers.
- `900` (Black): Hero display titles, marquee impact slogans, watermark backgrounds.

### 2.3 Typographic Scale & Hierarchy

| Token / Usage | Font Size | Line Height | Tracking | Weight | Class Examples |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hero Display** | 3.5rem – 5.5rem (56px–88px) | 1.05 – 1.1 | `-0.035em` | 800/900 | `text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight` |
| **Section H1 / H2** | 2.25rem – 3.25rem (36px–52px) | 1.15 | `-0.025em` | 700/800 | `text-3xl sm:text-4xl lg:text-5xl font-bold tracking-tight` |
| **Card H3 / Modal H2** | 1.25rem – 1.75rem (20px–28px) | 1.25 | `-0.015em` | 700 | `text-xl sm:text-2xl font-bold` |
| **Feature Lead / H4** | 1.05rem – 1.25rem (17px–20px) | 1.4 | `-0.01em` | 600/700 | `text-lg sm:text-xl font-semibold` |
| **Body Large** | 1.125rem (18px) | 1.6 | normal | 400 | `text-lg leading-relaxed` |
| **Body Default** | 0.9375rem – 1.0rem (15px–16px) | 1.6 | normal | 400 | `text-base leading-relaxed` |
| **Body Small / Muted** | 0.8125rem – 0.875rem (13px–14px) | 1.5 | `+0.01em` | 400/500 | `text-sm text-gray-400` |
| **Micro Labels / Tags** | 0.6875rem – 0.75rem (11px–12px) | 1.3 | `+0.05em` | 600/700 | `text-xs uppercase tracking-wider font-semibold` |
| **Code / Terminal** | 0.8125rem – 0.875rem (13px–14px) | 1.5 | normal | 400/500 | `font-mono text-sm` |

---

## 3. Color System & Dual Theme Tokens

The system is architected around dual-theme variables with instant CSS override support.

### 3.1 Color Palette

```
+--------------------------------------------------------------------------+
| DARK THEME (Obsidian Cyber)                                             |
| Base: #02040a  |  Card: #0d1117  |  Header: #161b22  |  Text: #ffffff    |
+--------------------------------------------------------------------------+
| LIGHT THEME (Technical Greyish Off-White)                                |
| Base: #ebedf0  |  Card: #f3f4f6  |  Header: #e5e7eb  |  Text: #02040a    |
+--------------------------------------------------------------------------+
| ACCENT SYSTEM                                                            |
| Brand Blue: #2563eb  |  Glow: rgba(37,99,235,0.5)  |  Success: #10b981   |
| Purple: #8b5cf6      |  Cyan: #06b6d4             |  Warning: #f59e0b   |
+--------------------------------------------------------------------------+
```

### 3.2 Theme Semantic Variables

| Variable | Dark Theme (Default) | Light Theme (`data-theme="light"`) | Intent |
| :--- | :--- | :--- | :--- |
| `--bg-app` | `#02040a` | `#ebedf0` | Viewport backdrop, outer body canvas |
| `--bg-card` | `#0d1117` | `#f3f4f6` | Modular cards, panels, feature bento boxes |
| `--bg-header` | `#161b22` | `#e5e7eb` | Window headers, terminal top-bars, table heads |
| `--text-primary` | `#ffffff` / `#ededed` | `#02040a` | High-impact headings, primary text |
| `--text-secondary` | `#a1a1aa` / `#9ca3af` | `#374151` / `#4b5563` | Paragraphs, explanatory copy, metadata |
| `--border-subtle` | `rgba(255, 255, 255, 0.08)` | `rgba(0, 0, 0, 0.08)` | Internal card dividers, table borders |
| `--border-strong` | `rgba(255, 255, 255, 0.20)` | `rgba(0, 0, 0, 0.15)` | Global margin guidelines, section borders |
| `--color-accent` | `#2563eb` | `#2563eb` | Brand blue action points, link hovers |
| `--color-glow` | `rgba(37, 99, 235, 0.5)` | `rgba(37, 99, 235, 0.35)` | Neon trace lines, active halos, node pulses |

---

## 4. Spacing, Margin Guidelines & Layout Geometry

### 4.1 Architectural Margin Grid Lines
One of the signature characteristics is the continuous vertical margin boundary lines that span the entire page:
- **Left Margin Rule:** Fixed/absolute line at `left-4 sm:left-6 lg:left-8` (`w-px bg-white/20`).
- **Right Margin Rule:** Fixed/absolute line at `right-4 sm:right-6 lg:right-8` (`w-px bg-white/20`).
- **Central Max-Width Container Grid:** `max-w-7xl border-x border-white/20` (`hidden xl:block`).

### 4.2 Safe Content Padding Rule
To prevent text or UI controls from touching or colliding with the margin lines across mobile and desktop:
- Every container MUST enforce inner horizontal padding:
  - Mobile (`< 640px`): `px-5` or `px-6` (giving minimum 16px–24px clear margin from line to glyph).
  - Tablet (`640px – 1024px`): `px-8`.
  - Desktop (`> 1024px`): `px-10` or `px-12`.
- Standard section container wrapper:
  ```html
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24">
    <!-- content -->
  </div>
  ```

### 4.3 Vertical Rhythm
- Section separation: `py-16 sm:py-24 lg:py-32` combined with `border-b border-white/20`.
- Card internal padding: `p-5 sm:p-6 lg:p-8`.
- Element gaps:
  - Micro gap (badges, tags, small items): `gap-2` (8px).
  - Component gap (button groups, input clusters): `gap-3` to `gap-4` (12px–16px).
  - Grid card gaps: `gap-6` to `gap-8` (24px–32px).

---

## 5. Component Design Patterns

### 5.1 Buttons

#### A. Primary Action (High-Contrast Inverted)
- **Dark Mode:** White fill with deep black text (`bg-white text-black hover:bg-gray-200 active:scale-95`).
- **Light Mode:** Deep black fill with crisp white text (`bg-[#02040a] text-white hover:bg-gray-800`).
- **Shape:** Softened modern rectangular geometry (`rounded-lg` or `rounded-md`), never circular pill capsules.
- **Typography:** `font-semibold text-sm tracking-tight`.

#### B. Brand Accent (Electric Blue)
- **Styling:** `bg-blue-600 hover:bg-blue-500 text-white font-medium shadow-lg shadow-blue-500/25 transition-all`.
- **Use Case:** Primary conversions, "Install Server", "Deploy Agent", "Get Started".

#### C. Ghost / Technical Outline
- **Styling:** `border border-white/20 hover:border-white/40 bg-white/5 hover:bg-white/10 text-white transition-all`.
- **Use Case:** Secondary CTAs, "View Docs", "Copy Command", "Explore Protocol".

### 5.2 Terminal & Code Command Block
- **Container:** Dark slate `#0d1117` (`#f3f4f6` in light mode) with `rounded-xl border border-white/15 overflow-hidden`.
- **Header:** `#161b22` bar containing:
  - 3 macOS window dots (Red: `#ef4444`, Yellow: `#f59e0b`, Green: `#10b981`).
  - Centered file/tool breadcrumb (e.g. `bash - forge install github/mcp-server`).
  - Quick action copy button with confirmation tooltip.
- **Content:** Monospace text with command prompt `$` in electric blue, glowing cursor block, and clean output formatting.

### 5.3 Bento Grid & Feature Cards
- **Card Background:** `bg-[#0d1117]/80 backdrop-blur-sm border border-white/10 hover:border-blue-500/50`.
- **Hover Micro-interaction:** Transition border illumination `transition-all duration-300` and subtle `shadow-lg shadow-blue-950/20`.
- **Card Header:** Categorical badge (`text-xs font-mono uppercase text-blue-400 bg-blue-500/10 px-2 py-1 rounded`).
- **Card Title:** `text-xl font-bold tracking-tight text-white mb-2`.
- **Card Body:** `text-sm text-gray-400 leading-relaxed`.

### 5.4 Live Telemetry & Network Visualizer
- **Nodes:** Geometric circular tags with `border border-blue-500/40 bg-blue-950/40 backdrop-blur`.
- **Active Pulse:** Green or Blue dot with CSS ping animation (`animate-ping`).
- **Connecting Traces:** Curved SVG lines (`stroke-blue-500/30 stroke-dasharray`) with gradient stroke fades.

### 5.5 Theme Toggle Button (Footer / Navigation)
- High-contrast, unambiguous button with active state indicator:
  - Icon: Lucide `Sun` (when in dark mode) or `Moon` (when in light mode).
  - Caption: Explicit label showing "Theme: Dark / Light (Switch)".
  - Feedback: Instant CSS transition across all borders, cards, and canvas tokens.

---

## 6. Motion & Visual Effects

### 6.1 Infinite Marquee Ribbon
```css
@keyframes marquee {
  0% { transform: translateX(0%); }
  100% { transform: translateX(-50%); }
}

.animate-marquee {
  animation: marquee 30s linear infinite;
  display: flex;
  width: max-content;
}
.animate-marquee:hover {
  animation-play-state: paused;
}
```

### 6.2 Glowing Vertical Trace Line (`.glow-line`)
```css
.glow-line {
  position: relative;
}
.glow-line::after {
  content: '';
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 1px;
  height: 100%;
  background: linear-gradient(180deg, transparent, #2563eb, transparent);
  box-shadow: 0 0 20px 2px #2563eb;
}
```

### 6.3 Text Gradient Clip
```css
.text-gradient {
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-image: linear-gradient(90deg, #ffffff, #a1a1aa);
}
html[data-theme="light"] .text-gradient {
  background-image: linear-gradient(90deg, #02040a, #4b5563) !important;
}
```

### 6.4 Intersection Observer Scroll Reveals (`<ScrollReveal>`)
Sections and cards animate in smoothly with an Apple-grade fluid curve (`cubic-bezier(0.16, 1, 0.3, 1)`):
- **Trigger Strategy:** Native `IntersectionObserver` with `rootMargin: '0px 0px -40px 0px'` and `threshold: 0.05 – 0.1` so elements begin gliding in right as they cross into view.
- **Micro-Delays:** Staggered cascading reveals (e.g. `delay={0}`, `delay={120}`, `delay={240}`) across bento cards, terminal visualizers, and metric counters.
- **GPU Layer Cleanup:** Transforms and filters are cleared upon completion (`style = { opacity: 1 }`) to preserve CSS `position: sticky` and crisp subpixel font rendering.
- **Accessibility:** Honors `prefers-reduced-motion: reduce` by bypassing delays and transforms.

---

## 7. Responsive Breakpoint Matrix

| Breakpoint | Width | Grid Columns | Padding Token | Guideline Spacing |
| :--- | :--- | :--- | :--- | :--- |
| **Mobile (Default)** | `< 640px` | 1 Column | `px-4` – `px-6` | 16px from edge |
| **Tablet (`sm`)** | `640px – 768px` | 2 Columns | `px-6` | 24px from edge |
| **Laptop (`md` / `lg`)** | `768px – 1024px` | 2 – 3 Columns | `px-8` | 32px from edge |
| **Desktop (`xl`)** | `1024px – 1280px` | 3 – 4 Columns | `px-8` | Outer container + margin rules |
| **Ultra-wide (`2xl`)** | `> 1280px` | Max width bounded | Centered max-w-7xl | Pinned side rails |

---

## 8. Quick Implementation Boilerplate

### 8.1 Tailwind Config / Theme Declaration
```css
@import url('https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@800,500,700,400,900,300&display=swap');
@import "tailwindcss";

@theme {
  --font-sans: "Cabinet Grotesk", ui-sans-serif, system-ui, sans-serif;
  --font-display: "Cabinet Grotesk", ui-sans-serif, system-ui, sans-serif;
  --color-lc-dark: #02040a;
  --color-lc-light: #f8f9fa;
  --color-lc-blue: #2563eb;
  --color-lc-blue-glow: rgba(37, 99, 235, 0.5);
}

:root {
  --bg-app: #02040a;
  --bg-card: #0d1117;
  --bg-header: #161b22;
  --text-primary: #ffffff;
  --text-secondary: #a1a1aa;
}

html[data-theme="light"] {
  --bg-app: #ebedf0;
  --bg-card: #f3f4f6;
  --bg-header: #e5e7eb;
  --text-primary: #02040a;
  --text-secondary: #374151;
}
```

### 8.2 React Theme Handler
```tsx
import React, { useState, useEffect } from 'react';

export function useTheme() {
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('theme');
      if (saved === 'light' || saved === 'dark') return saved;
    }
    return 'dark';
  });

  useEffect(() => {
    const root = document.documentElement;
    root.setAttribute('data-theme', theme);
    if (theme === 'light') {
      root.classList.add('light');
      root.classList.remove('dark');
    } else {
      root.classList.add('dark');
      root.classList.remove('light');
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme(prev => prev === 'light' ? 'dark' : 'light');

  return { theme, toggleTheme };
}
```

---
*Created for ForgeMCP. Universal standard applicable to any modern technical web application.*
