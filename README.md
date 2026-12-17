# Baegu

Version: **v1.4.2** (Dec 2026)

Volleyball stat tracking for coaches. Single-page web app, installable on a phone (Add to Home Screen) and works offline after the first visit.

- `index.html` is the whole app. Data (team, matches) is saved in the browser on each device.
- Hosted with GitHub Pages from the `main` branch root.

## v1.4.2 (Dec 13, 2026, live Dec 14)

- Simple pad: Serve and Pass are one button. It shows Serve (with the server's number) when we are about to serve, and Pass the rest of the time. Block moved up beside them.
- Default team updated from Isaac's saved team: full names (#1 Dalilah Carlsonsosa, #2 Olivia Severson, #8 Juliette Lafleur), #11 is now Pearl Monds, opponent "Opp", libero #13.
- Simple pad: Unforced error button (pick the player, point to them); Report shows UE per player and in the Error breakdown.

- Team tab: Libero spot under the starting six (pick which libero plays, or none).
- Team tab: save several starting sixes per team (dropdown, each with a name and libero); the selected one is used for new matches. The set lineup check can load any saved starting six.
- Match: Timeout button next to Replay and Sub, counter shows us:them for the set; tap it, then the team that called it (2 per team per set).
- Report: players listed by jersey number; table headers shortened to S, SE, AE, BD, BK and Eff column removed; Serve errors column and headline; team Hitting eff and Pass avg headlines; Timeouts with the score they were called at; Passing breakdown (0–3 counts, per player) above the Error breakdown.

## v1.4.1 (Dec 12, 2026)

- Team tab: editable "Your team name"; team names up to 40 characters, player names up to 30.
- Default team is now Cougar 2027 (14 players, starters #1, #7, #3, #11, #8, #4).
- Court view shows only our half (opponent half removed) when no video is loaded.
- Attack results reordered: Kill, Error, Blocked / Freeball, Opp. Dug (was In play), Recycle.
- A match in progress is kept on the device: leaving the app or reloading resumes it instead of ending it.
- Report: Delete this match (two taps) for past matches.
- Simple mode: attack result shows only Kill, Error, Blocked (Freeball, Opp. Dug, Recycle stay in Advanced).
- Libero never plays front row or serves: when the libero's spot rotates to the front (or to serve), the other middle comes back in.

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
