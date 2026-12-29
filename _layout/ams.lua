--[[
  ams.lua

  Na svakoj strani:
    ::: schedule :::  — tabela rasporeda iz `schedule:` (_raspored.yml).
                        Na početnoj (bulma: true) kao Bulma tabela sa SR/EN,
                        na ostalim stranama kao obična Markdown tabela (SR).

  Samo na početnoj (bulma: true):
    - Dvojezični parovi  ::: sr … :::  pa  ::: en … :::  spajaju se blok po blok
      (pasusi, liste; ostalo, npr. tabele, prikazuje se/sakriva u celini).
    - Svaki naslov ## postaje Bulma sekcija. Raspored se bira klasom:
        (bez klase)  — kao Kontakt / Preduslovi
        {.centered}  — tekst u sredini kolone, kao Opis predmeta
        {.full}      — puna širina (za liste i tabele)
        {.wide}      — kao Literatura
]]

local stringify = pandoc.utils.stringify

local function has_class(el, c)
  return el.classes and el.classes:includes(c)
end

local function esc(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function inlines_html(x)
  if x == nil then return "" end
  local html = pandoc.write(pandoc.Pandoc({ pandoc.Plain(x) }), "html")
  html = html:gsub("%s+$", "")
  -- .qmd linkovi u sirovom HTML-u → .html
  html = html:gsub('href="([^"]-)%.qmd', 'href="%1.html')
  return html
end

local function inlines_md(x)
  if x == nil then return "" end
  return (pandoc.write(pandoc.Pandoc({ pandoc.Plain(x) }), "markdown"):gsub("%s+$", ""):gsub("\n", " "))
end

---------------------------------------------------------------------------
-- Dvojezični parovi
---------------------------------------------------------------------------
local merge_lists

local function merge_block(a, b)
  if (a.t == "Para" or a.t == "Plain") and (b.t == "Para" or b.t == "Plain") then
    local ctor = a.t == "Para" and pandoc.Para or pandoc.Plain
    return { ctor({ pandoc.Span(a.content, { class = "sr" }), pandoc.Span(b.content, { class = "en" }) }) }
  end
  if (a.t == "BulletList" or a.t == "OrderedList") and a.t == b.t and #a.content == #b.content then
    local items = {}
    for i = 1, #a.content do
      local m = merge_lists(a.content[i], b.content[i])
      if not m then goto fallback end
      items[#items + 1] = m
    end
    if a.t == "BulletList" then return { pandoc.BulletList(items) } end
    return { pandoc.OrderedList(items, a.listAttributes) }
  end
  ::fallback::
  return { pandoc.Div({ a }, { class = "sr" }), pandoc.Div({ b }, { class = "en" }) }
end

merge_lists = function(as, bs)
  if #as ~= #bs then return nil end
  local out = {}
  for i = 1, #as do
    for _, m in ipairs(merge_block(as[i], bs[i])) do out[#out + 1] = m end
  end
  return out
end

local function merge_bilingual(blocks)
  local out, i = {}, 1
  while i <= #blocks do
    local b, nxt = blocks[i], blocks[i + 1]
    local merged = nil
    if b.t == "Div" and has_class(b, "sr") and nxt and nxt.t == "Div" and has_class(nxt, "en") then
      merged = merge_lists(b.content, nxt.content)
    end
    if merged then
      for _, m in ipairs(merged) do out[#out + 1] = m end
      i = i + 2
    else
      out[#out + 1] = b
      i = i + 1
    end
  end
  return out
end

---------------------------------------------------------------------------
-- Raspored
---------------------------------------------------------------------------
local COLS = {
  { sr = "Nedelja",        en = "Week" },
  { sr = "Predavanje",     en = "Lecture" },
  { sr = "Vežba / sesija", en = "Lab / session" },
  { sr = "Projekat",       en = "Project" },
}

local function bi_raw(sr, en)
  return '<span class="sr">' .. sr .. '</span><span class="en">' .. en .. '</span>'
end

local function cell(v, lang)
  if v == nil then return nil end
  return v[lang] or v
end

local function schedule_bulma(meta)
  local head = '<tr class="schedule-header">'
  for _, c in ipairs(COLS) do head = head .. "<th>" .. bi_raw(esc(c.sr), esc(c.en)) .. "</th>" end
  head = head .. "</tr>"

  local rows = {
    '<div class="bg-no-highlight"><div class="container is-max-desktop"><div class="section">',
    '<div class="row"><div class="col-md-12"><div class="row" style="margin-top:20px;"><div class="col-md-12">',
    '<table class="table" id="schedule" style="margin: 20px auto;">',
    head,
  }
  for _, w in ipairs(meta.schedule or {}) do
    local cls = "schedule-row"
    local hl = w.highlight and stringify(w.highlight) or ""
    if hl == "test" then cls = cls .. " section-row is-test" end
    if hl == "session" then cls = cls .. " is-session" end
    local n = stringify(w.week)
    local tr = '<tr class="' .. cls .. '"><td class="event-cell">' .. bi_raw("Nedelja " .. n, "Week " .. n) .. "</td>"
    for _, key in ipairs({ "lecture", "lab", "project" }) do
      tr = tr .. '<td class="topic-cell">'
        .. bi_raw(inlines_html(cell(w[key], "sr")), inlines_html(cell(w[key], "en"))) .. "</td>"
    end
    rows[#rows + 1] = tr .. "</tr>"
  end
  rows[#rows + 1] = "</table></div></div></div></div></div></div></div>"
  return pandoc.RawBlock("html", table.concat(rows, "\n"))
end

local function bi_md(v)
  local sr, en = inlines_md(cell(v, "sr")), inlines_md(cell(v, "en"))
  if sr == en then return sr end
  return "[" .. sr .. "]{.sr}[" .. en .. "]{.en}"
end

local function schedule_markdown(meta)
  local head = "|"
  for _, c in ipairs(COLS) do head = head .. " [" .. c.sr .. "]{.sr}[" .. c.en .. "]{.en} |" end
  local lines = { head, "|---|---|---|---|" }
  for _, w in ipairs(meta.schedule or {}) do
    lines[#lines + 1] = "| " .. stringify(w.week)
      .. " | " .. bi_md(w.lecture)
      .. " | " .. bi_md(w.lab)
      .. " | " .. bi_md(w.project) .. " |"
  end
  return pandoc.read(table.concat(lines, "\n"), "markdown").blocks
end

---------------------------------------------------------------------------
-- Sekcije (početna)
---------------------------------------------------------------------------
local LAYOUT = {
  default  = { '<section class="section"><div class="container is-max-desktop"><div class="columns"><div class="columns is-centered"><div class="column is-full-width">',
               '</div></div></div></div></section>' },
  centered = { '<section class="section"><div class="container is-max-desktop"><div class="columns is-centered has-text-centered"><div class="column is-full-width">',
               '</div></div></div></section>' },
  full     = { '<section class="section"><div class="container is-max-desktop"><div class="columns is-centered"><div class="columns is-centered is-full"><div class="column is-full-width">',
               '</div></div></div></div></section>' },
  wide     = { '<section class="section"><div class="container is-max-desktop"><div class="columns is-centered"><div class="columns is-centered"><div class="column is-full-width">',
               '</div></div></div></div></section>' },
}

local function emit_section(out, sec)
  local layout = "default"
  local classes = pandoc.List()
  for _, c in ipairs(sec.header.classes) do
    if LAYOUT[c] then layout = c else classes:insert(c) end
  end
  classes:insert("title"); classes:insert("is-3")
  sec.header.classes = classes

  out:insert(pandoc.RawBlock("html", LAYOUT[layout][1]))
  out:insert(sec.header)
  if #sec.content > 0 then
    out:insert(pandoc.RawBlock("html", '<div class="content has-text-justified">'))
    out:extend(sec.content)
    out:insert(pandoc.RawBlock("html", "</div>"))
  end
  out:insert(pandoc.RawBlock("html", LAYOUT[layout][2]))
end

---------------------------------------------------------------------------
-- Napomene predavača
--   Objavljeni sajt: svaka napomena (::: notes) se izbacuje.
--   Profil „predavac“ (napomene: true): čitaju se iz _napomene/<predavanje>.md,
--   gde je „## oznaka“ oznaka slajda, i dodaju na kraj tog slajda.
---------------------------------------------------------------------------
local function ucitaj_napomene()
  local ime = pandoc.path.split_extension(pandoc.path.filename(quarto.doc.input_file))
  local f = io.open(pandoc.path.join({ quarto.project.directory or ".", "_napomene", ime .. ".md" }), "rb")
  if not f then return {} end
  local t = f:read("a"):gsub("\r\n", "\n"); f:close()
  local po_id, id = {}, nil
  for l in (t .. "\n"):gmatch("(.-)\n") do
    local novi = l:match("^## ([%w_%-]+)%s*$")
    if novi then id = novi; po_id[id] = (po_id[id] or "") .. "\n"
    elseif id then po_id[id] = po_id[id] .. l .. "\n" end
  end
  return po_id
end

function napomene(doc)
  if not (doc.meta.napomene and stringify(doc.meta.napomene) == "true") then
    return doc:walk({ Div = function(d) if has_class(d, "notes") then return {} end end })
  end
  local po_id = ucitaj_napomene()
  if next(po_id) == nil then return doc end
  local function umetni(blocks)
    local out, ceka = pandoc.List(), nil
    local function isprazni()
      if ceka then
        out:insert(pandoc.Div(pandoc.read(ceka, "markdown").blocks, { class = "notes" })); ceka = nil
      end
    end
    for _, b in ipairs(blocks) do
      if b.t == "Header" and b.level <= 2 then isprazni(); ceka = po_id[b.identifier]; po_id[b.identifier] = nil end
      out:insert(b)
    end
    isprazni()
    return out
  end
  doc = doc:walk({ Blocks = umetni })
  for id in pairs(po_id) do quarto.log.warning("Napomena za slajd #" .. id .. " nema svoj slajd.") end
  return doc
end

function Pandoc(doc)
  if not quarto.doc.is_format("html") then return doc end
  doc = napomene(doc)
  local bulma = doc.meta.bulma and stringify(doc.meta.bulma) == "true"

  if not bulma then
    doc = doc:walk({ Blocks = merge_bilingual })
    return doc:walk({
      Div = function(d)
        if has_class(d, "schedule") then return schedule_markdown(doc.meta) end
      end,
    })
  end

  doc = doc:walk({ Blocks = merge_bilingual })

  local out, cur = pandoc.List(), nil
  local function flush()
    if cur then emit_section(out, cur); cur = nil end
  end
  for _, b in ipairs(doc.blocks) do
    if b.t == "Header" and b.level == 2 then
      flush()
      cur = { header = b, content = pandoc.List() }
    elseif b.t == "Div" and has_class(b, "schedule") then
      flush()
      out:insert(schedule_bulma(doc.meta))
    elseif cur then
      cur.content:insert(b)
    else
      out:insert(b)
    end
  end
  flush()
  doc.blocks = out
  return doc
end
