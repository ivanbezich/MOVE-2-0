# **M.O.V.E. IoT Sensor Nodes: System Architecture & Design Package**

System Architecture & Technical Design Specification for Distributed Edge Peripherals

# **1\. Executive Summary & Project Objectives**

The Model of Virtuous Evolution (M.O.V.E.) ecosystem requires distributed ambient sensing and interaction points across physical environments without inflating hardware costs or creating maintenance silos. This project establishes an architectural framework to repurpose legacy consumer mobile devices—specifically unused Android smartphones, alongside an evaluation of Single-Board Computers (Raspberry Pi)—as low-cost, bidirectional sensory endpoints.

These endpoints operate as integrated smart-assistant receivers comparable to consumer ambient interfaces (e.g., Amazon Echo, Google Nest Home). Instead of functioning inside proprietary walled gardens, they directly route real-time telemetry into the central M.O.V.E. orchestrator (Mission Control / Hermes).

## **Strategic Design Principles**

* **Zero Marginal Hardware Cost:** Utilize functional hardware inventory (discarded smartphones) featuring integrated camera arrays, high-gain microphones, multi-frequency radios, internal speakers, and lithium-ion battery backups.  
* **Low-Latency Local Edge Connectivity:** Default to uninhibited local Area Network (LAN) operations for real-time sub-second voice/video response loops, backed by secure site-to-site cryptographic overlay tunnels for remote or off-premises deployment.  
* **Absolute Privacy & Local Sovereign Control:** Eliminate reliance on vendor cloud processing pipelines. Raw visual frames and audio samples remain strictly inside the private compute boundary.  
* **Centralized Intelligence via Ultra-Thin Edge Clients:** Prevent device-level software rot and fragmentation by maintaining edge nodes purely as raw media transport bridges. Complex machine perception, wake-word detection, language synthesis, and reasoning loops are strictly handled by distributed backend compute.

# **2\. System Architecture Overview**

The M.O.V.E. sensor topology splits responsibilities across three logical planes: the Edge Node Tier, the Network & Transport Layer, and the Distributed Orchestration/Compute Tier.

```
+-----------------------------------------------------------------------+

|                           EDGE NODE TIER                              |
|   +---------------------------------------------------------------+   |
|   | Repurposed Android Device / Dedicated SBC                     |   |
|   | - Sensors: Camera (RGB/Depth), Mic Array (PCM)                |   |
|   | - Actuators: Loudspeaker (TTS Return Channel)                 |   |
|   | - Codec: Android MediaCodec Hardware Acceleration (H.264/Opus)|   |
|   | - Software Bridge: Lightweight Native WebRTC/RTSP Client      |   |
|   +---------------------------------------------------------------+   |
+-----------------------------------------------------------------------+
                                  |
                                  | Local LAN / WireGuard Encrypted Tunnel
                                  v
+-----------------------------------------------------------------------+
|                     NETWORK & TRANSPORT LAYER                         |
|   +---------------------------------------------------------------+   |
|   | - WebRTC (Bidirectional DataChannel, Opus Audio, Low-Delay VP8) |
|   | - RTSP / MediaMTX (Lightweight Unidirectional Ingestion)      |   |
|   +---------------------------------------------------------------+   |
+-----------------------------------------------------------------------+
                                  |
                                  | Demuxed Event Streams
                                  v
+-----------------------------------------------------------------------+
|           CENTRAL ORCHESTRATION & DISTRIBUTED COMPUTE TIER            |
|                                                                       |
|   +---------------------------------------------------------------+   |
|   | M.O.V.E. Hermes Mission Control (Traffic Router / Event Bus)  |   |
|   +---------------------------------------------------------------+   |
|              |                                            |           |
|              v                                            v           |
|   +-----------------------+                    +------------------+   |
|   | Local Inference Cluster|                   | Distributed Cloud|   |
|   | - Ollama (LLM/Vision) |                    | / Serverless Ops |   |
|   | - Whisper.cpp / STT   |                    | - Async Analysis |   |
|   | - Piper / Native TTS  |                    | - Offsite Archive|   |
|   +-----------------------+                    +------------------+   |
+-----------------------------------------------------------------------+
```

