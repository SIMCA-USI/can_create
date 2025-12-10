import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy
import can
from can_msgs.msg import Frame


class CanCreateNode(Node):
    def __init__(self):
        super().__init__('can_create')

        self.buses = {}
        self.can_publishers = {}

        can_list = ['can0', 'can1'] ##### Modificar aqui el numero de lineas CAN

        for can_name in can_list:
            try:
                # -------------------------
                # Crear interfaz física CAN
                # -------------------------
                bus = can.interface.Bus(channel=can_name, bustype='socketcan')
                self.buses[can_name] = bus
                self.get_logger().info(f"Conectado a {can_name}")

            except Exception as e:
                self.get_logger().error(f"No se pudo conectar a {can_name}: {e}")
                self.buses[can_name] = None
                continue

            # --------------------------------------
            # Publisher ROS2 -> para mensajes recibidos
            # --------------------------------------
            pub = self.create_publisher(Frame, f'CAN/{can_name}/receive', qos_profile=HistoryPolicy.KEEP_LAST)
            self.can_publishers[can_name] = pub

            # --------------------------------------
            # Subscriber ROS2 -> para enviar al bus
            # --------------------------------------
            self.create_subscription(Frame, f'CAN/{can_name}/transmit', lambda msg, name=can_name: self.send_to_can(msg, name),qos_profile=HistoryPolicy.KEEP_LAST)

            # --------------------------------------
            # Timer para leer del bus CA            N
            # --------------------------------------
            self.create_timer(0.001, lambda name=can_name: self.read_from_can(name))

    # =====================================================
    #               LECTURA DESDE EL BUS CAN
    # =====================================================
    def read_from_can(self, can_name):
        bus = self.buses.get(can_name)
        if bus is None:
            return

        try:
            msg = bus.recv(timeout=0.0)
            if msg is None:
                return  # no hay mensaje

            frame = Frame()
            frame.id = msg.arbitration_id
            frame.is_rtr = msg.is_remote_frame
            frame.is_extended = msg.is_extended_id
            frame.is_error = msg.is_error_frame
            frame.dlc = msg.dlc
            frame.data = list(msg.data)

            self.can_publishers[can_name].publish(frame)

        except Exception as e:
            self.get_logger().error(f"Error leyendo {can_name}: {e}")

    # =====================================================
    #            ENVÍO DESDE ROS2 -> BUS CAN
    # =====================================================
    def send_to_can(self, msg: Frame, can_name: str):
        bus = self.buses.get(can_name)
        if bus is None:
            self.get_logger().warn(f"Bus {can_name} no disponible")
            return

        try:
            can_msg = can.Message(
                arbitration_id=msg.id,
                is_extended_id=msg.is_extended,
                is_remote_frame=msg.is_rtr,
                dlc=msg.dlc,
                data=bytes(msg.data)
            )
            bus.send(can_msg)

        except Exception as e:
            self.get_logger().error(f"Error enviando a {can_name}: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = CanCreateNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
