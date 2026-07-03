if vim.g.loaded_dic_nvim then
  return
end
vim.g.loaded_dic_nvim = true

vim.api.nvim_create_user_command("Dic", function(opts)
  require("dic").lookup(opts.args ~= "" and opts.args or nil)
end, { nargs = "?", desc = "Look up a word with dic (defaults to word under cursor)" })
