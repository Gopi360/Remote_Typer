from flask import Flask, render_template, request, jsonify
import threading
import time
import pyautogui
import queue

app = Flask(__name__)

# --- Backend Logic ---

class TyperManager:
    def __init__(self):
        self.queue = queue.Queue()
        self.stop_event = threading.Event()
        self.status = "idle"  # idle, counting_down, typing
        self.current_text = ""
        self.start_delay = 3
        self.typing_speed = 0.02
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def _worker(self):
        while True:
            try:
                # Wait for a job
                job = self.queue.get()
                self.current_text = job['text']
                self.start_delay = float(job.get('delay', 3))
                self.typing_speed = float(job.get('speed', 0.02))
                
                # Countdown Phase
                self.status = "counting_down"
                self.stop_event.clear()
                
                # Check stop event periodically during delay
                start_time = time.time()
                while time.time() - start_time < self.start_delay:
                    if self.stop_event.is_set():
                        break
                    time.sleep(0.1)

                if self.stop_event.is_set():
                    self.status = "idle"
                    self.queue.task_done()
                    continue

                # Typing Phase
                self.status = "typing"
                for char in self.current_text:
                    if self.stop_event.is_set():
                        break
                    pyautogui.typewrite(char)
                    time.sleep(self.typing_speed)
                
                self.status = "idle"
                self.queue.task_done()

            except Exception as e:
                print(f"Error in worker: {e}")
                self.status = "error"

    def start_typing(self, text, delay=3, speed=0.02):
        # Clear existing queue if any (optional, but good for single-user local tool)
        with self.queue.mutex:
            self.queue.queue.clear()
        
        self.stop_event.set() # Stop current if running
        time.sleep(0.1) # Give it a moment to stop
        
        self.queue.put({
            'text': text,
            'delay': delay,
            'speed': speed
        })

    def stop_typing(self):
        self.stop_event.set()
        with self.queue.mutex:
            self.queue.queue.clear()
        self.status = "idle"

    def get_status(self):
        return self.status

typer_manager = TyperManager()

# --- Routes ---

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/type", methods=["POST"])
def type_code():
    data = request.json
    text = data.get("code", "")
    delay = data.get("delay", 3)
    speed = data.get("speed", 0.05)
    
    if not text:
        return jsonify({"error": "No text provided"}), 400

    typer_manager.start_typing(text, delay, speed)
    return jsonify({"message": "Typing started", "status": "counting_down"})

@app.route("/api/stop", methods=["POST"])
def stop_typing():
    typer_manager.stop_typing()
    return jsonify({"message": "Typing stopped", "status": "idle"})

@app.route("/api/status", methods=["GET"])
def get_status():
    return jsonify({"status": typer_manager.get_status()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
