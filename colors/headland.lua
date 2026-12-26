-- Headland and Sage Midnight use the same generated theme.
local root = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":p:h:h")
dofile(root .. "/design-system/generated/native/colors/sage-midnight.lua")
vim.g.colors_name = "headland"
