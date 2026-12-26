"""Paired checks on synthetic examples. They do not assert standard requirements."""
import pytest
from ocs_qa.grounding import validate_response, validate_archive_response
from ocs_qa.library_ui import export_turn


def response(claim, quote, number=1):
    return {"status": "answered", "claims": [{"text": claim, "citations": [
        {"source": number, "quote": quote}]}]}


def run(claim, quote, question="", before="", after=""):
    return validate_response(response(claim, quote), [{"source": 1, "text": before + quote + after}], question)


@pytest.mark.parametrize("quote,good,bad", [
    ("示例拨线范围≥600 mm。", "范围不应小于600 mm。", "范围小于600 mm。"),
    ("示例拨线范围不应小于左右各600 mm。", "拨线≥600 mm。", "拨线>600 mm。"),
    ("示例电流不得超过10 kA。", "电流≤10 kA。", "电流<10 kA。"),
    ("额定电流为10 kA。", "额定电流为10 kA。", "电流为12 kA。"),
    ("示例试验范围是0～10 km/h。", "速度0 - 10 km/ h。", "速度3～10 km/h。"),
    ("测量区间为0 - 10 km/ h。", "测量区间为0至10 km/h。", "测量区间为0至11 km/h。"),
    ("测量区间为0 - 10 km/ h。", "测量区间为0至10 km/h。", "测量值为-10 km/h。"),
    ("可用温度为-40℃～+40℃。", "温度为−40°C 至 +40°C。", "温度为40°C 至 +40°C。"),
    ("示例运行速度小于或等于800 mm/ min。", "速度不大于800 mm/min。", "速度不大于800 mm/s。"),
    ("示例误差在±3%以内。", "误差不超过±3%。", "误差在3%以内。"),
    ("容许的扭矩误差为±1. 5 N · m。", "误差为±1.5 N·m。", "误差为±15 N·m。"),
    ("辐照量取1000 W/m2。", "辐照量取1000 W/m²。", "辐照量取100 W/m²。"),
    ("示例电压为25 kV。", "电压为25 kV。", "电压为25 kA。"),
    ("示例精度优于±3%。", "精度优于±3%。", "精度劣于±3%。"),
    ("标准长度为 6 450 mm。", "标准长度为6450 mm。", "标准长度为450 mm。"),
    ("设定值为 10 m in。", "设定值为10 min。", "设定值为10 m。"),
])
def test_paired_cases(quote, good, bad):
    ok = run(good, quote)
    assert ok["status"] == "answered" and ok["claims"][0]["citations"][0]["quote"] == quote
    no = run(bad, quote)
    assert no["status"] == "invalid_quantity" and not no["claims"] and bad not in no["answer"]
    assert "review_context" in no


def test_ambiguous_object_is_flagged_even_if_value_matches():
    quote = "左右拨线值应大于600 mm。"
    got = run("左右拨线值应大于600 mm。", quote, "导线拨线装置的要求？", "抬拨线装置应满足下列要求。")
    assert got["error_code"] == "device_context"
    assert "review_context" not in export_turn({**got, "sources": []})
    assert run(quote, quote, "抬拨线装置如何？", "抬拨线装置。")["status"] == "answered"


def test_cannot_splice_range_from_separate_citations():
    a, b = "示例速度为0 km/h。", "示例速度为10 km/h。"
    data = response("速度为0～10 km/h。", a)
    data["claims"][0]["citations"].append({"source": 2, "quote": b})
    got = validate_response(data, [{"source": 1, "text": a}, {"source": 2, "text": b}])
    assert got["error_code"] == "range_mismatch"


def test_quote_cannot_start_after_negation_or_drop_measurement_unit():
    assert run("小于20 mm。", "小于20 mm，必须记录。", before="高度不应")["error_code"] == "cropped_bound"
    assert run("高度为10。", "示例高度为10 mm。")["error_code"] == "missing_unit"
    quote = "设备精度为士3%。"
    assert run("设备精度为±3%。", quote)["error_code"] == "uncertain_symbol"


def test_table_header_units_are_not_inferred():
    assert run("长度为0.5 m。", "示例表格行数据 10  0.5  2.0")["error_code"] == "measure_mismatch"


def test_legacy_response_does_not_rewrite_current_screening():
    quote = "示例拨线范围≥600 mm。"
    claim = "范围<600 mm。"
    assert validate_archive_response(response(claim, quote), [{"source": 1, "text": quote}])["status"] == "answered"
    assert run(claim, quote)["error_code"] == "relation_mismatch"


