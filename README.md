# 🌐 Laboratorio IIoT LoRaWAN con ChirpStack v4

[![Docker](https://img.shields.io/badge/Docker-Compatible-blue?logo=docker)](https://www.docker.com/)
[![ChirpStack](https://img.shields.io/badge/ChirpStack-v4-orange?logo=lora)](https://www.chirpstack.io/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Metrics-E6522C?logo=prometheus)](https://prometheus.io/)
[![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800?logo=grafana)](https://grafana.com/)

Este repositorio contiene un entorno de red LoRaWAN completo, local y contenerizado (mediante Docker Compose). Está diseñado para pruebas, simulaciones y observabilidad de tráfico IoT utilizando el stack moderno de **ChirpStack v4**. Ideal para estudiantes, investigadores y desarrolladores de soluciones IIoT (Industrial IoT).

## 📋 Requisitos Previos

Antes de clonar este repositorio, asegúrate de tener instalado:
- [Docker](https://docs.docker.com/get-docker/) y [Docker Compose](https://docs.docker.com/compose/install/)
- Python 3.x (solo si deseas usar el script emulador de tráfico)
- Git

## 🏗️ Arquitectura del Sistema

El flujo de datos sigue el estándar LoRaWAN, desde la recepción física (o emulada) en el Gateway hasta el Network Server y su posterior monitoreo.

```mermaid
graph TD
    %% Entidades Externas
    Nodos[Nodos LoRaWAN / Sensores] -. RF .-> GW[Gateway Físico]
    Sim[simulador_gateway.py] -. UDP 1700 .-> GB

    %% Componentes Core
    subgraph "Docker Compose Network (iot-network)"
        GB[ChirpStack Gateway Bridge]
        MQ[Eclipse Mosquitto MQTT]
        CS[ChirpStack v4 Network Server]
        
        %% Bases de datos
        PG[(PostgreSQL)]
        RD[(Redis)]
        
        %% Observabilidad
        PROM[Prometheus]
        GRAF[Grafana]
    end

    %% Conexiones
    GW -. UDP 1700 .-> GB
    GB -- Publica Eventos (JSON) --> MQ
    MQ -- Suscrito a eu868/gateway/... --> CS
    
    CS --> PG
    CS --> RD
    
    PROM -- Scrape (puerto 8090) --> CS
    GRAF -- Lee Métricas --> PROM
```

## 📦 Componentes Desplegados

1. **ChirpStack v4:** El cerebro de la red. En la v4 unifica las funciones de Application Server y Network Server. Expone una interfaz web en el puerto `8080`.
2. **ChirpStack Gateway Bridge:** Escucha paquetes en el protocolo Semtech UDP (puerto `1700`) provenientes de los gateways y los traduce a cargas útiles JSON sobre MQTT.
3. **Eclipse Mosquitto:** Broker MQTT (puerto `1883`) que actúa como bus de mensajes entre el Gateway Bridge y ChirpStack.
4. **PostgreSQL 14 & Redis 7:** Motores de persistencia y caché para ChirpStack.
5. **Prometheus & Grafana:** Stack de observabilidad. Prometheus recolecta métricas expuestas por ChirpStack (puerto `8090`) y Grafana (puerto `3000`) las visualiza.

## Desafíos Resueltos en la Configuración

Durante el desarrollo de este laboratorio se aplicaron las siguientes correcciones críticas:
* **Compatibilidad de Rutas:** Se corrigieron los comandos `-c` en los contenedores para apuntar directamente a los archivos `.toml` y no a directorios.
* **Manejo de Regiones (v4):** Se añadió el archivo `region_eu868.toml`. Sin este archivo, ChirpStack v4 no sabe a qué broker suscribirse para escuchar a los gateways de la región, lo que causaba que el tráfico se ignorara silenciosamente.
* **Simulador Obsoleto:** Se eliminó la dependencia a la imagen `fogguru/chirpstack-simulator` porque fue diseñada exclusivamente para la API de ChirpStack v3 (que usaba Service Profiles, los cuales no existen en v4).
* **Migraciones de Base de Datos:** Se habilitaron manualmente las extensiones `pg_trgm` y `hstore` en PostgreSQL para permitir que ChirpStack cree correctamente sus tablas y el usuario administrador inicial.

## 🚀 Cómo Usar el Entorno

### 1. Iniciar o Detener la Infraestructura
Para encender el laboratorio en segundo plano:
```bash
docker compose up -d
```
Esto levantará los 7 contenedores. Puedes verificar su estado con `docker compose ps`.

Para detener la infraestructura sin perder los datos (los volúmenes se conservan):
```bash
docker compose down
```

### 2. Acceso a las Interfaces
* **ChirpStack UI:** [http://localhost:8080](http://localhost:8080) (Usuario: `admin` | Contraseña: `admin`)
* **Grafana UI:** [http://localhost:3000](http://localhost:3000) (Usuario: `admin` | Contraseña: `admin`)

### 3. Probar el Entorno (Emulación de Gateway)
Dado que el simulador oficial no es compatible con v4, se provee un script en Python (`simulador_gateway.py`) que actúa como un Gateway físico inyectando tráfico Semtech UDP directamente al Gateway Bridge.

1. Inicia el emulador:
   ```bash
   python3 simulador_gateway.py
   ```
2. Entra a ChirpStack y crea un nuevo Gateway con el ID: `aabbccddeeff0000`.
3. Verás que el gateway aparece instantáneamente como **Online** y sus gráficas de paquetes recibidos (Rx) y transmitidos (Tx) empezarán a poblarse gracias a los datos aleatorios generados por el script.

## 📁 Estructura del Repositorio
```text
├── docker-compose.yml        # Orquestación de los 7 contenedores
├── simulador_gateway.py      # Emulador de tráfico Semtech UDP en Python
└── configuration/            # Archivos de configuración (.toml, .yml, .conf)
    ├── chirpstack/           # Configuración del Network Server (y region_eu868)
    ├── chirpstack-gateway-bridge/
    ├── mosquitto/
    └── prometheus/
```

## 🤝 Contribuciones
¡Las contribuciones, problemas (issues) y solicitudes de extracción (pull requests) son bienvenidas! Siéntete libre de revisar la pestaña de issues.

## 📄 Licencia
Este proyecto es de código abierto y está disponible bajo la licencia [MIT](LICENSE).
