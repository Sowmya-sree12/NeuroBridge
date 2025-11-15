from flask import Flask, render_template, url_for, request
import sqlite3
#from A_Recognition import analyse
import os
from flask import Flask, render_template, request, send_file ,jsonify
from gtts import gTTS
from mutagen.mp3 import MP3
import pygame
import time
import os
import speech_recognition as sr
import pyttsx3
import uuid
import sqlite3



app = Flask(__name__)
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/userlog', methods=['GET', 'POST'])
def userlog():
    if request.method == 'POST':

        connection = sqlite3.connect('user_data.db')
        cursor = connection.cursor()

        name = request.form['name']
        password = request.form['password']

        query = "SELECT name, password FROM user WHERE name = '"+name+"' AND password= '"+password+"'"
        cursor.execute(query)

        result = cursor.fetchall()

        if len(result)==0:
            return render_template('index.html',msg='Sorry, Incorrect Credentials Provided,  Try Again')
        else:
            return render_template('userlog.html')

    return render_template('home.html')


@app.route('/userreg', methods=['GET', 'POST'])
def userreg():
    if request.method == 'POST':

        connection = sqlite3.connect('user_data.db')
        cursor = connection.cursor()

        name = request.form['name']
        password = request.form['password']
        mobile = request.form['phone']
        email = request.form['email']
        
        print(name, mobile, email, password)

        command = """CREATE TABLE IF NOT EXISTS user(name TEXT, password TEXT, mobile TEXT, email TEXT)"""
        cursor.execute(command)

        cursor.execute("INSERT INTO user VALUES ('"+name+"', '"+password+"', '"+mobile+"', '"+email+"')")
        connection.commit()

        return render_template('index.html', msg='Successfully Registered')
    
    return render_template('index.html')



@app.route('/home.html')
def home():
    return render_template('home.html')

@app.route('/userlog.html')
def user():
    return render_template('userlog.html')

# Initialize the recognizer
r = sr.Recognizer()

# Function to convert text to speech
def SpeakText(command):
    engine = pyttsx3.init()
    engine.say(command)
    engine.runAndWait()

# Route to handle text input and generate speech
@app.route('/speak', methods=['POST'])
def speak():
    text1 = request.form['text_input']

    # Generate speech file
    tts = gTTS(text=text1, lang='en', slow=False)
    filename = "voice.mp3"
    tts.save(filename)

    # Play the generated speech
    song = MP3(filename)
    pygame.mixer.init()
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()
    time.sleep(song.info.length)
    pygame.mixer.quit()

    return render_template('userlog.html', text=text1, message="Speech generated and played successfully!")

# Optional: route to download the mp3 file
@app.route('/download')
def download():
    path = "voice.mp3"
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return "No file generated yet!"

# Route for speech recognition
@app.route('/recognize', methods=['POST'])
def recognize_speech():
    try:
        # Record audio from the server microphone
        with sr.Microphone() as source2:
            r.adjust_for_ambient_noise(source2, duration=0.5)
            print("Listening...")
            audio2 = r.listen(source2)

            # Recognize speech
            MyText = r.recognize_google(audio2)
            MyText = MyText.lower()
            print(f"Recognized: {MyText}")

            # Generate a unique filename for each audio file
            filename = f"static/voice_{uuid.uuid4().hex}.mp3"

            # Convert text to speech and save
            tts = gTTS(text=MyText, lang='en', slow=False)
            tts.save(filename)

            # Return recognized text and audio file path
            return jsonify({"status": "success", "text": MyText, "audio": filename})

    except sr.RequestError as e:
        return jsonify({"status": "error", "message": f"Request Error: {str(e)}"})
    except sr.UnknownValueError:
        return jsonify({"status": "error", "message": "Could not understand audio"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})
    

#Gesture Recognition

@app.route('/Live1', methods=['GET', 'POST'])
def Live1():
    os.system('python recognition.py')
    return render_template('userlog.html')

#Object Detection   

@app.route('/Live2', methods=['GET', 'POST'])
def Live2():   
    os.system('python detect.py')
    return render_template('userlog.html')
   
if __name__ == "__main__":
    if not os.path.exists("static"):
        os.makedirs("static")

    app.run(debug=True, use_reloader=False)
