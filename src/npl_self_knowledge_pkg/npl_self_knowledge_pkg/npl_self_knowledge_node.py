"""
File: npl_self_knowledge_node.py
Author: Laura Sedano Molero

Description:
    ROS2 node that loads a local knowledge base (from a JSON file)
    and answers questions based on similarity matching using RapidFuzz.
    If no sufficiently good match is found, the question is forwarded 
    to another node to be processed via the OpenAI API.
"""

# Standard modules
import os
import json
import re

# 3rd party modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from rapidfuzz import process, fuzz
import time


class NplSelfKnowledgeNode(Node):
    """
    Attributes:
        knowledge_base (dict): Dictionary of normalized questions and answers.
        question_subscriber (Subscriber): Subscribes to the 'question_b' topic.
        response_publisher (Publisher): Publisher of answers on the 'answer_b' topic.
        response_publisher_question_ia (Publisher): Publisher to forward questions to 'question_ia'.
        similarity_threshold (int): Minimum similarity threshold to accept a match.
        speaking_publisher (Publisher): Publishes if it can speak
        listening_publisher (Publisher): Publishes if it can listen 

    Methods:
        __init__(): Initializes the node, loads the knowledge base, and sets up ROS communications.
        initation() -> None: Function for mode start
        normalize_text(text: str) -> str: Normalizes text by removing punctuation, spaces, and capital letters.
        load_knowledge_base() -> dict: Loads and normalizes the JSON file with questions/answers.
        ask_question(question_b: str) -> str: Compares the question to the base and returns the best answer.
        publish_speaking_status(self, speak_init: Bool, listen_init: Bool) -> None: Post the statuses of who is talking.
        listener_callback(msg: String) -> None: Receives questions, searches for an answer, and publishes the result.
    """

    def __init__(self):
        """
        Initializes the node, setting up subscriptions and publishers.
        """
        super().__init__('npl_self_knowledge_node')

        self.knowledge_base = self.load_knowledge_base()

        # Publisher
        self.response_publisher = self.create_publisher(String, 'answer_b', 10)
        self.response_publisher_question_ia = self.create_publisher(String, 'question_ia', 10)
        self.speaking_publisher = self.create_publisher(Bool, 'speaking', 10)
        self.listening_publisher = self.create_publisher(Bool, 'listening', 10) 

        # Subscriber
        self.question_subscriber = self.create_subscription(String, 'question_b', self.listener_callback, 10)
                                                    
        # Minimum similarity threshold to accept a response
        self.similarity_threshold = 85  

        self.initation()
 
        self.get_logger().info("Knowledge base node started.")

    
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
        msg.data = "Modo conversacion activado. Recuerda hablar siempre después de la señal"
        self.response_publisher.publish(msg)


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


    def normalize_text(self, text: str) -> str:
        """
        Normalizes the input text by converting to lowercase, removing punctuation, and trimming spaces.

        Args:
            text (str): Text to normalize.

        Returns: 
            str: Normalized text
        """
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)  
        text = text.strip()
        return text
    

    def load_knowledge_base(self) -> dict:
        """
        Loads the knowledge base from a JSON file and normalizes its keys.

        Returns:
            dict: Dictionary of questions and answers.
        """
        from ament_index_python.packages import get_package_share_directory
        package_share_directory = get_package_share_directory('npl_self_knowledge_pkg')
        file_path = os.path.join(package_share_directory, 'config', 'data.json')

        self.get_logger().info(f"Knowledge file path: {file_path}")

        try:
            with open(file_path, 'r') as f:
                knowledge_base = json.load(f)
            return {self.normalize_text(k): v for k, v in knowledge_base.items()}
        except Exception as e:
            self.get_logger().error(f"Error reading the file {file_path}: {e}")
            return {}
        

    def ask_question(self, question_b: str) -> str:
        """
        Finds the best match in the knowledge base using text similarity.

        Args:
            question_b (str): Incoming question.

        Returns: 
            str: Matched answer or forwarding message.
        """
        normalized_question = self.normalize_text(question_b)
        match = process.extractOne(
            normalized_question, 
            self.knowledge_base.keys(), 
            scorer=fuzz.ratio
        )

        if match:
            best_match = match[0]
            score = match[1]
            self.get_logger().info(f"Best match: '{best_match}' with score: {score}")
            if score >= self.similarity_threshold:
                return self.knowledge_base[best_match]

        self.get_logger().info("No sufficiently good match found.")
        msg = String()
        msg.data = question_b
        self.response_publisher_question_ia.publish(msg)
        return None
    

    def listener_callback(self, msg: String) -> None:
        """
        Callback function that processes incoming questions and publishes a response. 

        Args:
            msg (String): Message received on the 'question_b' topic.
        """
        question_b = msg.data
        self.get_logger().info(f"Received question: {question_b}")

        answer = self.ask_question(question_b)

        if answer is not None:
            response_msg = String()
            response_msg.data = answer
            self.response_publisher.publish(response_msg)
            self.get_logger().info(f"Published answer: {answer}")
        else:
            self.get_logger().info("No answer published because no good match was found.")


def main(args=None):
    """
    Main function that starts the ROS2 node and keeps it running until interrupted.
    """

    rclpy.init(args=args)
    node = NplSelfKnowledgeNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

