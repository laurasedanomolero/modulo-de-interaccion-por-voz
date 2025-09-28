"""
File: guessing_game_node.py
Author: Laura Sedano Molero

Description:
    ros2 node that generates a game to guess a number that is chosen at random 
    and indicates whether it is greater or not.
"""

# Standard modules
import random
import threading
import re
import time

# 3rd party modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool

NUM_WORDS = {
    "uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5,
    "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10,
    "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15,
    "dieciséis": 16, "diecisiete": 17, "dieciocho": 18, "diecinueve": 19,
    "veinte": 20, "veintiuno": 21, "veintidós": 22, "veintitrés": 23, "veinticuatro": 24,
    "veinticinco": 25, "veintiséis": 26, "veintisiete": 27, "veintiocho": 28, "veintinueve": 29,
    "treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60, "setenta": 70,
    "ochenta": 80, "noventa": 90, "cien": 100
}

class GuessingGameNode(Node):
    """
    Attributes:
        speaking_publisher (Publisher): Publishes if it can speak
        listening_publisher (Publisher): Publishes if it can listen 
        answer_camera (Publisher): Publishes the reply to be reproduced
        speech_text (Subscriber): Subscribe to the text you hear
    """
    def __init__(self):
        """
        Initializes the node, setting up subscriptions and publishers.
        """
        super().__init__('guessing_game_node')

        # Publisher
        self.pub_answer = self.create_publisher(String, 'answer_camera', 10)
        self.pub_speaking_A = self.create_publisher(Bool, 'speaking', 10)
        self.pub_speaking_B = self.create_publisher(Bool, 'listening',
         10)

        # Subscriber
        self.subscription = self.create_subscription( String, 'speech_text', self.speech_callback, 10)

        self.game_started = False
        self.guessed_correctly = False
        self.target_number = None
        self.awaiting_restart_response = False

        self.initation()
 
        self.get_logger().info("Guessing Game...")

    

    def initation(self):
        """
        Function that sends the message to start the mode and to be replayed. 
        """
        time.sleep(6)
        self.get_logger().info("Start mode")

        # Publish the initial statuses of the speaker
        self.publish_speaking_status(True, False)

        # Direct initial message
        msg = String()
        msg.data = "Vamos a jugar a adivinar el número. Cuando digas vamos empezamos"
        self.pub_answer.publish(msg)
        

    def publish_speaking_status(self, speaking_a: Bool, speaking_b: Bool) -> None:
        """ 
        Publica los estados de quién está hablando en el juego. 

        Args: 
            speak_init (Bool): Boolean to speak
            listen_init (Bool): Boolean to listen
        """
        speak_a = Bool()
        speak_b = Bool()
        speak_a.data = speaking_a
        speak_b.data = speaking_b
        self.pub_speaking_A.publish(speak_a)
        self.pub_speaking_B.publish(speak_b)


    def text_to_number(self, text: String) -> int:
        """
        Convert the number from a letter to a whole number 

        Args:
            text (String) : Number to be converted

        Return:
            int : number in int format
        """
        text = text.replace(" y ", " ").strip().lower()

        if text in NUM_WORDS:
            return NUM_WORDS[text]

        for ten in ["treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]:
            if ten in text:
                base = NUM_WORDS[ten]
                for u in NUM_WORDS:
                    if u in text and NUM_WORDS[u] < 10 and u != ten:
                        return base + NUM_WORDS[u]
                return base
        return None


    def reset_game(self):
        """
        Re-launch or stop the programme
        """
        self.get_logger().info("Restarting the game...")
        self.game_started = True
        self.guessed_correctly = False
        self.awaiting_restart_response = False
        self.target_number = random.randint(1, 100)
        self.get_logger().info(f"New secret number: {self.target_number}")
        msg = String()
        msg.data = "Dime un número del uno al cien"
        self.pub_answer.publish(msg)

    def speech_callback(self, msg: String):
        """
        Check whether it is the intended number or not. And indicate whether it is larger or smaller.

        Args:
            msg (String): Text that has been listened to.
        """
        text = msg.data.lower()
        self.get_logger().info(f"Received speech_text: '{text}'")

        if self.awaiting_restart_response:
            if "sí" in text or "si quiero" in text or "si" in text or "si vale" in text:
                self.reset_game()
            elif "no" in text:
                msg = String()
                msg.data = "¡Gracias por jugar!"
                self.pub_answer.publish(msg)
                threading.Timer(2.0, self.shutdown_node).start()
            else:
                msg = String()
                msg.data = "¿Quieres jugar otra vez? Di sí o no."
                self.pub_answer.publish(msg)
            return

        if not self.game_started:
            if "vamos" in text:
                self.reset_game()
            return

        if self.guessed_correctly:
            return

        number = None

        match = re.search(r'\b\d+\b', text)
        if match:
            number = int(match.group())
        else:
            number = self.text_to_number(text)

        if number is not None and 1 <= number <= 109:
            response = String()
            speak_a = Bool()
            speak_b = Bool()
            speak_a.data = False
            speak_b.data = True

            if number < self.target_number:
                response.data = "Es un número mayor"
            elif number > self.target_number:
                response.data = "Es un número menor"
            else:
                response.data = "Has acertado, enhorabuena. ¿Quieres jugar otra vez?"
                self.guessed_correctly = True
                self.awaiting_restart_response = True

            self.pub_answer.publish(response)
            self.pub_speaking_A.publish(speak_a)
            self.pub_speaking_B.publish(speak_b)
        else:
            msg = String()
            msg.data = "No he entendido el número, intenta de nuevo"
            self.pub_answer.publish(msg)


    def shutdown_node(self):
        self.get_logger().info("Closing the node after the player's decision.")
        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)
    node = GuessingGameNode()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
