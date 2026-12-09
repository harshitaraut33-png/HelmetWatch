import cv2
#Open video
cap = cv2.VideoCapture('sample.mp4')
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f'Video Width: {width}, Height: {height}, FPS: {fps}, Frame Count: {frame_count}')

while True:
    #Read one frame
    ret, frame = cap.read()
    
    #Check if frame is read correctly
    if not ret:
        break
    cv2.rectangle(frame, (50, 50), (300, 300), (0, 255, 0), 3)
    #Display the frame
    cv2.imshow('My First Video', frame)
    
    #Press 'q' to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()
cv2.putText(frame, 'Helmet Detection', (50, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)


