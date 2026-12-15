# Lay out a report, from content/report.md to HTML and PDF
# Status: not executed yet (written 2026-11-19, annual type added 2026-11-23). The same steps
#   run in Python in tests/synthetic-example-annual/script/other-language/render.py, which
#   produced the first annual PDF.
#
# Intent
#   The authors write plain markdown. The renderer adds the cover from
#   report.yml, turns the summary into finding cards, sets figures with their
#   captions and applies the theme. Nothing in the text depends on the layout.

render_report = function(report, settings = "report.yml") {

  cfg = read_config(report, settings)
  theme = read_theme(cfg)
  cfg = with_analysis_level(cfg, report)
  esc = function(x) {
    x = gsub("&", "&amp;", x, fixed = TRUE)
    x = gsub("<", "&lt;", x, fixed = TRUE)
    gsub(">", "&gt;", x, fixed = TRUE)
  }

  # 1. content, without the sections the authors hold back
  lines = readLines(file.path(report, if (is.null(cfg$content)) file.path("content", "report.md") else cfg$content), encoding = "UTF-8")
  # stories layout, magazine pages led by photographs (script/helper/stories.R)
  stories_style = identical(cfg$style, "stories")
  if (stories_style) photos = photo_library(cfg, report)
  section = cumsum(grepl("^## ", lines))
  heads = sub("^## ", "", lines[grepl("^## ", lines)])
  drop = which(trimws(heads) %in% unlist(cfg$exclude_sections))
  lines = lines[!(section %in% drop)]
  lines = lines[!grepl("^# ", lines)]  # the title comes from report.yml

  # 1b. tables inserted from result files, <!-- insert: output/tables/<file>.csv -->
  lines = insert_tables(lines, report)

  # 1c. every report cites maniva, the statement and the reference (template/colophon.yml)
  lines = cite_maniva(lines, cfg, read_colophon(cfg))

  # 2. markdown to HTML
  body = commonmark::markdown_html(paste(lines, collapse = "\n"), extensions = TRUE)

  # 3. figures, an image paragraph followed by a caption paragraph
  pat = "<p><img src=\"([^\"]*)\" alt=\"([^\"]*)\" ?/?></p>\\s*<p><em>(Figure [0-9]+)\\. (.*?)</em></p>"
  m = gregexpr(pat, body, perl = TRUE)
  hits = regmatches(body, m)[[1]]
  for (h in hits) {
    src = sub(pat, "\\1", h, perl = TRUE)
    alt = sub(pat, "\\2", h, perl = TRUE)
    num = sub(pat, "\\3", h, perl = TRUE)
    cap = sub(pat, "\\4", h, perl = TRUE)
    w = cfg$figure_widths[[basename(src)]]
    if (is.null(w)) w = 100
    fd = figure_data(report, src)
    hidden = if (is.null(fd)) "" else paste0("<div class=\"machine-data\" data-figure=\"", num, "\" data-source=\"", fd$path, "\"><p>Data of ",
                                             num, ", ", fd$path, "</p><table>",
                                             paste0("<tr>", vapply(fd$rows, function(r) paste0("<td>", esc(r), "</td>", collapse = ""), character(1)), "</tr>", collapse = ""),
                                             "</table></div>")
    fig = paste0("<figure><img src=\"", src, "\" alt=\"", alt, "\" style=\"width:", w, "%\">",
                 "<figcaption><span class=\"fignum\">", num, "</span> ", cap, "</figcaption>", hidden, "</figure>")
    body = sub(h, fig, body, fixed = TRUE)
  }

  # 4. summary, a lead paragraph and finding cards
  annual = identical(cfg$type, "annual")
  sm = regexpr("<h2>(Section [0-9]+: )?(Summary|Fact sheet and executive summary)</h2>", body, perl = TRUE)
  s0 = as.integer(sm)
  if (s0 > 0) {
    rest = substr(body, s0 + attr(sm, "match.length"), nchar(body))
    s1 = regexpr("<h2>", rest, fixed = TRUE)
    s = if (s1 > 0) substr(rest, 1, s1 - 1) else rest
    new = sub("<p>", "<p class=\"lead\">", s, fixed = TRUE)
    ul = regmatches(new, regexpr("(?s)<ul>.*?</ul>", new, perl = TRUE))
    if (length(ul) == 1 && grepl("<strong>", ul, fixed = TRUE)) {
      cards = gsub("(?s)<li>\\s*(?:<p>)?(.*?)(?:</p>)?\\s*</li>", "<div class=\"card\">\\1</div>", ul, perl = TRUE)
      cards = sub("<ul>", "<div class=\"cards\">", cards, fixed = TRUE)
      cards = sub("</ul>", "</div>", cards, fixed = TRUE)
      new = sub(ul, cards, new, fixed = TRUE)
    }
    body = sub(s, new, body, fixed = TRUE)
  }

  # 5. layout markers written in the markdown as HTML comments
  body = gsub("<!-- class: ([A-Za-z0-9_-]+) -->\\s*<table>", "<table class=\"\\1\">", body, perl = TRUE)
  body = gsub("(?s)<!-- split -->\\s*(<figure>.*?</figure>)\\s*(<table.*?</table>)", "<div class=\"split\">\\1\\2</div>", body, perl = TRUE)
  for (word in c("on track", "delayed", "off track")) {
    chip = paste0("<span class=\"chip ", gsub(" ", "-", word), "\">", tools::toTitleCase(word), "</span>")
    body = gsub(paste0("[", word, "]"), chip, body, fixed = TRUE)
  }

  # 6. page breaks, numbered sections and wide tables
  hs = regmatches(body, gregexpr("<h2>(Section [0-9]+: )?[^<]*</h2>", body, perl = TRUE))[[1]]
  heads = data.frame(lab = sub("^<h2>(Section [0-9]+): .*$", "\\1", hs), nm = sub("^<h2>(Section [0-9]+: )?(.*)</h2>$", "\\2", hs))
  heads$lab[!grepl("^Section", heads$lab)] = ""
  for (i in seq_along(hs)) {
    new = if (nzchar(heads$lab[i])) paste0("<h2 class=\"section\"><span class=\"lab\">", heads$lab[i], ":</span> ", heads$nm[i], "</h2>")
          else if (annual) paste0("<h2 class=\"unnumbered\">", heads$nm[i], "</h2>") else hs[i]
    body = sub(hs[i], new, body, fixed = TRUE)
  }
  for (h in unlist(cfg$page_break_before)) {
    body = sub(paste0("<h2>", esc(h), "</h2>"), paste0("<h2 class=\"newpage\">", esc(h), "</h2>"), body, fixed = TRUE)
  }
  tabs = regmatches(body, gregexpr("(?s)<table>.*?</table>", body, perl = TRUE))[[1]]
  for (tb in tabs) {
    head = strsplit(tb, "</thead>", fixed = TRUE)[[1]][1]
    if (lengths(regmatches(head, gregexpr("<th", head, fixed = TRUE))) >= 8) {
      body = sub(tb, sub("<table>", "<table class=\"wide\">", tb, fixed = TRUE), body, fixed = TRUE)
    }
  }

  # 7. key result story, headline, standfirst, two columns and the side panel
  st = regmatches(body, regexpr("(?s)<h2 class=\"section\"><span class=\"lab\">Section [0-9]+:</span> Key result story</h2>.*?(?=<h2|$)", body, perl = TRUE))
  if (length(st) == 1) {
    h2 = sub("(?s)^(<h2.*?</h2>).*$", "\\1", st, perl = TRUE)
    inner = substr(st, nchar(h2) + 1, nchar(st))
    inner = sub("<h3>", "<h3 class=\"headline\">", inner, fixed = TRUE)
    inner = sub("(?s)(</h3>\\s*)<p>", "\\1<p class=\"standfirst\">", inner, perl = TRUE)
    sc = cfg$story
    rf_file = file.path(report, "output", "tables", "reporting-fields.csv")
    rf = if (file.exists(rf_file)) utils::read.csv(rf_file, colClasses = "character") else NULL
    sug_ia = if (is.null(rf)) character(0) else rf$field[rf$group == "Impact Areas" & rf$suggested == "1"]
    sug_sdg = if (is.null(rf)) "" else rf$suggested[rf$group == "SDGs"][1]
    sug_rl = if (is.null(rf)) "" else rf$suggested[grepl("^Innovation readiness", rf$field)][1]
    # a story about one result can carry its own suggestions, when the portfolio values do not fit it
    sg = sc$suggested
    if (!is.null(sg$impact_areas)) sug_ia = unlist(sg$impact_areas)
    if (!is.null(sg$sdgs)) sug_sdg = sg$sdgs
    if (!is.null(sg$readiness_level)) sug_rl = sg$readiness_level
    item = function(title, v, suggestion = NULL) {
      v = unlist(v); v = v[nzchar(v)]
      val = if (length(v) > 0) paste(esc(v), collapse = " &middot; ")
            else if (!is.null(suggestion) && length(suggestion) == 1 && !is.na(suggestion) && nzchar(suggestion))
              paste0("<span class=\"empty\">Suggested by maniva, to confirm</span><br>", esc(suggestion))
            else "<span class=\"empty\">Empty, to be set by the programme</span>"
      paste0("<div><h4>", title, "</h4>", val, "</div>")
    }
    panel = paste0("<aside class=\"panel\">", item("Primary Impact Area", sc$primary_impact_area),
                   item("Other Impact Areas", sc$other_impact_areas, if (length(sug_ia) > 0) paste(paste(sug_ia, collapse = ", "), "(significant)") else NULL),
                   item("SDGs", sc$sdgs, sug_sdg), item("Innovation readiness", sc$readiness_level, sug_rl),
                   item("Geographic scope", sc$geographic_scope),
                   item("Contributing programmes and funders", sc$contributing), item("Contributing centres", sc$centres),
                   item("Contributing partners", sc$partners), "</aside>")
    head_part = sub("(?s)^(.*?<p class=\"standfirst\">.*?</p>).*$", "\\1", inner, perl = TRUE)
    rest = substr(inner, nchar(head_part) + 1, nchar(inner))
    fig = regmatches(rest, regexpr("(?s)<figure>.*?</figure>", rest, perl = TRUE))
    if (length(fig) == 1) rest = sub(fig, "", rest, fixed = TRUE) else fig = ""
    inner = paste0(head_part, "<div class=\"storygrid\"><div><div class=\"storytext\">", rest, "</div>", fig, "</div>", panel, "</div>")
    body = sub(st, paste0("<section class=\"story\">", h2, inner, "</section>"), body, fixed = TRUE)
  }

  # 7b. stories layout. Headings get ids first, which the story cards and the contents link to.
  found = list()
  if (stories_style) {
    k = 0
    while (grepl("<h2(?! id=)", body, perl = TRUE)) { k = k + 1; body = sub("<h2(?! id=)", paste0("<h2 id=\"sec-", k, "\""), body, perl = TRUE) }
    sb = stories_body(body, cfg, theme, photos)
    body = sb$body
    found = sb$stories
  }

  # 8. cover from report.yml
  tiles = paste(vapply(cfg$highlights, function(t) {
    paste0("<div class=\"tile\"><div class=\"n\">", esc(as.character(t$value)), "</div><div class=\"l\">", esc(t$label), "</div></div>")
  }, character(1)), collapse = "")
  au = unlist(cfg$authors)
  author_line = if (length(au) > 1) paste(paste(au[-length(au)], collapse = ", "), "and", au[length(au)]) else paste(au, collapse = "")
  inst = paste(esc(unlist(cfg$institutions)), collapse = " &middot; ")
  logos = paste(vapply(resolve_logos(cfg$logos, report), logo_img, character(1)), collapse = "")
  kicker = if (is.null(cfg$kicker)) "Technical report" else cfg$kicker
  tiles_of = function(ts) paste(vapply(ts, function(t) {
    paste0("<div class=\"tile\"><div class=\"n\">", esc(as.character(t$value)), "</div><div class=\"l\">", esc(t$label), "</div></div>")
  }, character(1)), collapse = "")
  cover = paste0("<section class=\"cover\"><div class=\"top\"><div class=\"kicker\">", esc(kicker), "</div>",
                 "<h1>", esc(cfg$title), "</h1><div class=\"sub\">", esc(cfg$subtitle), "</div></div>",
                 "<div class=\"bottom\"><div class=\"tiles\">", tiles, "</div>",
                 "<div class=\"authors\">", esc(author_line), "</div><div class=\"inst\">", inst, "</div>",
                 if (nzchar(logos)) paste0("<div class=\"logos\">", logos, "</div>") else "",
                 "<div class=\"meta\"><div>", esc(as.character(cfg$date)), "</div>",
                 if (!is.null(cfg$status)) paste0("<div class=\"status\">", esc(cfg$status), "</div>") else "",
                 "</div></div></section>")
  if (identical(cfg$cover_style, "annual")) {
    per = vapply(cfg$highlights, function(t) if (is.null(t$period)) "" else t$period, character(1))
    groups = paste0("<div class=\"tilegroups\"><div class=\"tilegroup year\"><div class=\"gl\">In ", esc(as.character(cfg$reporting_year)),
                    "</div><div class=\"tiles\">", tiles_of(cfg$highlights[per == "year"]), "</div></div>",
                    if (any(per == "cumulative")) paste0("<div class=\"tilegroup cumulative\"><div class=\"gl\">Since the start, ", esc(as.character(cfg$period_label)),
                    "</div><div class=\"tiles\">", tiles_of(cfg$highlights[per == "cumulative"]), "</div></div>") else "", "</div>")
    pic = if (!is.null(cfg$cover_photo)) paste0("<img src=\"", esc(cfg$cover_photo$file), "\" alt=\"\"><div class=\"credit\">", esc(cfg$cover_photo$credit), "</div>")
          else "<div class=\"rings\"></div><div class=\"rings2\"></div>"
    cover = paste0("<section class=\"cover annual\"><div class=\"logobar\">", logos, "</div>",
                   "<div class=\"band\"><div class=\"programme\">", esc(cfg$programme_label), "</div><div class=\"kicker\">", esc(kicker), "</div>",
                   "<h1>", esc(cfg$title), "</h1><div class=\"sub\">", esc(cfg$subtitle), "</div></div>",
                   "<div class=\"photo\">", pic, "</div>",
                   "<div class=\"bottom\">", groups, "<div class=\"inst\">", inst, "</div>",
                   "<div class=\"meta\"><div>", esc(as.character(cfg$date)), "</div>",
                   if (!is.null(cfg$status)) paste0("<div class=\"status\">", esc(cfg$status), "</div>") else "",
                   "</div></div></section>")
  }

  if (stories_style) {
    st_html = if (!is.null(cfg$status)) paste0("<div class=\"status\">", esc(cfg$status), "</div>") else ""
    cover = stories_cover(cfg, photos, logos, st_html)
  }

  # 9. colophon and contents, annual type only
  front = ""
  shared = read_colophon(cfg)
  if (annual) {
    co = cfg$colophon
    ff = file.path(report, "output", "tables", "funders.csv")
    fund = if (file.exists(ff)) utils::read.csv(ff) else NULL
    fund_txt = if (is.null(fund)) "" else paste(paste0(esc(fund$funder), ", ", esc(fund$award), " (", esc(fund$number), ")"), collapse = "; ")
    handle = if (is.null(co$handle) || !nzchar(co$handle)) "<em>Handle to be issued by CGSpace</em>" else esc(co$handle)
    lic = if (is.null(co$licence)) "CC BY 4.0" else co$licence
    # texts that depend on the data module, overridable in report.yml colophon
    or_else = function(x, y) if (is.null(x) || !nzchar(x)) y else x
    data_licence = or_else(co$data_licence, "The trial data it uses are released under CC0 1.0.")
    evidence = or_else(co$evidence, "This report presents evidence from the trial data it names.")
    ack = or_else(co$acknowledgements, if (isTRUE(cfg$synthetic)) "No real farmer, trial or funder is behind this synthetic report." else
                  paste0("We thank the farmers who tested the varieties on their own farms and shared their assessments. The trials were funded by ", fund_txt, "."))
    maps_note = if (isTRUE(co$no_maps)) "" else "<p>Boundaries on the maps are indicative and do not imply any opinion on the legal status of any country, territory or area, or on the delimitation of its frontiers.</p>"
    front = paste0("<section class=\"colophon\"><div class=\"cite\">",
                   "<p><strong>Author.</strong> ", esc(cfg$corporate_author), "</p>",
                   "<p><strong>Title.</strong> ", esc(if (is.null(co$title)) cfg$title else co$title), "</p>",
                   "<p><strong>Suggested citation.</strong> ", esc(co$citation), "</p><p>", handle, "</p>",
                   "<p>This publication is licensed under a Creative Commons Attribution 4.0 International License (", esc(lic),
                   "). ", esc(data_licence), "</p></div>",
                   "<h4>Disclaimers</h4><p>", esc(evidence), " Views and interpretations are those of the authors and do not necessarily represent those of their institutions or funders.</p>",
                   maps_note,
                   if (isTRUE(cfg$example) || isTRUE(cfg$synthetic)) paste0("<h4>About this document</h4><p>",
                     esc(if (isTRUE(cfg$synthetic)) shared$synthetic else shared$example), "</p>") else "",
                   "<h4>Use of artificial intelligence</h4><p>", esc(shared$generated_by), " ",
                   esc(if (isTRUE(cfg$approved)) shared$reviewed else shared$not_reviewed), " ", esc(if (is.null(co$ai_statement)) "" else co$ai_statement), " ", esc(cfg$level_text), "</p>",
                   "<p><strong>Cite maniva as</strong> ", esc(shared$maniva_citation), "</p>",
                   "<p><strong>Cite maniva-reports as</strong> ", esc(shared$maniva_reports_citation), "</p>",
                   "<h4>Machine-readable content</h4><p>", esc(shared$machine_readable), "</p>",
                   "<div class=\"ack\"><h4>Acknowledgements</h4><p>", esc(ack), "</p></div></section>")
    items = paste0("<li><a><span class=\"lab\">", heads$lab, "</span><span class=\"nm\">", heads$nm,
                   "</span><span class=\"pg\">{{PG:", seq_len(nrow(heads)), "}}</span></a></li>", collapse = "")
    front = paste0(front, "<section class=\"contents\"><h2>Table of contents</h2><ol>", items, "</ol></section>")
  }

  if (stories_style) {
    # one contents page on the theme colour, in every report type of this layout
    front = paste0(sub("(?s)<section class=\"contents\">.*?</section>", "", front, perl = TRUE), stories_contents(heads, found))
  }

  # 10. theme variables and stylesheet
  co = theme$colours
  vars = paste0(" --", gsub("_", "-", names(co)), ": ", unlist(co), ";", collapse = "")
  if (!is.null(theme$status)) vars = paste0(vars, paste0(" --status-", gsub("_", "-", names(theme$status)), ": ", unlist(theme$status), ";", collapse = ""))
  footer = if (annual) paste0(kicker, ". ", cfg$title) else cfg$title
  vars = paste0(":root {", vars,
                " --font-body: \"", theme$fonts$body, "\"; --font-display: \"", theme$fonts$display,
                "\"; --font-mono: \"", theme$fonts$mono, "\"; --footer-title: \"", gsub("\"", "'", footer), "\"; }")
  if (stories_style) {
    # the whole document, page footers included, takes the font of the layout
    sf = if (is.null(cfg$story_font)) "Barlow" else cfg$story_font
    vars = sub(paste0("--font-body: \"", theme$fonts$body, "\""), paste0("--font-body: \"", sf, "\""), vars, fixed = TRUE)
    vars = sub(paste0("--font-display: \"", theme$fonts$display, "\""), paste0("--font-display: \"", sf, "\""), vars, fixed = TRUE)
    vars = paste0(stories_font_css(report), "\n", sub(" }$", paste0(" --story-font: \"", sf, "\"; }"), vars))
  }
  css = paste(readLines(file.path("template", "report.css"), encoding = "UTF-8"), collapse = "\n")
  lang = if (is.null(cfg$language)) "en" else cfg$language
  doc = paste0("<!DOCTYPE html><html lang=\"", lang, "\"><head><meta charset=\"utf-8\"><title>", esc(cfg$title), ". ",
               esc(cfg$subtitle), "</title><style>", vars, "\n", css, "</style></head><body", if (stories_style) " class=\"stories\"" else "", ">\n", cover, "\n", front, "\n", body, "\n</body></html>")

  out_html = file.path(report, "report.html")
  writeLines(doc, out_html, useBytes = TRUE)

  # 11. PDF with headless Chrome
  name = if (is.null(cfg$output_name)) basename(normalizePath(report)) else cfg$output_name
  out_pdf = file.path(report, "output", paste0(name, ".pdf"))
  dir.create(dirname(out_pdf), showWarnings = FALSE, recursive = TRUE)
  print_pdf = function() pagedown::chrome_print(input = normalizePath(out_html), output = out_pdf,
                         options = list(printBackground = TRUE, preferCSSPageSize = TRUE),
                         extra_args = c("--no-pdf-header-footer"))

  # Chrome has no target-counter(), so the contents get their page numbers from a first print with
  # two-digit placeholders. Each heading is found as the first page after the contents whose text
  # holds it, then the numbers are written in and the page is printed again. The Python renderer
  # reads the named destinations of the PDF instead, which pdftools does not expose.
  if (grepl("{{PG:", doc, fixed = TRUE)) {
    writeLines(gsub("\\{\\{PG:[0-9]+\\}\\}", "00", doc), out_html, useBytes = TRUE)
    print_pdf()
    txt = gsub("\\s+", " ", pdftools::pdf_text(out_pdf))
    # the stories layout titles its contents page "Contents"
    toc = which(grepl("Table of contents", txt, fixed = TRUE) | (stories_style & grepl("^\\s*Contents", txt)))[1]
    from = if (is.na(toc)) 1 else toc + 1
    for (i in seq_len(nrow(heads))) {
      key = gsub("\\s+", " ", trimws(heads$nm[i]))
      pg = which(grepl(key, txt, fixed = TRUE) & seq_along(txt) >= from)[1]
      doc = gsub(paste0("{{PG:", i, "}}"), if (is.na(pg)) "" else as.character(pg), doc, fixed = TRUE)
      if (!is.na(pg)) from = pg
    }
    writeLines(doc, out_html, useBytes = TRUE)
  }
  print_pdf()

  # 11b. machine-readable summary and attachments
  if (stories_style) photos$write()
  attach_data(report, cfg, shared, out_pdf)

  # 12. Word version, for comments and edits, with the styles of template/reference.docx
  if (stories_style) lines = strsplit(stories_docx_markdown(paste(lines, collapse = "\n"), photos), "\n", fixed = TRUE)[[1]]
  out_docx = render_docx(report, cfg, lines, sub("[.]pdf$", ".docx", out_pdf))

  c(out_pdf, out_docx)

}


