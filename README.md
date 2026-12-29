# homebrew-tap

Command line tools from the Swift packages of [ThorFuchs](https://github.com/ThorFuchs), for
[Homebrew](https://brew.sh) on macOS and Linux.

| Command | What it does | From |
| --- | --- | --- |
| `dgc` | Draw Mermaid, PlantUML and Graphviz diagrams, and turn data into charts | [Swift-Diagram-Engine](https://github.com/ThorFuchs/Swift-Diagram-Engine) |
| `jnc` | Check, query, compare and transform JSON, with JSON Schema validation | [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) |
| `lqc` | Render, validate and inspect Shopify Liquid templates | [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid) |
| `mdc` | Build HTML, EPUB, Word, OpenDocument, Typst, LaTeX and PDF from Markdown | [Swift-Markdown-Engine](https://github.com/ThorFuchs/Swift-Markdown-Engine) |
| `mtc` | Check KaTeX formulas and render them as MathML, Typst, Word, SVG, PNG or PDF | [Swift-Math-Engine](https://github.com/ThorFuchs/Swift-Math-Engine) |

Examples, commands and exit codes: [thorfuchs.github.io/homebrew-tap](https://thorfuchs.github.io/homebrew-tap/)

## Install

```sh
brew install thorfuchs/tap/dgc thorfuchs/tap/jnc thorfuchs/tap/lqc thorfuchs/tap/mdc thorfuchs/tap/mtc
dgc help
jnc help
lqc --help
mdc help
mtc help
```

The full name matters: Homebrew then trusts the formulae you name and not the whole tap.
You get a finished program, so Swift is not needed.

- **macOS:** 15 or later on Apple silicon. The programs are signed with a Developer ID and
  notarized by Apple.
- **Linux:** arm64 and x86_64 with glibc 2.34 or later.

`dgc` is also installed as `diagram-engine`. It draws on macOS only; on Linux it finds diagram types, checks diagram
documents and writes the source for an engine.
`jnc` is also installed as `swift-json`, the name used in its help and in the
[documentation](https://github.com/ThorFuchs/Swift-JSON/blob/main/Documentation/CLI.md).
`lqc` is also installed as `liquid`; see its
[documentation](https://github.com/ThorFuchs/Swift-Liquid/blob/main/Documentation/CLI.md).
`mdc` is also installed as `swift-markdown`, the name used in its help. It is a candidate for 1.0. On Linux it leaves
diagrams as source text.
`mtc` is also installed as `swift-math`, the name used in its help and in the
[documentation](https://github.com/ThorFuchs/Swift-Math-Engine/blob/main/Docs/CLI.md).

## Update a formula

The programs are built and released in their own repositories. After a release:

1. Set the three `url` lines and the three `sha256` lines in `Formula/NAME.rb`. The
   checksums are in the release's `SHA256SUMS`.
2. Open a pull request. It installs and tests the formula on macOS and Linux.

## Update the site

`Site/build.py` writes the [site](https://thorfuchs.github.io/homebrew-tap/) from the formulae and
the installed programs. Commands, exit codes and example output come from the programs, so a
new version needs no edit there. A new tool needs an entry in `Site/tools.json` and its example
files in `Site/examples/NAME`; the build stops if the entry is missing. To look at it locally:

```sh
python3 Site/build.py --output /tmp/site
python3 -m http.server --directory /tmp/site
```

A push to `main` publishes the site.

Problems with a program belong in its own repository, problems with installing it here.
