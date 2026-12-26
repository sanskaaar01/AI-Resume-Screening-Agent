import io
import json
import re
from datetime import datetime
import streamlit as st
from openai import OpenAI
from PyPDF2 import PdfReader

st.set_page_config(page_title="Nexus AI · Resume Intelligence", page_icon="N", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--bg:#f7f7f4;--paper:#fff;--ink:#191d1a;--muted:#737a73;--line:#e4e7e1;--green:#176b52;--greenbg:#eaf3ee;--amber:#94651a;--amberbg:#f8f1e3;--red:#a33e3e;--redbg:#f8eded}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:var(--bg);color:var(--ink)}
[data-testid="stHeader"]{background:rgba(247,247,244,.94)}
#MainMenu,footer{visibility:hidden}
.block-container{max-width:1360px;padding-top:1.45rem;padding-bottom:2.5rem}
h1,h2,h3,h4{font-family:'Manrope',sans-serif!important;color:var(--ink)!important;letter-spacing:-.035em!important}
h1{font-size:1.9rem!important;font-weight:700!important}h2{font-size:1.3rem!important}h3{font-size:1rem!important}
p,li{color:#424a43;line-height:1.62}
[data-testid="stSidebar"]{background:#fbfbf9;border-right:1px solid var(--line)}
.wordmark{display:flex;align-items:center;gap:9px;font:800 1rem 'Manrope';letter-spacing:-.04em;padding:3px 0 22px}
.mark{width:27px;height:27px;border-radius:6px;background:var(--green);color:white;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem}
.eyebrow,.kicker{font-size:.67rem;font-weight:700;letter-spacing:.13em;text-transform:uppercase;color:var(--green)}
.topbar{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--line);padding-bottom:1rem;margin-bottom:1.5rem}
.top-title{font:700 1.35rem 'Manrope';letter-spacing:-.045em;color:var(--ink);margin-top:3px}
.muted{color:var(--muted);font-size:.84rem}
.panel{background:var(--paper);border:1px solid var(--line);border-radius:9px;padding:1.1rem 1.2rem}
.metric-label{font-size:.65rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:700}
.metric-value{font:700 2.15rem 'Manrope';letter-spacing:-.065em;margin:.15rem 0;color:var(--ink)}
.scorebar{height:7px;background:#e9ece7;border-radius:20px;overflow:hidden;margin:.6rem 0}
.scorefill{height:100%;background:var(--green);border-radius:20px}
.pill{display:inline-block;border-radius:20px;padding:5px 9px;font-size:.7rem;font-weight:700}
.good{color:var(--green);background:var(--greenbg)}.warn{color:var(--amber);background:var(--amberbg)}.bad{color:var(--red);background:var(--redbg)}
.insight{padding:.75rem 0;border-bottom:1px solid var(--line)}.insight:last-child{border:0}
.insight-title{font-size:.88rem;font-weight:700;color:var(--ink)}.insight-copy{font-size:.8rem;color:var(--muted);margin-top:3px}
.doc{background:white;border:1px solid var(--line);padding:1.5rem;min-height:360px;border-radius:4px;box-shadow:0 1px 3px #17201508}
.doc pre{white-space:pre-wrap;overflow-wrap:anywhere;font: .77rem/1.7 'DM Sans';color:#343a34}
.empty{border:1px dashed #cbd2c9;border-radius:9px;padding:2.2rem;text-align:center;background:#ffffff80}
.empty strong{display:block;color:var(--ink);margin-bottom:5px}.empty span{font-size:.82rem;color:var(--muted)}
.stButton>button,.stDownloadButton>button{border-radius:7px;min-height:2.5rem;font-weight:600;border:1px solid #d8ded7;transition:background .15s,border-color .15s,transform .15s}
.stButton>button[kind="primary"]{background:var(--green);border-color:var(--green);color:white}
.stButton>button[kind="primary"]:hover{background:#10563f;border-color:#10563f;color:white;transform:translateY(-1px)}
.stButton>button:not([kind="primary"]):hover,.stDownloadButton>button:hover{background:#f8faf7;border-color:#9aa99d}
.stTextArea textarea{border-radius:7px;background:#fff;color:var(--ink)}
[data-testid="stFileUploader"]{background:#fbfcfa;border:1px dashed #c8d0c7;border-radius:8px;padding:.5rem}
[data-testid="stTabs"] button{font-size:.83rem;font-weight:600}
[data-testid="stTabs"] button[aria-selected="true"]{color:var(--green)}
hr{border-color:var(--line)}
@media(max-width:800px){.block-container{padding:1rem}.top-title{font-size:1.1rem}.panel{padding:.9rem}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important}}
</style>
""", unsafe_allow_html=True)

# Session-only state. No history is claimed to persist beyond the session.
for key, default in {
    "result": None, "resume_text": "", "resume_name": "",
    "job_text": "", "analyzed_at": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def client_from_secrets():
    try:
        key = st.secrets.get("OPENROUTER_API_KEY", "").strip()
    except Exception:
        key = ""
    if not key:
        return None
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)

def pdf_text(file):
    reader = PdfReader(io.BytesIO(file.getvalue()))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages).strip()

def call_analysis(client, resume, job):
    prompt = f"""
Assess this resume against the job description. Use only evidence in the resume.
Do not invent qualifications, tools, experience or outcomes. "Not demonstrated"
does not mean the candidate lacks the skill. Do not use protected characteristics.
Return ONLY valid JSON with this schema:
{{
 "summary":"2-3 sentences",
 "score":0,
 "score_reason":"short evidence-based explanation",
 "category":"Strong Fit | Moderate Fit | Weak Fit",
 "matched":["skill — resume evidence"],
 "unproven":["requirement not demonstrated in the resume"],
 "projects":["project — relevance"],
 "strengths":["evidence-based strength"],
 "improvements":[{{"priority":"High | Medium | Low","title":"short title","detail":"what to improve","suggestion":"truthful suggested action"}}],
 "keywords":["supported resume keyword"],
 "lens":{{
  "Structure":["observation"],"Impact":["observation"],
  "Skills":["observation"],"Job Relevance":["observation"]
 }}
}}
Score is an internal heuristic from 0-100, not an official ATS score or hiring probability.
Keep lists concise. Resume:\n{resume[:20000]}\n\nJob description:\n{job[:12000]}
"""
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[
            {"role":"system","content":"Return valid JSON only, without markdown fences."},
            {"role":"user","content":prompt}
        ],
        temperature=0.15,
        max_tokens=2200
    )
    raw = response.choices[0].message.content or ""
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
    return json.loads(raw)

def bullets(items, empty="Nothing identified in this analysis."):
    if not isinstance(items, list) or not items:
        st.caption(empty)
    else:
        for item in items:
            st.markdown(f"- {item}")

def score_panel(score, category, reason):
    score = max(0, min(100, int(score)))
    css, label = {
        "Strong Fit":("good","Strong alignment"),
        "Moderate Fit":("warn","Partial alignment"),
        "Weak Fit":("bad","Limited alignment")
    }.get(category,("warn","Review assessment"))
    st.markdown(f"""
    <div class="panel">
      <div class="metric-label">Estimated job alignment</div>
      <div class="metric-value">{score}<span style="font-size:.95rem;color:#737a73;font-weight:500"> / 100</span></div>
      <div class="scorebar"><div class="scorefill" style="width:{score}%"></div></div>
      <span class="pill {css}">{label}</span>
      <div class="muted" style="margin-top:10px">{reason}</div>
      <div class="muted" style="font-size:.7rem;margin-top:7px">Internal heuristic · not an official ATS score</div>
    </div>""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div class="wordmark"><span class="mark">N</span> NEXUS AI</div>',unsafe_allow_html=True)
    st.markdown('<div class="kicker">Workspace</div>',unsafe_allow_html=True)
    page = st.radio("Navigate",["Overview","Resume Lens","Job Match","Skills","Improvement Studio","History"],label_visibility="collapsed")
    st.divider()
    st.markdown('<div class="kicker">Current document</div>',unsafe_allow_html=True)
    if st.session_state.resume_name:
        st.markdown(f"**{st.session_state.resume_name}**")
        st.caption("PDF · extracted text")
    else:
        st.caption("No resume loaded")
    if st.session_state.analyzed_at:
        st.caption(f"Last analyzed · {st.session_state.analyzed_at}")
    st.divider()
    st.caption("Private session · AI-assisted analysis")
    st.caption("Human review is required for all consequential decisions.")

st.markdown("""
<div class="topbar">
 <div><div class="eyebrow">Resume intelligence workspace</div>
 <div class="top-title">Make every application more intentional.</div></div>
 <div class="muted">NEXUS / WORKSPACE</div>
</div>""",unsafe_allow_html=True)

with st.expander("Upload resume or change target role",expanded=not bool(st.session_state.resume_text)):
    c1,c2=st.columns([.9,1.1],gap="large")
    with c1:
        upload=st.file_uploader("Resume document · PDF",type=["pdf"],help="Text-based PDFs are supported. Scanned PDFs require OCR.")
        if upload: st.caption(f"Selected · {upload.name}")
    with c2:
        job=st.text_area("Target job description",value=st.session_state.job_text,height=145,placeholder="Paste responsibilities, required skills and qualifications.")
    b1,b2=st.columns([1,2])
    with b1: analyze=st.button("Analyze resume",type="primary",use_container_width=True)
    with b2: st.caption("The resume text is sent to OpenRouter to generate this analysis. Do not upload sensitive documents unless you are comfortable sharing their contents with that provider.")

if analyze:
    if not upload: st.error("Choose a PDF resume first.")
    elif not job.strip(): st.error("Paste the target job description first.")
    else:
        client=client_from_secrets()
        if not client: st.error("OPENROUTER_API_KEY is missing from Streamlit Secrets.")
        else:
            try:
                with st.spinner("Reading document and evaluating evidence against the role…"):
                    extracted=pdf_text(upload)
                    if len(extracted)<50:
                        st.error("Not enough selectable text found. This may be a scanned PDF; OCR is not included yet.")
                    else:
                        result=call_analysis(client,extracted,job)
                        score=result.get("score")
                        if not isinstance(score,(int,float)) or not 0<=score<=100:
                            raise ValueError("The model returned an invalid score.")
                        if result.get("category") not in ["Strong Fit","Moderate Fit","Weak Fit"]:
                            result["category"]="Moderate Fit"
                        st.session_state.result=result
                        st.session_state.resume_text=extracted
                        st.session_state.resume_name=upload.name
                        st.session_state.job_text=job
                        st.session_state.analyzed_at=datetime.now().strftime("%d %b %Y, %H:%M")
                        st.success("Analysis complete. Workspace updated.")
            except json.JSONDecodeError:
                st.error("The AI returned an unreadable report. Please retry.")
            except Exception as e:
                st.error(f"Analysis failed: {e}")

result=st.session_state.result

if page=="Overview":
    st.title("Overview")
    st.markdown('<div class="muted">A concise assessment of the candidate profile and its alignment with the selected role.</div>',unsafe_allow_html=True)
    if not result:
        st.markdown('<div class="empty"><strong>Your workspace is ready</strong><span>Upload a resume and add a job description to generate an evidence-based assessment.</span></div>',unsafe_allow_html=True)
    else:
        a,b=st.columns([1,1.15],gap="large")
        with a:
            score_panel(result["score"],result["category"],result.get("score_reason",""))
            st.write("")
            st.markdown("#### Candidate summary")
            st.write(result.get("summary",""))
        with b:
            st.markdown("#### Key strengths")
            bullets(result.get("strengths"))
            st.markdown("#### Priority improvements")
            for item in result.get("improvements",[])[:4]:
                st.markdown(f'<div class="insight"><div class="insight-title">{item.get("title","Improvement")} <span style="font-size:.68rem;color:#737a73;font-weight:500">· {item.get("priority","Medium")} priority</span></div><div class="insight-copy">{item.get("detail","")}</div></div>',unsafe_allow_html=True)
        st.write("")
        st.markdown("#### Relevant projects and experience")
        bullets(result.get("projects"))
        st.download_button("Export analysis · JSON",json.dumps(result,indent=2,ensure_ascii=False),"nexus_analysis.json","application/json")

elif page=="Resume Lens":
    st.title("Resume Intelligence Lens")
    st.markdown('<div class="muted">Inspect the extracted document through four analytical layers. Findings use section-level evidence.</div>',unsafe_allow_html=True)
    if not result: st.info("Run an analysis first to activate the Resume Intelligence Lens.")
    else:
        layer=st.segmented_control("Analysis layer",["Structure","Impact","Skills","Job Relevance"],default="Structure")
        left,right=st.columns([1.05,.95],gap="large")
        with left:
            st.markdown('<div class="kicker">Extracted document</div>',unsafe_allow_html=True)
            safe_text=st.session_state.resume_text[:10000].replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            st.markdown(f'<div class="doc"><div class="metric-label">{st.session_state.resume_name}</div><hr><pre>{safe_text}</pre></div>',unsafe_allow_html=True)
        with right:
            st.markdown(f"#### {layer}")
            bullets(result.get("lens",{}).get(layer,[]))
            st.caption("Exact PDF-coordinate highlighting is not available in the current text-extraction pipeline. This view provides a section-level fallback.")

elif page=="Job Match":
    st.title("Job match")
    st.markdown('<div class="muted">What the resume demonstrates against the requirements of the target role.</div>',unsafe_allow_html=True)
    if not result: st.info("Run an analysis with a job description to see the comparison.")
    else:
        score_panel(result["score"],result["category"],result.get("score_reason",""))
        x,y=st.columns(2,gap="large")
        with x:
            st.markdown("#### Demonstrated matches")
            bullets(result.get("matched"),"No matches were identified.")
        with y:
            st.markdown("#### Not demonstrated in the resume")
            bullets(result.get("unproven"),"No unproven requirements were identified.")
        st.caption("A missing item means it was not evidenced in the supplied document; it does not prove the candidate lacks that capability.")

elif page=="Skills":
    st.title("Skills intelligence")
    st.markdown('<div class="muted">A structured view of skills evidenced in the resume and their relevance to the selected role.</div>',unsafe_allow_html=True)
    if not result: st.info("Run an analysis first to identify skills.")
    else:
        x,y=st.columns(2,gap="large")
        with x:
            st.markdown("#### Skills evidenced")
            bullets(result.get("matched"),"No skill matches returned.")
        with y:
            st.markdown("#### Skills to clarify or develop")
            bullets(result.get("unproven"),"No unproven requirements returned.")
        st.markdown("#### Relevant keywords")
        kws=result.get("keywords",[])
        st.markdown(" · ".join(f"`{k}`" for k in kws) if kws else "No keywords returned.")

elif page=="Improvement Studio":
    st.title("Improvement studio")
    st.markdown('<div class="muted">Actionable, truthful edits based on the supplied resume. Suggestions never add unsupported experience.</div>',unsafe_allow_html=True)
    if not result: st.info("Run an analysis first to generate improvement priorities.")
    else:
        for i,item in enumerate(result.get("improvements",[])):
            with st.container(border=True):
                st.markdown(f"#### {item.get('title','Suggested improvement')}")
                st.caption(f"{item.get('priority','Medium')} priority")
                st.write(item.get("detail",""))
                suggestion=st.text_area("Suggested action",value=item.get("suggestion",""),key=f"suggestion_{i}",height=85)
                st.code(suggestion,language=None)
                st.caption("Review and adapt this suggestion. Only include claims you can substantiate.")

elif page=="History":
    st.title("Analysis history")
    st.markdown('<div class="muted">Analyses created in this browser session.</div>',unsafe_allow_html=True)
    if not result:
        st.markdown('<div class="empty"><strong>No analyses yet</strong><span>Your current session has no completed analysis.</span></div>',unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="panel"><strong>{st.session_state.resume_name}</strong><div class="muted">{st.session_state.analyzed_at} · {result["category"]} · {result["score"]}/100</div></div>',unsafe_allow_html=True)
        st.caption("History is session-only in this version. It is not stored in a database and may be lost when the session resets.")

st.divider()
st.markdown('<div style="display:flex;justify-content:space-between;flex-wrap:wrap;color:#858b84;font-size:.7rem"><span>NEXUS AI · RESUME INTELLIGENCE</span><span>AI-assisted analysis · Human review required</span></div>',unsafe_allow_html=True)
