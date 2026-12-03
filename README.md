# CanCreate

Repositorio para crear y gestionar nodos **socket-can** en **ROS 2**.

## Descripción

Este repositorio permite:

- Crear nodos socket-CAN fácilmente en ROS 2.

## Instalación y Configuración

1. **Editar la ruta del archivo `vehicle.yaml`:**  
   Ve al archivo `launch` correspondiente y modifica la ruta al archivo `vehicle.yaml` si no se encuentra en la ruta por defecto.

2. **Configurar el número de líneas CAN:**  
   Abre el Launch y añade tantos nodos por cada linea de can que tengas


## Uso

1. Lanza los nodos modificando el launch file según tu configuración:  
   ros2 launch CanBridge can_bridge.launch.py
