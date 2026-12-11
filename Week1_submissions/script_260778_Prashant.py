import cv2 as cv

capture = cv.VideoCapture(r"c:\Users\Prashant\Downloads\vedio_Cv.mp4")

fps = capture.get(cv.CAP_PROP_FPS)
delay = int(1000 / fps) if fps > 0 else 33

frame_count = 0

while True:
    ret, frame = capture.read()
    if not ret:
        break

    elapsed_time = frame_count / fps if fps > 0 else 0

    
    cv.rectangle(frame, (40, 15), (480, 65), (0, 0, 0), -1)

    
    cv.rectangle(frame, (200, 150), (500, 400), (255, 0, 0), 2)

    cv.putText(
        frame,
        f"Frame: {frame_count} | Time: {elapsed_time:.2f}s",
        (50, 50),
        cv.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2,
    )

    cv.imshow("Video", frame)
    frame_count += 1

    if cv.waitKey(delay) & 0xFF == ord("q"):
        break

capture.release()
cv.destroyAllWindows()