"""Create a two-page, unnumbered working form. It never infers a student activity."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent
doc=Document()
section=doc.sections[0]
section.page_width=Mm(210)
section.page_height=Mm(297)
section.left_margin=section.right_margin=Mm(21)
section.top_margin=section.bottom_margin=Mm(22)
base=doc.styles["Normal"]
base.font.name="Calibri"
base.font.size=Pt(11)
base.font.color.rgb=RGBColor.from_string("142F43")
base.paragraph_format.space_after=Pt(6)
base.paragraph_format.line_spacing=1.12


def write(p,text,size=11,bold=False,colour="142F43"):
    r=p.add_run(text)
    r.font.name="Calibri"
    r.font.size=Pt(size)
    r.font.bold=bold
    r.font.color.rgb=RGBColor.from_string(colour)
    return p


def label(t):
    p=write(doc.add_paragraph(),t,14,True)
    p.paragraph_format.space_before=Pt(9)
    p.paragraph_format.space_after=Pt(5)


def grid(rows,widths,heights):
    tab=doc.add_table(rows=0,cols=len(widths))
    tab.autofit=False
    for col,w in zip(tab.columns,widths):
        col.width=Mm(w)
    for i,values in enumerate(rows):
        line=tab.add_row()
        line.height=Mm(heights[i])
        for j,text in enumerate(values):
            c=line.cells[j]
            c.width=Mm(widths[j])
            sh=OxmlElement("w:shd")
            sh.set(qn("w:fill"),"173851" if not i else "EFF4F6" if i%2 else "F8FAFB")
            c._tc.get_or_add_tcPr().append(sh)
            p=write(c.paragraphs[0],text,10.5,i==0 or j==0,"FFFFFF" if i==0 else "173851")
            p.paragraph_format.space_before=Pt(4)
            p.paragraph_format.space_after=Pt(4)
    return tab


write(section.header.paragraphs[0],"ELEC3801    /    Individual Engineering Project                                      WORKING TEMPLATE",9,True,"446579")
write(section.footer.paragraphs[0],"Junkai Huang    ·    201804121                                      OCS standards question answering",9,False,"446579")
write(doc.add_paragraph(),"Review Document [number]",22,True)
write(doc.add_paragraph(),"Meeting [n]     /     Week [ ]     /     [date]     /     [venue or platform]     /     [participants]",11)
label("1    Meeting record")
write(doc.add_paragraph(),"[Give a concise account of the actual discussion. Distinguish a supervisor’s advice from a suggestion that you brought to the meeting.]")
grid([("Agreed action","Owner","Due","How to verify"),
      ("[Decision or action]","[Name]","[Date]","[Evidence]"),
      ("[Decision or action]","[Name]","[Date]","[Evidence]")],[68,27,26,47],[10,16,16])
label("2    Summary slide")
write(doc.add_paragraph(),"[Use the single slide below at the next meeting. Replace it if a different period or topic applies. Keep one slide only.]",10,False,"4D6475")
grid([("26 December diagnostic","When the standard number is missing"),
      ("Progress","On the same 12 facts phrased in everyday language without an identifier, the top five contained the target 2 times for BM25, 8 for Dense and 9 for Hybrid."),
      ("Challenge","The 12 facts were selected after the main study. The original 64 answerable items all had a known scope. The two hit counts cannot be pooled."),
      ("Proposed next step","Inspect one failure from each ranking, then check whether an alternative clause answers the same question. Keep the original target list fixed.")],
     [49,119],[12,24,24,24])
doc.add_page_break()
write(doc.add_paragraph(),"Progress and reflection",22,True)
write(doc.add_paragraph(),"From [meeting n] to [next meeting or submission]     /     Journal weeks [ ]",11)
label("3    Journal summary")
write(doc.add_paragraph(),"[Which decision changed after the previous meeting? Give an example from your dated journal and describe what you personally checked. Link any running code, page reference or saved result to the decision.]")
grid([("Dated entry","Work completed","Evidence or limitation"),
      ("[Week and date]","[Specific observation]","[File, page or record]"),
      ("[Week and date]","[Specific observation]","[File, page or record]")],[35,66,67],[10,20,20])
label("Reflection")
write(doc.add_paragraph(),"[Which assumption did the evidence challenge? What trade-off did you make? Describe the skill you developed, and one change you would make next time. Use your own observations.]")
label("4    Progress against the Gantt chart")
grid([("Objective","Planned checkpoint","Actual status and reason"),
      ("[O / M]","[Week and criterion]","[Outcome and evidence]"),
      ("[O / M]","[Week and criterion]","[Difference and effect]")],[35,59,74],[10,15,15])
label("5    Next meeting")
write(doc.add_paragraph(),"[State the next action, how you will check it, and a specific question for the supervisor. For the final meeting, record agreed close-out actions and the plan to obtain approval.]")
write(doc.add_paragraph(),"[Remove prompts and the working-template header only after checking the record against the original notes. Record the actual Teams handover and approval separately.]",10,False,"4D6475")
doc.core_properties.title="Review Document · Working template"
doc.core_properties.author="OCS project working materials"
doc.save(HERE/"Review_Document_Working_Template.docx")
