HelmetWatch is a Streamlit web app that detects and tracks motorcycle riders in traffic videos to flag possible helmet violations and generate a CSV report.
Run it locally by installing the dependencies (`pip install streamlit ultralytics pandas opencv-python`) and launching `python -m streamlit run app.py` with `best.pt` in the same folder.
One limitation is that riders who are briefly occluded by other vehicles or appear for fewer than `MIN_FRAMES` can be missed or assigned a new track ID.