#' Logos of a report, from file paths or ids of logos/registry.json
#'
#' Each entry of logos in report.yml is a file path relative to the report folder, as before, or
#' an institution or variant id of the registry, or a list with institution and variant. An
#' institution id takes its current variant for light backgrounds. Each logo then sits in a box
#' of fixed height and maximum width (template/report.css), with the optical_scale of the
#' registry, so a long wordmark does not outweigh a compact mark.
resolve_logos = function(items, report) {

  reg = jsonlite::fromJSON(file.path("logos", "registry.json"), simplifyVector = FALSE)
  insts = setNames(reg$institutions, vapply(reg$institutions, function(i) i$id, character(1)))
  vars = list()
  for (i in reg$institutions) for (v in i$variants) vars[[v$id]] = list(i = i, v = v)
  # path from the report folder to logos/, however deep the folder is
  depth = length(strsplit(substring(normalizePath(report), nchar(normalizePath(".")) + 2), "/")[[1]])
  rel = paste(c(rep("..", depth), "logos"), collapse = "/")
  lapply(items, function(it) {
    key = if (is.list(it)) (if (!is.null(it$variant)) it$variant else it$institution) else it
    if (grepl("[/.]", key)) {
      hit = vars[[tools::file_path_sans_ext(basename(key))]]
      return(list(src = key, png = sub("[.](svg|pdf)$", ".png", key), name = if (is.null(hit)) "" else hit$i$name,
                  scale = if (is.null(hit)) 1 else hit$v$optical_scale, aspect = if (is.null(hit)) NULL else hit$v$aspect))
    }
    if (!is.null(vars[[key]])) {
      i = vars[[key]]$i
      v = vars[[key]]$v
    } else if (!is.null(insts[[key]])) {
      i = insts[[key]]
      if (length(i$variants) == 0) stop("No logo file for ", i$name, " yet. See the requests in logos/README.md.")
      ok = vapply(i$variants, function(x) x$status == "current" && x$background == "light", logical(1))
      v = i$variants[[if (any(ok)) which(ok)[1] else 1]]
    } else {
      stop("Logo ", key, " is neither a file nor an id in logos/registry.json.")
    }
    if (i$status == "historical") message("note: ", i$name, " now works as ", insts[[i$replaced_by]]$name, ". Its logo is kept for earlier reports.")
    list(src = paste0(rel, "/", v$files[[v$canonical]]), png = paste0(rel, "/", v$files$png), name = i$name,
         scale = v$optical_scale, aspect = v$aspect)
  })

}

