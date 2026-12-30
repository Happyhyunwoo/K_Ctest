import streamlit as st
import re, time, uuid, unicodedata
import tempfile
from pathlib import Path
import streamlit.components.v1 as components

TEXTS = ['안녕하세요. 제 이름은 김철수입니다. 저는 대학@@1_01:2@@ 다닙니다. 아침에 일어@@1_02:2@@ 학교 체육@@1_03:2@@ 갑니다. 체육@@1_04:3@@ 운동을 합@@1_05:2@@. 운동을 한 다@@1_06:2@@ 아침을 먹습니다. 아침은 기숙@@1_07:1@@ 식당에서 먹습니다. 저는 대학@@1_08:3@@ 한국어를 배@@1_09:3@@. 한국어 수@@1_10:2@@ 매일 오@@1_11:1@@ 10시에 시작@@1_12:3@@. 한국어는 쓰@@1_13:2@@ 말하기가 어@@1_14:4@@. 그렇지만 듣@@1_15:2@@ 읽기는 쉽@@1_16:3@@. 한국어 배@@1_17:2@@ 것이 참 재미@@1_18:4@@. 주말에는 친@@1_19:3@@ 같이 극@@1_20:3@@ 영화를 봅니다. 영화를 @@1_21:1@@ 후에 한국 식당에서 저@@1_22:2@@ 먹습니다. 한국 식@@1_23:2@@ 극장 바@@1_24:1@@ 옆에 있습니다. 불고@@1_25:2@@ 맛있습니다. 김치찌개는 맵습니다.', '도시의 가장 큰 문제점이라면 뭐니뭐니해도 교통 문제가 제일 크다. 도로에서는 교@@2_01:1@@ 체증으로 인@@2_02:2@@ 에너지와 시@@2_03:2@@ 낭비된다. 특히 출@@2_04:2@@ 시간에는 한꺼@@2_05:2@@ 차량이 일제@@2_06:1@@ 몰려서 도@@2_07:2@@ 아주 복@@2_08:3@@. 게다가 뉴욕 같은 대도@@2_09:2@@ 주차난은 매@@2_10:1@@ 심각한 수준@@2_11:2@@. 자동@@2_12:2@@ 점점 많아@@2_13:2@@ 반면 주@@2_14:1@@공간은 제@@2_15:3@@ 있기 때@@2_16:2@@ 주차난이 생@@2_17:2@@. 주차장이 부족하면 사람@@2_18:2@@ 주택가 골@@2_19:1@@이나 도로에까지 주차를 하@@2_20:1@@경우가 많다. 이렇게 불@@2_21:1@@으로 주@@2_22:2@@ 차량은 또 다시 교통 혼@@2_23:2@@ 원인이 되@@2_24:1@@ 더 심@@2_25:2@@ 교통 체증을 일으킨다. 따라서 교통 문제를 해결하기 위해서는 자가용보다는 버스나 지하철을 많이 이용해야 할 것이다.']
KEYS = [['교에', '나서', '관에', '관에서', '니다', '음에', '사', '교에서', '웁니다', '업은', '전', '합니다', '기와', '렵습니다', '기와', '습니다', '우는', '있습니다', '구들과', '장으로', '본', '녁을', '당은', '로', '기는'], ['통', '하여', '간이', '퇴근', '번에', '히', '로가', '잡하다', '시의', '우', '이다', '차는', '지는', '차', '한되어', '문에', '긴다', '들은', '목', '는', '법', '차된', '잡의', '어', '각한']]

# Target completions reconstructed from the supplied HTML; not an official answer key.
ALTERNATIVES = {'1_01': ['에'], '1_20': ['장에'], '2_04': ['근'], '2_02': ['해서'], '2_24': ['고']}
DURATION = 20 * 60  # configurable; not a validated time limit for this two-passage form

def norm(s):
    return unicodedata.normalize('NFC', s).strip()

def items():
    for p, text in enumerate(TEXTS):
        for j, m in enumerate(re.finditer(r'@@(\d_\d+):(\d+)@@', text)):
            yield p, m.group(1), int(m.group(2)), KEYS[p][j]

