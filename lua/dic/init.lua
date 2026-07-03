-- dic.nvim — look up the word under the cursor with the `dic` CLI,
-- shown in a floating window.
local M = {}

M.config = {
  -- executable name or path; use a table for extra args,
  -- e.g. { "dic", "--dict", "/path/to/other.mdx" }
  cmd = "dic",
  max_width = 80,
  max_height = 0.6, -- fraction of the screen height
  border = "rounded",
  -- set to e.g. "<leader>k" to map lookup in normal + visual mode
  keymap = nil,
}

local state = { win = nil }
local augroup = vim.api.nvim_create_augroup("DicNvim", { clear = true })

local function close_float()
  vim.api.nvim_clear_autocmds({ group = augroup })
  if state.win and vim.api.nvim_win_is_valid(state.win) then
    vim.api.nvim_win_close(state.win, true)
  end
  state.win = nil
end

local function show_float(word, lines)
  close_float()

  local buf = vim.api.nvim_create_buf(false, true)
  vim.api.nvim_buf_set_lines(buf, 0, -1, false, lines)
  vim.bo[buf].modifiable = false
  vim.bo[buf].bufhidden = "wipe"

  local width = 0
  for _, line in ipairs(lines) do
    width = math.max(width, vim.fn.strdisplaywidth(line))
  end
  width = math.max(math.min(width, M.config.max_width, vim.o.columns - 4), 20)
  local height = math.max(math.min(#lines, math.floor(vim.o.lines * M.config.max_height)), 1)

  state.win = vim.api.nvim_open_win(buf, false, {
    relative = "cursor",
    row = 1,
    col = 0,
    width = width,
    height = height,
    style = "minimal",
    border = M.config.border,
    title = " " .. word .. " ",
    title_pos = "center",
  })
  vim.wo[state.win].wrap = true

  for _, key in ipairs({ "q", "<Esc>" }) do
    vim.keymap.set("n", key, close_float, { buffer = buf, nowait = true })
  end

  vim.api.nvim_create_autocmd({ "CursorMoved", "InsertEnter" }, {
    group = augroup,
    callback = function()
      -- keep the float open while the cursor is inside it (scrolling)
      if vim.api.nvim_get_current_win() ~= state.win then
        close_float()
      end
    end,
  })
end

local function word_at_cursor()
  local mode = vim.fn.mode()
  if mode == "v" or mode == "V" then
    local saved = vim.fn.getreg("v")
    vim.cmd('noautocmd normal! "vy')
    local text = vim.fn.getreg("v")
    vim.fn.setreg("v", saved)
    return vim.trim(text:gsub("%s+", " "))
  end
  return vim.fn.expand("<cword>")
end

--- Look up `word`, or the word under the cursor / visual selection if nil.
function M.lookup(word)
  -- invoking again while the float is open focuses it for scrolling
  if state.win and vim.api.nvim_win_is_valid(state.win) then
    vim.api.nvim_set_current_win(state.win)
    return
  end

  word = word or word_at_cursor()
  if not word or word == "" then
    vim.notify("dic: no word under cursor", vim.log.levels.WARN)
    return
  end

  local cmd = type(M.config.cmd) == "table" and vim.deepcopy(M.config.cmd) or { M.config.cmd }
  if vim.fn.executable(cmd[1]) ~= 1 then
    vim.notify(
      ("dic: '%s' is not executable — install the dic CLI first (see the dic-cli README)"):format(cmd[1]),
      vim.log.levels.ERROR
    )
    return
  end
  table.insert(cmd, word)

  vim.system(cmd, { text = true }, function(out)
    vim.schedule(function()
      -- not-found lookups print "did you mean" suggestions on stderr;
      -- show those in the float too
      local output = vim.trim(out.stdout or "")
      if output == "" then
        output = vim.trim(out.stderr or "")
      end
      if output == "" then
        vim.notify("dic: no definition found for '" .. word .. "'", vim.log.levels.WARN)
        return
      end
      show_float(word, vim.split(output, "\n", { trimempty = true }))
    end)
  end)
end

function M.setup(opts)
  M.config = vim.tbl_deep_extend("force", M.config, opts or {})
  if M.config.keymap then
    vim.keymap.set({ "n", "v" }, M.config.keymap, function()
      M.lookup()
    end, { desc = "Dictionary lookup (dic)" })
  end
end

return M
