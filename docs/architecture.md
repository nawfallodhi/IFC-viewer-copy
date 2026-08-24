# Krafzen Architecture Documentation

## 1. System Overview

Krafzen is a hybrid AI and BIM workspace that combines cloud-based project management with local processing capabilities.

The architecture consists of:

* Krafzen web application
* Cloud backend
* Krafzen Local Agent
* Local AI runtime
* OCR processing services
* IFC/BIM processing
* Three.js BIM viewer

The intended architecture is:

```text
                    Krafzen Cloud
                         |
              -----------------------
              |                     |
          Web Frontend          Backend API
                                    |
                              Cloud Job Queue
                                    |
                              Krafzen Agent
                                    |
          ---------------------------------------------
          |                  |                        |
      AI Runtime           OCR                 BIM Processing
          |                                          |
       Ollama                                  IFC / Geometry
                                                     |
                                                BIM Viewer
                                                     |
                                                  Three.js
```

The local node allows engineering and BIM workloads to be processed on the user's workstation while maintaining integration with the cloud platform.

---

## 2. Local Krafzen Agent

The Krafzen Local Agent is a desktop-side service responsible for communicating with the Krafzen backend and coordinating local processing.

### Responsibilities

* Register the local device
* Authenticate with the backend
* Maintain a heartbeat with the cloud
* Poll for available jobs
* Execute local processing tasks
* Track job states
* Return processing results to the cloud

### Job Lifecycle

Jobs use the following states:

```text
queued
   |
   v
running
   |
   +----> completed
   |
   +----> failed
```

The agent provides the foundation for executing workloads locally while maintaining integration with the cloud platform.

### Current Status

The local agent and processing components have been implemented and can run locally.

The remaining issue is that the heartbeat and job-polling components are currently unable to establish a successful connection to the cloud backend. As a result, the complete cloud-to-local-to-cloud workflow has not yet been fully validated.

---

## 3. AI Runtime

The AI runtime provides local inference capabilities for workloads that can be executed on the user's workstation.

The intended architecture supports local models through Ollama, including:

* Qwen
* DeepSeek
* Llama

The general flow is:

```text
Krafzen Agent
      |
      v
  AI Runtime
      |
      v
   Ollama
      |
      v
 Local Model
```

This allows AI inference to be performed locally using the workstation's available compute resources.

---

## 4. OCR and Document Processing

OCR processing is designed to run locally as part of the hybrid processing architecture.

The planned processing stack includes:

* PaddleOCR
* Florence-2
* Document parsing
* Redline extraction

The processing flow is:

```text
Input Document
      |
      v
Local OCR Runtime
      |
      v
Text / Visual Extraction
      |
      v
Structured Processing Result
```

This architecture allows documents and drawings to be processed locally rather than requiring all source material to be uploaded to a remote service.

---

## 5. BIM / IFC Viewer Architecture

The BIM viewer provides interactive visualization of IFC models inside the Krafzen workspace.

The main technologies are:

* Three.js
* IFC.js
* web-ifc

The basic pipeline is:

```text
IFC File
   |
   v
web-ifc / IFC.js
   |
   v
IFC Geometry + Metadata
   |
   v
Three.js Scene
   |
   v
Interactive BIM Viewer
```

### BIM Scene

The viewer is designed to represent common BIM elements such as:

* Levels
* Walls
* Doors
* Windows
* Rooms
* Other IFC objects

### Model Navigation

The viewer supports core navigation interactions required for BIM inspection:

* Orbit
* Pan
* Zoom
* Object selection
* Hide/show objects
* Object isolation

### Metadata Inspection

Selecting an object allows its BIM information to be displayed.

Typical metadata includes:

* Object type
* Level
* Material
* Dimensions
* IFC properties

The general flow is:

```text
User selects BIM object
          |
          v
     IFC Object ID
          |
          v
   Metadata Lookup
          |
          v
    Inspector Panel
```

---

## 6. Review and Clash Visualization

The BIM viewer also acts as a visualization layer for AI and rule-based review results.

Review issues can be displayed directly inside the 3D model.

Examples include:

* Clashes
* Geometry issues
* Violations
* Warnings

A review issue can contain:

```text
Issue
 ├── Severity
 ├── Location
 ├── Description
 ├── Related Objects
 └── Suggested Fix
```

The intended workflow is:

```text
Review Result
      |
      v
Issue List
      |
      v
User selects issue
      |
      v
Viewer focuses on geometry
      |
      v
Issue details displayed
```

