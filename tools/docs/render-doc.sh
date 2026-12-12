#!/usr/bin/env bash
# Render a Markdown document to a brand-styled HTML + PDF pair.
#
#   tools/docs/render-doc.sh <input.md> [--rtl]
#
# Produces <input>.html and <input>.pdf beside the source.
#
# The Markdown file is the single source: the HTML and the PDF are generated and
# may be regenerated at any time. That is the opposite of the hand-written
# HTML/PDF documents in docs/03-hardware/, where the HTML *is* the source —
# do not mix the two conventions for one document.
#
# --rtl switches the page to Arabic (dir="rtl", IBM Plex Sans Arabic). Latin runs
# inside Arabic prose still need explicit isolation, which Markdown cannot express;
# an Arabic document with inline Latin technical terms should be authored as HTML
# instead. See docs/00-project-overview/leak-detection-methods-ar.html.
set -euo pipefail

SRC="${1:?usage: render-doc.sh <input.md> [--rtl]}"
RTL=""
[ "${2:-}" = "--rtl" ] && RTL="1"

command -v pandoc >/dev/null || { echo "pandoc not found" >&2; exit 1; }
BROWSER="$(command -v google-chrome || command -v chromium || true)"
[ -n "$BROWSER" ] || { echo "no chrome/chromium found" >&2; exit 1; }

BASE="${SRC%.md}"
TITLE="$(head -1 "$SRC" | sed 's/^#* *//')"

if [ -n "$RTL" ]; then
  HTML_ATTR='lang="ar" dir="rtl"'
  BODY_FONT='"IBM Plex Sans Arabic","Noto Kufi Arabic",sans-serif'
  BODY_SIZE='8.5pt'; BODY_LH='1.62'; FOOTSPACE='6mm'
else
  HTML_ATTR='lang="en"'
  BODY_FONT='"IBM Plex Sans","Noto Sans",sans-serif'
  BODY_SIZE='8.4pt'; BODY_LH='1.45'; FOOTSPACE='5mm'
fi

