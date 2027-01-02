# btry

`try` in [Blood](https://github.com/anomalyco/blood): one place for all your experiments, with a
fuzzy selector to find them again. It follows [nbbaier/try-cli](https://github.com/nbbaier/try-cli),
a fork of [tobi/try-cli](https://github.com/tobi/try-cli) that added `try fork`, and takes newer
ideas from [tobi/try](https://github.com/tobi/try).

## Install

This needs Blood 0.0.26.

```
./install.sh            # builds btry and puts it in ~/.local/bin
```

The program is called `btry`, so it doesn't replace a `try` you have. The shell function that it
defines is called `try`. To test it, run this in one shell; to keep it, put it in your shell's config:

```
eval "$(~/.local/bin/btry init)"      # bash, zsh
~/.local/bin/btry init | source       # fish
```

Whichever `try` is defined last wins, and a new shell without that line has your old one again.

Tries are in `~/src/tries`. Set `TRY_PATH` for another place, or fix one with `btry init ~/my/tries`.

## Use

| Command | What it does |
| --- | --- |
| `try [query]` | Choose a try, or create one |
| `try -` | Go back to the try you used before |
| `try go <query>` | Go to the best match |
| `try new <name>` | Create a try |
| `try list [query]` | Print names, best first; takes `--paths`, `--print0` and `--limit <n>` |
| `try path [query]` | Print the path of the best match |
| `try rename <try> <name>` | Rename a try; its date stays |
| `try remove <try>` | Delete a try, after you type `YES` |
| `try promote <try> [place]` | Move a try to your projects, and leave a link |
| `try <url> [name]` | Clone a repository, or a GitHub pull request, into a new try |
| `try fork [query]` | Copy a try, without what its `.gitignore` leaves out; `--preserve-history` keeps the commits |
| `try . <name>` | Add a worktree of this repository |
| `try <./path> [name]` | Add a worktree of another one |

`go` and `path` take the first match that the selector would show. `rename`, `remove` and `promote` want
the name of a try, with or without its date, and never guess. To search for a word that is a command, put
`cd` before it: `try cd new`.

The selector opens below the prompt and goes away when you're done. The date of a try has a column of its
own, and typing still searches it.

```
 try / his                                                       2 of 7
────────────────────────────────────────────────────────────────────────
 ›   history                                       2026-10-02    1h ago
     hemostatic-site                               2026-12-31   17h ago
   + his                                           2027-01-02       new
────────────────────────────────────────────────────────────────────────
 enter open   esc cancel   ^T create   ^R rename   ^P promote
```

`^R` renames, `^D` marks for deletion (Enter then asks for a `YES`), `^T` creates a try with the typed
name, and `^P` promotes a try. That moves it to your projects and leaves a link in its place, marked `↗`.
Projects are next to the tries, or in `TRY_PROJECTS`.

`try --help` has the rest.

## Differences from nbbaier/try-cli

The selector is new, and so are the commands from `-` to `promote` above, most of them after
[tobi/try-blood](https://github.com/tobi/try-blood). Also new, after tobi/try: promoting (it calls that
graduating), pull requests, worktrees of other repositories, addresses such as
`ssh://host:port/…`, free names when one is taken, checks on new names, and tab titles in herdr and cmux.

Fixed:

- `TRY_PATH` works.
- Deleting works in fish, and doesn't leave you in another directory.
- The fish function gets whole scripts, not one line.
- Tries that are marked but filtered out are shown and deleted too.
- Forking follows all of git's rules for `.gitignore`, and keeps links within the try as links.
- `try` reports failure to the shell.

A clone or worktree whose name is taken gets a number. Left out of tobi/try: `try install` and PowerShell.

## Test

```
blood test btry              # from the top of the repository
btry/tests/commands.py       # the commands, in bash, zsh and fish; build first
```

tobi/try's suite (`spec/tests/runner.sh /path/to/btry` in that repository) has 399 checks. 349 pass once its
keys are changed to the ones here (`^P` promotes, and only the arrows move). Of the others, 47 look for the
old full-screen layout, one for the word "Graduated", and two for the exact quoting of the tab titles.

## License

MIT, like the original, which is by Tobi Lütke.
