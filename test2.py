import cv2

image = cv2.imread("image.png")
cv2.circle(image,(300,400),50,(255,255,255),-1)
cv2.imshow("Image", image)
cv2.waitKey()

cv2.destroyAllWindows()
