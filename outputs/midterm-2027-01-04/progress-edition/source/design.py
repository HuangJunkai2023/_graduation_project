"""All coordinates are PowerPoint points on the original 960 x 540 canvas."""
from facts import *
from panel_objects import *
from flash_decks import package_zip
import pymupdf as fitz
from zipfile import ZipFile

def intro(p):
    p.text(34,73,892,42,"A reader can ask a question and open the page that supports the answer.",22,NAVY,True)
    data=[['Work planned','Evidence so far','Status'],
      ['Document library','25 standards with source locations','Built'],
      ['Application','Question, answer and source viewer','Working'],
      ['Test questions','100 questions (20 development, 80 test)','Review pending'],
      ['Comparison','400 first attempts across five settings','Grades provisional'],
      ['Final submission','Report draft and demo recording','In progress']]
    p.table(34,137,[209,482,201],data,[43,52,52,52,52,52],18,name='Progress against the project proposal',left=(1,),pad=12)
    for i,row in enumerate(p.tree.findall('.//{*}tr')[1:]):
        cell=row.findall('{*}tc')[-1]
        cell.find('./{*}tcPr/{*}solidFill/{*}srgbClr').set('val',MINT if i<2 else SAND)
        for r in cell.findall('.//{*}rPr'):
            r.set('b','1')
            r.find('./{*}solidFill/{*}srgbClr').set('val',TEAL if i<2 else RUST)
    p.ribbon("The main library has one edition per standard. I still need to verify the grades.",18)

def library(p):
    p.heading(34,74,398,'How I selected the documents',21)
    for j,(num,lab) in enumerate([('1,051','PDF and Word files screened'),('138','candidate records'),('27','eligible standard editions'),('25','standards in the study')]):
        y=124+j*64
        p.text(34,y,91,51,num,29,TEAL if j==3 else BLUE,True,'r')
        p.text(144,y,283,51,lab,18,NAVY,j==3)
        if j<3:p.rule(35,y+56,387)
    p.rule(442,83,1,367)
    p.heading(465,74,463,'The document library in the app',21)
    p.picture('library.png',460,115,473,167,'Document management tab. Counts, PDF and DOCX import.')
    p.rule(466,292,461)
    p.heading(465,302,457,'One passage from the index',19)
    p.picture('procedure.png',465,345,462,65,'TB/T 2074-2020, clause 3.4 on PDF page 6.')
    p.text(465,414,462,34,'TB/T 2074-2020, clause 3.4, PDF page 6',17,GREY)
    p.text(34,381,391,74,'I kept the edition and original location of each passage.',18,BLUE,True)
    p.ribbon("The index contains 3,341 passages. Each has a search vector.",19)

def pipeline(p):
    p.heading(34,74,412,'From the question to the source')
    p.heading(481,74,448,'Three ways to rank the passages')
    p.rule(452,85,1,368)
    for j,word in enumerate(['Ask a question','Check the standard and year','Rank the passages','Screen the top five (Evidence Gate)','Let DeepSeek draft the answer','Check citations and show the source']):
        y=120+58*j
        p.text(34,y,392,38,word,18,WHITE if j==2 else BLUE,True,'ctr',bg=BLUE if j==2 else SKY)
        if j!=5:
            p.rule(228,y+38,3,8)
            p.text(222,y+46,15,10,'',bg=BLUE,role='Rule')
            p.tree[-1].find('.//{*}prstGeom').set('prst','triangle')
            p.tree[-1].find('.//{*}xfrm').set('flipV','1')
    for j,(how,example) in enumerate([
        ('BM25 matches words','Jieba splits Chinese text into words. A rare match like “accuracy” carries more weight.'),
        ('Dense compares meanings','BGE-M3 turns text into vectors. I compare the directions of those vectors.'),
        ('Hybrid combines the scores','I scale each score to the same range, then give each one half the weight.')]):
        y=114+j*114
        p.heading(481,y,449,how,20)
        p.text(481,y+34,445,68,example,18)
        if j<2:p.rule(481,y+109,445)
    p.ribbon('If no passage passes the relevance check, the program stops before calling DeepSeek.',18)

