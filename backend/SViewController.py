
from flask import Flask, request, jsonify, Response
import cv2
import os
import threading
from dotenv import load_dotenv
from flask_cors import CORS

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests

# Load CCTV configurations
protocol = os.getenv("CCTV_SERVER_PROTOCOL")
username = os.getenv("CCTV_USERNAME")
password = os.getenv("CCTV_PASSWORD")
cctv_ip = [
    os.getenv("CCTV_SERVER_IP_A"),
    os.getenv("CCTV_SERVER_IP_B"),
    os.getenv("CCTV_SERVER_IP_C"),
    os.getenv("CCTV_SERVER_IP_D"),
    os.getenv("CCTV_SERVER_IP_E"),
    os.getenv("CCTV_SERVER_IP_F"), 
    os.getenv("CCTV_SERVER_IP_G"),
    os.getenv("CCTV_SERVER_IP_H"),
    os.getenv("CCTV_SERVER_IP_I")
]
cctv_port = os.getenv("CCTV_SERVER_PORT")
cctv_channels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16"]

# Global state for channel and IP
current_ip = 0
current_channel = 0
cap = None
lock = threading.Lock()  # Prevent race conditions

def get_rtsp_url():
    """Generate the RTSP URL based on the current IP and channel."""
    return f"{protocol}://{username}:{password}@{cctv_ip[current_ip]}:{cctv_port}/Streaming/Channels/{cctv_channels[current_channel]}01"

def start_stream():
    """Initialize the video capture."""
    global cap
    with lock:
        if cap is not None:
            cap.release()
            
        cap = cv2.VideoCapture(get_rtsp_url())

@app.route('/change_channel', methods=['POST'])
def change_channel_api():
    """Handle channel change requests from the frontend."""
    global current_channel
    direction = request.json.get("direction")

    with lock:
        if direction == "left":
            current_channel = (current_channel - 1) % len(cctv_channels)
        elif direction == "right":
            current_channel = (current_channel + 1) % len(cctv_channels)
        elif direction == "1":
            current_channel = 0
        elif direction == "2":
            current_channel = 1
        elif direction == "3":
            current_channel = 2
        elif direction == "4":
            current_channel = 3
        elif direction == "5":
            current_channel = 4
        elif direction == "6":
            current_channel = 5
        elif direction == "7":
            current_channel = 6
        elif direction == "8":
            current_channel = 7
        elif direction == "9":
            current_channel = 8
        elif direction == "10":
            current_channel = 9
        elif direction == "11":
            current_channel = 10
        elif direction == "12":
            current_channel = 11
        elif direction == "13":
            current_channel = 12
        elif direction == "14":
            current_channel = 13
        elif direction == "15":
            current_channel = 14
        elif direction == "16":
            current_channel = 15

    start_stream()  # Restart stream with new channel
    return jsonify({"device": cctv_ip[current_ip], "channel": cctv_channels[current_channel]})

@app.route('/change_ip', methods=['POST'])
def change_ip_api():
    """Handle IP change requests from the frontend dropdown selection."""
    global current_ip
    ip_index = request.json.get("ip_index")

    with lock:
        if 0 <= ip_index < len(cctv_ip):
            current_ip = ip_index
            print("IP changed to: ", cctv_ip[current_ip] + " Channel: " + cctv_channels[current_channel])
            # start_stream()
            return jsonify({"message": "IP changed", "device": cctv_ip[current_ip], "channel": cctv_channels[current_channel]})
        else:
            return jsonify({"error": "Invalid IP index"}), 400

def generate_frames():
    """Continuously capture frames and send them to the frontend."""
    while True:
        with lock:
            if cap is None or not cap.isOpened():
                continue  # Skip iteration if the stream is not ready

            success, frame = cap.read()
            if not success:
                continue  # Skip this frame if reading fails

            _, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/video_feed')
def video_feed():
    """Stream the CCTV video feed."""
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# Start streaming initially
start_stream()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
