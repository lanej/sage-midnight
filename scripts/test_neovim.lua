-- Exercise the plugin entry point without the author's dotfiles.
vim.opt.runtimepath:prepend(vim.fn.getcwd())
vim.opt.termguicolors = true
vim.cmd.colorscheme("sage-midnight")
assert(vim.g.colors_name == "sage-midnight")
local function color(name)
  return vim.api.nvim_get_hl(0, { name = name, link = false }).fg
end
local export = vim.json.decode(table.concat(vim.fn.readfile("design-system/generated/colors.json"), "\n"))
local function role(name)
  return tonumber(export.roles[name]:sub(2), 16)
end
assert(color("Normal") == role("text"))
assert(color("Comment") == role("syntax.comment"))
assert(color("Function") == role("syntax.function"))
assert(color("@function") == color("Function"))
assert(vim.g.terminal_color_0 == export.ansi[1])
vim.cmd.colorscheme("default")
vim.cmd.colorscheme("sage-midnight")
assert(vim.g.colors_name == "sage-midnight")
assert(color("Function") == role("syntax.function"))

vim.cmd.colorscheme("headland")
assert(vim.g.colors_name == "headland")
assert(color("Normal") == role("text"))
assert(color("Comment") == role("syntax.comment"))
assert(color("Function") == role("syntax.function"))
assert(vim.g.terminal_color_0 == export.ansi[1])
vim.cmd.colorscheme("sage-midnight")
assert(vim.g.colors_name == "sage-midnight")
assert(color("Function") == role("syntax.function"))
