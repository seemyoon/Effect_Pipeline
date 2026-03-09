"""
streamlit_demo.py — Effect Pipeline UI
Run: streamlit run streamlit_demo.py
"""

import cv2
import streamlit as st
import tempfile
import os
from pathlib import Path

# ── page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Effect Pipeline",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

* { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
    background: #080c10;
    color: #e8e4dc;
    font-family: 'Syne', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse at 20% 0%, #0a1628 0%, #080c10 60%);
}

h1, h2, h3 { font-family: 'Syne', sans-serif; font-weight: 800; }

.title-block {
    padding: 2.5rem 0 1rem;
    border-bottom: 1px solid #1a2535;
    margin-bottom: 2rem;
}

.title-block h1 {
    font-size: 3rem;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #4a9eff 0%, #a78bfa 50%, #38d9a9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}

.title-block p {
    color: #4a5568;
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    margin: 0.4rem 0 0;
    letter-spacing: 0.05em;
}

.panel {
    background: #0d1117;
    border: 1px solid #1a2535;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

.panel-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    color: #4a9eff;
    text-transform: uppercase;
    margin-bottom: 0.8rem;
}

.frame-box {
    background: #0a0e14;
    border: 1px solid #1a2535;
    border-radius: 8px;
    overflow: hidden;
    aspect-ratio: 16/9;
    display: flex;
    align-items: center;
    justify-content: center;
}

.prompt-box {
    background: #0a0e14;
    border: 1px solid #1a2535;
    border-left: 3px solid #4a9eff;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    line-height: 1.7;
    color: #c8d6e8;
    white-space: pre-wrap;
    word-break: break-word;
}

.analysis-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.6rem;
}

.analysis-item {
    background: #0a0e14;
    border: 1px solid #1a2535;
    border-radius: 6px;
    padding: 0.6rem 0.8rem;
}

.analysis-key {
    font-family: 'Space Mono', monospace;
    font-size: 0.6rem;
    color: #4a5568;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.2rem;
}

.analysis-val {
    font-size: 0.8rem;
    color: #e8e4dc;
    font-weight: 600;
}

.log-line {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #38d9a9;
    padding: 0.2rem 0;
    border-bottom: 1px solid #0d1117;
}

.badge {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    border-radius: 4px;
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.08em;
}

