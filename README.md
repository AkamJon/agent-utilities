# agent-utilities

The command line tools I install for AI coding agents (Claude Code, GitHub Copilot, Codex, and agent mode in VS Code), kept in one place so each of my machine setups uses the same list. These tools give agents structured, non-interactive output, let them check their own edits, and let them query data without reading all of it into their context. They're useful by hand too.

[tools.tsv](./tools.tsv) is the list. Each setup repo clones this one next to itself (`~/goldload/agent-utilities`) and does its own installing and checking; this repo only says what to install and how agents should use it.

## The list format
`tools.tsv` is `|`-separated, one row per command, with `#` comment lines:

| Column | Meaning |
| --- | --- |
| Command | the command agents run (what a PATH check looks for) |
| Category | `search`, `lint`, `data`, `scan`, `network` or `helpers` |
| Purpose | a few words on what it does |
| macOS / Windows | how to get it: `brew:<formula>`, `cask:<tap/cask>`, `winget:<Id>`, `scoop:<name>`, or `uvx:<package>` / `npx:<package>` for tools agents run on demand; `-` when there's no build for that platform; empty when not checked yet |
| Agent note | a short rule for agents, if the tool needs one |

This repo is public: keep anything employer- or customer-specific out of it, in the setup repo's own instructions.

## render.py
Plain `python3`, no packages:

```sh
python3 -I render.py readme                    # regenerate the table below
python3 -I render.py agents path/to/AGENTS.md  # regenerate the block between <!-- BEGIN/END agent-utilities --> markers
python3 -I render.py agents path/to/AGENTS.md --platform windows
python3 -I render.py commands --platform macos # installed commands, one per line, for a PATH check
```

Add `--check` to `readme` or `agents` to change nothing and exit 1 when the file is out of date.

## Adding a tool
1. Add a row to `tools.tsv` and run `python3 -I render.py readme`.
2. In each setup repo: run `render.py agents` on its AGENTS.md, add the install line to its own setup steps, and run its checks.
3. Commit here and in the setup repos.