logo_img = function(l) {
  style = if (l$scale != 1) paste0(" style=\"--logo-scale: ", l$scale, "\"") else ""
  paste0("<img src=\"", l$src, "\" alt=\"", l$name, "\"", style, ">")
}


#' Shared colophon text, with the statement in the language of the report
#'
#' The statement of template/colophon.yml is a model. A report in another language, or one that
#' needs other wording, sets colophon.generated_by in report.yml, written by the agent in the
#' language of the report. It still says the report was generated with AI through maniva and
#' cites it.
read_colophon = function(cfg) {

  shared = yaml::read_yaml(file.path("template", "colophon.yml"))
  own = cfg$colophon$generated_by
  if (!is.null(own) && nzchar(own)) shared$generated_by = own
  shared

}


#' Cite maniva in the text of every report
#'
#' Every report generated with maniva-reports states that it was generated with AI through
#' maniva and cites it. The colophon of an annual report prints the statement, so the other
#' types get it as a short section before the references. Every type lists the maniva reference,
#' added here when the authors have not listed it. A reference list is created when the text
#' has none. The statement is not added twice when the text already carries it.
cite_maniva = function(lines, cfg, shared) {

  if (!any(grepl("^## +References\\s*$", lines))) lines = c(lines, "", "## References", "")
  has_stmt = any(grepl(shared$maniva_intext, lines, fixed = TRUE)) ||
             any(grepl(trimws(shared$generated_by), lines, fixed = TRUE))
  if (!identical(cfg$type, "annual") && !has_stmt) {
    stmt = gsub("\\s+", " ", trimws(paste(shared$generated_by,
                                         if (isTRUE(cfg$approved)) shared$reviewed else shared$not_reviewed,
                                         if (is.null(cfg$level_text)) "" else cfg$level_text)))
    at = grep("^## +References\\s*$", lines)[1] - 1
    lines = append(lines, c("## Use of artificial intelligence", "", stmt, ""), after = at)
  }
  if (!any(grepl(shared$maniva_doi, lines, fixed = TRUE))) {
    at = grep("^## +References\\s*$", lines)[1]
    lines = append(lines, c("", paste0("- ", trimws(shared$maniva_citation))), after = at)
  }
  if (!any(grepl(shared$maniva_reports_doi, lines, fixed = TRUE))) {
    at = grep("^## +References\\s*$", lines)[1]
    lines = append(lines, c("", paste0("- ", trimws(shared$maniva_reports_citation))), after = at)
  }
  lines

}


