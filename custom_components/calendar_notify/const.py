"""Costanti Calendar Notify - Salvatore Lentini · DomHouse.it"""
from datetime import time, timedelta

DOMAIN = "calendar_notify"
VERSION = "3.0.1"
CARD_URL = "/calendar_notify/domhouse-calendar-card.js"

CONF_NOME = "nome"
CONF_CALENDARI = "calendari"
CONF_GOOGLE = "google"
CONF_TTS = "tts"
CONF_ALEXA = "alexa"
CONF_PUSH = "dispositivi"
CONF_ALTRI = "altri_servizi"

GIORNI = 7                         # giorni letti dal calendario
ORA_TUTTO_IL_GIORNO = time(8, 0)   # gli eventi di tutto il giorno si annunciano alle 8
TOLLERANZA = timedelta(minutes=5)  # recupera un evento se HA era in riavvio