## The tools
<!-- BEGIN tools -->
| Command | Purpose | macOS | Windows | Agent note |
| --- | --- | --- | --- | --- |
| **Search, diff, and code** | | | | |
| `rg` | fast recursive grep (ripgrep) | `brew:ripgrep` |  | prefer your built-in file read/search/edit tools; otherwise use `rg`/`fd` |
| `fd` | fast, friendlier find | `brew:fd` |  |  |
| `ast-grep` | search and rewrite code by syntax tree (also installed as `sg`) | `brew:ast-grep` |  | use it when a match depends on code structure (e.g. a call pattern across Python/TS/Go); use `rg` for plain text and for languages it has no grammar for, such as zsh |
| `sd` | simpler search and replace than sed | `brew:sd` |  |  |
| `fzf` | fuzzy finder | `brew:fzf` |  |  |
| `tree` | directory tree listing | `brew:tree` |  |  |
| `delta` | prettier git diff output (git-delta) | `brew:git-delta` |  |  |
| `difft` | syntax-aware diffs (difftastic) | `brew:difftastic` |  |  |
| `hyperfine` | command line benchmarking | `brew:hyperfine` |  |  |
| `tokei` | counts lines of code by language | `brew:tokei` |  |  |
| `shellcheck` | lints bash and sh scripts | `brew:shellcheck` |  | bash/sh only; check zsh with `zsh -n` |
| `shfmt` | formats bash and sh scripts | `brew:shfmt` |  | bash/sh only |
| **Check your own edits** | | | | |
| `ruff` | very fast Python linter and formatter | `brew:ruff` |  |  |
| `basedpyright` | Python type checker (brings its own Node.js) | `uvx:basedpyright` | `uvx:basedpyright` | run it with uvx, never from brew (the formula pulls in Homebrew's node) |
| `pyright` | Python type checker (uses your Node.js) | `uvx:pyright` | `uvx:pyright` | run it with uvx, never from brew |
| `markdownlint-cli2` | Markdown linter | `npx:markdownlint-cli2` | `npx:markdownlint-cli2` | run it with npx, never from brew |
| `actionlint` | lints GitHub Actions workflows | `brew:actionlint` |  |  |
| `yamllint` | lints any YAML, including Ansible and Kubernetes files | `brew:yamllint` |  |  |
| `tflint` | Terraform linter | `cask:terraform-linters/tap/tflint` |  |  |
| `terraform-docs` | generates Terraform module docs from variables and outputs | `brew:terraform-docs` |  |  |
| `hadolint` | Dockerfile linter | `brew:hadolint` |  |  |
| `kubeconform` | validates Kubernetes manifests against their schemas | `brew:kubeconform` |  |  |
| `golangci-lint` | Go linters | `brew:golangci-lint` |  |  |
| `gopls` | Go language server | `brew:gopls` |  |  |
| **Data** | | | | |
| `duckdb` | SQL over CSV, JSON and Parquet files in place | `brew:duckdb` |  | query big files instead of reading them into context; run `SET TimeZone='UTC'` first so timestamps show in UTC |
| `jc` | turns the output of dig, ps, netstat, ls and more into JSON | `brew:jc` |  |  |
| `mlr` | fast CSV, TSV and JSON processing (Miller) | `brew:miller` |  |  |
| `qsv` | fast CSV toolkit for very large files | `brew:qsv` |  |  |
| `pandoc` | converts between Markdown, Word, HTML and more | `brew:pandoc` |  |  |
| `pdftotext` | extracts text from PDFs (poppler, with pdfinfo and friends) | `brew:poppler` |  |  |
| **Scanners (only on the user's own code and images)** | | | | |
| `gitleaks` | finds committed secrets | `brew:gitleaks` |  | run `gitleaks git --staged` before committing; scan only your own code |
| `semgrep` | static analysis | `brew:semgrep` |  | always `--metrics=off` with an explicit `--config` (e.g. `p/default`), never --config auto |
| `trivy` | vulnerability scans of images, filesystems and infrastructure as code | `brew:trivy` |  |  |
| `grype` | vulnerability scans of images and filesystems (Anchore) | `brew:grype` |  |  |
| `syft` | software bills of materials (Anchore) | `brew:syft` |  |  |
| `osv-scanner` | checks lockfiles against osv.dev | `brew:osv-scanner` |  | sends package names and versions to osv.dev; ask first for internal-only packages |
| **Network and TLS** | | | | |
| `step` | inspect certificates and chains | `brew:step` |  | e.g. `step certificate inspect https://host` |
| `testssl.sh` | full TLS configuration test | `brew:testssl` |  | only against hosts the user has confirmed are authorized targets |
| `grpcurl` | curl for gRPC | `brew:grpcurl` |  |  |
| `websocat` | WebSocket client | `brew:websocat` |  |  |
| **Images, terminal sessions, and shell helpers** | | | | |
| `magick` | resize or crop images (ImageMagick) | `brew:imagemagick` |  | shrink screenshots before attaching them |
| `exiftool` | reads and strips image metadata | `brew:exiftool` |  | strip metadata from screenshots before sharing them |
| `tmux` | terminal sessions for interactive and long-running programs | `brew:tmux` | none | only on your own socket (`tmux -L agent ...`), never the user's sessions; kill that server when done |
| `sponge` | soak up stdin before writing a file, plus ts, vipe and more (moreutils) | `brew:moreutils` | none |  |
| `pv` | progress bars for pipes | `brew:pv` |  |  |
| `entr` | reruns a command when files change | `brew:entr` | none |  |
| `watchexec` | reruns a command when files change | `brew:watchexec` |  |  |
| `just` | per-project command runner (a justfile) | `brew:just` |  |  |
| `tldr` | short, example-first help pages (tealdeer) | `brew:tealdeer` |  | run `tldr --update` after installing; the pages are a separate download |
<!-- END tools -->

## License
[MIT](./LICENSE)