#' Analysis level of a report and its colophon text
#'
#' From analysis_level in report.yml, else output/preflight.json written by tests/preflight.py,
#' else draft. A report computed neither with the R workflow nor with Python ports checked against R
#' values (python-checked) keeps a draft status on its cover.
with_analysis_level = function(cfg, report) {

  pf = file.path(report, "output", "preflight.json")
  level = cfg$analysis_level
  if (is.null(level)) level = if (file.exists(pf)) jsonlite::fromJSON(pf)$analysis_level else "draft"
  co = yaml::read_yaml(file.path("template", "colophon.yml"))
  cfg$analysis_level = level
  cfg$level_text = if (is.null(co$analysis_levels[[level]])) "" else co$analysis_levels[[level]]
  if (!level %in% c("r-workflow", "python-checked") && is.null(cfg$status) && !isTRUE(cfg$synthetic)) cfg$status = co$draft_status
  cfg

}


#' Word version of a report, for comments and edits
#'
#' Same text as the PDF. Figures and logos go in as PNG, layout markers become plain Word
#' content and status chips stay as their words. Needs pandoc, which comes with RStudio.
render_docx = function(report, cfg, lines, out_docx) {

  annual = identical(cfg$type, "annual")
  shared = read_colophon(cfg)
  page = "\n```{=openxml}\n<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n```\n"
  md = paste(lines, collapse = "\n")
  split_figs = regmatches(md, gregexpr("<!-- split -->\\s*!\\[[^]]*\\]\\(([^)]+)\\)", md, perl = TRUE))[[1]]
  split_figs = sub(".*\\(([^)]+)\\)$", "\\1", split_figs)
  md = gsub("(?s)<!--.*?-->\\n?", "", md, perl = TRUE)

  # figures with their width, the caption paragraph kept as it is
  annex = list()
  figs = regmatches(md, gregexpr("!\\[[^]]*\\]\\([^)]+\\)", md, perl = TRUE))[[1]]
  for (f in unique(figs)) {
    src = sub("^!\\[[^]]*\\]\\(([^)]+)\\)$", "\\1", f)
    w = if (src %in% split_figs) 60 else if (!is.null(cfg$figure_widths[[basename(src)]])) cfg$figure_widths[[basename(src)]] else 100
    md = gsub(f, paste0("![](", src, "){width=", round(w * 16.5 / 100, 1), "cm}"), md, fixed = TRUE)
    # data behind the figure, collected for the annex
    fd = figure_data(report, src)
    if (!is.null(fd)) annex[[length(annex) + 1]] = fd
  }

  if (annual) {
    md = gsub("(?m)^## (Section [0-9]+: )", paste0(gsub("\\\\", "\\\\\\\\", page), "# \\1"), md, perl = TRUE)
    md = gsub("(?m)^## ", "# ", md, perl = TRUE)
    md = gsub("(?m)^### ", "## ", md, perl = TRUE)
    sc = cfg$story
    val = function(v) { v = unlist(v); v = v[nzchar(v)]; if (length(v) > 0) paste(v, collapse = "; ") else "*To be set by the programme*" }
    panel = paste0("- **", c("Primary Impact Area", "Other Impact Areas", "Geographic scope", "Contributing programmes and funders",
                             "Contributing centres", "Contributing partners"), ".** ",
                   c(val(sc$primary_impact_area), val(sc$other_impact_areas), val(sc$geographic_scope), val(sc$contributing),
                     val(sc$centres), val(sc$partners)), collapse = "\n")
    md = sub("(?s)(# Section [0-9]+: Key result story\\n.*?)(?=\\n# |$)", paste0("\\1\n\n", gsub("\\\\", "\\\\\\\\", panel), "\n"), md, perl = TRUE)
  }

  # the Word file carries the data behind the figures as a visible annex, one table per figure.
  # The PDF carries the same data as hidden text and as attachments.
  if (length(annex) > 0) {
    md = paste0(md, page, "\n# Annex. Data behind the figures\n\nThe numbers each figure draws, as published with the report in `output/figure-data/`.\n")
    for (fd in annex) {
      r = fd$rows
      md = paste0(md, "\n## ", basename(fd$path), "\n\n| ", paste(r[[1]], collapse = " | "), " |\n|", strrep("---|", length(r[[1]])), "\n",
                  paste(vapply(r[-1], function(x) paste0("| ", paste(x, collapse = " | "), " |"), character(1)), collapse = "\n"), "\n")
    }
  }

  styled = function(style, txt) if (is.null(txt) || !nzchar(txt)) "" else paste0("::: {custom-style=\"", style, "\"}\n", txt, "\n:::\n")
  hl = cfg$highlights
  rows = vapply(hl, function(t) {
    per = if (identical(t$period, "year")) paste("In", cfg$reporting_year) else if (identical(t$period, "cumulative")) cfg$period_label else ""
    paste0("| ", tools::toTitleCase(t$label), " | ", t$value, " | ", per, " |")
  }, character(1))
  # Word, 1.4 cm high by default and no wider than 4.9 cm, the same box as the PDF
  logo_list = resolve_logos(cfg$logos, report)
  logos = paste(vapply(logo_list, function(l) {
    h = 1.4 * l$scale
    if (!is.null(l$aspect)) h = min(h, 4.9 / l$aspect)
    paste0("![](", l$png, "){height=", round(h, 2), "cm}")
  }, character(1)), collapse = " ")
  byline = if (!is.null(cfg$corporate_author)) cfg$corporate_author else paste(unlist(cfg$authors), collapse = ", ")
  front = paste0(if (length(cfg$logos) > 0) logos else "", "\n\n**", cfg$kicker, "**\n\n",
                 styled("Title", cfg$title), styled("Subtitle", cfg$subtitle), styled("Author", byline),
                 styled("Date", as.character(cfg$date)), if (!is.null(cfg$status)) paste0("**", cfg$status, "**\n\n") else "",
                 "| Highlight | Value | Period |\n|---|---:|---|\n", paste(rows, collapse = "\n"), "\n\n",
                 paste(unlist(cfg$institutions), collapse = " · "), "\n")
  if (annual) {
    co = cfg$colophon
    front = paste0(front, page, "**Author.** ", cfg$corporate_author, "\n\n**Title.** ", co$title,
                   "\n\n**Suggested citation.** ", co$citation, "\n\n",
                   if (is.null(co$handle) || !nzchar(co$handle)) "*Handle to be issued by CGSpace*" else co$handle,
                   "\n\nThis publication is licensed under a Creative Commons Attribution 4.0 International License (",
                   if (is.null(co$licence)) "CC BY 4.0" else co$licence, "). ",
                   if (is.null(co$data_licence)) "The trial data it uses are released under CC0 1.0." else co$data_licence, "\n\n",
                   if (isTRUE(cfg$example) || isTRUE(cfg$synthetic)) paste0("**About this document.** ",
                     if (isTRUE(cfg$synthetic)) shared$synthetic else shared$example, "\n\n") else "",
                   "**Use of artificial intelligence.** ", shared$generated_by, " ",
                   if (isTRUE(cfg$approved)) shared$reviewed else shared$not_reviewed, " ", if (is.null(co$ai_statement)) "" else co$ai_statement, " ", cfg$level_text,
                   "\n\n**Cite maniva as** ", shared$maniva_citation,
                   "\n\n**Cite maniva-reports as** ", shared$maniva_reports_citation,
                   "\n\n**Machine-readable content.** ", shared$machine_readable, " In this Word file the figure data are in the annex.\n")
  }

  src = file.path(report, "report-docx.md")
  writeLines(paste0(front, if (annual) "" else page, md), src, useBytes = TRUE)
  on.exit(unlink(src))
  rmarkdown::pandoc_convert(normalizePath(src), to = "docx", output = normalizePath(out_docx, mustWork = FALSE), wd = normalizePath(report),
                            options = c("--reference-doc", normalizePath(file.path("template", "reference.docx")),
                                        "--resource-path", normalizePath(report)))
  out_docx

}



