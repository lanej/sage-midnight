# Native theme artifacts

All files in [native](../design-system/generated/native) are generated from the resolved Sage Midnight system. They are appearance data or configuration fragments. Use the application's own installation and configuration procedure.

| Application | Artifact | Use |
| --- | --- | --- |
| Kitty | `kitty.conf` | Include from kitty.conf |
| Neovim | `colors/sage-midnight.lua` | Install the repository as a plugin or copy the standalone native artifact |
| Neovim integration | `neovim.lua`, `lualine.lua` | Lua data tables for UI and statusline consumers |
| Vim / MacVim | `colors/sage-midnight.vim` | Copy into `~/.vim/colors` and select `colorscheme sage-midnight`. MacVim needs nothing else; terminal Vim needs `set termguicolors` for exact colors and otherwise uses the nearest xterm-256 colors |
| iTerm2 | `sage-midnight.itermcolors` | Import under Profiles > Colors > Color Presets, or open the file |
| Zellij | `zellij.kdl` | Place in the themes directory and select `sage-midnight` |
| Atuin | `atuin.toml` | Store as a named theme and select it |
| btop | `btop.theme` | Place in the themes directory |
| eza | `eza.yml` | Use as theme.yml in the eza configuration directory |
| fzf / Skim | `fzf.txt`, `skim.txt`, `skim-5.txt` | Pass the matching native color options (Skim 5 uses the theme string) |
| jq | `jq-colors.txt` | Read into JQ_COLORS |
| Glow | `glow.json` | Select with --style |
| bat / Delta | `sage-midnight-bat.tmTheme`, `delta.gitconfig` | Install and cache the TextMate theme with bat, include the Delta feature and select sage-midnight |
| Codex CLI | `sage-midnight.tmTheme` | Install as a custom TextMate theme |
| Claude Code | `sage-midnight.json` | Install as a custom interface theme |
| Chrome | `chrome-sage-midnight/manifest.json` | Load the containing directory as an unpacked theme |
| Mermaid | `sage-midnight.mermaid.json` | Merge the appearance configuration with the renderer's own configuration |
| Pi / Lumis | `pi.json`, `lumis.json` | Native theme JSON |
| X11 | `Xresources` | Merge these color definitions with existing X resources |
| Terminal UI | `terminal-ui.json`, `terminal-ui.lua` | Resolved roles, colors and state symbols for integrations |

The checked-in `compat/dotfiles` profile uses historical dotfiles identifiers and formatting. It deliberately keeps the existing assets compatible with the current installation and review tooling. Dotfiles maintains its shell initialization, terminal layouts, patches, tool options and native regression fixtures. The public profile can evolve independently of machine configuration.

## Neovim

The repository root contains a runtimepath entry point that loads the generated
artifact in place. Any plugin manager can install the repository; a separate
build or dotfiles checkout is unnecessary. Enable true color and select the
scheme:

```lua
vim.opt.termguicolors = true
vim.cmd.colorscheme("sage-midnight")
```

Alternatively, copy `design-system/generated/native/colors/sage-midnight.lua`
from a pinned release into `~/.config/nvim/colors/sage-midnight.lua`. That file
is standalone; the lightweight root entry point is not.

The normal background is transparent. Set your terminal background to Midnight
(`#0D1513`) for the intended contrast. Tree-sitter and LSP highlight groups are
defined by the theme, but parsers and language servers are installed separately.
