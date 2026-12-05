# Lay out a report as HTML and PDF
# Status: not executed yet (written 2026-11-19)
#
# Run from the repository root with
#   Rscript script/03-render.R reports/<folder> [settings.yml]
# The optional second argument names another settings file in the report folder, such as stories.yml.
# Needs Google Chrome or Chromium for the PDF, and pandoc for the Word version.

library("yaml")
library("commonmark")
library("pagedown")
library("rmarkdown")   # pandoc, for the Word version

args = commandArgs(trailingOnly = TRUE)
report = if (length(args) > 0) args[1] else stop("give the report folder")

source("script/helper/read-trials.R")
source("script/helper/render.R")
source("script/helper/stories.R")

pdf = render_report(report, if (length(args) > 1) args[2] else "report.yml")

cat("Report written to", paste(pdf, collapse = " and "), "\n")