def example(p):
    p.text(34,70,891,43,'How should I tighten the bolt, and what should I check afterwards?',24,NAVY,True)
    p.picture('003.png',30,121,577,253,'26 December Flash replay, Q003. Question, five retrieved passages, answer and source.')
    p.rule(621,126,1,242)
    for j,(key,msg) in enumerate([('1   Ask','Specify the 2020 edition.'),('2   Search','Five passages matched.'),('3   Read the answer','Apply torque slowly. Check for damage or deformation.')]):
        y=120+[0,72,144][j]
        p.text(641,y,287,31,key,19,TEAL if j==2 else BLUE,True)
        p.text(641,y+31,287,72 if j==2 else 34,msg,18)
    p.rule(33,385,894)
    p.picture('procedure.png',33,399,577,84,'Original definition and inspection, PDF file page six, printed page two.')
    p.text(641,393,287,32,'4   Check the citation',19,BLUE,True)
    p.text(641,427,287,55,'TB/T 2074-2020\nClause 3.4, PDF page 6',18)
    p.text(34,489,892,33,'Flash replay, 26 December 2026. The English text summarises the Chinese answer.',15,GREY)

def error(p):
    p.text(34,70,892,44,'How accurate must the torque tester be?',24,NAVY,True)
    p.text(34,126,278,57,'TB/T 2074-2020\nClause 5.6.2, PDF page 10',18,BLUE,True)
    p.picture('instrument.png',314,124,612,58,'The original accuracy requirement is better than ±3%.')
    p.rule(34,193,892)
    p.heading(34,205,415,'The error during text extraction')
    p.heading(482,205,449,'The warning I added')
    p.rule(456,213,1,235)
    for x,c,t,l in [(34,TEAL,'±3%','Original PDF'),(242,RUST,'士3%','Extracted text')]:
        p.text(x,251,201,80,t,49,c,True,'ctr')
        p.text(x,337,201,38,l,19,c,True,'ctr')
    p.text(34,382,409,68,'The program read the plus or minus sign as a Chinese character.',18)
    p.picture('041.png',482,252,444,77,'December Flash replay. A symbol mismatch prompts the reader to inspect the PDF.')
    p.text(482,341,441,104,'The app now checks numbers, signs and units. When they disagree, it asks the reader to check the PDF.',18)
    p.ribbon('A correct answer can trigger this warning when the extracted text is wrong.',18)

def tests(p):
    p.text(34,74,892,49,'20 questions to choose settings. 80 more to test the system.',23,NAVY,True)
    p.text(34,128,892,49,'80 test questions × 5 settings = 400 first attempts',22,BLUE,True,'ctr',bg=SKY)
    p.heading(34,193,466,'Did the right passage reach the top five?',19)
    p.text(34,230,458,37,'64 questions with answers in the library',17,GREY)
    p.chart(1,32,273,448,132,'Top-five hits out of 64 before the Evidence Gate')
    p.text(34,406,452,40,'BM25 found one more passage than Hybrid.',17,BLUE,True)
    p.rule(507,197,1,244)
    p.heading(530,193,395,'What did the checks change?',19)
    p.text(530,236,395,76,'The year check stopped four requests for editions the library lacked.',18)
    p.rule(530,321,392)
    p.text(530,331,395,98,'The Evidence Gate saved four calls. With it on or off, one answer in 80 included an unsupported claim.',18)
    p.text(33,460,894,65,'The same AI assistant drafted the questions and graded the answers.\nThe grades remain provisional until I check them against the original documents.',17,RUST,True,'ctr',bg=SAND)

def close(p):
    p.text(34,77,892,65,'The application works. My next task is to check the evidence behind each grade.',22,NAVY,True)
    for i,(wk,title,desc) in enumerate([('Week 20','Check 100 questions and review 296 grades','Verify each number, unit and condition against the original text.'),('Week 21','Revise the report and record the narration','Document any changes to the scores and explain the remaining limits.'),('Week 24','Complete the submission checks','Test the software, files and video before submission.')]):
        y=160+94*i
        p.text(34,y,144,69,wk,22,BLUE,True,'ctr',bg=SKY)
        p.text(201,y,725,33,title,21,BLUE,True)
        p.text(201,y+36,725,38,desc,18)
        if i<2:p.rule(34,y+81,892)
    p.text(34,431,892,37,'The system supports document study. Railway operating decisions remain outside its scope.',16,GREY)
    p.ribbon('Thank you. I welcome your questions.',22)