#' Replace <!-- insert: output/tables/<file>.csv --> with a markdown table of that file
#'
#' The reporting fields get their own layout, with the value the programme gave beside the one
#' maniva suggests. Every other file is printed as it is.
insert_tables = function(lines, report) {

  cell = function(v) { v = as.character(v); v[is.na(v) | v %in% c("NA", "")] = ""; gsub("|", "/", v, fixed = TRUE) }
  out = character(0)
  for (l in lines) {
    m = regmatches(l, regexec("<!-- insert: ([^ ]+) -->", l))[[1]]
    if (length(m) == 0) { out = c(out, l); next }
    d = utils::read.csv(file.path(report, m[2]), check.names = FALSE, colClasses = "character")
    if (basename(m[2]) == "reporting-fields.csv") {
      ia = c("0" = "0, not targeted", "1" = "1, significant", "2" = "2, principal")
      tb = c("| Field | Given by the programme | Suggested by maniva | Basis of the suggestion |", "|---|---|---|---|")
      group = ""
      for (i in seq_len(nrow(d))) {
        if (d$group[i] != group) { group = d$group[i]; tb = c(tb, paste0("| **", group, "** | | | |")) }
        sug = cell(d$suggested[i])
        if (d$group[i] == "Impact Areas" && sug %in% names(ia)) sug = ia[[sug]]
        basis = paste0(cell(d$rule[i]), if (nzchar(cell(d$evidence[i]))) paste0(". ", cell(d$evidence[i])) else "")
        tb = c(tb, paste0("| ", d$field[i], " | ", if (nzchar(cell(d$given[i]))) cell(d$given[i]) else "Empty", " | ",
                          if (nzchar(sug)) sug else "None", " | ", basis, " |"))
      }
    } else {
      tb = c(paste0("| ", paste(names(d), collapse = " | "), " |"), paste0("|", strrep("---|", ncol(d))),
             apply(d, 1, function(r) paste0("| ", paste(cell(r), collapse = " | "), " |")))
    }
    out = c(out, tb)
  }
  out

}