{
cat <<HEAD
<!DOCTYPE html>
<html ${HTML_ATTR}>
<head>
<meta charset="utf-8">
<title>MawjaLab — A1 Water Leak Detector — ${TITLE}</title>
<style>
  :root{ --paper:#FAFAF7; --ink:#22262B; --copper:#B85C1F; --grey:#9AA0A6;
         --rule:#D8D4CC; --surface:#F2EFEA; }
  @page{ size:A4; margin:12mm 12mm 10mm 12mm; }
  *{ box-sizing:border-box; }
  html,body{ margin:0; padding:0; }
  body{ background:var(--paper); color:var(--ink); font-family:${BODY_FONT};
        font-weight:400; font-size:${BODY_SIZE}; line-height:${BODY_LH};
        -webkit-print-color-adjust:exact; print-color-adjust:exact; }
  code,tt{ font-family:"IBM Plex Mono","DejaVu Sans Mono",monospace; font-size:0.93em; }
  .en{ direction:ltr; unicode-bidi:isolate; font-family:"IBM Plex Sans",sans-serif; }
  .v{ direction:ltr; unicode-bidi:isolate; font-family:"IBM Plex Mono",monospace; font-size:0.93em; }

  .brandbar{ display:flex; align-items:center; justify-content:space-between;
             border-bottom:2px solid var(--copper); padding-bottom:5px; margin-bottom:11px; }
  .lockup{ display:flex; align-items:center; gap:9px; direction:ltr; }
  .lockup svg{ width:34px; height:auto; display:block; }
  .word{ font-family:"IBM Plex Sans",sans-serif; font-size:14pt; font-weight:700; }
  .word .lab{ color:var(--copper); }
  .arname{ font-family:"IBM Plex Sans Arabic",sans-serif; font-size:11pt; color:var(--grey); direction:rtl; }

  h1{ font-size:16pt; font-weight:700; margin:0 0 7px; letter-spacing:-0.01em; line-height:1.3; }
  h1+blockquote{ margin-top:0; }
  h2{ font-size:11pt; font-weight:700; margin:13px 0 5px; border-bottom:1px solid var(--rule);
      padding-bottom:2px; break-after:avoid; page-break-after:avoid; break-inside:avoid; }
  h3{ font-size:9.2pt; font-weight:700; margin:9px 0 3px; color:var(--copper);
      break-after:avoid; page-break-after:avoid; }
  h4{ font-size:8.6pt; font-weight:600; margin:7px 0 3px; break-after:avoid; }
  p{ margin:0 0 6px; }
  b,strong{ font-weight:600; }
  ul,ol{ margin:0 0 7px; padding-inline-start:16px; }
  li{ margin-bottom:2px; }

  blockquote{ background:var(--surface); border-inline-start:2px solid var(--copper);
              border-radius:0 3px 3px 0; padding:7px 11px; margin:8px 0 10px;
              font-size:0.95em; break-inside:avoid; }
  blockquote p:last-child{ margin-bottom:0; }

  table{ width:100%; border-collapse:collapse; margin:4px 0 9px; font-size:7.6pt; }
  th{ text-align:start; font-weight:600; font-size:6.8pt; text-transform:uppercase;
      letter-spacing:0.05em; color:var(--grey); border-bottom:1px solid var(--rule);
      padding:2px 7px 2px 0; vertical-align:bottom; }
  td{ padding:3px 7px 3px 0; border-bottom:1px solid #D8D4CC; vertical-align:top; }
  tr:last-child td{ border-bottom:none; }

  hr{ border:none; border-top:1px solid var(--rule); margin:11px 0; }

  .pagewrap{ width:100%; border-collapse:collapse; margin:0; font-size:inherit; }
  .pagewrap > tbody > tr > td, .pagewrap > tfoot > tr > td{ padding:0; border:none; vertical-align:top; }
  .footspace{ height:${FOOTSPACE}; }
  footer{ position:fixed; bottom:0; left:0; right:0; background:var(--paper);
          font-size:6.7pt; color:var(--grey); border-top:1px solid var(--rule);
          padding-top:3px; display:flex; justify-content:space-between; }
  footer .lat{ direction:ltr; unicode-bidi:isolate; font-family:"IBM Plex Sans",sans-serif; }
</style>
</head>
<body>

<footer>
  <span>MawjaLab · A1 Water Leak Detector · ${TITLE}</span>
  <span class="lat">mawjalab.com · hello@mawjalab.com</span>
</footer>

<table class="pagewrap">
<tfoot><tr><td><div class="footspace"></div></td></tr></tfoot>
<tbody><tr><td>

<div class="brandbar">
  <div class="lockup">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 432 220" role="img" aria-label="MawjaLab">
      <path d="M 45 110 H 68 C 86 18, 122 18, 142 110 C 162 202, 198 202, 216 110 L 216 40 H 290 V 180 H 364 V 110 H 387"
            fill="none" stroke="#B85C1F" stroke-width="30" stroke-linecap="butt" stroke-linejoin="round"/>
      <circle cx="36" cy="110" r="15.5" fill="none" stroke="#B85C1F" stroke-width="13"/>
      <circle cx="396" cy="110" r="15.5" fill="none" stroke="#B85C1F" stroke-width="13"/>
    </svg>
    <span class="word">Mawja<span class="lab">Lab</span></span>
  </div>
  <span class="arname">موجة لاب</span>
</div>
HEAD

pandoc -f gfm -t html5 "$SRC"

cat <<'TAIL'

</td></tr></tbody>
</table>

</body>
</html>
TAIL
} > "${BASE}.html"

"$BROWSER" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$(realpath "${BASE}.pdf")" \
  "file://$(realpath "${BASE}.html")" >/dev/null 2>&1

echo "rendered: ${BASE}.html + ${BASE}.pdf"
