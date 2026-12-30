# blood-tools

Small programs ported to the [Blood](https://github.com/anomalyco/blood) language, one folder each.

| Port | What it is | License |
| --- | --- | --- |
| [brecutils](brecutils) | GNU recutils' tools for plain-text databases (`recsel`, `recins`, …) | GPL-3.0 |
| [btry](btry) | `try`, a home for experiments with a fuzzy selector, and `fork` | MIT |

Each folder has its own README, license and `install.sh`. There is no license for the repo as a whole,
since a port often has to keep the one of the program it follows.

## Work on them

All ports share one pinned Blood version, 0.0.26, set in `workspace.blood`.

```
blood check                    # every port
blood test                     # every port
./brecutils/install.sh DIR     # build and install one
```

To add a port, make a folder with a `package.blood`, a README, its license and an `install.sh`, run
`blood pkg lock`, and give it a line in the table above. A new folder is picked up by itself.
Blood wants `grants` and `toolchain` in `workspace.blood`, not in the port's own `package.blood`.
