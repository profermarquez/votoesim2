
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register_face/', views.register_face, name='register_face'),
    path('cast_vote/', views.cast_vote, name='cast_vote'),
    path('results/', views.results, name='results'),
    path('load_voters/', views.load_voters, name='load_voters'),
    path('add_candidate/', views.add_candidate, name='add_candidate'), 
]
