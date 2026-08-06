#!/usr/bin/env python3
"""Build the published copies of the Life in the UK practice app.

The vault file is the source of truth:
    C:\\Users\\szain\\Vaults\\ILR\\Life in the UK Test\\Practice Test.html

From it this writes:
  1. index.html in this repo  = master + site nav + the legal footer
  2. Practice Test.artifact.html in the vault = master with the outer
     html/head/body tags stripped, ready to paste into a Claude artifact

Run it after editing the master, then commit and push. Written 2026-08-06 to
replace the old "copy it over and re-apply the footer by hand" step, which had
drifted out of date.
"""
import pathlib
import sys

MASTER = pathlib.Path(r"C:\Users\szain\Vaults\ILR\Life in the UK Test\Practice Test.html")
REPO_INDEX = pathlib.Path(__file__).with_name("index.html")
ARTIFACT = MASTER.with_name("Practice Test.artifact.html")

NAV_STYLE = """<style>
.sitenav{display:flex;gap:.4rem;flex-wrap:wrap;align-items:center;font-size:.78rem;max-width:46rem;margin:0 auto;padding:.55rem max(.85rem,env(safe-area-inset-left));}
.sitenav a{color:inherit;opacity:.62;text-decoration:none;border:1px solid currentColor;border-radius:99px;padding:.25rem .6rem;}
.sitenav a:hover{opacity:1}
.sitenav a[aria-current]{opacity:1;font-weight:600}
.sitenav .n{opacity:.45;margin-right:.15rem}
</style>
"""

NAV = ('<nav class="sitenav"><span class="n">Life in the UK:</span>'
       '<a href="./" aria-current="page">Practice quiz</a>'
       '<a href="timeline.html">History timeline</a>'
       '<a href="at-a-glance.html">At a glance</a></nav>\n\n')

OLD_FOOTER = ("<footer>Question bank written from the official handbook (3rd edition) notes "
              "in the ILR vault. Pass mark on the real test: 18/24.</footer>")

PUBLIC_FOOTER = """<footer>
  <p>Questions written from the official handbook (3rd edition). Pass mark on the real test: 18/24.</p>
  <p>Unofficial practice tool, not affiliated with the Home Office. Book your test at <a href="https://www.gov.uk/life-in-the-uk-test">gov.uk/life-in-the-uk-test</a>.</p>
  <p>Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>. Free to use and share.</p>
</footer>"""


def require(condition, message):
    if not condition:
        sys.exit("build failed: " + message)


def main():
    src = MASTER.read_text(encoding="utf-8")
    require(OLD_FOOTER in src, "the master's footer line has changed, update OLD_FOOTER")
    require("</head>\n<body>\n" in src, "the master's head/body boundary has changed")

    # 1. public site
    public = src.replace("</head>\n", NAV_STYLE + "</head>\n", 1)
    public = public.replace("<body>\n", "<body>\n" + NAV, 1)
    public = public.replace(OLD_FOOTER, PUBLIC_FOOTER, 1)
    REPO_INDEX.write_text(public, encoding="utf-8")

    # 2. artifact copy: no doctype/html/head/body wrapper
    body = src.split("</head>\n<body>\n", 1)[1]
    style = src.split("<style>", 1)[1].split("</style>", 1)[0]
    artifact = "<style>" + style + "</style>\n\n\n" + body
    artifact = artifact.rsplit("</script>", 1)[0] + "</script>"
    ARTIFACT.write_text(artifact, encoding="utf-8")

    qs = src.count('\n{"c":')
    print(f"built from master ({qs} questions)")
    print(f"  {REPO_INDEX}")
    print(f"  {ARTIFACT}")


if __name__ == "__main__":
    main()
