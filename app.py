from flask import Flask, render_template, request
import threading
import time
import pyautogui

app = Flask(__name__)
shared_code = {"text": ""}

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        shared_code["text"] = request.form["code"]
        return "✅ Code received! It will start typing in 3 seconds..."
    return render_template("index.html")

def typer():
    while True:
        if shared_code["text"]:
            time.sleep(3)  # give time to place cursor
            pyautogui.typewrite(shared_code["text"], interval=0.02)
            shared_code["text"] = ""  # reset
        time.sleep(1)

threading.Thread(target=typer, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