def score(answers):
    return {i: int(norm(answers.get(i,'')) in [norm(k), *ALTERNATIVES.get(i,[])]) for _,i,_,k in items()}

INLINE_HTML = '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>\nbody{margin:0;font-family:system-ui,sans-serif;color:var(--fg,#202124);background:transparent} .passage{font-size:19px;line-height:2.6;overflow-wrap:normal;word-break:keep-all;margin-bottom:24px} .word{display:inline-block;white-space:nowrap} input{box-sizing:border-box;width:1.65em;height:1.65em;font:inherit;text-align:center;padding:0;border:1px solid #9299a3;border-radius:4px;background:var(--bg,#fff);color:inherit;margin:0 1px;vertical-align:baseline} input:focus{outline:2px solid #4684df;outline-offset:1px} h3{font-size:21px;margin:12px 0} button{background:#d43c3c;color:white;border:0;border-radius:8px;padding:12px 22px;font:inherit;cursor:pointer} button:disabled{opacity:.5} #status{margin:12px 0;font-size:14px}</style><main id="root"></main><script>\nconst send=(type,data={})=>parent.postMessage({isStreamlitMessage:true,type,...data},\'*\');\nconst resize=()=>send(\'streamlit:setFrameHeight\',{height:Math.ceil(document.body.getBoundingClientRect().height)+12});\nlet rendered=false;const root=document.getElementById(\'root\');\nfunction render(args){if(rendered)return;rendered=true;const groups={};\nargs.texts.forEach((text,p)=>{const h=document.createElement(\'h3\');h.textContent=\'지문 / Passage \'+(p+1);root.append(h);const para=document.createElement(\'div\');para.className=\'passage\';\ntext.split(/(\\s+)/).forEach(word=>{if(/^\\s+$/.test(word)){para.append(document.createTextNode(word));return;}const span=document.createElement(\'span\');span.className=\'word\';let last=0;for(const m of word.matchAll(/@@(\\d_\\d+):(\\d+)@@/g)){span.append(document.createTextNode(word.slice(last,m.index)));const id=m[1];groups[id]=[];for(let j=0;j<Number(m[2]);j++){const input=document.createElement(\'input\');input.type=\'text\';input.autocomplete=\'off\';input.spellcheck=false;input.setAttribute(\'aria-label\',\'문항 \'+id+\', 음절 \'+(j+1));input.lang=\'ko\';const clean=()=>{input.value=Array.from(input.value.normalize(\'NFC\').replace(/\\s/g,\'\')).slice(0,1).join(\'\');};input.addEventListener(\'compositionend\',clean);input.addEventListener(\'input\',e=>{if(!e.isComposing)clean();});input.addEventListener(\'blur\',clean);groups[id].push(input);span.append(input);}last=m.index+m[0].length;}span.append(document.createTextNode(word.slice(last)));para.append(span);});root.append(para);});\nconst status=document.createElement(\'div\');status.id=\'status\';status.setAttribute(\'aria-live\',\'polite\');root.append(status);const btn=document.createElement(\'button\');btn.textContent=\'최종 제출 / Submit\';root.append(btn);btn.onclick=()=>{const answers={};let blank=0;for(const [id,inputs] of Object.entries(groups)){answers[id]=inputs.map(x=>Array.from(x.value.normalize(\'NFC\').trim()).slice(0,1).join(\'\')||\'□\').join(\'\');if(answers[id].includes(\'□\'))blank++;}if(blank&&!confirm(\'빈칸이 남아 있습니다. 제출하시겠습니까? / Submit with incomplete answers?\'))return;btn.disabled=true;status.textContent=\'제출 중 / Submitting…\';send(\'streamlit:setComponentValue\',{value:{answers},dataType:\'json\'});resize();};resize();}\nwindow.addEventListener(\'message\',e=>{if(e.source!==parent||e.data.type!==\'streamlit:render\')return;const t=e.data.theme;if(t){document.body.style.setProperty(\'--fg\',t.textColor);document.body.style.setProperty(\'--bg\',t.backgroundColor);}render(e.data.args);resize();});new ResizeObserver(resize).observe(root);send(\'streamlit:componentReady\',{apiVersion:1});resize();</script></html>'

