from deck import *
import pymupdf as fitz
import cv2
from report import sections,title,path
v=O/'validation'
doc=fitz.open(ppt.with_suffix('.pdf'))
assert len(doc)==19
def norm(s):return re.sub(r'\s+','',s)
receipt={}
thumb=Image.new('RGB',(4*386,5*218),'#bacbdd')
def image(p,w):
    a=p.get_pixmap(matrix=fitz.Matrix(w/p.rect.width,w/p.rect.width))
    return Image.frombytes('RGB',(a.width,a.height),a.samples)
with zipfile.ZipFile(ppt) as z:
    assert not z.testzip()
    for i,p in enumerate(doc,1):
        img=image(p,1600)
        img.save(O/f'previews/{i:02}.png')
        thumb.paste(img.resize((382,215),Image.Resampling.LANCZOS),((i-1)%4*386,(i-1)//4*218))
        sp=E.fromstring(z.read('ppt/slides/slide%d.xml'%i))
        rels=E.fromstring(z.read(f'ppt/slides/_rels/slide{i}.xml.rels'))
        note=posixpath.normpath(posixpath.join('ppt/slides',next(x.get('Target') for x in rels if x.get('Type').endswith('/notesSlide'))))
        txt=''.join(t.text or '' for t in E.fromstring(z.read(note)).iter(A+'t'))
        assert all(norm(t) in norm(txt) for t in rows[i-1][2:]),(i,txt)
        body=' '.join(t.text or '' for t in sp.iter(A+'t'))
        assert '请输入' not in body and '某某' not in body and '/ 22' not in body
        if i==1:assert norm(title) in norm(body)
        for b in p.get_text('blocks'):
            if b[6]==0:assert b[0]>=-1 and b[1]>=-1 and b[2]<=p.rect.width+1 and b[3]<=p.rect.height+1,(i,b)
        miss=[t.text for t in sp.iter(A+'t') if t.text and norm(t.text) not in norm(p.get_text())]
        if miss:print('Check reading order',i,str(miss)[:150])
        receipt[i]=dict(editable_runs=len(list(sp.iter(A+'t'))),notes_ok=True)
thumb.save(O/'previews/overview.png')
print('Slides OK')
form=fitz.open(path.with_suffix('.pdf'));assert len(form)==5
for i,p in enumerate(form,1):
    image(p,1000).save(O/f'previews/report-{i}.png')
sheet=Image.new('RGB',(3*413,2*585),'#eeeeee')
for j,p in enumerate(form):
    sheet.paste(image(p,408),((j%3)*413,(j//3)*585))
    assert len(p.get_images())==[1,2,1,1,1][j]
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2))
    rgb=pix.samples
    assert rgb[::3]==rgb[1::3]==rgb[2::3],f'Non-monochrome pixels on page {j+1}'
    assert all(s['color']==0 for b in p.get_text('dict',flags=0)['blocks']
               for line in b.get('lines',[]) for s in line['spans'] if s['text'].strip())
    for b in p.get_text('blocks'):
        assert 0<=b[0]<b[2]<=p.rect.width and 0<=b[1]<b[3]<=p.rect.height
sheet.save(O/'previews/report-overview.png')
words=0
for j,(page,sect) in enumerate(zip([1,2,3,4,4],sections)):
    printed=norm(form[page].get_text())
    for item in sect:
        if isinstance(item,str):
            words+=len(item.split())
            assert norm(item) in printed,(j,item)
        elif item[0]=='table':
            for row in item[2]:assert norm(''.join(row)) in printed,(j,row)
        else:assert norm(item[-1]) in printed,(j,item)
with zipfile.ZipFile(path) as package:
    body=E.fromstring(package.read('word/document.xml'))
    assert len(body.findall('.//{*}tbl'))==2
    assert len(body.findall('.//{*}drawing'))==1
    assert '请用英文填写' not in ''.join(body.itertext())
print(words,'English prose words')
for page in [0,1]:assert norm(title) in norm(form[page].get_text())
assert '指导教师（签字）' in norm(form[-1].get_text())
print('Form OK')
video=cv2.VideoCapture(str(O/'show/OCS_Demo.mp4'));count=0
expect=int(video.get(cv2.CAP_PROP_FRAME_COUNT))
secs=expect/video.get(cv2.CAP_PROP_FPS)
while True:
    ok,frame=video.read()
    if not ok:break
    count+=1
video.release()
assert count==expect and secs>40
voice=json.loads((v/'voice.json').read_text(encoding='utf-8-sig'))
print('video',count,secs,'timing',sum(plan),sum(voice['seconds']))
(v/'delivery.json').write_text(json.dumps(dict(renderer='Windows Word and PowerPoint',slides=receipt,report_pages=len(form),report_figures=1,report_tables=1,report_monochrome=True,report_body_words=words,video_frames=count,seconds=secs,voice_seconds=sum(voice['seconds']),slots=plan,words=sum(len(row[2].split()) for row in rows[:14])),indent=2)+'\n',encoding='utf8')
