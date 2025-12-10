# can_create

Repositorio para crear y gestionar nodos **socket-can** en **ROS 2**, así como nodos de traducción de mensajes CAN de manera sencilla.

## Descripción

Este repositorio permite:

- Crear nodos socket-CAN fácilmente en ROS 2.
- Configurar nodos de traducción de mensajes CAN según sea necesario.
- Ajustar dinámicamente el número de líneas CAN y remappings.

## Instalación y Configuración

1. **Editar la ruta del archivo `vehicle.yaml`:**  
   Ve al archivo `launch` correspondiente y modifica la ruta al archivo `vehicle.yaml` si no se encuentra en la ruta por defecto.

2. **Configurar el número de líneas CAN:**  
   Abre el nodo `can_create` y modifica la lista de líneas CAN según tus necesidades. Puedes aumentar o disminuir el número de líneas fácilmente.

3. **Configurar nodos de traducción (opcional):**  
   - Si no necesitas la capa de traducción, elimina los nodos correspondientes del archivo `launch`.  
   - Si se necesita, ajusta los `remappings` según sea necesario para adaptarlos a tu proyecto.

## Uso

1. Lanza los nodos modificando el launch file según tu configuración:  
   ros2 launch can_create can.launch.py
