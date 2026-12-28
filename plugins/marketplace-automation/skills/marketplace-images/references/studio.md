# Studio procedure

## Photograph the item as supplied

Inspect the oriented original at full size. Note which edges, cutouts, feet, thin wires, transparent parts, printed markings, screens and damaged areas must survive the edit. Distinguish missing parts from background gaps. For a stack or kit, count items before and after. Do not add parts from other angles or manufacturer pictures.

Pick one quiet setting for the set. A neutral seamless sweep works for loose components. A desk suits a laptop, a bench suits a tool, and a clean treatment room with a matching stone counter suits a cosmetic device and handpieces. Match the light already falling on the unit. Use close framing for close-ups and preserve the original camera angle. Keep other inventory, people, distracting props, claims, graphics and private details out.

### Empty background prompt

Adapt measurements and direction to the original. Generate only the clean plate. Do not include the product or upload labels as scene references.

```text
Create a photorealistic empty professional product photography setting for a [category]. Show a [surface and background] from [camera elevation and perspective]. Match a broad diffused key light from [direction], soft fill and [neutral palette]. Leave [placement and proportion] clear for a separately composited object. Realistic surface texture, subtle falloff and clean separation. No product, stand, props, accessories, people, text, watermarks, logos, artificial reflections or pre-drawn object shadow.
```

Reuse a plate where the perspective fits. Prepare an opaque RGB canvas at least as large as the oriented original. Adjust the plate to the photo. Keep the product at native size. Put soft directional contact shadows only on the plate at actual contact points. Avoid floating feet or shadows on air gaps.

### Local cleanup prompt

Use the source as the edit target and specify each affected area. Use the host image tool to produce a candidate. Transfer only aligned, approved regions through a tight mask with the authorized compositor. Reject misregistration. Never accept an entire synthesized product as a replacement.

```text
Edit only [specific specks or reflected light at precise locations]. Remove loose dust from [surface] and soften [disruptive highlight] while keeping realistic material sheen, texture and nearby lighting. Keep the same unit, count, angle, color, frame, exposure, screen state and background. Preserve marks of use including [observed wear], scratches, cracks, chips, stains, seams, labels, fine print, QR codes and barcodes. Do not repaint surfaces, replace missing details, change functionality or make this look like a new item.
```

Delete irrelevant clauses. Compare other supplied angles if a speck could be a chip, corrosion, a dead pixel or a scratch. Leave ambiguity visible. If glare hides a label or defect, never infer the underlying detail. Use a clearer supplied view as evidence or flag a reshoot. Preserve normal gloss and texture. Blur only serial suffix text on a private copy, never the entire sticker. Inspect every visible occurrence including boxes, screens and reflected labels. Never invent a legible prefix or modify adjacent codes.

## Composite and verify

Use the host's authorized masking tools to trace the entire foreground on an oriented, source-sized grayscale PNG. Use 255 for solid product and included items, 0 for background including genuine holes, and fractional values only at true boundaries. Keep all printing, wear and product interiors solid. Keep the silhouette independent of retouch regions. Check the mask overlay at native size. A missing cable can pass a pixel comparison.

Use the bundled helper with the [plugin runtime](../../../references/tools.md) or a Python environment containing Pillow and pillow-heif. Use the preserved source from the resolved product root for chat attachments. Resolve the script relative to this skill, and supply absolute internal file paths. It cannot generate a mask, retouch, redact or assess visual quality.

```powershell
python scripts/composite-masked.py source.jpg silhouette.png plate.png first.png --x 0 --y 0
python scripts/composite-masked.py source.jpg silhouette.png plate.png final.png --x 0 --y 0 --verify-only --exceptions allowed.png
```

The first command combines the original with the plate and refuses overwrites. Use integer placement offsets. For retouches or privacy, create a separate binary grayscale PNG in **source** coordinates before the change. White marks only approved small regions within the solid subject, black protects everything else. Apply the edits to a separate lossless opaque RGB PNG using that region mask. Verify the actual final against the original with the same offsets and silhouette. Omit `--exceptions` if nothing was excluded. For a localized-only edit, protect the complete original frame using an all-white source-sized mask, zero offsets, and the original as the background argument.

```powershell
python scripts/composite-masked.py source.jpg white.png source.jpg local.png --verify-only --localized --exceptions allowed.png
```

Require positive protected coverage and zero changed protected pixels. Never shrink the protected region to accommodate drift. Check exceptions visually against the intended changes and record their size. Check outlines, vents, thin cords, translucent edges, contact shadows, lens reflections, exact text and code patterns at full resolution. Inspect the thumbnail crop for a usable main photo. Correct a specific failure and recheck from the original. Keep unresolved files out of uploads. A verified master and a platform's re-encoded preview are separate checks.
