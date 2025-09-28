# Jari 2.0
# comentario 
Desarrollo de un módulo de interacción de voz en ROS2 

## Comenzando 🚀

Desarrollo de una aplicación para un módulo de micrófono 360º más altavoz. Dicha aplicación se desarrollará de manera independiente, para que pueda integrase en los diferentes robots sociales desarrollados por el grupo de investigación MAD-Robotics (Mechatronics and Advanced Design in Robotics). Permitirá mantener conversaciones utilizando LLMs (Large Language Models) con el robot, formularle preguntas y obtener respuestas, ejecutar acciones específicas mediante comandos de voz, y dirigir su movimiento hacia la persona que le habla. 

## Construido con 🛠️

* [ROS2 Humble](https://docs.ros.org/en/humble/index.html)

## Autores ✒️

* **Laura Sedano Molero** - [laurasedano](https://github.com/laurasedano)



## Licencia 📄

Este proyecto está bajo la Licencia (Tu Licencia) - mira el archivo [LICENSE.md](LICENSE.md) para detalles


## Pasos previos a lanzar el programa
- configurar reglas udev para otorgar permisos a tu usuario

	comando para abrir el archivo -->
			sudo nano /etc/udev/rules.d/99-usb.rules
	incluir esta linea en el archivo -->
			SUBSYSTEM=="usb", ATTR{idVendor}=="2886", ATTR{idProduct}=="0018", MODE="0666"
	recargar las reglas de udev -->
			sudo udevadm control --reload-rules



- para ejecutar los paquetes

	angle_detector_pkg -->
			sudo apt install python3-pip
			pip install pyusb
			
	listener_pkg -->	
			pip install SpeechRecognition 
			sudo apt install portaudio19-dev
			pip install pyaudio 
			
			
	npl_self_knowledge_pkg -->	
			pip install rapidfuzz
			
	chatbot_pkg -->
			pip install openai==0.28
				
	voice_player_pkg -->
			pip install pygame 
			pip install edge_tts
			
	whisper
			pip install openai-whisper
			sudo apt install portaudio19-dev
			pip install pyaudio
			pip install numpy

