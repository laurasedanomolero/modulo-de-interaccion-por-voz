"""
File: command_processor_node.py
Author: Laura Sedano Molero

Description:
    ROS2 node that listens through the microphone and publishes it 
    in different topics.
"""

# Standard modules
import threading
import time

# 3rd party modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
import speech_recognition as sr


class ListenerNode(Node):
    """
        Attributes:
            speech_publisher (Publisher):
            is_listening_publisher (Publisher):
            question_publisher (Publisher):
            command_publisher (Publisher):
            npl_publisher (Publisher):
            is_speaking_subscriber (Subscriber):
        
        Methods:
            __init__(): Initializes the node, setting up subscribers and publishers.
            is_speaking_callback(self, msg: Bool) -> None : locks the speaker if audio is being played back
            listen_for_audio(self) -> None : listen to, recognise and transcribe speech
            get_respeaker_index(self) -> None :search for the microphone index
    """
    def __init__(self):
        """
        Initializes the node, setting up subscriptions and publishers.
        """
        super().__init__('listener_node')


        # Publisher
        self.speech_publisher = self.create_publisher(String, 'speech_text', 10)
        self.is_listening_publisher = self.create_publisher(Bool, '/listening', 10)
        self.question_publisher = self.create_publisher(String, 'question', 10)
        self.command_publisher = self.create_publisher(String, 'question_command', 10)
        self.npl_publisher = self.create_publisher(String, 'question_b', 10)

        # Subscriber
        self.is_speaking_subscriber = self.create_subscription(Bool, '/speaking', self.is_speaking_callback, 10)

        self.listen_flag = False

        self.recognizer = sr.Recognizer()

        # Listening thread
        self.listener_thread = threading.Thread(target=self.listen_for_audio)
        self.listener_thread.daemon = True
        self.listener_thread.start()

        self.get_logger().info("Speech to Text Node iniciado.")


    def is_speaking_callback(self, msg: Bool) -> None:
        """
        Locks the speaker if audio is being played back

        Args:
            speaking (Bool) : Boolean for know if it is speaking
        """
        if msg.data == True :
            self.listen_flag = False
        else:
            self.listen_flag = True

        self.get_logger().info(f"State listen_flag = {self.listen_flag}")

    def get_respeaker_index(self) -> None:
        """
        Busca el índice del micrófono ReSpeaker dinámicamente.
        """
        target_name = "ReSpeaker 4 Mic Array (UAC1.0)"
        for index, name in enumerate(sr.Microphone.list_microphone_names()):
            if target_name in name:
                return index
        self.get_logger().warn("ReSpeaker not found. Another microphone will be tried.")
        return None

    def listen_for_audio(self) -> None:
        """
        Listen to, recognise and transcribe speech.
        """
        while rclpy.ok():
            if self.listen_flag == True:

                mic_index = self.get_respeaker_index()
                if mic_index is None:
                    self.get_logger().warn("No valid microphone index found. Retrying...")
                    time.sleep(2)
                    continue

                try:
                    self.get_logger().info(f"Attempting to use index microphone {mic_index}...")
                    mic = sr.Microphone(device_index=mic_index)

                    with mic as source:
                        if source.stream is None:
                            self.get_logger().error("The microphone stream could not be opened.")
                            time.sleep(2)
                            continue

                        self.get_logger().info("Adjusting to ambient noise...")
                        self.recognizer.adjust_for_ambient_noise(source)

                        self.get_logger().info("Waiting for voice input...")
                        audio = self.recognizer.listen(source)

                        # Publicar inicio de escucha
                        #msg_start = Bool()
                        #msg_start.data = True
                        #self.is_listening_publisher.publish(msg_start)

                        text = self.recognizer.recognize_google(audio, language='es-ES')
                        self.get_logger().info(f"Acknowledged: {text}")

                        msg = String()
                        msg.data = text
                        self.speech_publisher.publish(msg)

                        self.command_publisher.publish(msg)
                        self.get_logger().info(f"Published to 'question_command': {text}")

                        self.npl_publisher.publish(msg)
                        self.get_logger().info(f"Published to 'question_b': {text}")

                        self.listen_flag = False

                        msg_end = Bool()
                        msg_end.data = False
                        self.is_listening_publisher.publish(msg_end)

                        time.sleep(8)

                except sr.UnknownValueError:
                    self.get_logger().warn("Audio not understood.")
                except sr.RequestError as e:
                    self.get_logger().error(f"Error in the recognition service: {e}")
                except OSError as e:
                    self.get_logger().error(f"OSError when opening the microphone: {e}")
                    time.sleep(2)
                except Exception as e:
                    self.get_logger().error(f"Unexpected error: {e}")
                    time.sleep(2)
            
            else:
                self.get_logger().info(f"Waiting")
                time.sleep(1)


    def shutdown_node(self):
        self.get_logger().info("Closing node.")
        rclpy.shutdown()


def main(args=None):

    rclpy.init(args=args)
    node = ListenerNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Interruption detected, closing node...")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

