# The stories layout of maniva-reports, for the R renderer
# Status: reviewed-not-executed (written 2026-12-05). It mirrors script/helper/stories.py, which is
#   tested-on-synthetic-data with reports/synthetic-example-annual/stories.yml.
#
# Intent
#   A magazine-style layout for annual reports and key result stories, led by photographs. It adds a
#   full-bleed photo cover, a coloured contents page, an index of story cards, story pages with a
#   lede column, pull quotes and photos, and blocks of key numbers. The text stays plain markdown with
#   a few markers, listed in docs/style-guide.md, so the same content renders in the standard layout.
#
#   Photos come from tricot-workshop, assets/img/photos. Only photos marked yes under Reports in its
#   CREDITS.md are used, each carries its credit, and a small photo never goes on the cover. Each
#   photo is copied into output/photos/ and listed in output/tables/photo-credits.csv, which
#   tests/check-report.py reads. The layout is the team's choice and not the brand of any
#   organisation.

story_esc = function(x) {
  x = gsub("&", "&amp;", x, fixed = TRUE)
  x = gsub("<", "&lt;", x, fixed = TRUE)
  x = gsub(">", "&gt;", x, fixed = TRUE)
  gsub("\"", "&quot;", x, fixed = TRUE)
}


#' Folder of the photo library, from photos.source, MANIVA_PHOTOS or a clone next to this repository
photo_folder = function(cfg, report) {

  tries = c()
  own = cfg$photos$source
  if (!is.null(own)) tries = c(tries, if (grepl("^/", own)) own else file.path(report, own))
  if (nzchar(Sys.getenv("MANIVA_PHOTOS"))) tries = c(tries, Sys.getenv("MANIVA_PHOTOS"))
  root = normalizePath(".")
  for (up in c(dirname(root), dirname(dirname(root)))) tries = c(tries, file.path(up, "tricot-workshop", "assets", "img", "photos"))
  for (t in tries) if (file.exists(file.path(t, "CREDITS.md"))) return(normalizePath(t))
  stop("No photo library found. Clone https://github.com/AgrDataSci/tricot-workshop next to maniva-reports, ",
       "or set MANIVA_PHOTOS or photos.source in report.yml to its assets/img/photos folder.")

}


#' CREDITS.md as a data frame with file, description, credit, use and reports
read_credits = function(folder) {

  lines = readLines(file.path(folder, "CREDITS.md"), encoding = "UTF-8")
  lines = lines[grepl("^\\|", lines) & !grepl("^\\|---", lines)]
  cells = lapply(lines, function(l) trimws(strsplit(sub("^\\|", "", sub("\\|\\s*$", "", l)), "|", fixed = TRUE)[[1]]))
  head = tolower(cells[[1]])
  if (!"reports" %in% head) stop("CREDITS.md of the photo library has no Reports column, so no photo is cleared for reports.")
  df = as.data.frame(do.call(rbind, cells[-1]), stringsAsFactors = FALSE)
  names(df) = head
  df

}


#' A photo library for one report. use() copies a cleared photo and returns its path and credit.
photo_library = function(cfg, report) {

  folder = photo_folder(cfg, report)
  lib = read_credits(folder)
  used = data.frame(file = character(0), role = character(0), credit = character(0), description = character(0),
                    use = character(0), reports = character(0), stringsAsFactors = FALSE)
  use = function(name, role) {
    p = lib[lib$file == name, ]
    if (nrow(p) == 0) stop("Photo ", name, " is not in CREDITS.md of the photo library.")
    if (p$reports != "yes") stop("Photo ", name, " is not cleared for reports (Reports is \"", p$reports, "\" in CREDITS.md).")
    if (role == "cover" && startsWith(p$use, "small")) stop("Photo ", name, " is marked small and would be blurred on the cover.")
    if (grepl("to confirm|unknown", tolower(p$credit))) stop("Photo ", name, " has no confirmed credit.")
    dest = file.path(report, "output", "photos", name)
    dir.create(dirname(dest), showWarnings = FALSE, recursive = TRUE)
    file.copy(file.path(folder, name), dest, overwrite = TRUE)
    if (!any(used$file == name & used$role == role)) {
      used <<- rbind(used, data.frame(file = name, role = role, credit = p$credit, description = p$description,
                                      use = p$use, reports = p$reports, stringsAsFactors = FALSE))
    }
    list(src = paste0("output/photos/", name), credit = p$credit)
  }
  write = function() {
    path = file.path(report, "output", "tables", "photo-credits.csv")
    dir.create(dirname(path), showWarnings = FALSE, recursive = TRUE)
    utils::write.csv(used, path, row.names = FALSE)
    path
  }
  list(use = use, write = write)

}

