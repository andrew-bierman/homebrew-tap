# homebrew-tap

Homebrew formulae and casks for andrew-bierman projects.

```sh
brew tap andrew-bierman/tap
brew install --cask andrew-bierman/tap/lambe
```

| Name | Kind | Install | What it is |
| --- | --- | --- | --- |
| `lambe` | cask | `brew install --cask andrew-bierman/tap/lambe` | Symphony-style supervisor for coding agents ([andrew-bierman/lambe](https://github.com/andrew-bierman/lambe)). Updated by its release workflow. |
| `fantasma` | cask | `brew install --cask andrew-bierman/tap/fantasma` | Synced from the latest signed Fantasma GitHub release by an hourly GitHub Actions workflow. |
| `abacus` | formula | `brew install andrew-bierman/tap/abacus` | TUI/CLI cockpit for coding agents, tasks, leases, queues and board ([andrew-bierman/abacus](https://github.com/andrew-bierman/abacus)). Signed, notarized macOS and Linux archives. |
| `abacus-app` | cask | `brew install --cask andrew-bierman/tap/abacus-app` | The native Mac app (Apple silicon and Intel from 0.19.0, Apple silicon only before), from the signed, notarized disk image of the latest [abacus](https://github.com/andrew-bierman/abacus) release. The cask appears here once a release carries the image; an hourly workflow keeps it current. |
| `teja` | formula | `brew install andrew-bierman/tap/teja` | Dynamic macOS window tiler built on Hammerspoon and SwiftUI ([andrew-bierman/teja](https://github.com/andrew-bierman/teja)). Synced from the latest GitHub release by an hourly GitHub Actions workflow. |
| `rex-tui` | formula | `brew install andrew-bierman/tap/rex-tui` | Ratatui terminal workspace client for Rex ([andrew-bierman/rex-tui](https://github.com/andrew-bierman/rex-tui)). macOS and Linux archives, synced from the latest GitHub release by an hourly GitHub Actions workflow. |
| `rex-chat` | cask | `brew install --cask andrew-bierman/tap/rex-chat` | Native macOS chat app (`Rat.app`) for coding agents running in Rex ([andrew-bierman/rex-chat](https://github.com/andrew-bierman/rex-chat)). Signed, notarized Apple silicon archive, synced from the latest GitHub release by an hourly GitHub Actions workflow. |

## Adding a package

See [docs/adding-a-package.md](docs/adding-a-package.md) for starter templates, the shared sync helper library (`scripts/tap_sync_common.py`), offline test conventions, and workflow setup.
