"""Self-contained public walkthrough. Fictional identifiers only, no standards, API keys or network."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from docx import Document
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ocs_qa.config import Settings
from ocs_qa.pipeline import Pipeline
from ocs_qa.reader import check_for_display
from ocs_qa.store import Store


def run(folder):
    store=Store(Settings(db_path=folder/"example.sqlite3"))
    for year,colour in [(2020,"蓝色"),(2021,"绿色")]:
        source=folder/f"TB-T 99999999-{year} 教学模拟.docx"
        doc=Document()
        doc.add_paragraph(f"TB/T 99999999-{year} 教学模拟，编号、版次和内容均为虚构。")
        doc.add_paragraph(f"练习册封面颜色应为{colour}。练习册不得使用金属装订夹。")
        doc.save(source)
        store.ingest(source,standard_override=f"TB/T 99999999-{year}",allow_cloud=False)
    qa=Pipeline(store)
    rows=[]
    for year,target in [(2020,"蓝色"),(2021,"绿色"),(2019,None)]:
        question=f"TB/T 99999999（{year}年版）的练习册封面颜色是什么？"
        result=qa.answer(question,mode="bm25",generate=False)
        sources=result.get("sources",[])
        row=dict(year=year,status=result["status"])
        if target:
            assert sources and all(s["document"]["year"]==str(year) for s in sources)
            assert target in sources[0]["text"]
            row.update(location=sources[0]["location"],colour=target)
            quote="练习册不得使用金属装订夹。"
            sample=dict(status="answered",claims=[dict(text="允许使用金属装订夹。",
                        citations=[dict(source=sources[0]["source"],quote=quote)])])
            row["deliberate_reversal"]=check_for_display(sample,sources,question)["error_code"]
            assert row["deliberate_reversal"]=="requirement_reversal"
        else:
            assert not sources and result["status"]=="missing_edition"
        rows.append(row)
    assert store.counts()[1]==0
    return dict(synthetic=True,provider_calls=0,results=rows)


if __name__=="__main__":
    with TemporaryDirectory() as folder:
        print(json.dumps(run(Path(folder)),ensure_ascii=False,indent=2))
