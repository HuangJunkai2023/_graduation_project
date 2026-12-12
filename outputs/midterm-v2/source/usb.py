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
                *D.glob("school/*.docx"),*D.glob("school/*.pdf")])
assert len(files) >= 13 and all(f.is_file() for f in files)
with ZipFile(target,"w",compression=ZIP_DEFLATED) as out:
    out.writestr("请先阅读.txt", """黄俊凯 · 交大中期答辩
放映请使用主目录 PPT。主讲第 1–16 页，17–20 为备问。第 16 页按 Esc 结束，或在自定义放映选择 Full briefing。
五分钟路线选择 Five-minute route 或 training 下配套 PDF。若字体显示异常请改用 PDF。
练习请双击 training/中期答辩练习室.html。离线支持中英文逐页稿和 24 个问题。演讲时只使用一种语言。
标准原件、API 密钥、研究日志不随包携带。讲稿末尾的研究记录与启动入口需在原电脑项目内访问。
school 内为学生审阅稿，转入当届正式表格后按实际签署。练习室、备注和内部问答请留作个人排练。
接触网照片由 AlexHe34 拍摄，CC BY-SA 3.0，原图 https://commons.wikimedia.org/wiki/File:Overhead-lines-railway.JPG
许可 https://creativecommons.org/licenses/by-sa/3.0/
""".encode("utf-8-sig"))
    for path in files:
        out.write(path, path.relative_to(D).as_posix())
with ZipFile(target) as archive:
    assert archive.testzip() is None
    for source in files:
        assert archive.read(source.relative_to(D).as_posix()) == source.read_bytes()
print("Defence files",len(files), "size",target.stat().st_size,sha256(target.read_bytes()).hexdigest())
