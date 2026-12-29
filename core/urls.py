from django.urls import path

from core.views import ContactRedirectView, ContactView

app_name = 'core'

urlpatterns = [
    path('', ContactView.as_view(), name='contact'),
    path('contato/', ContactRedirectView.as_view(), name='contact-legacy'),
]