@pytest.mark.parametrize("quote,n,code", [
    ("五个字符啊", 1, "quote_too_short"),
    ("试验条件与仪表校准的规则", True, "unknown_source"),
    ("试验条件与仪表校准的规则", 3, "unknown_source"),
    ("试验条件与仪表校准的规则", 1, "quote_not_contiguous"),
    (None, 1, "citation_schema"),
])
def test_citation_diagnostics(quote, n, code):
    got = validate_response(response("不应展示", quote, n), [{"source": 1, "text": "试验条件及校准说明。"}])
    assert got["status"] == "invalid_citation" and got["error_code"] == code
    assert not got["claims"] and "不应展示" not in got["answer"]


@pytest.mark.parametrize("question,text,expected", [
    ("应取多重的试样（g）？","试样长度为40 mm。","invalid_quantity"),
    ("试样重量是多少？","试样质量应为40 kg。","answered"),
    ("工作电压是多少？","运行电流为10 kA。","invalid_quantity"),
    ("测量应持续多长时间？","测量应持续10 min。","answered"),
    ("需要多长的试样？","浸泡时间为10 min。","invalid_quantity"),
    ("工作速度是多少？","工作速度为10 km/h。","answered"),
    ("试样长度是多少？","试样长度为40 mm。","answered"),
])
def test_asked_quantity(question,text,expected):
    from ocs_qa.reader import check_for_display
    r = check_for_display(response(text, text), [{"source":1, "text":text}], question)
    assert r["status"] == expected
    if expected != "answered":
        assert r["error_code"] == "requested_dimension" and not r["claims"]


def test_complete_status_and_missing_explanation_do_not_coexist():
    from ocs_qa.reader import check_for_display
    text = "试样长度为40 mm。"
    answer = response(text,text) | {"missing":"未说明其他要求。"}
    src = [{"source":1, "text":text}]
    assert check_for_display(answer, src)["error_code"] == "conflicting_completeness"
    assert check_for_display(answer | {"status":"partial"}, src)["status"] == "partial"
    assert check_for_display(answer | {"missing":"无。"}, src)["status"] == "answered"

@pytest.mark.parametrize("q,text,visible", [
    ("试件的质量是多少？", "试件长度为40 mm。", False),
    ("试件的质量是多少？", "试件质量为40 kg。", True),
    ("频率应为多少？", "输入电压为100 V。", False),
    ("试验温度应为多少？", "试验温度为45 ℃。", True),
    ("试验温度应为多少？", "试验频率为50 Hz。", False),
    ("加速度最大值是多少？", "加速度为10 m/s²。", True),
    ("扭矩测试仪精度是多少？", "仪器精度为±3%。", True),
    ("工作电压相对误差为多少？", "测量结果误差为5%。", True),
    ("紧固力矩为多少？", "紧固力矩为50 N·m。", True),
    ("紧固力矩是多少？", "铜线的拉力为50 N。", False),
    ("材料的质量合格率是多少？", "材料的合格率为95%。", True),
    ("试件直径是多少？", "试件质量为40 kg。", False),
])
def test_dimension_intent_is_distinct_from_a_device_or_accuracy(q, text, visible):
    from ocs_qa.reader import check_for_display
    result=check_for_display(response(text,text),[dict(source=1,text=text)],q)
    assert (result["status"]=="answered") is visible, result
    if not visible:
        assert result["error_code"]=="requested_dimension"


@pytest.mark.parametrize("claim,quote,before,expected", [
    ("允许出现裂纹。","试件表面不得出现裂纹。","","requirement_reversal"),
    ("不应出现裂纹。","试件表面可出现裂纹。","","requirement_reversal"),
    ("允许使用润滑剂。","允许使用润滑剂。","试验时不","requirement_reversal"),
    ("不得出现剥落。","试件不得出现剥落。","","answered"),
    ("允许出现磨损。","试件不得出现裂纹，允许出现磨损。","","answered"),
    ("试样的质量为40 g。","试样的质量为40 g。","","answered"),
    ("试样的质量为40 kg。","试样的质量为40 g。","","measure_mismatch"),
    ("试样的质量为40 g。","试样的质量为40 kg。","","measure_mismatch"),
    ("质量为41 g。","试样的质量为40 g。","","measure_mismatch"),
    ("试样的长度为40 mm。","试样的长度为40 mm。","","answered"),
])
def test_explicit_reversal_and_grams(claim,quote,before,expected):
    from ocs_qa.reader import check_for_display
    result=check_for_display(response(claim,quote),[dict(source=1,text=before+quote)])
    assert result.get("error_code",result["status"])==expected, result
    if expected!="answered":
        assert result["claims"]==[] and result.get("review_context")