.badge-blue  { background: #0d2540; color: #4a9eff; border: 1px solid #1a3a5c; }
.badge-green { background: #0d2520; color: #38d9a9; border: 1px solid #1a3a30; }
.badge-purple { background: #1a1040; color: #a78bfa; border: 1px solid #2d1a6e; }

.stButton > button {
    background: linear-gradient(135deg, #1a3a6e, #0d2540);
    color: #4a9eff;
    border: 1px solid #2a4a7e;
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    padding: 0.6rem 1.5rem;
    width: 100%;
    transition: all 0.2s;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #1e4080, #112d55);
    border-color: #4a9eff;
    color: #7ab8ff;
}

.run-btn > button {
    background: linear-gradient(135deg, #4a9eff, #a78bfa) !important;
    color: #080c10 !important;
    border: none !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    padding: 0.8rem 2rem !important;
}

.stFileUploader {
    background: #0d1117;
    border: 1px dashed #1a3a5c;
    border-radius: 8px;
}

[data-testid="stSelectbox"] > div > div {
    background: #0d1117;
    border-color: #1a2535;
    color: #e8e4dc;
}

.stProgress > div > div > div {
    background: linear-gradient(90deg, #4a9eff, #a78bfa);
}
</style>
""", unsafe_allow_html=True)


# ── helpers ───────────────────────────────────────────────────────────────────

def extract_frames(video_path: str) -> tuple[str, str]:
    """Extract first and last frame from video using OpenCV."""
    cap = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # first frame
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    ret, first = cap.read()
    first_path = None
    if ret:
        first_path = tempfile.mktemp(suffix="_start.png")
        cv2.imwrite(first_path, first)

    # last frame
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, total - 2))
    ret, last = cap.read()
    last_path = None
    if ret:
        last_path = tempfile.mktemp(suffix="_last.png")
        cv2.imwrite(last_path, last)

    cap.release()
    return first_path, last_path


def run_pipeline(video_path: str, start_path: str, last_path: str) -> dict:
    from agents.orchestrator import EffectPipeline
    pipeline = EffectPipeline()
    return pipeline.run(
        source_video=video_path,
        start_frame=start_path,
        last_frame=last_path,
    )


# ── session state ─────────────────────────────────────────────────────────────
for key in ["first_frame", "last_frame", "video_path", "result"]:
    if key not in st.session_state:
        st.session_state[key] = None


# ── header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="title-block">
    <h1>EFFECT PIPELINE</h1>
    <p>MULTI-AGENT VIDEO EFFECT REPLICATION SYSTEM</p>
</div>
""", unsafe_allow_html=True)


# ── layout ────────────────────────────────────────────────────────────────────
left, right = st.columns([1, 1], gap="large")

with left:
    # ── upload ────────────────────────────────────────────────────────────────
    st.markdown('<div class="panel-label">01 — SOURCE VIDEO</div>', unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Drop reference video",
        type=["mp4", "mov", "webm"],
        label_visibility="collapsed",
    )

    if uploaded:
        # save to temp file
        tmp_video = tempfile.mktemp(suffix=f".{uploaded.name.split('.')[-1]}")
        with open(tmp_video, "wb") as f:
            f.write(uploaded.read())
        st.session_state.video_path = tmp_video

        # show video preview
        st.video(tmp_video)

        # extract frames
        with st.spinner("Extracting frames..."):
            first, last = extract_frames(tmp_video)
            st.session_state.first_frame = first
            st.session_state.last_frame  = last

    # ── frame preview ─────────────────────────────────────────────────────────
    if st.session_state.first_frame or st.session_state.last_frame:
        st.markdown('<div class="panel-label">02 — EXTRACTED FRAMES</div>', unsafe_allow_html=True)
        fc, lc = st.columns(2)
        with fc:
            st.caption("START FRAME")
            if st.session_state.first_frame:
                st.image(st.session_state.first_frame, width=800)
        with lc:
            st.caption("LAST FRAME")
            if st.session_state.last_frame:
                st.image(st.session_state.last_frame, width=800)

    # ── run button ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    if st.session_state.video_path:
        st.markdown('<div class="run-btn">', unsafe_allow_html=True)
        run = st.button("▶ RUN PIPELINE", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if run:
            with st.spinner("Running pipeline..."):
                progress = st.progress(0, text="Analyzing video...")
                progress.progress(10, text="VideoAnalysisAgent — analyzing effect...")

                try:
                    result = run_pipeline(
                        st.session_state.video_path,
                        st.session_state.first_frame,
                        st.session_state.last_frame,
                    )
                    progress.progress(100, text="Done!")
                    st.session_state.result = result
                except Exception as e:
                    st.error(f"Pipeline error: {e}")
                    progress.empty()


with right:
    result = st.session_state.result

    if not result:
        st.markdown("""
        <div style="height: 400px; display: flex; align-items: center; justify-content: center;
                    border: 1px dashed #1a2535; border-radius: 12px; text-align: center;">
            <div>
                <div style="font-size: 3rem; margin-bottom: 1rem;">🌊</div>
                <div style="font-family: 'Space Mono', monospace; font-size: 0.7rem;
                            color: #2a3a4e; letter-spacing: 0.1em;">
                    UPLOAD A VIDEO AND RUN PIPELINE
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        analysis = result.get("analysis", {})

        # ── effect summary ────────────────────────────────────────────────────
        st.markdown('<div class="panel-label">03 — EFFECT ANALYSIS</div>', unsafe_allow_html=True)

        b1, b2, b3 = st.columns(3)
        with b1:
            st.markdown(f'<span class="badge badge-blue">{analysis.get("effect_type", "—")}</span>',
                        unsafe_allow_html=True)
        with b2:
            st.markdown(f'<span class="badge badge-green">{analysis.get("motion_style", "—")}</span>',
                        unsafe_allow_html=True)
        with b3:
            conf = analysis.get("confidence", 0)
            st.markdown(f'<span class="badge badge-purple">conf {conf:.0%}</span>',
                        unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # key analysis fields
        fields = [
            ("camera shot",    analysis.get("camera_shot", "—")),
            ("camera angle",   analysis.get("camera_angle", "—")),
            ("camera move",    analysis.get("camera_move", "—")),
            ("lighting mood",  analysis.get("lighting_mood", "—")),
            ("palette",        analysis.get("palette_dominant", "—")),
            ("speed ramps",    analysis.get("speed_ramps", "—")),
            ("direction °",    str(analysis.get("effect_direction_degrees", "—"))),
            ("start pos",      analysis.get("effect_start_xy", "—")),
        ]

        html = '<div class="analysis-grid">'
        for k, v in fields:
            html += f"""
            <div class="analysis-item">
                <div class="analysis-key">{k}</div>
                <div class="analysis-val">{v}</div>
            </div>"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── final prompt ──────────────────────────────────────────────────────
        st.markdown('<div class="panel-label">04 — GENERATED PROMPT</div>', unsafe_allow_html=True)

        prompt = result.get("prompt", "")
        st.markdown(f'<div class="prompt-box">{prompt}</div>', unsafe_allow_html=True)

        pc1, pc2 = st.columns([3, 1])
        with pc2:
            st.download_button(
                "↓ COPY PROMPT",
                data=prompt,
                file_name="effect_prompt.txt",
                mime="text/plain",
                use_container_width=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── output video ──────────────────────────────────────────────────────
        video_path = result.get("video_path", "")
        if video_path and Path(video_path).exists():
            st.markdown('<div class="panel-label">05 — OUTPUT VIDEO</div>', unsafe_allow_html=True)
            st.video(video_path)

            with open(video_path, "rb") as f:
                st.download_button(
                    "↓ DOWNLOAD VIDEO",
                    data=f,
                    file_name=Path(video_path).name,
                    mime="video/mp4",
                    use_container_width=True,
                )

        # ── trace logs ────────────────────────────────────────────────────────
        with st.expander("PIPELINE TRACE", expanded=False):
            for log in result.get("agent_logs", []):
                st.markdown(f'<div class="log-line">› {log}</div>', unsafe_allow_html=True)