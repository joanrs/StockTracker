#!/bin/bash

# Activar entorno virtual
source venv/bin/activate

# Establecer variable de entorno de debug
export FLASK_DEBUG=1
export DB_TYPE=remote

# Ejecutar Flask
flask run
