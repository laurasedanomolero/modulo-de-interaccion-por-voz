"""
File: voice_cordinator_node.py
Author: Laura Sedano Molero

Description:
    ROS2 node that coordinates and manages commands, responses, and movements of a robot
    by subscribing and publishing to various topics.
"""

# Standard modules
import math

# 3rd party modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String
from geometry_msgs.msg import Twist


class Cordinator(Node):
    """
    Attributes:
        publisher_angle_micro_command (Publisher): Publishes movement direction based on angle.
        publisher_angle_micro (Publisher): Publishes the computed angle value for robot turning.
        publisher_move_angle (Publisher): Publishes the angle to initiate a movement.
        publisher_command_micro (Publisher): Publishes translated movement commands to the robot.
        publisher_move_command (Publisher): Publishes movement command directly to the movement system.
        publisher_answer_fin (Publisher): Publishes the final response to be spoken or acted on.
        publisher_vel_micro (Publisher): Publishes velocity commands (Twist messages) for movement.

        subscription_angle (Subscription): Subscribes to angle input from perception system.
        subscription_send_angle_micro (Subscription): Subscribes to direct micro angle control.
        subscription_speech (Subscription): Subscribes to the question detected by speech system.
        subscription_command (Subscription): Subscribes to movement command (in Spanish).
        subscription_send_command_micro (Subscription): Subscribes to movement command (in English).
        subscription_answer (Subscription): Subscribes to answers from a non-AI source.
        subscription_answer_ia (Subscription): Subscribes to answers from the AI.

        last_angle (float or None): Stores the most recently detected angle.
        stop_timer (Timer or None): Timer to stop the robot after turning.
        movement_timer (Timer or None): Timer to continuously publish velocity commands during movement.

    Methods:
        __init__(): Initializes the node, sets up publishers, subscribers, and timers.
        listener_angle_callback(msg): Processes angle and commands robot to rotate.
        publish_twist_message(): Publishes velocity commands during movement.
        stop_robot(): Stops the robot and cancels any active timers.
        listener_speech_callback(msg): Receives voice question and republishes current angle if available.
        command_callback(msg): Translates and republishes commands from Spanish to English.
        listener_answer_callback(msg): Handles final answer and republishes it.
        listener_answer_ia_callback(msg): Handles AI answer and republishes it.
        listener_angle_micro_callback(msg): Receives micro angle input and republishes it.
        listener_command_micro_callback(msg): Translates and republishes command from English to Spanish.
    """
    
    def __init__(self):
        super().__init__('cordinator')

        # Create publishers
        self.publisher_angle_micro_command = self.create_publisher(String, '/angle_micro_command', 10)
        self.publisher_angle_micro = self.create_publisher(Float32, '/angle_micro', 10)
        self.publisher_move_angle = self.create_publisher(Float32, '/move_angle', 10)
        self.publisher_command_micro = self.create_publisher(String, '/cmd_micro', 10)
        self.publisher_move_command = self.create_publisher(String, '/move_command', 10)
        self.publisher_answer_fin = self.create_publisher(String, '/answer_fin', 10)
        self.publisher_vel_micro = self.create_publisher(Twist, 'cmd_vel', 10)

        # Create subscribers
        self.subscription_angle = self.create_subscription(Float32, '/angle', self.listener_angle_callback, 10)
        self.subscription_send_angle_micro = self.create_subscription(Float32, '/send_angle_micro', self.listener_angle_micro_callback, 10)
        self.subscription_speech = self.create_subscription(String, '/question', self.listener_speech_callback, 10)
        self.subscription_command = self.create_subscription(String, '/command', self.command_callback, 10)
        self.subscription_send_command_micro = self.create_subscription(String, '/send_cmd_micro', self.listener_command_micro_callback, 10)
        self.subscription_answer = self.create_subscription(String, '/answer_b', self.listener_answer_callback, 10)
        self.subscription_answer_ia = self.create_subscription(String, '/answer_ia', self.listener_answer_ia_callback, 10)

        # Internal state
        self.last_angle = None
        self.stop_timer = None
        self.movement_timer = None

        self.get_logger().info("Coordinator node initialized.")

    def listener_angle_callback(self, msg):
        """
        Handles an incoming angle and commands the robot to rotate accordingly.
        """
        try:
            angle_deg = msg.data
            self.last_angle = angle_deg  
            angle_deg_micro = Float32()

            if angle_deg < 180:
                angle_rad = math.radians(angle_deg)
                turn_direction = "turn_right"
                angle_deg_micro.data = angle_deg
            else:
                angle_rad = math.radians(360 - angle_deg)
                turn_direction = "turn_left"
                angle_deg_micro.data = -(360 - angle_deg)

            self.publisher_angle_micro.publish(angle_deg_micro)

            angular_speed = 0.2
            self.turn_duration = abs(angle_rad) / angular_speed

            self.twist_msg = Twist()
            self.twist_msg.angular.z = angular_speed if angle_deg < 180 else -angular_speed
            self.get_logger().info(f'Turning {angle_deg}° ({angle_rad:.2f} rad) with angular.z = {self.twist_msg.angular.z:.2f}')

            direction_msg = String()
            direction_msg.data = turn_direction
            self.publisher_angle_micro_command.publish(direction_msg)

            if self.movement_timer:
                self.movement_timer.cancel()
            self.movement_timer = self.create_timer(0.1, self.publish_twist_message)

            if self.stop_timer:
                self.stop_timer.cancel()
            self.stop_timer = self.create_timer(self.turn_duration, self.stop_robot)

        except Exception as e:
            self.get_logger().error(f'Error in listener_angle_callback: {e}')

    def publish_twist_message(self):
        """
        Publishes velocity message to command the robot's rotation.
        """
        try:
            self.publisher_vel_micro.publish(self.twist_msg)
        except Exception as e:
            self.get_logger().error(f'Error in publish_twist_message: {e}')

    def stop_robot(self):
        """
        Stops the robot by publishing a zero velocity command.
        """
        try:
            stop_msg = Twist()
            stop_msg.angular.z = 0.0
            stop_msg.linear.x = 0.0
            self.publisher_vel_micro.publish(stop_msg)

            stop_command = String()
            stop_command.data = "stop"
            self.publisher_angle_micro_command.publish(stop_command)

            self.get_logger().info("Robot stopped.")

            if self.stop_timer:
                self.stop_timer.cancel()
                self.stop_timer = None
            if self.movement_timer:
                self.movement_timer.cancel()
                self.movement_timer = None

        except Exception as e:
            self.get_logger().error(f'Error in stop_robot: {e}')

    def listener_speech_callback(self, msg):
        """
        Handles voice question input and republishes current angle if available.
        """
        try:
            question = msg.data
            self.get_logger().info(f'Voice question received: {question}')

            if self.last_angle is not None:
                angle_msg = Float32()
                angle_msg.data = self.last_angle
                self.get_logger().info(f'Publishing current angle: {self.last_angle}')
        except Exception as e:
            self.get_logger().error(f'Error in listener_speech_callback: {e}')

    def command_callback(self, msg):
        """
        Handles movement commands in Spanish, translates them to English, and republishes.
        """
        try:
            command = msg.data.strip()
            self.get_logger().info(f'Command received: {command}')

            translations = {
                "serio": "serious", "muy feliz": "very_happy", "feliz": "happy",
                "muy triste": "very_sad", "triste": "sad", "disgustado": "disgusted",
                "enfadado": "angry", "asustado": "scared", "sorprendido": "surprised",
                "adelante": "forward", "atras": "backward", "derecha": "right",
                "izquierda": "left", "girar derecha": "turn_right", "girar izquierda": "turn_left",
                "parar": "stop", "apagar": "off"
            }

            translated = translations.get(command, "")
            if translated:
                msg_micro = String()
                msg_micro.data = translated
                self.publisher_command_micro.publish(msg_micro)

            msg_to_publish = String()
            msg_to_publish.data = command
            self.publisher_move_command.publish(msg_to_publish)

        except Exception as e:
            self.get_logger().error(f'Error in command_callback: {e}')

    def listener_answer_callback(self, msg):
        """
        Handles response from non-AI module and republishes it with current angle.
        """
        try:
            if "No se encontró ninguna coincidencia." in msg.data:
                return

            answer = msg.data
            self.get_logger().info(f'Library response: {answer}')

            if self.last_angle is not None:
                self.get_logger().info(f'Publishing angle: {self.last_angle}')

            response = String()
            response.data = answer
            self.publisher_answer_fin.publish(response)
        except Exception as e:
            self.get_logger().error(f'Error in listener_answer_callback: {e}')

    def listener_answer_ia_callback(self, msg):
        """
        Handles AI-generated response and republishes it.
        """
        try:
            answer_ia = msg.data
            self.get_logger().info(f'AI response: {answer_ia}')

            if self.last_angle is not None:
                self.get_logger().info(f'Publishing angle: {self.last_angle}')

            response = String()
            response.data = answer_ia
            self.publisher_answer_fin.publish(response)
        except Exception as e:
            self.get_logger().error(f'Error in listener_answer_ia_callback: {e}')

    def listener_angle_micro_callback(self, msg):
        """
        Handles incoming micro angle and republishes it for movement.
        """
        try:
            angle_micro = msg.data
            self.get_logger().info(f'Micro angle received: {angle_micro}')
            msg_to_publish = Float32()
            msg_to_publish.data = angle_micro
            self.publisher_move_angle.publish(msg_to_publish)
        except Exception as e:
            self.get_logger().error(f'Error in listener_angle_micro_callback: {e}')

    def listener_command_micro_callback(self, msg):
        """
        Handles movement commands in English and translates them back to Spanish.
        """
        try:
            command = msg.data.strip()
            self.get_logger().info(f'Micro command received: {command}')

            translations = {
                "serious": "serio", "very_happy": "muy feliz", "happy": "feliz",
                "very_sad": "muy triste", "sad": "triste", "disgusted": "disgustado",
                "angry": "enfadado", "scared": "asustado", "surprised": "sorprendido",
                "forward": "adelante", "backward": "atras", "right": "derecha",
                "left": "izquierda", "turn_right": "girar derecha", "turn_left": "girar izquierda",
                "stop": "parar", "off": "apagar"
            }

            translated = translations.get(command, "")
            if translated:
                msg_micro = String()
                msg_micro.data = translated
                self.publisher_move_command.publish(msg_micro)
        except Exception as e:
            self.get_logger().error(f'Error in listener_command_micro_callback: {e}')


def main(args=None):
    rclpy.init(args=args)
    cordinator = Cordinator()

    try:
        rclpy.spin(cordinator)
    except KeyboardInterrupt:
        cordinator.get_logger().info('Interruption detected, shutting down node...')
    finally:
        cordinator.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