def scope(p):
    p.picture("standard.png",32,76,255,375,"Original cover of TB/T 2074-2020. The test example comes from this edition.")
    p.rule(311,86,1,358)
    for i,(title,desc) in enumerate([
      ('How did 15 files yield 25 standards?','Fourteen files contained one standard each. One collection supplied 11 parts with separate numbers and covers.'),
      ('Why did I select 25?','My target was 20 to 30 documents. I chose 25 of the 27 eligible editions and kept two in reserve.'),
      ('Can the library grow?','Readers can add authorised PDF or DOCX files. The research snapshot stays separate from the demo library.')]):
        y=76+i*129
        p.heading(336,y,586,title,20)
        p.text(336,y+34,586,85,desc,18)
        if i<2:p.rule(336,y+125,587)
    p.ribbon('The main test library contained one searchable edition per standard number.',18)

def limits(p):
    p.heading(34,76,435,'Why 400 attempts have 296 grades')
    p.table(34,127,[208,100,111],[['Matching outputs','Grades','Attempts'],['One attempt', '240','240'],['Shared grade','56','160'],['Total','296','400']],rh=44,sz=17.5,right=True,high=(3,),name="Grading groups")
    p.text(34,317,415,125,'Runs share a grade only when the question, answer, claims, status and ordered evidence all match. All nine first attempts that failed citation checks still count.',17.5)
    p.rule(477,82,1,362)
    p.heading(497,76,433,'What a reviewer still needs to check')
    for i,(key,msg) in enumerate([('The same AI drafted and graded','Hiding group names cannot remove the bias of drafting questions and grading answers.'),('A warning can block a correct reply','Later checks flagged 12 of 64 saved replies. Nine initially counted as correct.'),('I plan to review the original pages','I have seen the scores. My own review cannot establish independent agreement.')]):
        y=117+i*113
        p.text(497,y,433,31,key,18,BLUE,True)
        p.text(497,y+31,430,74,msg,17.5)
    p.ribbon('I will keep the original grades and document every change.',18)

def design(rows):
    with ZipFile(BASE) as z:raw={k:z.read(k) for k in z.namelist()}
    pack=raw.copy()
    pack['ppt/media/library.png']=(SRC/'library.png').read_bytes()
    standard=next(k for k in load(CORPUS/'manifest.json')['documents'] if k['standard']=='TBT2074')
    path=ROOT/standard['path']
    assert digest(path)==standard['document_id']
    with fitz.open(path) as pdf:pack['ppt/media/standard.png']=pdf[0].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).tobytes()
    for n,fn in [(2,intro),(3,library),(4,pipeline),(5,example),(6,error),(7,tests),(8,close),(10,scope),(17,limits)]:
        p=Page(pack,n,rows[n-1]['title'])
        fn(p)
        p.save()
    # Copy original native backup exhibits, preserving local relation IDs and the destination notes.
    for n,old in [(11,10),(12,4),(13,6),(14,7),(15,12),(16,14)]:
        path=lambda i:f'ppt/slides/slide{i}.xml'
        relpath=lambda i:f'ppt/slides/_rels/slide{i}.xml.rels'
        slide=E.fromstring(raw[path(old)])
        slide.set('show','0')
        rels=E.fromstring(raw[relpath(old)])
        for r in rels:
            if r.get('Type').endswith('/notesSlide'):r.set('Target',f'../notesSlides/notesSlide{n}.xml')
        pack[path(n)]=xml(slide)
        pack[relpath(n)]=xml(rels)
        p=Page.__new__(Page)
        p.tree=slide.find('.//{*}spTree')
        p.replace(1101,rows[n-1]['title'],role='Title')
        if old in (4,6,7):
            p.tree.find('./{*}sp/{*}spPr/{*}xfrm/{*}ext').set('cx',str(618*UNIT))
            flag=E.fromstring(raw[path(10)]).find('.//{*}spTree').findall('./{*}sp')[1]
            flag.find('.//{*}cNvPr').set('id','1599')
            p.tree.append(flag)
        if old==7:
            p.replace(1102,'Keep a passage if term coverage reaches 20% or raw cosine similarity reaches 0.50.',18)
        pack[path(n)]=xml(slide)
    ct=E.fromstring(pack['[Content_Types].xml'])
    for k in (3,4,5):
        for path in [f'ppt/charts/chart{k}.xml',f'ppt/charts/_rels/chart{k}.xml.rels',f'ppt/embeddings/Chart{k}.xlsx']:
            del pack[path]
            for item in list(ct):
                if item.get('PartName')=='/'+path:ct.remove(item)
    pack['[Content_Types].xml']=xml(ct)
    return pack
