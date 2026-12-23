# ARC-16 rehearsal outputs (development, not evidence)

What the registered scripts printed on the two rehearsals described in section 7 of `../PREREG.md`. Seeds 1611,
1620, 1640. No quantity written for this experiment is in them, and nothing here was run on the registered seeds.

| file | what it is |
|---|---|
| `score_lab.txt` | `score16.py` on the rehearsal of the lab's seven streams (the column "rehearsal" of section 5) |
| `check_lab.txt` | `check16.py` on the same run |
| `analyse_lab_log.txt` | `analyse16.py` on the same run: every adoption, drop and name, and hit rates by kind |
| `classes_lab.json` | the class table of the rehearsal's constants |
| `build_lab_log.txt` | times and held terms by stream, mode and arm (two commands: five streams, then all seven) |
| `score_blind.txt`, `analyse_blind_log.txt`, `classes_blind.json`, `build_blind_log.txt` | the same for two streams of the previous experiment's blind quantities (`../../arc15/blind`), which are development material |

The scoring script was changed during and after these runs (section 7 of the registration says how); the files
here are from the scripts as committed with them. `tool16.py` and `build16.py` are byte for byte the files the
rehearsals ran. In the build logs the output folder's path is replaced by `<out>`. The checks were not kept for
the second rehearsal: it built two streams only, which the check of completeness rejects by design.