#' The numbers a figure draws, from output/figure-data/, or NULL
figure_data = function(report, src) {

  f = file.path("output", "figure-data", sub("[.]png$", ".csv", basename(src)))
  if (!file.exists(file.path(report, f))) return(NULL)
  d = utils::read.csv(file.path(report, f), check.names = FALSE, colClasses = "character")
  rows = c(list(names(d)), lapply(seq_len(nrow(d)), function(i) unname(unlist(d[i, ]))))
  list(path = f, rows = rows)

}


#' Write output/report-data.json and attach it, the figure data and the result tables to the PDF
#'
#' A reporting tool reads the attachments without parsing the layout. No participant-level
#' table is attached. Needs the qpdf command line tool, skipped with a message when missing.
attach_data = function(report, cfg, shared, out_pdf) {

  out = file.path(report, "output")
  rd = function(f) if (file.exists(f)) utils::read.csv(f, colClasses = "character") else NULL
  figs = list.files(file.path(out, "figure-data"), pattern = "[.]csv$")
  summary = list(schema = "maniva-reports/report-data/0.1", title = cfg$title, subtitle = cfg$subtitle,
                 type = if (is.null(cfg$type)) "technical" else cfg$type, reporting_year = cfg$reporting_year,
                 period = cfg$period_label, corporate_author = cfg$corporate_author, authors = unlist(cfg$authors),
                 institutions = unlist(cfg$institutions), status = cfg$status, data_source = cfg$data$source,
                 generated_with = "maniva-reports", maniva_citation = shared$maniva_citation, maniva_reports_citation = shared$maniva_reports_citation,
                 overview = rd(file.path(out, "tables", "overview.csv")),
                 reporting_fields = rd(file.path(out, "tables", "reporting-fields.csv")),
                 prms_candidates = rd(file.path(out, "tables", "prms-results.csv")),
                 figures = lapply(figs, function(f) list(file = paste0("figures/", sub("csv$", "png", f)), data = paste0("figure-data/", f))))
  json = file.path(out, "report-data.json")
  jsonlite::write_json(summary, json, auto_unbox = TRUE, pretty = TRUE, null = "null", na = "null")
  files = c(json, file.path(out, "figure-data", figs),
            setdiff(list.files(file.path(out, "tables"), pattern = "[.]csv$", full.names = TRUE), file.path(out, "tables", "map-points.csv")))
  if (!nzchar(Sys.which("qpdf"))) { message("qpdf not found, the PDF has no attachments"); return(invisible(json)) }
  args = c(out_pdf, "--replace-input")
  for (f in files) {
    key = sub(paste0("^", normalizePath(out), "/"), "", normalizePath(f))
    args = c(args, "--add-attachment", f, paste0("--key=", key), paste0("--filename=", key),
             paste0("--mimetype=", if (grepl("json$", f)) "application/json" else "text/csv"), "--")
  }
  system2("qpdf", args)
  invisible(json)

}
