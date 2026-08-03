---
name: Kinetic High-Performance
colors:
  surface: '#141408'
  surface-dim: '#141408'
  surface-bright: '#3a3a2b'
  surface-container-lowest: '#0f0f04'
  surface-container-low: '#1c1c0f'
  surface-container: '#202013'
  surface-container-high: '#2b2b1d'
  surface-container-highest: '#363627'
  on-surface: '#e6e3ce'
  on-surface-variant: '#cac8aa'
  inverse-surface: '#e6e3ce'
  inverse-on-surface: '#313123'
  outline: '#939277'
  outline-variant: '#484831'
  surface-tint: '#cbce00'
  primary: '#ffffff'
  on-primary: '#323200'
  primary-container: '#e8eb00'
  on-primary-container: '#676800'
  inverse-primary: '#616200'
  secondary: '#c8c6c6'
  on-secondary: '#303030'
  secondary-container: '#494949'
  on-secondary-container: '#b9b8b8'
  tertiary: '#ffffff'
  on-tertiary: '#003546'
  tertiary-container: '#bee9ff'
  on-tertiary-container: '#406a7c'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e8eb00'
  primary-fixed-dim: '#cbce00'
  on-primary-fixed: '#1c1d00'
  on-primary-fixed-variant: '#494a00'
  secondary-fixed: '#e4e2e2'
  secondary-fixed-dim: '#c8c6c6'
  on-secondary-fixed: '#1b1c1c'
  on-secondary-fixed-variant: '#474747'
  tertiary-fixed: '#bee9ff'
  tertiary-fixed-dim: '#a2cde2'
  on-tertiary-fixed: '#001f2a'
  on-tertiary-fixed-variant: '#204c5e'
  background: '#141408'
  on-background: '#e6e3ce'
  surface-variant: '#363627'
typography:
  headline-xl:
    fontFamily: Montserrat
    fontSize: 48px
    fontWeight: '800'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Montserrat
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Montserrat
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
  headline-md:
    fontFamily: Montserrat
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-sm:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-bold:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.05em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 4px
  xs: 8px
  sm: 16px
  md: 24px
  lg: 40px
  xl: 64px
  gutter: 24px
  container-max: 1440px
---

## Brand & Style
The design system is engineered for high-intensity environments where efficiency and motivation intersect. It targets gym owners and performance coaches who require a high-density data interface that remains visually stimulating.

The style is **Corporate / Modern** infused with **High-Contrast / Bold** accents. It leverages a dark-mode foundation to reduce eye strain in dimly lit gym environments while using aggressive accent colors to highlight critical calls to action and performance metrics. The aesthetic is "Technical-Athletic"—utilizing clean lines, purposeful whitespace, and a rhythmic use of color to drive user focus toward growth and activity.

## Colors
The palette is rooted in a "Deep Charcoal" ecosystem to create a premium, high-performance feel, now refined with a cleaner, more technical secondary palette.

- **Primary (Vivid Sulphur):** Reserved for primary actions, success states, and progress indicators. It provides maximum contrast against the dark background.
- **Secondary (Steel Grey):** Used for secondary CTAs, utility actions, and structural balance, moving away from aggressive energy toward a more technical execution.
- **Tertiary (Sky Blue):** A bright, cool accent used for informational highlights and data visualization contrast.
- **Neutral/Background:** The base is dark charcoal. Surface elements (cards, headers) use elevated tonal layers to create subtle depth. 
- **Functional Colors:** High-visibility Red and Green are used strictly for status indicators (Active vs. Overdue) to ensure administrative clarity at a glance.

## Typography
The typography system prioritizes authority and legibility. 

- **Headlines:** Montserrat is used in heavy weights (700-800) with slight negative letter-spacing to evoke the bold, impactful feel of athletic branding.
- **Body:** Inter provides a systematic, neutral counterpoint. It ensures that dense member lists and schedule tables remain readable.
- **Labels:** Small caps with increased letter spacing are used for metadata and category headers to provide a clear structural hierarchy without occupying significant vertical space.

## Layout & Spacing
The design system utilizes a **Fluid Grid** with a 12-column structure for desktop and a 4-column structure for mobile. 

- **Rhythm:** An 8px linear scale is the foundation for all padding and margins. 
- **Density:** Dashboards use a "Compact-Large" approach—generous margins (24px) around the main container, but tight internal spacing within data tables and list items (12-16px) to maximize information density.
- **Adaptation:** On mobile, margins reduce to 16px. Cards typically transition from multi-column layouts to full-width stacked components.

## Elevation & Depth
In this dark-themed environment, depth is communicated through **Tonal Layers** rather than heavy shadows.

- **Level 0 (Base):** The primary background.
- **Level 1 (Surface):** Used for cards, navigation bars, and input fields.
- **Level 2 (Overlay):** Used for hover states and modal backgrounds.
- **Shadows:** Only used on Level 2 elements. Shadows are sharp and dark (`rgba(0,0,0,0.4)`), with a 12px blur and 4px offset to provide a "lifted" effect without breaking the clean, modern aesthetic.

## Shapes
The shape language is "Substantial." 

A `roundedness` value of `2` (0.5rem / 8px base) is applied to standard buttons and inputs. However, core container elements like **Cards** and **Large Buttons** should utilize the `rounded-xl` token (1.5rem / 24px) to create a friendly yet modern "high-performance" silhouette that feels contemporary. This contrast between smaller sharp-ish internal elements and large rounded containers creates a distinctive architectural look.

## Components
- **Buttons:** Primary buttons use the Vivid Sulphur background with black text for maximum impact. Secondary buttons use the Steel Grey tone for a more professional, understated appearance. They feature a subtle scale-down effect on press (0.98).
- **Cards:** Use a tonal shift to define edges against the dark background. Headers within cards should have a distinct background-fill to separate content.
- **Status Indicators:** Represented as "Pills." Active status uses a low-opacity green background with high-opacity green text. Overdue status uses Red.
- **Input Fields:** Dark fills with a 2px bottom border that glows in Vivid Sulphur when focused.
- **Lists:** Member and class lists use zebra-striping with a very subtle variance in charcoal tones to maintain horizontal scanning.
- **Progress Bars:** High-contrast tracks. The "filled" portion should use a gradient from Sky Blue to Vivid Sulphur to signify intensity and movement.