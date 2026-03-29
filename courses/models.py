from django.db import models

class Course(models.Model):
    SEMESTER_CHOICES = (
        (1, 'First Semester'),
        (2, 'Second Semester'),
    )

    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    
    department = models.ForeignKey('authentication.Department', on_delete=models.CASCADE)
    unit = models.IntegerField()
    level = models.ForeignKey('authentication.Level', on_delete=models.CASCADE)
    
    semester = models.IntegerField(choices=SEMESTER_CHOICES)

    def __str__(self):
        return f"{self.code} - {self.name}"







