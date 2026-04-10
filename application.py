from flask import Flask, jsonify, request
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

app = Flask(__name__)

def generate_realistic_events(student_id=1001, duration_minutes=1440, failure_bias=True,
                              student_name="Alex Doe", class_name="Year 2", section="A", 
                              email="alex@example.com"):
    
    data = []
    start_time = datetime(2026, 3, 30, 8, 0, 0)
    
    # Failure bias profile
    base_study_per_day = np.random.uniform(1.6, 3.1) if failure_bias else np.random.uniform(4.0, 6.5)
    base_sleep = np.random.uniform(4.6, 7.1) if failure_bias else np.random.uniform(6.5, 8.5)
    base_physical = np.random.uniform(0.3, 1.3)
    
    cum_study = 0.0
    cum_sleep = base_sleep * 0.3
    cum_physical = 0.0
    motivation = 66 + np.random.normal(0, 9) if failure_bias else 82
    stress = 55 + np.random.normal(0, 11) if failure_bias else 38
    previous_scores = np.random.uniform(51, 67)
    tutoring = 0 if failure_bias else np.random.randint(1, 3)
    
    weather = np.random.choice(['Rainy', 'Cloudy', 'Sunny'], p=[0.55, 0.35, 0.10])
    
    static_profile = {
        "student_name": student_name,
        "class_name": class_name,
        "section": section,
        "email": email,
        "Hours_Studied": int(base_study_per_day * 7),
        "Attendance": 67 if failure_bias else 92,
        "Parental_Involvement": "Low",
        "Access_to_Resources": "Medium",
        "Extracurricular_Activities": "No",
        "Sleep_Hours": int(base_sleep),
        "Previous_Scores": int(previous_scores),
        "Motivation_Level": "Low",
        "Internet_Access": "Yes",
        "Tutoring_Sessions": tutoring,
        "Family_Income": "Low",
        "Teacher_Quality": "Medium",
        "School_Type": "Public",
        "Peer_Influence": "Negative",
        "Physical_Activity": 1,
        "Learning_Disabilities": "No",
        "Parental_Education_Level": "High School",
        "Distance_from_Home": "Far",
        "Gender": "Male",
        "raga_energy_mean": 0.51,
        "raga_valence_mean": 0.48,
        "raga_danceability_mean": 0.52,
        "raga_popularity_mean": 48,
    }
    
    total_steps = max(1, (duration_minutes * 60) // 10)   # Fixed calculation
    study_rate = base_study_per_day / (24 * 360)
    
    for i in range(total_steps):
        current = start_time + timedelta(seconds=10 * i)
        hour = current.hour + current.minute / 60.0
        dow = current.weekday()
        
        # Activity logic
        if 0 <= hour < 7 or 23 <= hour:
            activity = 'sleeping'
            cum_sleep += 10 / 3600.0
            attendance = 0
        elif 8 <= hour < 16:
            activity = 'attending_class'
            attendance = 1 if np.random.rand() < (0.62 if failure_bias else 0.94) else 0
        else:
            activity = 'studying' if np.random.rand() < (0.38 if failure_bias else 0.72) else 'leisure'
            cum_study += study_rate * (1.05 if activity == 'studying' else 0.12)
            cum_physical += 0.07 if activity == 'leisure' else 0.02
            attendance = 0
        
        if np.random.rand() < 0.004 and tutoring < 2:
            tutoring += 1
        
        motivation += np.random.normal(-1.1 if failure_bias else 0.3, 1.5)
        stress += np.random.normal(0.8 if failure_bias else -0.4, 1.2)
        
        if activity == 'studying':
            motivation += 0.7
            stress -= 0.6
        elif activity == 'sleeping':
            stress -= 0.35
        
        # Music
        songs = 'none'
        has_song = 0
        dominant_song = 'none'
        if np.random.rand() < 0.17 and activity in ['studying', 'leisure']:
            songs = np.random.choice(['focus beats', 'motivational playlist', 'chill lo-fi', 'none'])
            if songs != 'none':
                has_song = 1
                dominant_song = songs
                motivation += np.random.uniform(4.5, 11.5)
        
        motivation = max(28, min(88, motivation))
        stress = max(38, min(94, stress))
        cum_study = min(base_study_per_day, cum_study)
        cum_sleep = min(base_sleep, cum_sleep)
        
        projected_score = (
            36 + 2.65 * cum_study +
            0.40 * (attendance * 100 if attendance == 1 else 42) +
            1.85 * cum_sleep +
            0.23 * motivation - 0.33 * stress +
            0.17 * previous_scores + 2.2 * tutoring + 0.65 * cum_physical
        )
        projected_score += np.random.normal(0, 2.4)
        projected_score = max(47, min(88, projected_score))
        
        risk_level = 'High' if projected_score < 65 else 'Medium' if projected_score < 78 else 'Low'
        pass_fail = 'Fail' if projected_score < 60 else 'Pass'
        
        record = {
            **static_profile,
            "timestamp": current.strftime('%Y-%m-%d %H:%M:%S'),
            "student_id": student_id,
            "activity": activity,
            "hours_studied_dyn": round(cum_study, 2),
            "sleep_hours_dyn": round(cum_sleep, 2),
            "attendance_dyn": attendance,
            "motivation_level_dyn": int(motivation),
            "stress_level_dyn": int(stress),
            "previous_scores_dyn": round(previous_scores, 1),
            "physical_activity_dyn": round(cum_physical, 2),
            "tutoring_sessions_dyn": tutoring,
            "weather_mode": weather,
            "songs_influencing_motivation": songs,
            "hour": current.hour,
            "day_of_week": dow,
            "has_song_signal": has_song,
            "dominant_song_signal": dominant_song,
            "projected_exam_score": round(projected_score, 1),
            "risk_level": risk_level,
            "pass_fail": pass_fail,
            "exam_score": round(projected_score, 1),
            "music_signal_present": has_song,
            "event_count": 1,
            "unique_activities": len(set([activity])),
            "raga_name": dominant_song if dominant_song != 'none' else 'Yaman'
        }
        data.append(record)
    
    return pd.DataFrame(data)

# ====================== ROUTES ======================

@app.route('/generate', methods=['GET'])
def generate():
    student_id = int(request.args.get('student_id', 1001))
    minutes = int(request.args.get('minutes', 180))
    student_name = request.args.get('student_name', 'Alex Doe')
    class_name = request.args.get('class_name', 'Year 2')
    section = request.args.get('section', 'A')
    email = request.args.get('email', 'alex@example.com')
    
    df = generate_realistic_events(student_id, minutes, True, student_name, class_name, section, email)
    return jsonify(df.to_dict(orient='records'))

@app.route('/generate_day_csv', methods=['GET'])
def generate_day_csv():
    student_id = int(request.args.get('student_id', 1001))
    minutes = int(request.args.get('duration_minutes', 1440))   # ← Fixed: Now reads from URL
    student_name = request.args.get('student_name', 'Alex Doe')
    class_name = request.args.get('class_name', 'Year 2')
    section = request.args.get('section', 'A')
    email = request.args.get('email', 'alex@example.com')
    
    df = generate_realistic_events(student_id, minutes, True, student_name, class_name, section, email)
    return df.to_csv(index=False), 200, {'Content-Type': 'text/csv'}

if __name__ == '__main__':
    print("🚀 SLEG v4.2 Fixed - duration_minutes now working properly!")
    print("\nTest these URLs:")
    print("15 minutes → http://127.0.0.1:5000/generate_day_csv?duration_minutes=15&student_id=1001&student_name=Alex%20Doe")
    print("60 minutes → http://127.0.0.1:5000/generate_day_csv?duration_minutes=60")
    print("Full day → http://127.0.0.1:5000/generate_day_csv")
    app.run(debug=True, port=5000)