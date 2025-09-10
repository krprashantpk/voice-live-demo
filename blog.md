# Building Real-Time Voice Agents with Azure Voice Live API: A Comprehensive Guide

## Introduction

Voice-driven experiences are rapidly transforming how users interact with digital systems. Azure's Voice Live API is a cutting-edge solution for developers seeking to build scalable, low-latency, and high-quality speech-to-speech agents. In this blog, we'll explore the capabilities of the Voice Live API, its architecture, supported models, pricing, and provide technical examples to help you get started.

---

## What is the Voice Live API?

The Voice Live API is a unified interface that integrates speech recognition, generative AI, and text-to-speech functionalities. Unlike traditional solutions that require manual orchestration of multiple components, Voice Live API streamlines the workflow, reducing engineering complexity and latency.

**Key Features:**

- Broad locale coverage: 15+ locales for speech-to-text, 600+ voices across 140+ locales for text-to-speech.
- Customizable input/output: Phrase lists for input customization, custom voices for output.
- Flexible AI models: GPT-4o, GPT-4o-mini, Phi, and more.
- Advanced conversational features: Noise suppression, echo cancellation, interruption detection, end-of-turn detection.
- Avatar integration: Synchronized visual avatars for voice agents.
- **Agent Integration:** Voice Live API supports agent integration, enabling the use of pre-configured agents managed within the Azure AI Foundry portal. This allows developers to leverage built-in prompts, conversational flows, configurations and tools without needing to specify instructions directly in the session code. By using agents, you can centralize logic management and streamline updates for scalable and maintainable voice applications.

---

## Why Choose Voice Live API?

Traditional speech-to-speech systems require chaining modules like speech-to-text, intent recognition, dialog management, and text-to-speech. This increases complexity and latency. Voice Live API consolidates these into a single managed service, allowing developers to focus on building applications rather than infrastructure.

**Ideal Scenarios:**

- Contact centers (interactive voice bots)
- Automotive assistants (hands-free command execution)
- Education (voice-enabled tutors)
- Public services (citizen support agents)
- Human resources (employee support tools)

---

## API Architecture & Integration

Voice Live API is accessed via WebSocket events, making server-to-server integration straightforward. Your backend connects to the API, sends audio input, and receives audio output, avatar visuals, and action triggers with minimal latency.

### Key Package

- `azure-ai-voicelive`: The official Python SDK for Voice Live API, supporting async operations, session management, and event handling.
- `azure-identity` and `azure-core`: For secure authentication using API keys or Azure credentials.

### Connecting to the API

The `connect` method is used to establish a WebSocket connection to the Voice Live API endpoint. You provide the endpoint, credentials, model (or agentId), and connection options such as message size, heartbeat interval, and timeout.

```python
from azure.ai.voicelive.aio import connect

async with connect(
    endpoint="wss://<your-voice-live-endpoint>",
    credential=AzureKeyCredential("<your-api-key>"),
    model="gpt-4o-realtime-preview",
    connection_options={
        "max_msg_size": 10 * 1024 * 1024,
        "heartbeat": 20,
        "timeout": 20,
    },
) as connection:
    # Session and audio handling goes here
```

### Session Configuration

The session configuration (`session.update`) is a powerful object that defines the behavior of your voice agent. It includes:

- **Turn Detection**: Controls how the system detects when a user has finished speaking, using semantic VAD (Voice Activity Detection) and end-of-utterance models.
- **Input Audio Transcription**: Specifies the speech-to-text model and language.
- **Noise Reduction & Echo Cancellation**: Enables advanced audio processing for clarity.
- **Voice**: Selects the output voice, its type, and temperature for generative variation.

Example session configuration:

```json
{
  "type": "session.update",
  "session": {
    "turn_detection": {
      "type": "azure_semantic_vad",
      "threshold": 0.3,
      "prefix_padding_ms": 200,
      "silence_duration_ms": 500,
      "end_of_utterance_detection": {
        "model": "semantic_detection_v1",
        "threshold": 0.01,
        "timeout": 2
      }
    },
    "input_audio_transcription": {
      "model": "azure-speech",
      "language": "en-US"
    },
    "input_audio_noise_reduction": { "type": "azure_deep_noise_suppression" },
    "input_audio_echo_cancellation": { "type": "server_echo_cancellation" },
    "voice": {
      "name": "en-US-Ava:DragonHDLatestNeural",
      "type": "azure-standard",
      "temperature": 0.8
    }
  },
  "event_id": ""
}
```

### Sending Audio

Audio is captured from the microphone (typically using `pyaudio` or similar libraries), encoded as PCM16, and streamed to the API via the WebSocket connection. The SDK provides methods to append audio chunks to the input buffer asynchronously:

```python
await connection.input_audio_buffer.append(audio=audio_base64)
```

### Receiving Audio

The API streams back audio responses as events. You listen for `RESPONSE_AUDIO_DELTA` events and play the received audio chunks in real time:

```python
async for event in connection:
    if event.type == ServerEventType.RESPONSE_AUDIO_DELTA:
        await audio_processor.queue_audio(event.delta)
```

## Building a Voice Agent with Azure Voice Live API and Foundry Models

To build a custom voice agent using Azure Voice Live API and Foundry models, you can interact directly with generative AI models for maximum flexibility. This approach is ideal for rapid prototyping, experimentation, and scenarios where you want to control prompts and session parameters programmatically.

**Workflow Overview:**

1. Authenticate using Azure credentials or API key.
2. Establish a WebSocket connection using the SDK's `connect` method.
3. Configure the session with your chosen model, voice, and advanced audio features.
4. Stream audio from the microphone to the API and handle real-time responses.

This direct model approach gives you granular control over the agent's behavior, including custom instructions, voice selection, and session features like turn detection and noise suppression.

---

## Using Azure AI Foundry Agents with Voice Live API

For production scenarios, Azure AI Foundry Agents provide a managed, scalable way to encapsulate business logic, conversational flows, and configuration. Agents are created and managed in the Azure AI Foundry portal, allowing you to update logic and flows without changing client code.

**Workflow Overview:**

1. Create and configure your agent in the Azure AI Foundry portal.
2. Connect to the Voice Live API using the agent's ID.
3. The agent handles prompts, tools, and session configuration internally.
4. Your client streams audio and receives responses, leveraging the agent's built-in logic.

This agent-based approach is recommended for maintainable, scalable solutions where conversational logic may evolve over time or be reused across multiple applications.

---

## When to Use Each Approach

| Approach               | Best For                                    | Key Advantages                                    |
| ---------------------- | ------------------------------------------- | ------------------------------------------------- |
| Direct Model (Foundry) | Prototyping, custom logic, experimentation  | Full control, flexible prompts, rapid iteration   |
| Foundry Agent          | Production, maintainability, business logic | Centralized management, easy updates, scalability |

- **Choose direct model integration** when you need to experiment, iterate quickly, or require custom session logic.
- **Choose agent integration** for production deployments, when you want to manage logic and flows centrally, or need to support multiple use cases with minimal code changes.

For step-by-step guides and more details, see:

- [Voice live quickstart](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-quickstart?tabs=windows%2Ckeyless&pivots=ai-foundry-portal)
- [Voice live agents quickstart](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-agents-quickstart?tabs=windows%2Ckeyless&pivots=ai-foundry-portal)
