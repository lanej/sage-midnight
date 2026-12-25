-- Make the generated standalone colorscheme discoverable on runtimepath.
local root = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":p:h:h")
dofile(root .. "/design-system/generated/native/colors/sage-midnight.lua")
