# CyberFlow Architecture Overview

Welcome to the internal architecture documentation for CyberFlow AI Studio.

## The Facade Pattern
CyberFlow is built using a strict modular approach. Every feature is isolated in its own `src/` subdirectory. A `Manager` class acts as the facade for each module.

For example, the API gateway does not directly query the graph database; it calls `KnowledgeGraphManager`, which handles the internal mechanics of the `KnowledgeGraphStore`.

## Communication via EventBus
Rather than tight coupling (e.g., the rendering engine directly calling the publishing engine upon completion), modules communicate asynchronously via the `EventBus`.

Example: The Renderer emits `VIDEO_RENDERED`. The Dispatcher listens for this and triggers the `PublishingManager`.

## Multi-Tenancy
All actions strictly require a `tenant_id`. Whether you are storing a prompt, extracting an entity for the graph, or saving a historical metric, tenant isolation is enforced at the lowest level of the persistence layer.
