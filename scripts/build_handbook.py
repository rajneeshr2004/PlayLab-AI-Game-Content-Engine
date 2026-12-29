"""Build the DOCX and PDF from the paginated Markdown study source."""
from pathlib import Path
from html import escape
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepInFrame
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

root=Path(__file__).resolve().parents[1]
base=root/"docs/PROJECT_AND_INTERVIEW_HANDBOOK"
pages=base.with_suffix(".md").read_text(encoding="utf-8").split("<!-- page -->")
doc=Document()
section=doc.sections[0]
section.page_width=Mm(210)
section.page_height=Mm(297)
section.top_margin=Mm(19)
section.bottom_margin=Mm(18)
section.left_margin=Mm(20)
section.right_margin=Mm(20)
normal=doc.styles["Normal"]
normal.font.name="Calibri"
normal.font.size=Pt(10.5)
normal.paragraph_format.space_after=Pt(5)
normal.paragraph_format.line_spacing=1.12
for name,size,color in [("Title",29,"171722"),("Heading 1",19,"322260"),("Heading 2",12,"433078")]:
    st=doc.styles[name]
    st.font.name="Calibri";st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string(color)
    st.paragraph_format.space_before=Pt(8);st.paragraph_format.space_after=Pt(4)
header=section.header.paragraphs[0]
header.text="PLAYLAB  /  STUDY HANDBOOK"
header.style="Caption"
foot=section.footer.paragraphs[0]
foot.alignment=2
foot.add_run("PlayLab  •  ")
field=OxmlElement("w:fldSimple");field.set(qn("w:instr"),"PAGE");foot._p.append(field)

fontdir=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"
if (fontdir/"arial.ttf").exists():
    pdfmetrics.registerFont(TTFont("PlayArial",str(fontdir/"arial.ttf")))
    pdfmetrics.registerFont(TTFont("PlayArialBold",str(fontdir/"arialbd.ttf")))
    regular,bold="PlayArial","PlayArialBold"
    if (fontdir/"consola.ttf").exists():
        pdfmetrics.registerFont(TTFont("PlayMono",str(fontdir/"consola.ttf")))
else:
    regular,bold="Helvetica","Helvetica-Bold"
styles={
 "title":ParagraphStyle("title",fontName=bold,fontSize=25,leading=30,textColor=colors.HexColor("#171722"),spaceAfter=12),
 "h1":ParagraphStyle("h1",fontName=bold,fontSize=17,leading=21,textColor=colors.HexColor("#322260"),spaceAfter=9),
 "h2":ParagraphStyle("h2",fontName=bold,fontSize=11,leading=14,textColor=colors.HexColor("#433078"),spaceBefore=6,spaceAfter=3),
 "code":ParagraphStyle("code",fontName="PlayMono" if "PlayMono" in pdfmetrics.getRegisteredFontNames() else "Courier",fontSize=9,leading=12,textColor=colors.HexColor("#433078"),spaceAfter=2),
 "body":ParagraphStyle("body",fontName=regular,fontSize=11,leading=15,textColor=colors.HexColor("#242431"),spaceAfter=5)
}
pdf=SimpleDocTemplate(str(base.with_suffix(".pdf")),pagesize=A4,leftMargin=57,rightMargin=57,topMargin=55,bottomMargin=51)
story=[]
for index,page in enumerate(pages):
    flows=[]
    if index: doc.add_page_break()
    in_code=False
    if index==0: flows.append(Spacer(1,65))
    for line in page.strip().splitlines():
        line=line.strip()
        if not line: continue
        if line.startswith("```"):
            in_code=not in_code
            continue
        if in_code:
            p=doc.add_paragraph()
            p.add_run(line).font.name="Consolas"
            p.paragraph_format.space_after=Pt(2)
            flows.append(Paragraph(escape(line),styles["code"]))
            continue
        if line.startswith("## "):
            text=line[3:]; style="h2"; docstyle="Heading 2"
        elif line.startswith("# "):
            text=line[2:];style="title" if index==0 else "h1";docstyle="Title" if index==0 else "Heading 1"
        else:
            text=line;style="body";docstyle="Normal"
        paragraph=doc.add_paragraph(text,style=docstyle)
        if index==0 and docstyle=="Title": paragraph.paragraph_format.space_before=Pt(65)
        flows.append(Paragraph(escape(text),styles[style]))
    if index: story.append(PageBreak())
    story.append(KeepInFrame(A4[0]-114,A4[1]-106,flows,mode="shrink"))
def decorate(canvas,doc):
    canvas.setFont(regular,8)
    canvas.setFillColor(colors.HexColor("#676579"))
    canvas.drawString(57,A4[1]-32,"PLAYLAB  /  STUDY HANDBOOK")
    canvas.drawRightString(A4[0]-57,29,f"PlayLab  |  {doc.page}")
doc.save(str(base.with_suffix(".docx")))
pdf.build(story,onFirstPage=decorate,onLaterPages=decorate)
print(f"Built {len(pages)} study sections.")