## **Edge Node Tier (Thin Client / Sensor Bridge)**

The edge node operates as a bare hardware bridge:

* **Hardware Capture & Egress:** Interfaces directly with native audio input (microphone arrays) and camera sensors (CMOS). Video feeds leverage native on-chip `MediaCodec` encoders (H.264/AVC or VP8), avoiding software-based encoding CPU penalties. Audio streams are captured via OpenSL ES or AAudio and mapped directly to an Opus encoder.  
* **Audio Return Execution:** Provides an active audio playback receiver endpoint mapped to the system loudspeaker, exposing an incoming stream channel for real-time Text-to-Speech (TTS) playback and acoustic feedback.  
* **Minimal Local Footprint:** Edge devices do not evaluate intent, execute complex computer vision models, or maintain historical state. This eliminates the need for updates tied to changing AI models and guarantees long-term OS stability across varying Android revisions (Android 7.0 to 14.0+).

## **Network & Transport Layer**

* **Local LAN Pipeline:** High-throughput, low-jitter transport optimized for sub-100ms packet delivery across local Wi-Fi 5/6 access points.  
* **Encrypted VPN Tunneling:** Remote nodes stationed outside the perimeter traverse kernel-level WireGuard VPN tunnels, ensuring symmetric NAT traversal, mutual authentication, and cryptographic protection over untrusted networks.  
* **Streaming Protocol Stack:**  
  * **WebRTC:** Primary bidirectional transport pipeline delivering ultra-low-latency (\<250ms) RTP streaming for interactive voice loops, speaker output, and dynamic bitrate adaptation.  
  * **RTSP (Real-Time Streaming Protocol):** Secondary ingestion pipeline using lightweight continuous H.264 delivery for background ambient surveillance and spatial occupancy tracking.

## **Central Orchestration & Distributed Compute Tier (M.O.V.E. Ecosystem)**

* **M.O.V.E. Orchestrator (Hermes Mission Control):** Serves as a high-throughput event router, connection registry, and session multiplexer. Hermes does not execute raw AI inference directly on its main event loop; it coordinates data flow between ingestion buffers and compute pools.  
* **Distributed Processing Pipeline:** Media streams demuxed by the ingest proxy are dispatched across specialized workers:  
  * **Local Compute Nodes:** Local GPU/NPU hosts running Ollama (multimodal visual-language reasoning), Whisper (Streaming Automatic Speech Recognition), and Piper/Coqui (TTS generation).  
  * **Cloud/Serverless Microservices:** Elastic workers invoked for secondary non-real-time compute, including long-term facial indexing, telemetry archiving, and deep historical analytics.  
* **Event Dispatch & Action Loop:** Synthesized intent resolves into structured automation commands (MQTT/REST) to physical environments, simultaneously streaming synthesized audio back through the node's speaker channel.

# **3\. End-to-End Workflow & Data Flow Diagrams**

## **Diagram A: System Topology & Distributed Compute Architecture**

```
+------------------+       +------------------+
| Android Node #1  |       | Android Node #2  |
|  (Living Room)   |       |  (Remote Office) |
+--------+---------+       +--------+---------+
         |                          |
   [Local Wi-Fi]            [WireGuard Tunnel]
         |                          |
         +------------+-------------+
                      |
                      v
      +-------------------------------+
      | Media Ingest / Signalling Hub |
      |   (MediaMTX / WebRTC SFU)     |
      +---------------+---------------+
                      |
                      | Raw Ingest Stream (Demuxed Audio/Video)
                      v
      +-------------------------------+
      |  M.O.V.E. Hermes Orchestrator  |
      |   (Mission Control Event Bus) |
      +-------+---------------+-------+
              |               |
     Audio / Frame Event      | Task Delegation
              |               |
              v               v
   +--------------------+   +------------------------------------+
   | Local GPU Cluster  |   | Distributed Cloud / Microservices  |
   | - STT (Whisper)    |   | - Long-term Embeddings Storage     |
   | - Ollama (LLM/VLM) |   | - Edge Node Health Telemetry       |
   | - TTS Engine       |   | - Serverless Compute Fallback      |
   +----------+---------+   +------------------------------------+
              |
              | Synthesized Audio Payload / Automation Event
              v
      +-------------------------------+
      | Return Dispatcher (Hermes)    |
      +---------------+---------------+
                      |
                      v
      +-------------------------------+
      | Android Node Return Speaker   |
      +-------------------------------+
```

