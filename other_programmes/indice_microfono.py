import speech_recognition as sr

# Imprimir todos los dispositivos de entrada de audio disponibles
for i, mic in enumerate(sr.Microphone.list_microphone_names()):
    print(f"{i}: {mic}")

