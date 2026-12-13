# Reaver XIII

[Light scene](light/Reaver-XIII.blend) · [Heavy scene](heavy/Reaver-XIII.blend) · [Credits and references](CREDITS.md)

![Reaver XIII in the Ready stance with Light and Heavy armor](preview.jpg)

Open either scene in Blender 5.2 to edit the character and its 34 animated takes. The takes share a timeline sampled at 60 fps. The two armor sets have different timing. Use the frame ranges below to find the corresponding take in each scene.

## Compare the armor sets

From this directory, run the following with Python 3.10+ and Blender 5.2 on your path.

```sh
python build_preview.py
```

On Windows you can supply the Blender executable directly.

```powershell
python build_preview.py --blender "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

Open `Compare.html` in a recent desktop browser. The page embeds both animations for offline playback. Keep the scene folders alongside it for the Blender download links. Generated exports and the HTML page are ignored by Git.

- Drag either pane to orbit both models. Scroll to zoom, Shift-drag to pan, and press **R** to reset.
- Select a take to loop it. Use **Space** to pause and the left and right arrow keys to step through frames.
- **Align peaks** matches cue markers across variants. **Real time** preserves each take's timing and holds the shorter take on its last frame.
- **Auto cycle** resumes the full tour. The preview uses simplified materials and locally simulated effects.

## Verify an edit

Run the build again after scene changes. Add `--audit` for joint limits and clearance checks at whole and half frames within each take. The audit uses collision proxies and excludes transitions between takes. Inspect the clothing and armor surfaces visually as well.

Use `--cached` for viewer-only changes after a successful export. The build checks the paired clip IDs, cue counts, animation buffers and stance transitions. The scene's `library` custom property supplies the clip metadata.

## Blender frame ranges

Both endpoints are included.

| Take | Clip ID | Light | Heavy |
| --- | --- | ---: | ---: |
| Ready | `idle` | 39-151 | 39-166 |
| Linked stances | `sequence` | 153-335 | 168-388 |
| Attack | `attack` | 337-397 | 390-467 |
| Jump smash | `smash` | 399-492 | 469-585 |
| Ready to brace | `brace-in` | 494-529 | 587-628 |
| Brace to ready | `brace-out` | 531-573 | 630-679 |
| Sweep | `sweep` | 575-651 | 681-781 |
| Counter | `counter` | 653-700 | 783-843 |
| Block | `block` | 702-765 | 845-928 |
| Cast | `cast` | 767-832 | 930-1011 |
| Evade | `evade` | 834-883 | 1013-1070 |
| Hit reaction | `react` | 885-939 | 1072-1145 |
| Guard break | `break` | 941-1013 | 1147-1242 |
| Defeat | `defeated` | 1015-1121 | 1244-1380 |
| Battle entrance | `entrance` | 1123-1249 | 1382-1529 |
| Advance | `advance` | 1251-1316 | 1531-1607 |
| Retreat | `retreat` | 1318-1380 | 1609-1682 |
| Sidestep left | `left` | 1382-1444 | 1684-1757 |
| Sidestep right | `right` | 1446-1508 | 1759-1832 |
| Light hit | `flinch` | 1510-1543 | 1834-1878 |
| Heavy hit | `heavy` | 1545-1632 | 1880-1999 |
| Stagger | `stagger` | 1634-1730 | 2001-2114 |
| Kneeling recovery | `rise` | 1732-1833 | 2116-2234 |
| Exhausted idle | `exhausted` | 1835-1987 | 2236-2408 |
| Wounded idle | `wounded` | 1989-2120 | 2410-2558 |
| Victory | `victory` | 2122-2270 | 2560-2734 |
| Final collapse | `collapse` | 2272-2406 | 2736-2900 |
| Defensive | `idle-defend` | 2408-2482 | 2902-2986 |
| Counter | `idle-counter` | 2484-2558 | 2988-3072 |
| Casting | `idle-casting` | 2560-2634 | 3074-3158 |
| Offensive | `idle-offensive` | 2636-2710 | 3160-3244 |
| Sweep | `idle-sweep` | 2712-2786 | 3246-3330 |
| Smash | `idle-smash` | 2788-2862 | 3332-3416 |
| Evade | `idle-evade` | 2864-2938 | 3418-3502 |
