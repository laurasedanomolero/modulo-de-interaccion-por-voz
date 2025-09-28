# Módulos estándar
import os
import random
import asyncio

# Módulos de terceros
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
import pygame
import edge_tts
from pydub import AudioSegment
from ament_index_python.packages import get_package_share_directory

# Constantes
VOICE = "es-ES-XimenaNeural"
OUTPUT_FILE = "output.wav"


class EmotionsNode(Node):
    def __init__(self):
        super().__init__('emotions_node')

        # Suscripción al tópico de texto
        self.subscription = self.create_subscription(
            String,
            'speech_text',
            self.listener_callback,
            10
        )

        # Publicador de estado de voz
        self.is_speaking_publisher = self.create_publisher(Bool, 'is_speaking', 10)

        self.emotion = None
        self.waiting_for_response = False

        # Obtener ruta real de instalación del paquete
        package_share_directory = get_package_share_directory('sounds_game_pkg')
        self.sounds_path = os.path.join(package_share_directory, 'sounds')
        self.get_logger().info(f"Ruta de sonidos: {self.sounds_path}")

        # Inicializar audio
        pygame.mixer.init()
        self.get_logger().info("Nodo de emociones iniciado.")

    async def save_audio(self, text: str) -> None:
        communicate = edge_tts.Communicate(text, VOICE)
        await communicate.save("temp.mp3")
        sound = AudioSegment.from_mp3("temp.mp3")
        sound.export(OUTPUT_FILE, format="wav")

    def play_audio(self) -> None:
        try:
            msg = Bool(data=True)
            self.is_speaking_publisher.publish(msg)

            pygame.mixer.music.load(OUTPUT_FILE)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)

            self.is_speaking_publisher.publish(Bool(data=False))
        except Exception as e:
            self.get_logger().error(f"Error en la reproducción del audio: {str(e)}")

    def play_sound_file(self, filename: str) -> None:
        path = os.path.join(self.sounds_path, filename)
        self.get_logger().info(f"Intentando reproducir: {path}")
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        except Exception as e:
            self.get_logger().error(f"Error al reproducir el archivo {path}: {str(e)}")

    def listener_callback(self, msg: String) -> None:
        text = msg.data.strip().lower()
        self.get_logger().info(f"Texto recibido: {text}")

        if not self.waiting_for_response:
            if text == "vamos":
                audio_file = random.choice(["prueba.wav", "prueba2.wav"])
                self.emotion = "triste" if audio_file == "prueba.wav" else "feliz"

                self.get_logger().info(f"Reproduciendo: {audio_file}, emoción: {self.emotion}")
                self.play_sound_file(audio_file)

                asyncio.run(self.save_audio("¿Qué emoción se ha reproducido?"))
                self.play_audio()

                self.waiting_for_response = True
        else:
            last_word = text.split()[-1]
            self.get_logger().info(f"Última palabra recibida: {last_word}")

            if last_word == self.emotion:
                self.get_logger().info("Respuesta correcta.")
                asyncio.run(self.save_audio("¡Enhorabuena!"))
                self.play_audio()
                self.waiting_for_response = False
            else:
                self.get_logger().info("Respuesta incorrecta.")
                asyncio.run(self.save_audio("Vuelve a intentarlo. ¿Qué emoción se ha reproducido?"))
                self.play_audio()


def main(args=None):
    rclpy.init(args=args)
    node = EmotionsNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Interrupción detectada. Cerrando nodo...")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

