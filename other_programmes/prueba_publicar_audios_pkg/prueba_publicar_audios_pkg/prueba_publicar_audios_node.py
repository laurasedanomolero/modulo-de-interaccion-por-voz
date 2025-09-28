import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from pathlib import Path
import base64
import sys  # ← Importar sys para acceder a sys.argv


class AudioPublisher(Node):
    def __init__(self, audio_path):
        super().__init__('audio_publisher')
        self.publisher_ = self.create_publisher(String, '/answer_audio', 10)
        self.audio_path = audio_path

        # Crear un Timer para publicar el mensaje cada 10 segundos
        self.timer = self.create_timer(10.0, self.publish_audio)

    def publish_audio(self):
        try:
            audio_bytes = Path(self.audio_path).read_bytes()
            audio_b64 = base64.b64encode(audio_bytes).decode('utf-8')

            msg = String()
            msg.data = audio_b64

            self.publisher_.publish(msg)
            self.get_logger().info(f'Publicado audio en base64 ({len(audio_b64)} caracteres)')
        except Exception as e:
            self.get_logger().error(f'Error al publicar el audio: {e}')


def main():
    rclpy.init()

    if len(sys.argv) != 2:
        print("Uso: ros2 run audio_publisher_pkg audio_publisher_node /ruta/al/audio.wav")
        return

    audio_path = sys.argv[1]
    node = AudioPublisher(audio_path)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