@st.cache_resource
def inline_component():
    folder = Path(tempfile.mkdtemp(prefix="korean_ctest_"))
    (folder / "index.html").write_text(INLINE_HTML, encoding="utf-8")
    return components.declare_component("inline_ctest", path=str(folder))

def main():
    st.set_page_config(page_title='한국어 C-Test',page_icon='📝',layout='wide')
    st.title('한국어 C-Test | Korean Word Completion')
    ss=st.session_state
    if 'phase' not in ss: ss.phase='intro'
    if ss.phase=='intro':
        st.markdown('두 개의 글을 읽고 빈칸에 빠진 글자를 입력하세요. 각 입력 칸에 한글 한 음절씩 입력하세요. 밑줄 하나는 한 음절을 나타냅니다. 모르는 문항은 비워 두어도 됩니다.\n\nRead two passages and supply the missing syllables. Enter one Korean syllable in each box. Each underscore represents one syllable. Do your best on both passages.')
        st.info('예시 / Example: 안녕___ → 하세요')
        pid=st.text_input('참가자 코드 / Participant ID',max_chars=80)
        st.caption('권장 시간: 20분 (연구자가 설정한 값) / Suggested time: 20 minutes. Do not enter your name.')
        if st.button('검사 시작 / Start',type='primary',disabled=not pid.strip()):
            ss.pid=pid.strip(); ss.run_id=str(uuid.uuid4()); ss.started=time.time(); ss.phase='test'; st.rerun()
    elif ss.phase=='test':
        st.markdown('각 칸에 한 음절씩 입력하세요. / Enter one syllable per box.')
        st.caption('권장 시간 20분 · 답안은 제출 전까지 현재 세션에 유지됩니다. / Suggested time: 20 minutes.')
        st.caption('경과 시간 / Elapsed: %d min' % ((time.time()-ss.started)//60))
        result = inline_component()(texts=TEXTS, key=f"inline_{ss.run_id}", default=None)
        if isinstance(result, dict) and isinstance(result.get('answers'), dict):
            raw = result['answers']
            ss.answers = {i: norm(str(raw.get(i, '')))[:n] for _, i, n, _ in items()}
            ss.elapsed=int(time.time()-ss.started); ss.phase='done'; st.rerun()
    else:
        st.success('검사가 완료되었습니다. / Thank you for participating.')
        scores = score(ss.answers)
        total = sum(scores.values())
        maximum = len(scores)
        st.header('검사 결과 / Test results')
        st.metric('총점 / Total score', f'{total} / {maximum}')
        st.progress(total / maximum)
        st.markdown(f'**정답률 / Accuracy: {100 * total / maximum:.1f}%**')
        for col, p in zip(st.columns(len(TEXTS)), range(len(TEXTS))):
            ids = [i for passage, i, _, _ in items() if passage == p]
            col.metric(f'지문 / Passage {p+1}', f'{sum(scores[i] for i in ids)} / {len(ids)}')
        answered = sum(any(c != "□" for c in v) for v in ss.answers.values())
        minutes, seconds = divmod(ss.elapsed, 60)
        st.write(f'응답 문항 수 / Answered: {answered} / {maximum}')
        st.write(f'소요 시간 / Duration: {minutes}분 {seconds}초 ({minutes}m {seconds}s)')
        st.caption('잠정 정답표 기반 이분형 자동 채점입니다. / Provisional exact-answer scoring; no partial credit.')
        st.caption('결과는 현재 세션에만 표시되며 서버에 영구 저장되지 않습니다. / Results are not permanently stored.')
    st.divider(); st.caption('Adapted from Lee-Ellis (2009), Language Testing, 26(2), 245–274. Two passages from the supplied HTML. DOI: 10.1177/0265532208101007.')

if __name__=='__main__': main()
