"""Copy only the material needed for a defence. No runtime database, logs or credentials."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

D = Path(__file__).resolve().parents[1]
T = D/"training"
target = D/"OCS_Midterm_Defense_Kit.zip"
files = sorted([*D.glob("OCS_Midterm*.pptx"),*D.glob("OCS_Midterm*.pdf"),*T.glob("*.md"),
                *T.glob("*.html"),*T.glob("*.pdf"),D/"previews/overview.png",
                T/"OCS_Demo.mp4",D/"research/OCS_References.bib",
                *D.glob("school/*.docx"),*D.glob("school/*.pdf")])
assert len(files) >= 13 and all(f.is_file() for f in files)
with ZipFile(target,"w",compression=ZIP_DEFLATED) as out:
    out.writestr("请先阅读.txt", """黄俊凯 · 交大中期答辩
放映请使用主目录 PPT。主讲第 1–17 页，18–22 为备问。第 17 页按 Esc 结束，或在自定义放映选择 Full briefing。
五分钟路线选择 Five-minute route 或 training 下配套 PDF。若字体显示异常请改用 PDF。
练习请双击 training/中期答辩练习室.html。离线支持中英文逐页稿和 30 个问题。演讲时只使用一种语言。
断网时可播放 training/OCS_Demo.mp4。46 秒，双语字幕，无声，包含本地查询和历史回答回放。
答问准备请看 training/文献研读与实验答辩手册.pdf，参考文献可从 research/OCS_References.bib 导入。
标准原件、API 密钥、研究日志不随包携带。讲稿末尾的研究记录与启动入口需在原电脑项目内访问。
school 内为学生审阅稿，转入当届正式表格后按实际签署。练习室、备注和内部问答请留作个人排练。
接触网照片由 AlexHe34 拍摄，CC BY-SA 3.0，原图 https://commons.wikimedia.org/wiki/File:Overhead-lines-railway.JPG
许可 https://creativecommons.org/licenses/by-sa/3.0/
""".encode("utf-8-sig"))
    for path in files:
        out.write(path, path.relative_to(D).as_posix())
with ZipFile(target) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist())==len(set(archive.namelist()))==len(files)+1
    assert not any('runtime/' in name or '原页' in name or '原文复核' in name or '.env' in name
                   for name in archive.namelist())
    for source in files:
        assert archive.read(source.relative_to(D).as_posix()) == source.read_bytes()
print("Defence files",len(files), "size",target.stat().st_size,sha256(target.read_bytes()).hexdigest())
