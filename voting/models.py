
from django.db import models

class Voter(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    dni = models.CharField(max_length=8, unique=True)
    locality = models.CharField(max_length=100)
    registration_key = models.CharField(max_length=50, unique=True)
    assigned_table = models.CharField(max_length=10)
    course = models.CharField(max_length=10)
    face_encoding = models.BinaryField(null=True, blank=True)
    has_voted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.last_name}, {self.first_name}"

class Candidate(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    course = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.last_name}, {self.first_name}"

class Vote(models.Model):
    voter = models.ForeignKey(Voter, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Vote by {self.voter} for {self.candidate}"


