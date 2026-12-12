"""Export the numbered sources in reading-guide order as UTF-8 BibTeX."""
from pathlib import Path
import re

folder=Path(__file__).resolve().parents[1]/'research'
rows=[s for s in (folder/'相关工作与研究定位.md').read_text(encoding='utf8').splitlines() if re.match(r'^\*\*\[\d+\]',s)]
# Format: cite key, year of the cited version, author list, venue or version id, page interval, DOI
meta=[
('LewisRAG',2020,'Patrick Lewis|Ethan Perez|Aleksandra Piktus|Fabio Petroni|Vladimir Karpukhin|Naman Goyal|Heinrich Küttler|Mike Lewis|Wen-tau Yih|Tim Rocktäschel|Sebastian Riedel|Douwe Kiela','Advances in Neural Information Processing Systems','9459--9474',''),
('RobertsonBM25',2009,'Stephen Robertson|Hugo Zaragoza','Foundations and Trends in Information Retrieval','333--389','10.1561/1500000019'),
('KarpukhinDPR',2020,'Vladimir Karpukhin|Barlas Oğuz|Sewon Min|Patrick Lewis|Ledell Wu|Sergey Edunov|Danqi Chen|Wen-tau Yih','EMNLP','6769--6781','10.18653/v1/2020.emnlp-main.550'),
('MaRewrite',2023,'Xinbei Ma|Yeyun Gong|Pengcheng He|Hai Zhao|Nan Duan','EMNLP','5303--5315','10.18653/v1/2023.emnlp-main.322'),
('ShiGSMIC',2023,'Freda Shi|Xinyun Chen|Kanishka Misra|Nathan Scales|David Dohan|Ed Chi|Nathanael Schärli|Denny Zhou','International Conference on Machine Learning','31210--31227',''),
('EsRAGAS',2024,'Shahul Es|Jithin James|Luis Espinosa-Anke|Steven Schockaert','EACL System Demonstrations','150--158','10.18653/v1/2024.eacl-demo.16'),
('ThakurBEIR',2021,'Nandan Thakur|Nils Reimers|Andreas Rücklé|Abhishek Srivastava|Iryna Gurevych','NeurIPS Datasets and Benchmarks','',''),
('ChenM3',2024,'Jianlv Chen|Shitao Xiao|Peitian Zhang|Kun Luo|Defu Lian|Zheng Liu','Findings of the Association for Computational Linguistics: ACL 2024','2318--2335','10.18653/v1/2024.findings-acl.137'),
('BruchFusion',2022,'Sebastian Bruch|Siyu Gai|Amir Ingber','2210.11934v1','',''),
('GaoTraction',2026,'高仕斌|王健|于龙|刘一谷|张冬凯|税懿|康腾龙','铁道技术标准（中英文）','',''),
('RussoRail',2026,'Andrea Gerardo Russo|Federico Ruggeri|Ivan Tomarchio|Davide Bombini|Nicolò Donati|Gianmarco Pappacoda|Paolo Torroni|La Cara, Giuseppe-Emiliano','2607.01244v2','',''),
('JiangTree',2025,'姜禹辰|王裴岩|冯煜博|余卓|纪贵阳','Proceedings of the 24th China National Conference on Computational Linguistics','143--155',''),
('OuyangHoH',2025,'Jie Ouyang|Tingyue Pan|Mingyue Cheng|Ruiran Yan|Yucong Luo|Jiaying Lin|Qi Liu','ACL','6036--6063','10.18653/v1/2025.acl-long.301'),
('StuhlmannVersionRAG',2026,'Linus Stuhlmann|Kajaluxan Mathitharan|Daniel Huwiler|Kurt Stockinger|Jonathan Fürst','2510.08109v2','',''),
('WangScope',2026,'Liuyin Wang|Shuaipeng Jin|Jiwei Shi|Jensen Hsu','2609.18769v1','',''),
('JorenContext',2025,'Hailey Joren|Jianyi Zhang|Chun-Sung Ferng|Da-Cheng Juan|Ankur Taly|Cyrus Rashtchian','International Conference on Learning Representations','',''),
('GaoALCE',2023,'Tianyu Gao|Howard Yen|Jiatong Yu|Danqi Chen','EMNLP','6465--6488','10.18653/v1/2023.emnlp-main.398')]
assert len(rows)==len(meta)==17
out=[]
for i,(row,(key,year,authors,venue,pages,doi)) in enumerate(zip(rows,meta),1):
    assert row.startswith(f'**[{i}]')
    title,url=re.search(r'\[([^\]]+)\]\((https://[^)]+)\)',row).groups()
    typ='article' if i in (2,10) else 'misc' if i in (9,11,14,15) else 'inproceedings'
    names=authors.split('|')
    if i in (10,12):names=['{'+x+'}' for x in names]
    fields={'title':'{'+title+'}','author':' and '.join(names),'year':year}
    if typ=='misc':
        fields.update(archivePrefix='arXiv',eprint=venue,note='Author manuscript, version consulted')
    else:
        fields['journal' if typ=='article' else 'booktitle']=venue
    if pages:fields['pages']=pages
    if doi:fields['doi']=doi
    if i==2:fields.update(volume=3,number=4)
    if i==1:fields['volume']=33
    if i==10:fields['note']='网络发布 2026-12-04，核对范围为期刊中英文摘要'
    fields['url']=url
    out.append('@'+typ+'{'+key+str(year)+',\n'+',\n'.join('  '+f+' = {'+str(v)+'}' for f,v in fields.items())+'\n}')
text='\n\n'.join(out)+'\n'
assert text.count('{')==text.count('}') and len({x[0] for x in meta})==17 and '\ufffd' not in text
(folder/'OCS_References.bib').write_text(text,encoding='utf8',newline='\n')