This connects the AI/review system with the spatial BIM interface.

---

## 7. Hybrid Cloud ↔ Local Architecture

The intended hybrid workflow is:

```text
Cloud
  |
  | Create Job
  v
Cloud Job Queue
  |
  | Poll
  v
Local Krafzen Agent
  |
  | Execute
  v
Local AI / OCR / IFC Processing
  |
  | Result
  v
Local Agent
  |
  | Sync
  v
Cloud
```

### Cloud → Local

The cloud creates and manages processing jobs.

The local agent periodically polls the backend for available work.

### Local Processing

Once a job is received, the local node executes the workload using the appropriate local service.

Examples include:

* OCR processing
* IFC processing
* Geometry processing
* AI inference
* Review processing

### Local → Cloud

After processing is complete, the agent is intended to send the job result and status back to the cloud.

### Current Synchronization Status

The local processing architecture has been validated independently.

The remaining issue is cloud connectivity for:

* Heartbeat
* Job polling
* Full result synchronization

Therefore, the complete production synchronization flow remains pending resolution of the cloud connectivity issue.

---

## 8. Security Model

The local node is designed to authenticate with the cloud backend before communicating with it.

The intended security architecture includes:

* Device registration
* Authentication
* JWT-based authorization
* Secure API communication
* Local credential/token storage

The general flow is:

```text
Local Device
     |
     | Registration / Authentication
     v
Cloud Backend
     |
     v
Device Identity / Token
     |
     v
Authenticated API Requests
```

Sensitive credentials and tokens should remain in environment configuration or secure local storage and should not be committed to source control.

---

## 9. Setup and Configuration

The local development environment consists of the main Krafzen services and their dependencies.

The project structure includes:

```text
Krafzen
├── agent/
├── ai_runtime/
├── ocr/
└── viewer/
```

### General Setup

1. Clone the repository.
2. Install the required dependencies.
3. Configure local environment variables.
4. Configure the backend/API URL.
5. Start the required services.
6. Start the local agent.
7. Start the viewer.
8. Verify local service health.
9. Test local processing functionality.

### Environment Configuration

Configuration should be stored using `.env` files or equivalent environment configuration.

Secrets, authentication tokens, and other sensitive credentials should not be committed to Git.

---

## 10. Deployment

The system consists of multiple components that can be deployed independently.

### Web Application

The frontend can be deployed using the project's configured web deployment platform.

### Local Node

The Krafzen Agent is intended to run on the user's Windows engineering workstation.

The local node requires:

* Runtime dependencies
* AI runtime dependencies where applicable
* OCR dependencies where applicable
* Access to the Krafzen backend
* Required environment variables
* Local model/runtime dependencies

### Production Considerations

Before production deployment, the following should be validated:

* Authentication
* API connectivity
* Heartbeat reliability
* Job polling
* Error recovery
* Local service startup
* Large IFC model performance
* Memory usage
* Secure credential handling

---

## 11. Testing and Validation

The following local functionality has been validated:

| Component                    | Status              |
| ---------------------------- | ------------------- |
| Local Agent Startup          | Complete            |
| Local Processing Framework   | Complete            |
| AI Runtime                   | Complete            |
| BIM / IFC Viewer             | Complete            |
| Model Navigation             | Complete            |
| BIM Metadata Inspection      | Complete            |
| Review / Clash Visualization | Complete            |
| Heartbeat → Cloud            | Blocked             |
| Job Polling → Cloud          | Blocked             |
| Cloud → Local Job Execution  | Pending             |
| Local → Cloud Result Sync    | Pending             |
| Full E2E Hybrid Flow         | Partially Validated |

The primary outstanding issue is cloud connectivity for the local agent's heartbeat and polling functionality.

---

## 12. Current Limitations and Next Steps

The main remaining infrastructure task is to establish reliable communication between the local agent and the cloud backend.

Recommended next steps:

1. Verify the configured cloud API URL.
2. Verify device registration and authentication.
3. Confirm JWT/token configuration.
4. Test network connectivity from the local workstation.
5. Verify the backend heartbeat endpoint.
6. Verify the job polling endpoint.
7. Run a cloud-created test job.
8. Confirm local execution.
9. Confirm result synchronization back to the cloud.
10. Repeat the complete workflow as an end-to-end test.

Once these steps are complete, the hybrid architecture can be validated from job creation through local processing and final result synchronization.