credit_line = function(credit) paste0("<span class=\"credit\">Photo ", story_esc(credit), "</span>")


#' Story colours of the theme, each with the text colour that reads on it
story_palette = function(theme) {

  cols = unlist(theme$story_colours)
  if (is.null(cols)) cols = c(theme$colours$primary, theme$colours$accent_dark)
  # the text colour with the higher contrast ratio on the story colour, white or ink
  lum = function(h) {
    v = grDevices::col2rgb(h)[, 1] / 255
    v = ifelse(v <= 0.03928, v / 12.92, ((v + 0.055) / 1.055)^2.4)
    sum(c(0.2126, 0.7152, 0.0722) * v)
  }
  ratio = function(a, b) { l = sort(c(lum(a), lum(b)), decreasing = TRUE); (l[1] + 0.05) / (l[2] + 0.05) }
  ink = vapply(cols, function(c) if (ratio(c, "#FFFFFF") >= ratio(c, "#010D09")) "#FFFFFF" else "#010D09", character(1))
  data.frame(bg = cols, ink = unname(ink), stringsAsFactors = FALSE)

}

story_attrs = function(s) {
  m = regmatches(s, gregexpr("(\\w+)=(\"[^\"]*\"|\\S+)", s, perl = TRUE))[[1]]
  out = list()
  for (x in m) out[[sub("=.*$", "", x)]] = gsub("^\"|\"$", "", sub("^[^=]*=", "", x))
  out
}

first_sentence = function(x, limit = 150) {
  t = trimws(gsub("<[^>]+>", "", x))
  s = sub("^(.+?[.!?])(\\s.*)?$", "\\1", t, perl = TRUE)
  if (nchar(s) <= limit) s else paste0(sub("\\s+\\S*$", "", substr(s, 1, limit)), "...")
}


