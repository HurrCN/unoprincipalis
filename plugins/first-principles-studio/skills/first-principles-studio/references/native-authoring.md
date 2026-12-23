# Native authoring and revisions

Use the host's existing presentation engine and libraries. Do not fetch or install a new engine because a feature is described here. These are authoring rules, not a promise that every host implements every feature.

## Object mapping

- **Text:** editable text boxes with clear typography and explicit line wrapping. Preserve the source language and units.
- **Architecture and process:** native shapes and connectors, grouped into semantic components where supported. Connect nodes with directional lines. Distinguish material, data, energy and control paths. Label ambiguous links and line styles.
- **Charts:** native, editable, with embedded data when the host supports it. Use a line for time, bars for comparison and scatter for relationships. Use meaningful units, an axis baseline and honest scales, and show uncertainty where relevant. Do not fabricate data to fill a chart.
- **Tables:** native cells where practical. Align numeric columns, keep units explicit and highlight only the differences that matter.
- **Physical visuals:** approved photo or render as an image, with separate editable text, callout lines and overlays. A raster image is not editable geometry; disclose that if it matters.
- **Complex vector art:** native shapes where fidelity allows; otherwise a static embedded SVG or image with separately editable annotations. Do not call it native geometry. Keep remote links, scripts and external references out of SVGs.

## Templates and continuity

When editing a supplied presentation, preserve size, theme, masters, layouts, media, fonts, notes and unchanged pages as far as the tools allow. Inspect a representative slide before creating a layout system, and use a small number of reusable masters or helpers. New slides inherit the template; they do not imitate it with screenshots. Preserve object IDs and grouping when supported. If exact preservation is impossible, say so before presenting the result as faithful.

## Motion

Default to static slides. Add native transitions or animation only when requested or clearly necessary, and actually supported. Use motion to disclose flow steps in order, not as ornament. Repeating a base visual across adjacent slides is a safe alternative. Do not fake native animation with a video or claim Morph support without verifying it.

## Speaker notes

Notes explain mechanism, rationale, assumptions and sources. Keep narration concise. If notes are unsupported, supply a short companion file. Do not send notes to an external text-to-speech service under this skill.

## Targeted revisions

1. Identify the slides to change and the shared style they depend on.
2. Edit only those slides, unless the user asks for a global change. Work on a copy, and do not modify or delete source files without authorization.
3. Verify the changed slides and anything that depends on them: numbering, theme, chart references and cross-slide continuity.

Never rebuild a whole presentation to fix one object.
