import qrcode

url = "http://127.0.0.1:5000/chat"

img = qrcode.make(url)
img.save("chatbot_qr.png")

print("QR Code Generated!")