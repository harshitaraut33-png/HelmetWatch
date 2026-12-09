import cv2

# Open input video
cap = cv2.VideoCapture("sample.mp4")

if not cap.isOpened():
    print("Error: Cannot open video")
    exit()

# Get video properties
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

if fps <= 0:
    fps = 25

frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print("Width:", width)
print("Height:", height)
print("FPS:", fps)
print("Total Frames:", frame_count)

# Create output video
fourcc = cv2.VideoWriter_fourcc(*'mp4v')

out = cv2.VideoWriter("output.mp4",fourcc,fps,(width, height))

frame_number = 0

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame_number += 1

    # Calculate time
    time_seconds = frame_number / fps

    # Draw rectangle
    cv2.rectangle(frame,(50, 50),(300, 300),(0, 255, 0),3)

    # Write frame number
    cv2.putText(frame,"Frame: " + str(frame_number),(50, 40),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0, 0, 255),2)

    # Write time
    cv2.putText(frame,"Time: " + str(round(time_seconds, 2)) + " sec",(50, 80),cv2.FONT_HERSHEY_SIMPLEX,0.8,(255, 0, 0),2)

    # Display video
    cv2.imshow("Processed Video", frame)

    # Save frame
    out.write(frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()

cv2.destroyAllWindows()

print("Output video saved successfully!")