#' Apply the story markers to the body HTML. Returns the body and the list of stories.
stories_body = function(body, cfg, theme, photos) {

  pal = story_palette(theme)
  found = list()

  # photos in the text, ![Description](photo:file.jpg), with the credit on the photo
  pat_img = "<p><img src=\"photo:([^\"]+)\" alt=\"([^\"]*)\" ?/?></p>"
  for (h in regmatches(body, gregexpr(pat_img, body, perl = TRUE))[[1]]) {
    p = photos$use(sub(pat_img, "\\1", h, perl = TRUE), "text")
    body = sub(h, paste0("<figure class=\"photo\"><img src=\"", p$src, "\" alt=\"", sub(pat_img, "\\2", h, perl = TRUE), "\">",
                        credit_line(p$credit), "</figure>"), body, fixed = TRUE)
  }

  # story sections, a heading followed by <!-- story: ... -->. The title may not run past its own heading.
  pat = "(?s)<h2 id=\"(sec-[0-9]+)\"[^>]*>((?:(?!</h2>).)*)</h2>\\s*<!-- story:(.*?)-->(.*?)(?=<h2[ >]|<!-- end-stories -->|$)"
  for (h in regmatches(body, gregexpr(pat, body, perl = TRUE))[[1]]) {
    hid = sub(pat, "\\1", h, perl = TRUE)
    title = sub(pat, "\\2", h, perl = TRUE)
    a = story_attrs(sub(pat, "\\3", h, perl = TRUE))
    inner = sub(pat, "\\4", h, perl = TRUE)
    k = ((if (is.null(a$colour)) length(found) + 1 else as.integer(a$colour)) - 1) %% nrow(pal) + 1
    lede = regmatches(inner, regexpr("(?s)<p>.*?</p>", inner, perl = TRUE))
    lede_html = if (length(lede) == 1) sub("(?s)^<p>(.*)</p>$", "\\1", lede, perl = TRUE) else ""
    rest = if (length(lede) == 1) sub(lede, "", inner, fixed = TRUE) else inner
    quotes = regmatches(rest, gregexpr("(?s)<blockquote>.*?</blockquote>", rest, perl = TRUE))[[1]]
    for (q in quotes) rest = sub(q, "", rest, fixed = TRUE)
    pic = ""; thumb = ""
    if (!is.null(a$photo)) {
      p = photos$use(a$photo, "story")
      pic = paste0("<figure class=\"photo\"><img src=\"", p$src, "\" alt=\"\">", credit_line(p$credit), "</figure>")
      thumb = p$src
    }
    found[[length(found) + 1]] = list(id = hid, title = title, lede = first_sentence(lede_html), colour = pal$bg[k], ink = pal$ink[k], photo = thumb)
    group = if (is.null(a$group)) "" else paste0("<div class=\"group\">", story_esc(a$group), "</div>")
    new = paste0("<section class=\"storypage\" style=\"--story: ", pal$bg[k], "; --story-ink: ", pal$ink[k], "\">", group,
                 "<h2 id=\"", hid, "\" class=\"story-title\">", title, "</h2><div class=\"storycols\"><aside><p class=\"lede\">", lede_html, "</p>",
                 pic, paste(sub("<blockquote>", "<blockquote class=\"pull\">", quotes, fixed = TRUE), collapse = ""),
                 "</aside><div class=\"storybody\">", rest, "</div></div></section>")
    body = sub(h, new, body, fixed = TRUE)
  }
  body = gsub("<!-- end-stories -->", "", body, fixed = TRUE)

  # index of story cards, with the page of each story
  cards = paste(vapply(found, function(s) paste0(
    "<a class=\"storycard\" href=\"#", s$id, "\" style=\"--story: ", s$colour, "; --story-ink: ", s$ink, "\">",
    if (nzchar(s$photo)) paste0("<div class=\"pic\"><img src=\"", s$photo, "\" alt=\"\"></div>") else "<div class=\"pic\"></div>",
    "<div class=\"txt\"><h3>", s$title, "</h3><p>", story_esc(s$lede), "</p><span class=\"pg\">Page {{PG:", sub("sec-", "", s$id), "}}</span></div></a>"),
    character(1)), collapse = "")
  body = gsub("(<p>)?<!-- story-index -->(</p>)?", paste0("<div class=\"storycards\">", gsub("\\", "\\\\", cards, fixed = TRUE), "</div>"), body, perl = TRUE)

  # blocks of key numbers, a list whose items open with a bold number
  pat_n = "(?s)(<p>)?<!-- numbers -->(</p>)?\\s*<ul>(.*?)</ul>"
  for (h in regmatches(body, gregexpr(pat_n, body, perl = TRUE))[[1]]) {
    items = regmatches(h, gregexpr("(?s)<li>\\s*(?:<p>)?<strong>(.*?)</strong>\\s*(.*?)(?:</p>)?\\s*</li>", h, perl = TRUE))[[1]]
    blocks = vapply(seq_along(items), function(i) {
      n = sub("(?s)^.*?<strong>(.*?)</strong>.*$", "\\1", items[i], perl = TRUE)
      l = sub("(?s)^.*?</strong>\\s*(.*?)(?:</p>)?\\s*</li>$", "\\1", items[i], perl = TRUE)
      k = (i - 1) %% nrow(pal) + 1
      paste0("<div class=\"numberblock\" style=\"--story: ", pal$bg[k], "; --story-ink: ", pal$ink[k], "\"><div class=\"n\">", n,
             "</div><div class=\"l\">", l, "</div></div>")
    }, character(1))
    body = sub(h, paste0("<div class=\"numberblocks\">", paste(blocks, collapse = ""), "</div>"), body, fixed = TRUE)
  }
  list(body = body, stories = found)

}


