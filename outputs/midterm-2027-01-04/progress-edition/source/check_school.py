"""Compare the exported file with the Word content, form, and referenced checks."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json, re, unicodedata
from lxml import etree as ET
import pymupdf as fitz

FOLDER=Path(__file__).resolve().parents[1]/'school'
NAME='5.2023115799_黄俊凯_中期检查报告'
def signed_file(p):
    return sha256(p.read_bytes()).hexdigest()
def flat(t):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',t)).replace('\xad','')
def check(root=FOLDER):
    path=root/(NAME+'.docx')
    pdf=path.with_suffix('.pdf')
    with ZipFile(path) as z:
        assert z.testzip() is None
        xml=ET.fromstring(z.read('word/document.xml'))
        assert not xml.xpath('//*[local-name()="del" or local-name()="ins" or local-name()="commentRangeStart"]')
        assert len(xml.findall('.//{*}tbl'))==3
        assert len(xml.findall('.//{*}drawing'))==3
        paras=[flat(''.join(p.itertext())) for p in xml.findall('.//{*}p')]
    anchors=[['2023115799','黄俊凯','黄德青'],['题目类型','Q003','Q041','Fig. 2','Research questions'],['Table 1','3,341','252','400','744','296','240','160'],['Table 2','62/64','49/64','61/64','59/64','45/64','57/64','0/68','13/16','16/16','14/16','0/64'],['Week 20','Week 21','Weeks 22–23','Week 24','Limits of the current evidence','指导教师（签字）']]
    checks=[]
    with fitz.open(pdf) as doc:
        assert len(doc)==5
        full=''
        for i,page in enumerate(doc):
            text=flat(page.get_text())
            full+=text
            for term in anchors[i]:assert flat(term) in text,(i,term)
            assert '�' not in text
            pix=page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),colorspace=fitz.csRGB,alpha=False)
            rgb=pix.samples
            assert rgb[::3]==rgb[1::3]==rgb[2::3],i+1
            words=page.get_text('words')
            assert all(page.rect.contains(fitz.Rect(*w[:4])) for w in words)
            assert not any(w[3]>766 and w[1]<779 for w in words)
            checks.append(dict(page=i+1,monochrome=True,word_count=len(words)))
        missing=[t for t in paras if len(t)>8 and t not in full]
        assert not missing,missing
    return dict(pages=checks,docx=signed_file(path),pdf=signed_file(pdf),form='Unsigned. Confirm registration fields before signing.',renderer='Microsoft Word')
if __name__=='__main__':
    result=check()
    print(result)
    (FOLDER/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
