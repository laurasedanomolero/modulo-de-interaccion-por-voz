#!/bin/bash

# Mostrar las opciones al usuario
echo "Seleccione el modo en el que desea trabajar:"
echo "1. Modo detección del ángulo"
echo "2. Modo conmandos"
echo "3. Modo conversación"
echo "4. Modo comandos telematico"
echo "5. Modo chatbot telematico"
echo "6. Salir"

# Leer la entrada del usuario
read -p "Ingrese el número del modo (1, 2, 3, 4 o 5): " MODO

# Evaluar la entrada con un if
if [ "$MODO" -eq 1 ]; then

    echo "Iniciando el modo detección del ángulo..."
    
    ros2 launch angle_detector_pkg angle_detector_pkg.launch.py > log/angle.log 2>&1 &
    ros2 launch voice_cordinator_pkg voice_cordinator_pkg.launch.py
    
elif [ "$MODO" -eq 2 ]; then
    echo "Iniciando el modo comandos..."
    
    ros2 launch voice_player_pkg voice_player_pkg.launch.py > log/voice.log 2>&1 &
    ros2 launch command_processor_pkg command_processor_pkg.launch.py > log/command.log 2>&1 &
    ros2 launch listener_pkg listener_pkg.launch.py > log/listener.log 2>&1 &
    ros2 launch voice_cordinator_pkg voice_cordinator_pkg.launch.py
    
elif [ "$MODO" -eq 3 ]; then
    echo "Iniciando el modo conversación..."
    
    ros2 launch voice_player_pkg voice_player_pkg.launch.py > log/voice.log 2>&1 &
    ros2 launch npl_self_knowledge_pkg npl_self_knowledge_pkg.launch.py > log/npl.log 2>&1 &
    ros2 launch chatbot_pkg chatbot_pkg.launch.py > log/chatbot.log 2>&1 &
    ros2 launch listener_pkg listener_pkg.launch.py > log/listener.log 2>&1 &
    ros2 launch voice_cordinator_pkg voice_cordinator_pkg.launch.py
    
elif [ "$MODO" -eq 4 ]; then
    echo "Iniciando el modo comandos telematico..."
    
    ros2 launch audio_sus_pkg audio_sus_pkg.launch.py log/sus.log 2>&1 &
    ros2 launch audio_pub_pkg audio_pub_pkg.launch.py 

elif [ "$MODO" -eq 5 ]; then
    echo "Iniciando el modo conversación telematico..."
    
    ros2 launch audio_sus_pkg audio_sus_pkg.launch.py > log/sus.log 2>&1 &
    ros2 launch audio_pub_pkg audio_pub_pkg.launch.py > log/pub.log 2>&1 &
    ros2 launch voice_player_pkg voice_player_pkg.launch.py > log/voice.log 2>&1 &
    ros2 launch npl_self_knowledge_pkg npl_self_knowledge_pkg.launch.py > log/npl.log 2>&1 &
    ros2 launch chatbot_pkg chatbot_pkg.launch.py > log/chatbot.log 2>&1 &
    ros2 launch voice_cordinator_pkg voice_cordinator_pkg.launch.py

    
elif [ "$MODO" -eq 6 ]; then
    echo "Saliendo del programa. ¡Adiós!"
    exit 0
else
    echo "Opción no válida. Por favor, inténtelo de nuevo."
fi