#' Full-bleed photo cover
stories_cover = function(cfg, photos, logos_html, status_html) {

  name = cfg$cover_photo$photo
  pic = ""
  if (!is.null(name)) {
    p = photos$use(name, "cover")
    pic = paste0("<img class=\"bg\" src=\"", p$src, "\" alt=\"\">", credit_line(p$credit))
  }
  tiles = paste(vapply(cfg$highlights, function(t) paste0("<div class=\"tile\"><div class=\"n\">", story_esc(as.character(t$value)),
                                                          "</div><div class=\"l\">", story_esc(t$label), "</div></div>"), character(1)), collapse = "")
  paste0("<section class=\"cover stories\">", pic, "<div class=\"shade\"></div>",
         if (nzchar(logos_html)) paste0("<div class=\"logochip\">", logos_html, "</div>") else "",
         "<div class=\"titleblock\"><div class=\"kicker\">", story_esc(cfg$kicker), "</div><h1>", story_esc(cfg$title), "</h1>",
         "<div class=\"sub\">", story_esc(cfg$subtitle), "</div>",
         if (nzchar(tiles)) paste0("<div class=\"tiles\">", tiles, "</div>") else "",
         "<div class=\"meta\"><span>", story_esc(as.character(cfg$date)), "</span>", status_html, "</div></div></section>")

}


#' Full-page contents on the theme colour. Stories carry a dot of their colour.
stories_contents = function(heads, found) {

  col = setNames(vapply(found, function(s) s$colour, character(1)), vapply(found, function(s) s$id, character(1)))
  items = vapply(seq_len(nrow(heads)), function(i) {
    hid = paste0("sec-", i)
    dot = if (hid %in% names(col)) paste0("<span class=\"dot\" style=\"background: ", col[[hid]], "\"></span>") else "<span class=\"dot\"></span>"
    paste0("<li><a href=\"#", hid, "\">", dot, "<span class=\"nm\">", heads$nm[i], "</span><span class=\"pg\">{{PG:", i, "}}</span></a></li>")
  }, character(1))
  paste0("<section class=\"contents stories\"><h2>Contents</h2><ol>", paste(items, collapse = ""), "</ol></section>")

}


#' @font-face rules for the bundled Barlow, with paths relative to the report folder
stories_font_css = function(report, family = "Barlow") {

  depth = length(strsplit(substring(normalizePath(report), nchar(normalizePath(".")) + 2), "/")[[1]])
  rel = paste(c(rep("..", depth), "template", "fonts", "barlow"), collapse = "/")
  faces = list(c("400", "normal", "400-normal"), c("400", "italic", "400-italic"), c("500", "normal", "500-normal"),
               c("600", "normal", "600-normal"), c("700", "normal", "700-normal"), c("800", "normal", "800-normal"))
  paste(vapply(faces, function(f) paste0("@font-face { font-family: \"", family, "\"; font-weight: ", f[1], "; font-style: ", f[2],
                                         "; src: url(\"", rel, "/barlow-latin-", f[3], ".woff2\") format(\"woff2\"); }"), character(1)), collapse = "\n")

}


#' Story markers out, photos in as files with their credit line, for the Word version
stories_docx_markdown = function(md, photos) {

  pat = "!\\[([^]]*)\\]\\(photo:([^)]+)\\)"
  for (h in unique(regmatches(md, gregexpr(pat, md, perl = TRUE))[[1]])) {
    p = photos$use(sub(pat, "\\2", h, perl = TRUE), "text")
    md = gsub(h, paste0("![", sub(pat, "\\1", h, perl = TRUE), "](", p$src, "){width=12cm}\n\n*Photo ", p$credit, "*"), md, fixed = TRUE)
  }
  pat_s = "<!-- story:(.*?)-->\n?"
  for (h in unique(regmatches(md, gregexpr(pat_s, md, perl = TRUE))[[1]])) {
    a = story_attrs(sub(pat_s, "\\1", h, perl = TRUE))
    out = if (is.null(a$group)) "" else paste0("*", a$group, "*\n\n")
    if (!is.null(a$photo)) {
      p = photos$use(a$photo, "story")
      out = paste0(out, "![](", p$src, "){width=12cm}\n\n*Photo ", p$credit, "*\n\n")
    }
    md = gsub(h, out, md, fixed = TRUE)
  }
  md

}
