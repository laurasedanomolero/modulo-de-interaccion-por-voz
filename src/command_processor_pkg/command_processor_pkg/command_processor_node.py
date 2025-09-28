"""
File: command_processor_node.py
Author: Laura Sedano Molero

Description:
    ROS2 node that processes spoken commands received from the 'question_command' topic.
    It compares the words against a list loaded from a file and publishes the detected 
    command to the 'command' topic.
"""

# Standard modules
import os

# 3rd party modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from ament_index_python.packages import get_package_share_directory
import time


class CommandProcessorNode(Node):
    """
    Attributes:
        commands (list[str]): List of valid commands loaded from a file.
        publisher_command (Publisher): Publishes the detected command to the 'command' topic.
        subscriber_question (Subscriber): Subscribes to the 'question_command' topic to receive spoken phrases.
        speaking_publisher (Publisher): Publishes if it can speak
        listening_publisher (Publisher): Publishes if it can listen 
    
    Methods:
        __init__(): Initializes the node, setting up subscribers and publishers.
        initation() -> None: Function for mode start
        load_commands_from_file(file_path: str) -> list[str]: Loads the commands from the specified file.
        listener_callback(msg: String) -> None: Processes the received message, detects commands, and publishes them.
        publish_speaking_status(self, speak_init: Bool, listen_init: Bool) -> None: Post the statuses of who is talking.
    """

    def __init__(self):
        """
        Initializes the node, setting up subscriptions and publishers.
        """
        super().__init__('command_processor_node')
        package_name = 'command_processor_pkg'

        # Path to the commands file
        commands_file_path = os.path.join(
            get_package_share_directory(package_name),
            'config',
            'command.txt'
        )
        self.get_logger().info(f"Generated path for command.txt: {commands_file_path}")

        # Load commands from file
        self.commands = self.load_commands_from_file(commands_file_path)
        
        # Publisher
        self.publisher_command = self.create_publisher(String, 'command', 10)
        self.speaking_publisher = self.create_publisher(Bool, 'speaking', 10)
        self.listening_publisher = self.create_publisher(Bool, 'listening', 10)       
        
        # Subscriber
        self.subscriber_question = self.create_subscription(String, 'question_command', self.listener_callback, 10)
   
        self.initation()
        
        self.get_logger().info("CommandProcessorNode started. Waiting for words on the 'question_command' topic...")


    def initation(self) -> None:
        """
        Function that sends the message to start the mode and to be replayed. 
        """
        time.sleep(6)
        self.get_logger().info("Start mode")
        
        # Publish the initial statuses of the speaker
        self.publish_speaking_status(True, False)

        # Direct initial message
        msg = String()
        msg.data = "Modo comandos activado, dime un comando empezando por mi nombre. Recuerda hablar siempre después de la señal"
        self.publisher_command.publish(msg)


    def publish_speaking_status(self, speak_init: Bool, listen_init: Bool) -> None:
        """ 
        Post the statuses of who is talking.

        Args: 
            speak_init (Bool): Boolean to speak
            listen_init (Bool): Boolean to listen
        """
        speak = Bool()
        listen = Bool()
        speak.data = speak_init
        listen.data = listen_init
        self.speaking_publisher.publish(speak)
        self.listening_publisher.publish(listen)

        
    def load_commands_from_file(self, file_path: str) -> list[str]:
        """
        Loads a list of commands from a text file.

        Args:
            file_path (str): Absolute path to the commands file.

        Returns: 
            list[str]: List of commands read from the file, or empty list if an error occurs.
        """
        try:
            with open(file_path, 'r') as file:
                commands = [line.strip() for line in file.readlines()]
                self.get_logger().info(f"Loaded commands: {commands}")
                return commands
        except FileNotFoundError:
            self.get_logger().error(f"File not found: {file_path}. Using an empty command list.")
            return []
        except Exception as e:
            self.get_logger().error(f"Error loading commands from {file_path}: {e}")
            return []
        

    def listener_callback(self, msg: String) -> None:
        """
        Callback function that processes a spoken phrase, looks for a command, and publishes it if found.

        Args:
            msg (String): Message received on the 'question_command' topic.
        """
        speech = msg.data.lower() 
        detected_command = None

        # Check if the phrase starts with any of the keynames
        if speech.startswith(("yari", "jari", "harry", "larry", "mari", "chari", "javi")):
            for command in self.commands:
                if command in speech:
                    detected_command = command
                    break
                if not detected_command:
                    detected_command = "Dime un comando"
        else:
            detected_command = "Dime un comando"

        if detected_command:
            command_msg = String()
            command_msg.data = detected_command
            self.publisher_command.publish(command_msg)
            self.get_logger().info(f"Detected command: {detected_command}")
        else:
            self.get_logger().info(f"No commands detected in: {speech}")


def main(args=None):
    """
    Main function that starts the ROS2 node and keeps it running until interrupted.
    """
    rclpy.init(args=args) 
    command_processor_node = CommandProcessorNode()  
    
    try:
        rclpy.spin(command_processor_node) 
    except KeyboardInterrupt:
        command_processor_node.get_logger().info('Interruption detected, shutting down node...')
    finally:
        command_processor_node.destroy_node()
        rclpy.shutdown()
        

if __name__ == '__main__':
    main()
