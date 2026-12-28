"""Run visual_method.py draw, then this file. Preserve the archived presentation."""
from visual_method import *
import practice,check_slides,release
import pymupdf as pdf
from PIL import Image,ImageChops
def scripts():
    for tag,rows,label in zip(['EN','Explained'],contents(),['正式稿　 /　 4 分 45 秒','详讲稿　 /　 自主控制时间']):
        name=NAME+'_'+tag+'_Script'
        old.print_text(rows,V,name,label)
        p=V/(name+'.md')
        write(p,read(p).replace('中期答辩逐页详讲稿','中期答辩逐页双语讲稿'))
    practice.talk=lambda:contents()[0][:8]
    result=json.loads(read(OUT/'practice_checks.json'))
    result['timing']=practice.timing()
    print(result['timing'],flush=True)
    write(V/'practice_checks.json',json.dumps(result,indent=2)+'\n')
def verify():
    check_slides.OUT=V
    check_slides.narratives=contents
    check_slides.run()
def pack():
    practice.OUT=V
    practice.illustrate()
    for i in range(1,18):
        f=Path('previews')/f'{i:02}.png'
        with Image.open(OUT/f) as orig,Image.open(V/f) as updated:
            diff=ImageChops.difference(orig.convert('RGB'),updated.convert('RGB'))
            if diff.getbbox():print('Visual change',i,diff.getbbox())
    with pdf.open(V/(NAME+'_EN_Script.pdf')) as f:
        f[3].get_pixmap().save(B/'script4.png')
    with pdf.open(V/(NAME+'_Explained_Script.pdf')) as f:
        for p in f:
            if 'Jieba' in p.get_text():p.get_pixmap().save(B/'scriptLong4.png');break
    release.narratives=contents
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        with ZipFile(OUT/(NAME+'_Kit.zip')) as previous:previous.extractall(tmp)
        for file in V.iterdir():
            if file.is_file() and file.suffix in ('.pdf','.md','.pptx','.png','.json') and file.name!='release_checks.json':
                shutil.copyfile(file,tmp/file.name)
        shutil.copytree(V/'previews',tmp/'previews',dirs_exist_ok=True)
        for f in ['visual_method.py','visual_method.mjs','check_slides.py','visual_release.py']:
            shutil.copyfile(SRC/f,tmp/'source'/f)
        p=tmp/'README.md'
        write(p,'# 第 4 页分词图解版\n\n现场请打开本包正式版，第 4 页以“螺栓怎么拧紧？”为口语示例。箭头只示意语义方向，第 5 页展示实际 Q003 回放。\n\n'+read(p).replace('## 本机重建','## 本机重建\n\n以下命令用于重建原版。在项目的 progress-edition/source 目录另运行 visual_method.py draw 和 visual_release.py 生成图解版。图解版保存在 visual 子目录。'))
        checks=release.inspect(tmp)
        files=[f for f in tmp.rglob('*') if f.is_file() and f.name!='release_checks.json']
        checks['sha256']={str(f.relative_to(tmp).as_posix()):digest(f) for f in files}
        write(tmp/'release_checks.json',json.dumps(checks,indent=2,ensure_ascii=False)+'\n')
        files.append(tmp/'release_checks.json')
        with ZipFile(V/'OCS_Midterm_Visual_Kit.zip','w',ZIP_DEFLATED) as z:
            for f in files:z.write(f,f.relative_to(tmp))
        with ZipFile(V/'OCS_Midterm_Visual_Kit.zip') as z:
            assert z.testzip() is None
            assert all(z.read(f.relative_to(tmp).as_posix())==f.read_bytes() for f in files)
        print(len(files),checks['EN'],checks['Explained'])
if __name__=='__main__':
    if len(sys.argv)==1 or 'verify' in sys.argv:verify()
    if len(sys.argv)==1 or 'scripts' in sys.argv:scripts()
    if len(sys.argv)==1 or 'pack' in sys.argv:pack()
