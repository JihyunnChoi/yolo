from ultralytics import YOLO

model = YOLO("yolo26n.pt")

results = model("image.png")

results[0].show()