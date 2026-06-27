
import os
import django
import face_recognition
import json
import sys

# Setup Django Environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'attendance.settings')
django.setup()

from face_recognition_app.models import Student

def populate_encodings():
    students = Student.objects.filter(face_encoding__isnull=True)
    count = students.count()
    print(f"Found {count} students without cached encodings.")
    
    updated = 0
    errors = 0
    
    for student in students:
        try:
            if not student.face_image:
                print(f"Skipping {student.name}: No image.")
                continue
                
            print(f"Processing {student.name}...", end='', flush=True)
            image = face_recognition.load_image_file(student.face_image.path)
            encodings = face_recognition.face_encodings(image)
            
            if encodings:
                student.face_encoding = json.dumps(encodings[0].tolist())
                student.save(update_fields=['face_encoding'])
                print(" Done.")
                updated += 1
            else:
                print(" No face detected.")
                errors += 1
                
        except Exception as e:
            print(f" Error: {e}")
            errors += 1
            
    print(f"\nCompleted. Updated: {updated}, Errors: {errors}")

if __name__ == "__main__":
    populate_encodings()