## **Diagram B: Real-Time Audio/Video Event & Response Sequence**

```
Node Mic/Cam           Ingestion Gateway        Hermes Orchestrator      Distributed AI Workers     Home Automations
     |                         |                         |                         |                       |
     |--- (1) Stream Media --->|                         |                         |                       |
     |    (WebRTC / RTSP)      |--- (2) Pipeline Frame ->|                         |                       |
     |                         |         & Audio Feed    |--- (3) Dispatch Data -->|                       |
     |                         |                         |    (Frames & PCM Chunk) |                       |
     |                         |                         |                         |-- (4) Inference --+   |
     |                         |                         |                         |   - Wake Word/STT |   |
     |                         |                         |                         |   - Gesture/VLM   |   |
     |                         |                         |                         |<-- Complete ------+   |
     |                         |                         |<-- (5) Intent Match ----|                       |
     |                         |                         |    (e.g., "Lights On")  |                       |
     |                         |                         |                         |                       |
     |                         |                         |--- (6) Execute Payload ------------------------>|
     |                         |                         |                                                 |
     |                         |                         |--- (7) Generate TTS Stream -------------------->|
     |                         |<-- (8) Audio Stream ----|                                                 |
     |<-- (9) Play Audio ------|    (WebRTC Data/Audio)  |                                                 |
     |    (Speaker Output)     |                         |                                                 |
```

# **4\. Architectural & Development Alternatives Analysis**

## **Alternative 1: Commercial/Open-Source Off-the-Shelf Apps**

* **Implementation:** Deploy third-party Android APKs (e.g., IP Webcam, Home Assistant Companion App) directly to target devices.  
* **Advantages:** Zero initial client-side code required; immediate RTSP or WebRTC outputs.  
* **Disadvantages:** Inconsistent API surfaces, proprietary telemetry, unwanted background resource consumption, poor remote lifecycle management, and a lack of integrated return-channel speaker multiplexing built for conversational turn-taking.

## **Alternative 2: Thick Edge Node Architecture (On-Device Inference)**

* **Implementation:** Deploy complex Android applications bundling on-device TensorFlow Lite, MediaPipe, and local wake-word neural networks.  
* **Advantages:** Reduces continuous network streaming bandwidth; edge triggers only stream on detected events.  
* **Disadvantages:** Extreme battery wear and high thermal throttling on older devices; high maintenance burden supporting varying NPU/GPU drivers across legacy Android releases; model updates require device-by-device app redeployments.

## **Alternative 3: Thin Bridge Node \+ Centralized M.O.V.E. Orchestration (Selected)**

* **Implementation:** A purpose-built, bare-metal Android bridge written in native Kotlin utilizing `android.hardware.camera2` and `MediaCodec`. Streams raw H.264/Opus payloads to central ingress hubs via WebRTC or RTSP. Return audio is written straight to `AudioTrack`.  
* **Advantages:** Fully decouples inference lifecycles from physical endpoints. The edge client remains stable, lightweight, and cool, while AI models scale dynamically on backend compute nodes (Ollama/Whisper).  
* **Disadvantages:** Requires reliable local networking and upfront implementation of the lightweight connector app.

| Architecture Option | Development Complexity | Edge Node Thermals & Wear | Inference Upgradability | Network Load | Ecosystem Flexibility |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **1\. COTS Ecosystem (IP Webcam / HA)** | Minimal (Config only) | Moderate to High | Low (App Dependent) | Moderate | Constrained |
| **2\. Thick Edge (On-Device TFLite)** | High (Per-device tuning) | Very High (Thermal stress) | Difficult (Redeploy app) | Minimal | Moderate |
| **3\. Thin Bridge \+ M.O.V.E. (Selected)** | Moderate (One-time client) | Very Low (Hardware codecs) | Instant (Backend updates) | Moderate | Maximum |

