"""
File: audio_speech_node.py
Author: Laura Sedano Molero

Description:
    ROS2 node that records voice from a USB microphone, saves it to a WAV file, 
    publishes the audio as a base64 string on the topic '/speech_audio', and 
    transcribes the speech using Google's speech recognition API, publishing the 
    text on the topic '/speech_text'. It listens periodically unless stopped temporarily 
    by a message on the 'stop_listen' topic.
"""

# Standard modules
import os
import time
import base64
import wave

# 3 person modules
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
import speech_recognition as sr


class AudioSpeechNode(Node):
    """
    Attributes:
        audio_publisher (Publisher): Publisher to post the audio (in base64) to '/speech_audio'.
        text_publisher (Publisher): Publisher to post transcribed text to '/speech_text'.
        stop_listen_subscription (Subscription): Subscription to pause recording temporarily.
        recognizer (sr.Recognizer): Speech recognition object to handle transcription.
        microphone (sr.Microphone): Microphone input device.
        is_speaking (bool): Controls if system can currently capture audio.
        ready_to_listen (bool): Indicates if the node is allowed to start listening.
        audio_output_path (str): Path where recorded WAV audio is saved.
        timer: Timer that triggers `process_audio` at regular intervals.
    Methods:
        __init__(): Initialises the node, configures the timer, USB and necessary components.
        stop_listen_callback(msg): Callback to stop listening temporarily when receiving True in 'stop_listen'.
        process_audio(): Handles audio capture, saves WAV, publishes audio, and transcribes to text.
    """

    def __init__(self):
        """
        Initializes the node, configuring microphone, topics, and timers.
        """
        super().__init__('audio_speech_node')

        #  Publisher
        self.audio_publisher = self.create_publisher(String, '/speech_audio', 10)
        self.text_publisher = self.create_publisher(String, '/speech_text', 10)

        # Subscriber
        self.stop_listen_subscription = self.create_subscription(Bool, 'stop_listen', self.stop_listen_callback, 10)

        # Internal state
        self.is_speaking = True
        self.ready_to_listen = True

        # Configure recognizer and microphone
        self.recognizer = sr.Recognizer()
        mic_index = 2 
        self.microphone = sr.Microphone(device_index=mic_index)

        # Audio file output path
        self.audio_output_path = '/home/jari/Escritorio/audio.wav'

        self.get_logger().info("Audio and speech recognition node initiated.")

        # Timer to process audio every 5 seconds
        self.timer = self.create_timer(5.0, self.process_audio)

    def stop_listen_callback(self, msg: Bool):
        """
        Callback function triggered by messages on 'stop_listen' topic.
        Temporarily disables listening for 10 seconds if True is received.
        """
        if msg.data:
            self.get_logger().info("Listening paused for 10 seconds.")
            self.ready_to_listen = False
            time.sleep(10)
            self.ready_to_listen = True
            self.get_logger().info("Listening resumed.")

    def get_respeaker_index(self):
        """
        Search the ReSpeaker microphone index dynamically.
        """
        target_name = "ReSpeaker 4 Mic Array (UAC1.0)"
        for index, name in enumerate(sr.Microphone.list_microphone_names()):
            if target_name in name:
                return index
        self.get_logger().warn("ReSpeaker no encontrado. Se intentará usar otro micrófono.")
        return None

    def process_audio(self):
        """
        Main function to capture and process audio input.
        Adjusts for noise, listens to voice, saves as WAV, encodes in base64, 
        publishes audio, and performs transcription if listening conditions are met.
        """
        if not self.ready_to_listen or not self.is_speaking:
            self.get_logger().info("Waiting for conditions to listen...")
            return

        mic_index = self.get_respeaker_index()
        if mic_index is None:
            self.get_logger().warn("No valid microphone index found. Retrying later...")
            return

        try:
            with sr.Microphone(device_index=mic_index) as source:
                self.get_logger().info("Calibrating for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source)

                self.get_logger().info("Listening for speech...")
                audio = self.recognizer.listen(source)

                # Save WAV file
                with open(self.audio_output_path, "wb") as f:
                    f.write(audio.get_wav_data())
                self.get_logger().info(f"Audio saved at: {self.audio_output_path}")

                # Encode audio to base64 and publish
                with open(self.audio_output_path, "rb") as audio_file:
                    audio_base64 = base64.b64encode(audio_file.read()).decode('utf-8')
                    msg_audio = String()
                    msg_audio.data = audio_base64
                    self.audio_publisher.publish(msg_audio)
                    self.get_logger().info("Audio published on /speech_audio.")

                # Transcribe audio and publish text
                text = self.recognizer.recognize_google(audio, language='es-ES')
                msg_text = String()
                msg_text.data = text
                self.text_publisher.publish(msg_text)
                self.get_logger().info(f"Transcribed text published: {text}")

                # Prevent self-triggered reactivation
                self.is_speaking = False
                time.sleep(6)
                self.is_speaking = True

        except sr.UnknownValueError:
            self.get_logger().warn("Could not understand audio.")
        except sr.RequestError as e:
            self.get_logger().error(f"Recognition service error: {e}")
        except Exception as e:
            self.get_logger().error(f"Error processing audio: {str(e)}")



def main(args=None):
    """
    Main function to initialize the ROS2 node and keep it alive until interrupted.
    """
    rclpy.init(args=args)
    node = AudioSpeechNode()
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
