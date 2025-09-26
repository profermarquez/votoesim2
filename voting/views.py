from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Voter, Candidate, Vote
import face_recognition
import numpy as np
import json

def index(request):
    return render(request, 'voting/index.html')

def register_face(request):
    if request.method == 'POST':
        dni = request.POST.get('dni')
        image_file = request.FILES.get('image')

        try:
            voter = Voter.objects.get(dni=dni)
            if voter.face_encoding:
                return JsonResponse({'error': 'Face already registered.'}, status=400)

            image = face_recognition.load_image_file(image_file)
            face_encodings = face_recognition.face_encodings(image)

            if len(face_encodings) == 1:
                # Convertir el encoding a lista, luego a JSON string, luego a bytes
                encoding_list = face_encodings[0].tolist()
                voter.face_encoding = json.dumps(encoding_list).encode('utf-8')  # ✅ bytes
                voter.save()
                return JsonResponse({'success': 'Face registered successfully.'})
            else:
                return JsonResponse({'error': 'No face or multiple faces detected.'}, status=400)

        except Voter.DoesNotExist:
            return JsonResponse({'error': 'Voter not found.'}, status=404)

    return render(request, 'voting/register_face.html')

def cast_vote(request):
    if request.method == 'POST':
        dni = request.POST.get('dni')
        image_file = request.FILES.get('image')
        candidate_id = request.POST.get('candidate')

        try:
            voter = Voter.objects.get(dni=dni)
            if voter.has_voted:
                return JsonResponse({'error': 'Voter has already voted.'}, status=400)

            if not voter.face_encoding:
                return JsonResponse({'error': 'Face not registered for this voter.'}, status=400)

            # Decodificar de bytes a string, luego a lista, luego a numpy array
            known_face_encoding = np.array(json.loads(voter.face_encoding.decode('utf-8')))  # ✅ decode

            unknown_image = face_recognition.load_image_file(image_file)
            unknown_face_encodings = face_recognition.face_encodings(unknown_image)

            if len(unknown_face_encodings) == 1:
                match = face_recognition.compare_faces([known_face_encoding], unknown_face_encodings[0])
                if match[0]:
                    candidate = Candidate.objects.get(id=candidate_id)
                    Vote.objects.create(voter=voter, candidate=candidate)
                    voter.has_voted = True
                    voter.save()
                    return JsonResponse({'success': 'Vote cast successfully.'})
                else:
                    return JsonResponse({'error': 'Face verification failed.'}, status=401)
            else:
                return JsonResponse({'error': 'No face or multiple faces detected.'}, status=400)

        except Voter.DoesNotExist:
            return JsonResponse({'error': 'Voter not found.'}, status=404)
        except Candidate.DoesNotExist:
            return JsonResponse({'error': 'Candidate not found.'}, status=404)

    candidates = Candidate.objects.all()
    return render(request, 'voting/cast_vote.html', {'candidates': candidates})

def results(request):
    candidates = Candidate.objects.all()
    results = []
    for candidate in candidates:
        vote_count = Vote.objects.filter(candidate=candidate).count()
        results.append({'candidate': candidate, 'votes': vote_count})
    return render(request, 'voting/results.html', {'results': results})

def add_candidate(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        course = request.POST.get('course')

        if first_name and last_name and course:
            Candidate.objects.create(
                first_name=first_name,
                last_name=last_name,
                course=course
            )
            return redirect('results')  # O a donde quieras redirigir
        else:
            return JsonResponse({'error': 'All fields are required.'}, status=400)

    return render(request, 'voting/add_candidate.html')

def load_voters(request):
    if request.method == 'POST':
        json_file = request.FILES.get('json_file')
        data = json.load(json_file)

        for item in data:
            Voter.objects.update_or_create(
                dni=item['dni'],
                defaults={
                    'first_name': item['first_name'],
                    'last_name': item['last_name'],
                    'locality': item['locality'],
                    'registration_key': item['registration_key'],
                    'assigned_table': item['assigned_table'],
                    'course': item['course'],
                }
            )
        return redirect('results')

    return render(request, 'voting/load_voters.html')