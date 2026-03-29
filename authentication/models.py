from django.db import models
from django.contrib.auth.models import User
from datetime import datetime
import random
from django.db.models.signals import post_save
from django.dispatch import receiver

# =========================
# Department Model
# =========================
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    abbreviation = models.CharField(max_length=10)  # e.g., "CS" for Computer Science

    def __str__(self):
        return self.name


# =========================
# Level Model
# =========================
class Level(models.Model):
    name = models.CharField(max_length=10)  # e.g., "ND 1", "HND 2"

    def __str__(self):
        return self.name


# =========================
# Student Model
# =========================
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    matric_number = models.CharField(max_length=30, unique=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    level = models.ForeignKey(Level, on_delete=models.SET_NULL, null=True)

    # 🔹 Generate matric number
    def generate_matric_number(self):
        dept_code = self.department.abbreviation
        level_name = self.level.name
        year = str(datetime.now().year)[-2:]  # e.g. 2026 → 26
        random_number = str(random.randint(1000, 9999))
        return f"{dept_code}/{level_name}/{year}/{random_number}"

    # 🔹 Override save method
    def save(self, *args, **kwargs):
        if not self.matric_number and self.department and self.level:
            while True:
                matric = self.generate_matric_number()
                if not Student.objects.filter(matric_number=matric).exists():
                    self.matric_number = matric
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.matric_number}"


# =========================
# Signals
# =====================


# Save Student when User is saved
@receiver(post_save, sender=User)
def save_student_profile(sender, instance, **kwargs):
    if hasattr(instance, 'student'):
        instance.student.save()
        





  