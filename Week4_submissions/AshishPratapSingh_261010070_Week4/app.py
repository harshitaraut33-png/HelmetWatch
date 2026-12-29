import tempfile
from collections import defaultdict
import cv2
import pandas as pd
import streamlit as st
from ultralytics import YOLO

MODEL_PATH = "best.pt"

def clean(name):
    return name.lower().replace("_", " ").strip()

def is_helmet(name):
    n = clean(name)
    return n.startswith("with ") or n == "helmet"

def is_no_helmet(name):
    n = clean(name)
    return n.startswith("without") or n.startswith("no ") or n == "no helmet"

def process_video(video_path, conf, min_frames):
    """Runs the Week 3 pipeline. Returns (rows, output video path, preview frame)."""
    model = YOLO(MODEL_PATH)  # a fresh model for each video, so tracker IDs start again from 1
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return [], None, None

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    out_path = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4").name
    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    first_frame = {}
    votes = defaultdict(lambda: defaultdict(int))
    preview = None
    bar = st.progress(0)

    frame_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        result = model.track(frame, persist=True, tracker="bytetrack.yaml", conf=conf, verbose=False)[0]
        if result.boxes.is_track:
            ids = result.boxes.id.int().tolist()
            classes = result.boxes.cls.int().tolist()
            for track_id, cls in zip(ids, classes):
                name = model.names[cls]
                if not (is_helmet(name) or is_no_helmet(name)):
                    continue
                first_frame.setdefault(track_id, frame_idx)
                votes[track_id][name] += 1

        annotated = result.plot()
        cv2.putText(annotated, f"Riders seen: {len(first_frame)}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        writer.write(annotated)

        if preview is None or frame_idx == total // 2:
            preview = annotated.copy()  # keep one frame to show on the page

        frame_idx += 1
        if total > 0 and frame_idx % 10 == 0:
            bar.progress(min(frame_idx / total, 1.0))

    cap.release()
    writer.release()
    bar.progress(1.0)

    rows = []
    for track_id, counts in votes.items():
        if sum(counts.values()) < min_frames:
            continue
        label = max(counts, key=counts.get)
        rows.append({
            "rider_id": track_id,
            "first_frame": first_frame[track_id],
            "time_sec": round(first_frame[track_id] / fps, 2),
            "label": label,
            "status": "Possible no-helmet" if is_no_helmet(label) else "Helmet",
        })
    rows.sort(key=lambda r: r["first_frame"])
    return rows, out_path, preview

# ---------- The web page ----------
st.title("HelmetWatch")
st.caption("An aid for reviewing footage. It only says 'Possible no-helmet', and a person must check the result.")

uploaded = st.file_uploader("Upload a short traffic video", type=["mp4", "mov", "avi"])
conf = st.slider("Confidence", 0.1, 0.9, 0.4, 0.05)
min_frames = st.slider("Minimum frames per rider", 1, 20, 5)

if uploaded is not None and st.button("Analyse video"):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        tmp.write(uploaded.read())
        video_path = tmp.name

    with st.spinner("Analysing the video. This can take a few minutes..."):
        rows, out_path, preview = process_video(video_path, conf, min_frames)

    if out_path is None:
        st.error("Could not open this video.")
    else:
        no_helmet = sum(r["status"] == "Possible no-helmet" for r in rows)
        col1, col2 = st.columns(2)
        col1.metric("Riders counted", len(rows))
        col2.metric("Possible no-helmet", no_helmet)

        if preview is not None:
            st.image(preview, channels="BGR", caption="One frame from the analysed video")

        if rows:
            df = pd.DataFrame(rows)
            st.dataframe(df)
            st.download_button("Download report.csv", df.to_csv(index=False), "report.csv", "text/csv")
        else:
            st.info("No riders were counted. Try a lower confidence.")

        with open(out_path, "rb") as f:
            st.download_button("Download annotated video", f.read(), "output.mp4", "video/mp4")
