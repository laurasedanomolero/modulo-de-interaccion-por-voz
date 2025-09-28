"""
File: angle_detector_node.py
Author: Laura Sedano Molero

Description:
        ROS2 node that calculates the angle from which the talker is speaking, processes 
        if it is valid if it is within a range and publishes it in the /angle topic. 
        It recalculates the angle once it receives the command from the /detect_angle topic.
"""
# Standard modules
import time

# 3 person modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String
import usb.core
import usb.util
import speech_recognition as sr

from .tuning import Tuning  


class AngleDetectorNode(Node):
    """
    Attributes:
        angle (Publisher): Publishes  a Float32 which is the angle it captures of the speaker's voice.
        detect_angle (Subscriber) : Subscribes to know when to detect the angle.
    Methods:
        __init__():  Initialises the node, configures the timer, USB and necessary components.
        detect_angle_once(self): detects the angle from which it is spoken to and publishes it if the codes are good.
        body_callback(self, msg): it receives that it can pick up the angle and calls this function to pick it up.
    """
    def __init__(self):
        """
        Initializes the node.
        """
        super().__init__('angle_detector_node')

        # Publishers
        self.publisher_angle = self.create_publisher(Float32, 'angle', 10)
        
        # Subscribers
        self.subscription = self.create_subscription(String, 'detect_angle', self.body_callback, 10)

        # Initialise USB microphone
        self.dev = usb.core.find(idVendor=0x2886, idProduct=0x0018)
        if self.dev:
            self.get_logger().info('USB device found.')
            self.mic_tuning = Tuning(self.dev)
        else:
            self.get_logger().error('USB device not found.')
            self.mic_tuning = None

        # Initialising speech recognition
        self.recognizer = sr.Recognizer()
        mic_index = 5  
        self.microphone = sr.Microphone(device_index=mic_index)

        self.last_detection_time = 0
        self.delay_seconds = 10

        self.get_logger().info("Angle detector node using speech recognition ready.")
        self.detect_angle_once()


    def detect_angle_once(self) -> None:
        """
        Uses speech_recognition to detect if someone spoke.
        If they spoke, it retrieves and publishes the angle of arrival of the sound.
        """
        while True:
            current_time = time.time()

            if (current_time - self.last_detection_time) < self.delay_seconds:
                self.get_logger().info("Waiting for minimum time between detections...")
                time.sleep(1)
                continue

            with self.microphone as source:
                try:
                    self.get_logger().info("Adjusting ambient noise...")
                    self.recognizer.adjust_for_ambient_noise(source)

                    self.get_logger().info("Waiting for voice...")
                    audio = self.recognizer.listen(source, timeout=5)

                    self.get_logger().info("Procesando voz...")
                    text = self.recognizer.recognize_google(audio, language='es-ES')
                    self.get_logger().info(f"Voice detected: {text}")

                    if self.mic_tuning:
                        direction = self.mic_tuning.direction

                        if 45 < direction < 325:
                            msg = Float32()
                            msg.data = float(direction)
                            self.publisher_angle.publish(msg)
                            self.get_logger().info(f'Published angle: {direction}°')
                            self.last_detection_time = current_time
                            break
                        else:
                            self.get_logger().info(f'Angle out of range: {direction}°')
                except sr.WaitTimeoutError:
                    self.get_logger().info("Timeout exceeded without detecting voice.")
                except sr.UnknownValueError:
                    self.get_logger().warn("The audio was not understood.")
                except sr.RequestError as e:
                    self.get_logger().error(f"Recognition service error: {e}")


    def body_callback(self, msg: String) -> None:
        """
        Callback executed when a message is received in the detect_angle topic.

        Args:
            msg (String) : ROS2 message containing whether to detect angle.
        """
        self.get_logger().info(f"Message received in detect_angle: {msg.data}")
        self.detect_angle_once()


def main(args=None):
    rclpy.init(args=args)
    angle_detector_node = AngleDetectorNode()

    try:
        rclpy.spin(angle_detector_node)
    except KeyboardInterrupt:
        angle_detector_node.get_logger().info('Interruption detected. Closing node...')
    finally:
        angle_detector_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()