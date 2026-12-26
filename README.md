# homebrew-tap

Command line tools from the Swift packages of [ThorFuchs](https://github.com/ThorFuchs), for
[Homebrew](https://brew.sh) on macOS and Linux.

| Command | What it does | From |
| --- | --- | --- |
| `jnc` | Check, query, compare and transform JSON, with JSON Schema validation | [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) |
| `lqc` | Render, validate and inspect Shopify Liquid templates | [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid) |

## Install

```sh
brew install thorfuchs/tap/jnc thorfuchs/tap/lqc
jnc help
lqc --help
```

The full name matters: Homebrew then trusts the formulae you name and not the whole tap.
You get a finished program, so Swift is not needed.

- **macOS:** 15 or later on Apple silicon. The programs are signed with a Developer ID and
  notarized by Apple.
- **Linux:** arm64 and x86_64 with glibc 2.34 or later.

`jnc` is also installed as `swift-json`, the name used in its help and in the
[documentation](https://github.com/ThorFuchs/Swift-JSON/blob/main/Documentation/CLI.md).
`lqc` is also installed as `liquid`; see its
[documentation](https://github.com/ThorFuchs/Swift-Liquid/blob/main/Documentation/CLI.md).

## Update a formula

The programs are built and released in their own repositories. After a release:

1. Set the three `url` lines and the three `sha256` lines in `Formula/NAME.rb`. The
   checksums are in the release's `SHA256SUMS`.
2. Open a pull request. It installs and tests the formula on macOS and Linux.

Problems with a program belong in its own repository, problems with installing it here.
