"""
File: text_and_audio_player_node.py
Author: Laura Sedano Molero

Description:
    ROS2 node that receives either text or base64-encoded audio from topics ('answer_text' or 'answer_audio'),
    stops the speech recognition temporarily by publishing to the 'stop_listen' topic, 
    then plays the converted or decoded audio using the pygame mixer. Text is converted to speech
    using Microsoft Edge TTS and saved locally before playback.
"""

# Standard modules
import base64
import tempfile
import time
import asyncio

# 3 person modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
import pygame
import edge_tts
from pydub import AudioSegment


VOICE = "es-ES-XimenaNeural"
TTS_OUTPUT_FILE = "tts_output.wav"


class TextAndAudioPlayerNode(Node):
    """
    Attributes:
        stop_listen_publisher (Publisher): Publishes a Bool to 'stop_listen' to pause external listening nodes.
        text_subscription (Subscription): Listens to 'answer_text' for incoming text to synthesize and play.
        audio_subscription (Subscription): Listens to 'answer_audio' for base64-encoded audio to decode and play.
    
    Methods:
        __init__():  Initialises the node, configures the timer, USB and necessary components.
        save_tts_audio(text): Asynchronously converts text to speech using Edge TTS and saves it as WAV.
        play_audio(file_path): Plays an audio file using pygame.
        text_callback(msg): Handles received text, stops listening, converts to speech, and plays audio.
        audio_callback(msg): Handles received audio in base64, decodes, stops listening, and plays it.
    """

    def __init__(self):
        """
        Initializes the node, audio mixer, topics, and logs node readiness.
        """
        super().__init__('text_and_audio_player')

        # Initialize pygame audio system
        pygame.mixer.init()

        #  Publisher
        self.stop_listen_publisher = self.create_publisher(Bool, 'stop_listen', 10)

        # Subscriber
        self.text_subscription = self.create_subscription(String, 'answer_text', self.text_callback, 10)
        self.audio_subscription = self.create_subscription(String, 'answer_audio', self.audio_callback, 10)

        self.get_logger().info("Text and audio playback node initiated.")

    async def save_tts_audio(self, text: str):
        """
        Converts input text to speech using Edge TTS and saves it as a WAV file.

        Args:
            text (str): Text to convert to speech.
        """
        try:
            communicate = edge_tts.Communicate(text, VOICE)
            await communicate.save("temp.mp3")

            sound = AudioSegment.from_mp3("temp.mp3")
            sound.export(TTS_OUTPUT_FILE, format="wav")
        except Exception as e:
            self.get_logger().error(f"Error converting text to speech: {str(e)}")

    def play_audio(self, file_path):
        """
        Plays an audio file using pygame mixer.

        Args:
            file_path (str): Path to the audio file to play.
        """
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        except Exception as e:
            self.get_logger().error(f"Error playing audio: {str(e)}")

    def text_callback(self, msg: String):
        """
        Callback triggered when text is received on the 'answer_text' topic.
        Stops listening temporarily, converts the text to audio, and plays it.

        Args:
            msg (String): ROS2 message containing the text.
        """
        text = msg.data
        self.get_logger().info(f"Received text: '{text}'")

        # Publish stop signal
        stop_msg = Bool()
        stop_msg.data = True
        self.stop_listen_publisher.publish(stop_msg)

        # Wait before proceeding
        time.sleep(7)

        # Convert to speech and play audio
        asyncio.run(self.save_tts_audio(text))
        self.play_audio(TTS_OUTPUT_FILE)

    def audio_callback(self, msg: String):
        """
        Callback triggered when base64-encoded audio is received on 'answer_audio'.
        Stops listening temporarily, decodes and plays the audio.

        Args:
            msg (String): ROS2 message containing base64-encoded WAV audio.
        """
        self.get_logger().info("Base64 audio received, decoding...")

        # Publish stop signal
        stop_msg = Bool()
        stop_msg.data = True
        self.stop_listen_publisher.publish(stop_msg)

        # Wait before proceeding
        time.sleep(3)

        try:
            audio_data = base64.b64decode(msg.data)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                temp_audio.write(audio_data)
                temp_audio_path = temp_audio.name

            self.play_audio(temp_audio_path)
        except Exception as e:
            self.get_logger().error(f"Error processing received audio: {str(e)}")


def main(args=None):
    """
    Main function to initialize and run the ROS2 node until interrupted.
    """
    rclpy.init(args=args)
    node = TextAndAudioPlayerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Interruption detected, shutting down node...")
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
