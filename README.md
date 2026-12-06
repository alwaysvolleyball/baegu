# Baegu

Version: **v1.4.0** (Dec 2026)

Volleyball stat tracking for coaches. Single-page web app, installable on a phone (Add to Home Screen) and works offline after the first visit.

- `index.html` is the whole app. Data (team, matches) is saved in the browser on each device.
- Hosted with GitHub Pages from the `main` branch root.

## v1.4.0 (Dec 5, 2026)

- Report: Send Match shares the selected match as a small file (text, email, AirDrop); Import Match adds a file another coach sent. Imported matches show who sent them; re-importing the same match is ignored.
- ☰ menu left of the Baegu name opens the Team / Match / Report / Log tabs just below the header (tab bar no longer at the bottom) and stays open until you tap ☰ again (remembered on the device).

## v1.3.0 (Dec 5, 2026)

- New app icon: Isaac's orange volleyball on the dark rounded square.
- Fills the whole phone screen (no card frame on phones).
- Removed the mockup intro text.

## v1.2.0 (Dec 1, 2026)
- Live app is Simple mode only (`SIMPLE_ONLY` in `index.html`; the v2 beta sets it to false).
- Simple mode shows the court with the current rotation instead of video.
- Team tab: "Your team" is a dropdown of saved teams, with + Add new team.
- Our attack: Kill, In play, Freeball, Blocked, Recycle, Error; Line/Cross/Tip asked only after a Kill. Recycle keeps the ball on our side.
- Attack, block, ball handling and ref violation pickers use the in-rally layout (front OH, MB, S/OPP; back L/MB, OH, OPP/S).
- Their attack: Freeball on the first step (Advanced).
- Report: Kills by shot.

## v2 work (AI video stats)
- `tools/`: rally finder experiments (whistle detection), labeler scoring, rally list builder.
- `data/`: coach labels used to test the rally finder. `rallies/`: rally lists the app can load (Advanced, Load video > Rally list).
