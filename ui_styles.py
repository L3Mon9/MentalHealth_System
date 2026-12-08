import streamlit as st

def apply_styles():
    st.markdown('''<style>
    html{font-size:20px}
    section.main>div,.main .block-container,.stMain .block-container,
    [data-testid="stMainBlockContainer"],.block-container{
      width:100%!important;max-width:100%!important;
      padding-left:clamp(1rem,2vw,2.5rem)!important;padding-right:clamp(1rem,2vw,2.5rem)!important;
      padding-top:1.5rem;padding-bottom:3rem;box-sizing:border-box}
    [data-testid="stSidebar"]{width:300px;min-width:300px}
    [data-testid="stBottomBlockContainer"],[data-testid="stBottom"] .block-container{
      width:100%!important;max-width:100%!important}
    [data-testid="stChatMessage"]{width:100%;padding:1.3rem;border-radius:16px}
    [data-testid="stChatMessageContent"]{width:100%;min-width:0}
    [data-testid="stChatInput"] textarea{font-size:1.15rem!important;line-height:1.6!important;min-height:3.6rem}
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li{font-size:1.05rem;line-height:1.7}
    [data-testid="stWidgetLabel"] p{font-size:1.05rem;font-weight:600;line-height:1.5}
    [data-testid="stCaptionContainer"] p{font-size:.9rem;line-height:1.6}
    h1{font-size:clamp(2rem,3vw,3.2rem)!important}
    h2{font-size:clamp(1.6rem,2.3vw,2.3rem)!important}
    h3{font-size:clamp(1.3rem,1.8vw,1.7rem)!important}
    .hero{background:linear-gradient(115deg,#103e42,#17776c);padding:clamp(1.5rem,3vw,3rem);border-radius:22px;color:#fff;margin-bottom:1.5rem}
    .hero h1{color:#fff;letter-spacing:-.04em;margin:.3rem 0 .8rem}
    .hero p{max-width:none;color:#e4f4ed;font-size:1.2rem;line-height:1.7}
    .eyebrow{font-size:.9rem;letter-spacing:.12em;font-weight:700;color:#bcdfcc}
    .chat-hero{position:relative;overflow:hidden;background:linear-gradient(115deg,#103e42 0%,#176b60 64%,#248a72 100%);box-shadow:0 12px 32px #143f3320}
    .chat-hero:after{content:"";position:absolute;right:-80px;top:-130px;width:380px;height:380px;border-radius:50%;border:48px solid #ffffff08;pointer-events:none}
    .chat-hero h1{max-width:1100px;position:relative;z-index:1}
    .chat-hero p{position:relative;z-index:1}
    .chat-pills{display:flex;gap:.65rem;flex-wrap:wrap;margin-top:1.4rem}
    .chat-pills span{font-size:.8rem;line-height:1.5;padding:.4rem .8rem;border:1px solid #ffffff33;border-radius:999px;background:#ffffff0c;color:#edf7f0}
    .st-key-chat_toolbar{padding:1rem 1.2rem;background:#fff;border:1px solid #dce8e1;border-radius:18px;box-shadow:0 3px 14px #183b3606}
    .st-key-chat_toolbar .stButton,.st-key-chat_toolbar .stDownloadButton{padding-top:1.55rem}
    .st-key-chat_toolbar button{white-space:normal;border-color:#c9ded3}
    .chat-welcome{padding:2rem 1.5rem;margin:.5rem 0 1rem;border:1px solid #dce8e1;border-radius:22px;text-align:center;background:linear-gradient(180deg,#fff,#f0f7f2)}
    .welcome-icon{display:inline-flex;align-items:center;justify-content:center;width:72px;height:72px;border-radius:24px;background:#e1f0e6;font-size:2rem;margin-bottom:.6rem}
    .chat-welcome h2{color:#173f35;margin:.5rem 0}
    .chat-welcome p{color:#536d62;font-size:1rem}
    .chat-steps{display:flex;justify-content:center;gap:1rem 2rem;flex-wrap:wrap;margin-top:1.5rem}
    .chat-steps span{display:flex;align-items:center;gap:.6rem;color:#355c4c;font-size:.9rem}
    .chat-steps b{background:#dfede3;color:#27664c;border-radius:50%;padding:.4rem;font-size:.8rem}
    .st-key-chat_thread{padding:.5rem 0}
    .st-key-chat_thread [data-testid="stChatMessage"]{background:#fff;border:1px solid #dce8e1;box-shadow:0 3px 10px #1e493008;margin-bottom:.8rem}
    .st-key-chat_review{background:#fff;border:1px solid #cfe1d5;border-radius:22px;padding:1.5rem;margin-top:1rem;box-shadow:0 8px 24px #123c2f08}
    .review-heading .eyebrow{color:#367354;font-size:.75rem}
    .review-heading h2{margin:.45rem 0;color:#1f4d3c}
    .review-heading p{color:#597264;font-size:1rem}
    .st-key-chat_review [data-testid="stForm"]{padding:1rem 0 0;border:0}
    [data-testid="stChatInput"]{border:1px solid #92bca5!important;border-radius:20px!important;box-shadow:0 6px 24px #1f513016;background:#fff}
    button[kind="primaryFormSubmit"]{box-shadow:0 5px 14px #16746622}
    button:focus-visible,a:focus-visible{outline:3px solid #4b9d7a!important;outline-offset:3px}
    .stButton>button,.stDownloadButton>button,.stLinkButton>a{border-radius:12px;min-height:3.2rem;padding:.7rem 1.2rem;font-size:1.05rem}
    .stButton>button p,.stDownloadButton>button p,.stLinkButton>a p{font-size:1.05rem}
    [data-baseweb="select"]>div{min-height:3.2rem;font-size:1.05rem}
    [data-baseweb="input"] input,textarea{font-size:1.05rem!important}
    [data-baseweb="radio"] p,[data-baseweb="checkbox"] p{font-size:1rem;line-height:1.6}
    [data-baseweb="tab"]{min-height:3rem;font-size:1rem}
    div[data-testid="stForm"]{border-radius:18px;padding:clamp(1rem,2vw,2rem)}
    div[data-testid="stMetric"]{border:1px solid #81978d55;padding:1.3rem;border-radius:14px}
    @media(max-width:900px){
      html{font-size:18px}
      [data-testid="stSidebar"]{width:300px;min-width:300px}
      [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
      [data-testid="stColumn"]{min-width:min(100%,24rem);flex:1 1 24rem}
      .st-key-chat_toolbar .stButton,.st-key-chat_toolbar .stDownloadButton{padding-top:0}
    }
    @media(max-width:600px){
      .block-container{padding:1.2rem .85rem 2rem}
      .hero{padding:1.3rem}
      .eyebrow{letter-spacing:.06em}
      .chat-welcome,.st-key-chat_review{padding:1.1rem}
      .chat-steps{justify-content:flex-start;text-align:left}
      .chat-pills span{font-size:.75rem}
    }
    </style>''', unsafe_allow_html=True)
