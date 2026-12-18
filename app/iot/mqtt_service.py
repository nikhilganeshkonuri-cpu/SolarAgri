"""
MQTT Architecture & ESP32 Integration Bridge for SOLAR FARM AI.
Connects to an external MQTT broker (e.g., Eclipse Mosquitto) when MQTT_ENABLED=true,
and falls back cleanly to an in-memory simulated MQTT message log when offline.
"""

from __future__ import annotations

import json
import logging
from collections import deque
from datetime import datetime, timezone
from typing import Any

import paho.mqtt.client as mqtt

from app.core.config import settings

logger = logging.getLogger("solarfarm.mqtt")


class MQTTBridge:
    def __init__(self) -> None:
        self.connected: bool = False
        self.client: mqtt.Client | None = None
        self.recent_messages: deque[dict[str, Any]] = deque(maxlen=40)

    def start(self) -> None:
        if not settings.MQTT_ENABLED:
            logger.info("MQTT_ENABLED=false; running with simulated local MQTT event bus.")
            return
        try:
            client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="solar-farm-ai-backend")

            def on_connect(_client, _userdata, _flags, reason_code, _properties=None):
                self.connected = reason_code == 0
                if self.connected:
                    client.subscribe(f"{settings.MQTT_TOPIC_PREFIX}/sensors/+/telemetry")
                    client.subscribe(f"{settings.MQTT_TOPIC_PREFIX}/robots/+/telemetry")
                    logger.info("Connected to MQTT broker at %s:%s", settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT)

            def on_disconnect(_client, _userdata, _flags, _reason_code, _properties=None):
                self.connected = False

            client.on_connect = on_connect
            client.on_disconnect = on_disconnect
            client.connect_async(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
            client.loop_start()
            self.client = client
        except Exception as exc:
            logger.warning("MQTT broker unreachable (%s); continuing in simulated MQTT mode.", exc)
            self.connected = False

    def stop(self) -> None:
        if self.client is not None:
            try:
                self.client.loop_stop()
                self.client.disconnect()
            except Exception:
                pass
            self.client = None
            self.connected = False

    def publish(self, topic: str, payload: dict[str, Any], is_simulated: bool = True) -> None:
        envelope = {
            "topic": topic,
            "payload": payload,
            "is_simulated": is_simulated,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "transport": "mqtt_broker" if self.connected else "simulated_bus",
        }
        self.recent_messages.appendleft(envelope)
        if self.client is not None and self.connected:
            try:
                self.client.publish(topic, json.dumps(payload), qos=0)
            except Exception as exc:
                logger.debug("MQTT publish error: %s", exc)

    def get_architecture_info(self) -> dict[str, Any]:
        return {
            "mqtt_enabled": settings.MQTT_ENABLED,
            "broker_connected": self.connected,
            "broker_host": settings.MQTT_BROKER_HOST,
            "broker_port": settings.MQTT_BROKER_PORT,
            "mode": "Live MQTT Broker" if self.connected else "Simulated Local MQTT Bus (ESP32-Ready)",
            "topics": {
                "sensor_telemetry": f"{settings.MQTT_TOPIC_PREFIX}/sensors/{{node_id}}/telemetry",
                "robot_telemetry": f"{settings.MQTT_TOPIC_PREFIX}/robots/{{robot_id}}/telemetry",
                "irrigation_command": f"{settings.MQTT_TOPIC_PREFIX}/irrigation/{{zone_id}}/command",
            },
            "recent_messages": list(self.recent_messages)[:12],
        }


mqtt_bridge = MQTTBridge()
