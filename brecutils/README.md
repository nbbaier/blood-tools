# recutils-blood

The command line tools of [GNU recutils](https://www.gnu.org/software/recutils/) 1.9, ported to the
[Blood](https://github.com/anomalyco/blood) language. They work on text databases in the rec format:

```
$ cat books.rec
%rec: Book
%key: Title
%type: Year int

Title: Dune
Year: 1965

Title: Neuromancer
Year: 1984

$ recsel -t Book -e 'Year > 1970' -P Title books.rec
Neuromancer
$ recins -t Book -f Title -v Hyperion -f Year -v 1989 books.rec
```

`recsel` selects and prints, `recins`, `recdel` and `recset` change records, `recinf` lists what a
file holds, `recfix` checks, sorts and encrypts, `recfmt` fills in templates, and `csv2rec` and
`rec2csv` convert. The [GNU manual](https://www.gnu.org/software/recutils/manual/) describes them all;
each has `--help`.

This is not a GNU project. Please don't send its bugs there.

## Build

Needs Blood 0.0.26. Blood is early and changes between releases, so the version is pinned.

```
./install.sh ~/.local/bin
```

That builds one program, `recutils`, and links the nine tool names to it. `recutils recsel …` works
without links. The script refuses to replace tools that it didn't put there, such as a GNU install.
So far it has been built and run on Linux only.

## Not covered

- `mdb2rec`, the bash builtins, the C library and the Emacs mode.
- Translations: messages are in English.
- Record descriptors fetched from a URL (`%rec: Book http://…`). The integrity check reports an error
  rather than skip the rules; `--no-external` does without them. Descriptors from files work.

## Differences

Output and exit status are meant to be the same as GNU's. Where they aren't, it is because of what
looks like a bug in GNU recutils 1.9:

- **`recins` keeps a file that it can't parse.** GNU reports the syntax error, then writes the file
  with only the new record in it.
- **Comments of several lines survive.** GNU joins them into one line whenever it writes a file.
- **Encrypted values can always be read back.** GNU fails on some, 3 in 100 in a test: those whose
  checksum has a zero byte in it, and some whose length leaves no padding. The files themselves are
  fine, and this version reads them.
- `Name:é`, a letter outside ASCII right after the colon, is no syntax error.
- With several input files, record sets after an untyped one are not dropped.
- `recfix --sort` with `%size` doesn't count every record twice.
- `csv2rec` keeps a last line that has no newline at its end, and reports a quote that is never closed.
- Arithmetic and logic on real numbers in selection expressions are defined; GNU reads memory that was
  never set. "Now" is one moment for a whole run, so `Date == Date` holds for relative dates.
- `recset` with a record type that isn't there, and joins with a type that has no `%key`, give an error
  message. GNU crashes, or says that it is out of memory.
- `recfmt` exits with 1 after a syntax error, and `recinf` reports missing files on standard error.
- `recins` takes `--field`, which GNU's help mentions, as well as `--name`.
- `%auto` fields of type `uuid` get random UUIDs, not ones made from the time and network address.

## Encryption

`%confidential` fields use the scheme of GNU recutils, so that both programs can read a file. That
scheme is weak: AES-128 in CBC mode, with the password itself as the key, repeated to 16 bytes and cut
off there, and a CRC as the check. The AES here is written for this port, has no protection against
timing attacks and has not been reviewed. Don't rely on it for real secrets.

## Test

```
blood test          # the parts
tests/run.sh        # GNU recutils' own test suite, against the port
```

`tests/compare_edits.py` and `tests/compare_parsers.py` run the port next to the GNU programs on random
input, and show where they differ.

## License

GNU General Public License version 3; see [COPYING](COPYING). The port follows the source of GNU
recutils, Copyright (C) 2010-2020 Jose E. Marchesi, and so has to carry its licence. Most files are under
version 3 or later. `src/csv.blood` follows recutils' copy of libcsv, which is under version 3 only.
Changes from the original: rewritten in Blood in December 2026, with the differences listed above.
