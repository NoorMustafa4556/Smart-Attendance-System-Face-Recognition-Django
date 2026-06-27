from django.db import models

class Student(models.Model):
    student_id = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    face_image = models.ImageField(upload_to='student_faces/')
    face_encoding = models.TextField(blank=True, null=True) # Cache for performance
    
    # Auth Fields
    username = models.CharField(max_length=100, unique=True, null=True, blank=True)
    password = models.CharField(max_length=100, null=True, blank=True) # Storing simple hash/plain for FYP
    is_approved = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Auto-generate encoding on save if image is present
        super().save(*args, **kwargs) # Save first to ensure file is on disk
        
        if self.face_image and not self.face_encoding:
            try:
                import face_recognition
                import json
                image = face_recognition.load_image_file(self.face_image.path)
                encodings = face_recognition.face_encodings(image)
                if encodings:
                    self.face_encoding = json.dumps(encodings[0].tolist())
                    super().save(update_fields=['face_encoding'])
            except Exception as e:
                print(f"Error generating encoding for {self.name}: {e}")

    def __str__(self):
        return f"{self.name} ({self.student_id})"

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True, db_index=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.name} - {self.date.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        verbose_name = "Attendance Record"
        verbose_name_plural = "Attendance Records"
        indexes = [
            models.Index(fields=['student', 'date']),
            models.Index(fields=['date']),
        ]