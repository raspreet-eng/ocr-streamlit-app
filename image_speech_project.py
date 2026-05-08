import streamlit as st
from PIL import Image
from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from msrest.authentication import CognitiveServicesCredentials
import azure.cognitiveservices.speech as speechsdk
import time

# -----------------------------------
# AZURE OCR CONFIGURATION
# -----------------------------------
ENDPOINT = "https://cv97898657.cognitiveservices.azure.com/"

API_KEY = "3rjI2tJgEjvUS9ve9DnwGTdgu0JW5B5i0u2mE8QpRzgaCPh4l1AwJQQJ99CEACYeBjFXJ3w3AAAFACOG0FxE"

# -----------------------------------
# AZURE SPEECH CONFIGURATION
# -----------------------------------
SPEECH_KEY = "2LNcNfQUrK6f0jj3eZ1ssHm1qALaeiXmn1foajdEdGGo9bxH06i5JQQJ99CEACYeBjFXJ3w3AAAYACOGrjDr"

SPEECH_REGION = "eastus"

# -----------------------------------
# CREATE OCR CLIENT
# -----------------------------------
client = ComputerVisionClient(
    ENDPOINT,
    CognitiveServicesCredentials(API_KEY)
)

# -----------------------------------
# TEXT TO SPEECH FUNCTION
# -----------------------------------
def text_to_speech(text, output_file="output_audio.wav"):

    speech_config = speechsdk.SpeechConfig(
        subscription=SPEECH_KEY,
        region=SPEECH_REGION
    )

    # Voice selection
    speech_config.speech_synthesis_voice_name = "en-IN-AaravNeural"

    # Audio output
    audio_config = speechsdk.audio.AudioOutputConfig(
        filename=output_file
    )

    # Speech synthesizer
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    # Convert text to speech
    synthesizer.speak_text_async(text).get()

# -----------------------------------
# STREAMLIT UI
# -----------------------------------
st.title("OCR Text To Speech App")

uploaded_file = st.file_uploader(
    "Upload Image",
    type=["jpg", "jpeg", "png"]
)

# -----------------------------------
# OCR + SPEECH PROCESS
# -----------------------------------
if uploaded_file is not None:

    # Display image
    image = Image.open(uploaded_file)

    st.image(
        image,
        caption="Uploaded Image",
        use_container_width=True
    )

    # Reset pointer
    uploaded_file.seek(0)

    # OCR request
    read_response = client.read_in_stream(
        uploaded_file,
        raw=True
    )

    # Get operation ID
    operation_id = read_response.headers[
        "Operation-Location"
    ].split("/")[-1]

    # Wait for OCR result
    while True:

        result = client.get_read_result(operation_id)

        if result.status not in ["notStarted", "running"]:
            break

        time.sleep(1)

    # Extract text
    all_text = []

    if result.status == "succeeded":

        for page in result.analyze_result.read_results:

            for line in page.lines:

                all_text.append(line.text)

    # Convert list to string
    final_text = " ".join(all_text)

    # Display extracted text
    st.subheader("Extracted Text")

    st.text_area(
        "",
        final_text,
        height=200
    )

    # Text to Speech
    if final_text:

        text_to_speech(final_text)

        # Read generated audio
        audio_file = open("output_audio.wav", "rb")

        audio_bytes = audio_file.read()

        # Play audio
        st.subheader("Audio Output")

        st.audio(
            audio_bytes,
            format="audio/wav"
        )