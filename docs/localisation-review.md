# Localisation review — candidate 0.4.2-beta.1

Review base: b44d0e056b009f04e6ac550a4c3f1ec94d55f5d4 (existing draft #5), independent from #7's release guard.

## Changes and limits

The existing candidate only ships English. Sensors and W/X already use translation keys; this patch adds an Arabic draft catalogue and native translation keys for static light, button, select, binary sensor, media-player and auxiliary-number names, and config-flow user types. English labels remain unchanged. Auxiliary numbers use a channel placeholder; API opcodes, unique IDs, user role values, filenames, existing option values, units and numeric scales are unchanged. The user-supplied controller nickname and media names must never be translated, and static option strings are intentionally unchanged to preserve existing automations; translating fixed options safely needs a defined compatibility strategy. Untranslated user-facing action errors, state attributes and media browse title remain separate work. Arabic strings need a native speaker review.

HA custom integrations ship finished translation files. This repo retains strings.json for the staged Core export and verifies en.json parity. Add languages individually; never translate keys, placeholders, filenames, API constants or IDs. See the [official translation reference](https://contributors.home-assistant.io/core/integrations/translations/) and [entity naming translation rule](https://contributors.home-assistant.io/core/quality-scale/entity-translations/).

## RTL and accessibility

No custom frontend is installed. Pixel brightness is standard LightEntity brightness (0–255), auxiliary output and W/X are native NumberEntity SLIDER (0–100%, and 0–65535 respectively). They should inherit HA direction, not custom CSS or reverse numeric values. Upstream [ha-slider](https://github.com/home-assistant/frontend/blob/dev/src/components/ha-slider.ts) follows document direction. This cannot prove every card works. [Upstream RTL light slider issue #52525](https://github.com/home-assistant/frontend/issues/52525) is relevant; test installed frontend versions, not dev source alone.

## Native acceptance before release

1. Isolated HA 2026.10.2 and 2026.12.2 with simulator, English and Arabic profiles at desktop and phone widths. Verify full page direction, setup/reconfigure/reauth labels, roles, validation strings, 7 entity domains, dynamic bank/output/aux placeholders, native dialogs and standard buttons. Check screen-reader name and keyboard focus.
2. With simulated outputs muted, drag brightness and number sliders visually in RTL, keyboard Home/End and arrow controls. Confirm 0, midpoint, maximum both displayed and sent to API (brightness 0/128/255; Aux 0/50/100; W/X 0/32768/65535). Confirm no reverse backend mapping and no change of program output to compensate for UI. Test light tile and more-info dialogs independently; if any frontend discrepancy remains, report against the HA version. Use explicit labels, not direction-only descriptions.
3. Verify Arabic filenames (including mixed English/Arabic), placeholders and units stay exact; reconnect, language-switch and reload; manual installation upgrade preserves saved unique IDs, entity IDs, custom names, state/action payloads and automations. New English install must retain historical default names. Validate unsupported W/X channels and disconnection behaviour; no physical cue tests in this review.
4. Run full prior candidate tests and native Marketplace frontend acceptance on exact merged release payload. Preserve existing PRs #5 and #7, review this branch separately, combine tested deltas on release candidate only, rebase/recreate review branches if their base changes, then repeat release guard against new exact tested commit. No publication/release is authorised by this review.

Offline checks here verify catalogue shape and placeholder parity and Python parsing, not native UI. No runtime or hardware claims.