# **5\. Hardware Platform Comparison: Android Phones vs. Raspberry Pi**

| Evaluation Criteria | Repurposed Android Smartphones | Raspberry Pi (Model 4B / 5\) |
| :---- | :---- | :---- |
| **Marginal Hardware Cost** | **\$0.00** (Harvested existing inventory) | **\$70.00 – \$130.00+** (Base board, camera, mic array, power) |
| **Visual Capture (Camera)** | Integrated (5MP–48MP auto-focus, dynamic exposure) | Requires external CSI ribbon module or USB UVC camera |
| **Audio Capture (Microphone)** | Integrated multi-mic arrays with hardware noise filters | Requires external USB microphone array or I2S HAT |
| **Audio Egress (Speaker)** | Built-in speaker | Requires external 3.5mm/USB speaker or amplifier HAT |
| **Power Fault Resilience** | Integrated Lithium-Ion battery serves as native UPS | Unprotected; requires dedicated external UPS board |
| **Network Interfaces** | Integrated 802.11ac/ax Wi-Fi, Bluetooth 5.x, Cellular | Integrated Wi-Fi/Gigabit Ethernet |
| **Hardware Codec Engines** | Hardened MediaCodec blocks (H.264, VP8/VP9, HEVC) | Broadcom VPU hardware encoders (varies by board/OS) |
| **Physical I/O (GPIO Expansion)** | Highly limited (USB-OTG only) | Extensive (40-pin GPIO, I2C, SPI, UART) |
| **Software Bridge Layer** | Ultra-thin native Android WebRTC/RTSP app | Python/C++ pipeline (GStreamer, aiortc, MediaMTX) |

## **Platform Verdict**

Repurposed Android smartphones are the primary hardware platform for the M.O.V.E. sensor tier. They provide integrated optics, audio I/O, battery resilience, and hardware acceleration at zero marginal cost.

Raspberry Pi SBCs remain a viable secondary path for specialized environments requiring direct GPIO-driven physical actuators, relay controls, or industrial sensor integration.

# **6\. Recommended Open-Source Stack & Implementation Roadmap**

## **Software Stack Selection**

* **Streaming & Media Ingestion:**  
  * *Android Client:* Native Android WebRTC SDK (`org.webrtc`) and RootEncoder for RTSP/RTMP fallback.  
  * *Ingress Hub:* MediaMTX (formerly rtsp-simple-server) or Pion WebRTC for multi-protocol ingest and transport to compute clusters.  
* **Networking Layer:**  
  * WireGuard (via official Android WireGuard tunnel service) for secure node routing outside primary LAN boundaries.  
* **Development & Acceleration:**  
  * Modern Android Jetpack tooling combined with native `MediaCodec` surfaces to guarantee sub-5% CPU utilization during high-framerate capture.

## **Phased Implementation Roadmap**

### **Phase 1: Ingestion Proof of Concept**

* Construct minimal Android bridge app delivering raw camera frames via H.264 hardware encoding over RTSP/WebRTC.  
* Verify baseline stream ingestion into MediaMTX and Hermes orchestrator with end-to-end latency below 200ms across local Wi-Fi.

### **Phase 2: Full-Duplex Audio & Inference Integration**

* Implement continuous Opus audio streaming alongside the video pipeline.  
* Wire the edge node loudspeaker to incoming WebRTC audio tracks to establish the TTS return channel.  
* Route real-time audio streams into an ingestion consumer feeding a local Whisper STT instance and an Ollama inference container.

### **Phase 3: Multi-Node Deployment & Secure Expansion**

* Deploy client APK across secondary and tertiary Android test devices with unique node identifier bindings.  
* Provision automated WireGuard tunnels for off-site edge endpoints.  
* Finalize orchestration routing inside Hermes to steer dynamic audio playback specifically back to the triggering edge node.

