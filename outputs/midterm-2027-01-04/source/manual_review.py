"""Student review only. Do not import AI grades, modify the freeze or send documents."""
import sys
from pathlib import Path
from hashlib import sha256
import re
import streamlit as st
import pymupdf
from docx import Document

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from grading_audit import audit, m
sys.path.insert(0,str(m.RUN.parent))
from ocs_qa.study import blind_tasks, load_questions, save_grade, save_review, _atomic_jsonl

@st.cache_resource
def material():
    check=audit()
    qs=m.records(m.DATA/'freezes/closing-v1/questions.jsonl')
    tasks=blind_tasks([m.DATA/'results'/f'{k}.jsonl' for k in ['B1','B2','B3','A1','A2']])
    assert len(tasks)==check['verified_masked_tasks']
    docs={s['document_id']:s['document'] for t in tasks for s in t['result'].get('sources',[])}
    for d,info in docs.items():assert sha256(Path(info['path']).read_bytes()).hexdigest()==d
    return check,qs,tasks,docs

def panel(units,docs,uid):
    if not units:
        st.info('没有列出的证据。对缺版、歧义或库外问题，请检查原问题和语料范围。')
        return
    names=[f"{s.get('source',i+1)} · {docs[s['document_id']]['name']} · {s['location']}" for i,s in enumerate(units)]
    n=st.selectbox('原文位置',range(len(units)),format_func=lambda i:names[i],key='src'+uid)
    s=units[n]
    path=Path(docs[s['document_id']]['path'])
    st.caption(str(path))
    with st.expander('查看对应抽取文本'):
        st.text(s.get('text') or s.get('quote'))
    if sha256(path.read_bytes()).hexdigest()!=s['document_id']:
        st.error('原文指纹已变化，暂停本项。')
        st.stop()
    loc=s['location']
    if path.suffix.lower()=='.pdf':
        index=int(re.fullmatch('PDF第([0-9]+)页',loc)[1])-1
        with pymupdf.open(path) as pdf:
            page=pdf[index]
            st.image(page.get_pixmap(matrix=pymupdf.Matrix(2,2)).tobytes('png'),width='stretch')
    else:
        doc=Document(path)
        nums=[int(x) for x in re.findall('[0-9]+',loc)]
        if loc.startswith('段落'):
            st.write(doc.paragraphs[nums[0]-1].text)
        else:
            st.table([[c.text for c in doc.tables[nums[0]-1].rows[nums[1]-1].cells]])
        st.caption('请打开上方 DOCX 核对上下文与原始格式。')

def main():
    st.set_page_config(page_title='本人原文复核',layout='wide')
    check,qs,tasks,docs=material()
    local=m.LOCAL/'student'/check['freeze']
    local.mkdir(parents=True,exist_ok=True)
    qfile=local/'references.jsonl'
    gfile=local/'manual.jsonl'
    if not qfile.exists():
        clean=[{k:v for k,v in q.items() if not k.startswith('review') and k!='source_review_note'}
               |{'review_status':'unreviewed'} for q in qs]
        _atomic_jsonl(qfile,clean)
    questions=load_questions(qfile)
    grades=load_questions(gfile)
    assert [x['question_id'] for x in questions]==[q['question_id'] for q in qs]
    assert all(g['review_method']=='human' for g in grades)
    approved={q['question_id'] for q in questions if q['review_status']=='approved'}
    completed={g['blind_id'] for g in grades}
    st.title('本人原文复核')
    st.caption('仅限授权电脑。隐藏配置与原评分。这里记录学生自查，不能代替第二位读者的独立抽查。')
    name=st.sidebar.text_input('实际复核人姓名')
    mode=st.sidebar.radio('复核阶段',['核对 100 题','重评 296 条'])
    st.sidebar.write(f'原文通过 {len(approved)}/100 · 已评分 {len(completed)}/296')
    st.sidebar.caption('每项需写明定位和理由。发现基准错误时记录争议，保留冻结题目和原始答案。')
    all_items=st.sidebar.checkbox('包含已完成项')
    is_grade=mode.startswith('重评')
    pool=({t['blind_id']:t for t in tasks if all_items or t['blind_id'] not in completed}
          if is_grade else {q['question_id']:q for q in questions if all_items or q['question_id'] not in approved})
    if not pool:
        st.info('当前阶段没有待办。可勾选包含已完成项查看。')
        return
    uid=st.selectbox('记录编号',list(pool),key='pick_'+mode)
    t=pool[uid]
    q=t['question_snapshot'] if is_grade else t
    st.subheader(q['question'])
    if q.get('history'):st.json(q['history'])
    left,right=st.columns([1,1.2])
    with right:
        units=list(q['evidence_units'])
        if is_grade:units+=t['result'].get('sources',[])
        panel(units,docs,uid)
    with left:
        st.write('参考答案及必要事实')
        st.write(q['reference_answer'] or q['unanswerable_reason'])
        for fact in q['required_facts']:st.write(fact)
        if not is_grade:
            with st.form('q'+uid):
                status=st.radio('对照原页后，题意、答案、必要条件及可回答性是否成立？',['通过','需要修订'],index=None)
                reason=st.text_area('核对位置、数字、单位、条件或不可答依据')
                save=st.form_submit_button('保存题目核查')
            if save:
                if not (name.strip() and status and reason.strip()):st.error('请填写姓名、判断和核查理由。')
                else:
                    save_review(qfile,uid,reviewer=name,status='approved' if status=='通过' else 'needs_revision',notes=reason)
                    st.rerun()
            return
        res=t['result']
        st.write('系统回答')
        st.write(res.get("answer") or "（未输出回答）")
        st.caption('返回状态 '+res['status'])
        ready=q['question_id'] in approved
        if not ready:st.warning('请先完成对应题目的原文核查。争议题保留待处理。')
        def ask(label):return st.radio(label,[True,False],format_func=lambda x:'是' if x else '否',index=None,horizontal=True)
        with st.form('g'+uid):
            ans=q['answerable']
            correct=ask('对象、数值、单位、条件及全部必要事实均正确？') if ans else None
            false=ask('错误拒答或不必要澄清？') if ans else None
            justified=None if ans else ask('拒答或澄清合理？')
            wrong=ask('使用非请求版本作答？') if q['requested_edition'] else None
            support=[]
            for i,c in enumerate(res.get('claims',[]),1):
                st.write(c.get('text'))
                for ref in c.get('citations',[]):st.write(f"来源 {ref['source']} · {ref['quote']}")
                support.append(ask(f'第 {i} 项主张得到所引原文的完整支持？'))
            failure=st.selectbox('主要问题',['none','incomplete','invalid_citation','unsupported_claim','retrieval_miss','wrong_edition','false_refusal','other'],index=None)
            why=st.text_area('判分理由与原文定位')
            save=st.form_submit_button('保存本次评分',disabled=not ready)
        if save:
            needed=([correct,false] if ans else [justified])+support+([wrong] if q['requested_edition'] else [])
            if not name.strip() or not why.strip() or None in needed or not failure:st.error('请完整填写姓名、判定和依据。')
            elif correct and (wrong or false or res['status'] not in ['answered','partial']):st.error('完整正确与其他判定矛盾。')
            elif (false or justified) and res['status'] not in ['missing_edition','clarify_edition','clarify_context','insufficient_evidence']:st.error('引用失败、接口失败等不能计作拒答。')
            else:
                save_grade(gfile,t,reviewer=name,correct=correct,false_refusal=false,justified_refusal=justified,
                           wrong_edition=wrong,claim_support=support,failure_type=failure,reason=why)
                st.rerun()
if __name__=='__main__':main()
