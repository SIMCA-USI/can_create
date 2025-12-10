import traceback
from traceback import format_exc
import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy
from rcl_interfaces.msg import SetParametersResult
from rclpy.parameter import Parameter
from can_msgs.msg import Frame
from insia_msg.msg import CAN, CANGroup
from INSIA_control.utils.utils import decoder_can
from std_msgs.msg import Header






class CanTranslateNode(Node):
    def __init__(self):
        super().__init__('can_translate')

        # Parámetros
        self.declare_parameter("can_bus", "can0")

        self.can_bus = self.get_parameter("can_bus").value

        self.get_logger().info(f"  Bus CAN:   {self.can_bus}")

        # ------------------------
        # Suscriptor desde el nodo externo (CANGroup)
        # ------------------------
        self.create_subscription(CANGroup,'input',self.send_msgs,qos_profile=HistoryPolicy.KEEP_LAST)

        # ------------------------
        # Suscriptor desde el puente CAN (Frame)
        # ------------------------
        self.create_subscription(Frame,f"CAN/{self.can_bus}/receive",self.handle_frame,qos_profile=HistoryPolicy.KEEP_LAST)

        # ------------------------
        # Publicadores
        # ------------------------
        self.pub_to_can = self.create_publisher(Frame,f"CAN/{self.can_bus}/transmit",qos_profile=HistoryPolicy.KEEP_LAST)

        self.pub_to_ros = self.create_publisher(CAN, topic='CAN', qos_profile=HistoryPolicy.KEEP_LAST)

    # ==========================================================
    #     CANGroup → Frame → CAN/{bus}/transmit
    # ==========================================================
    def send_msgs(self, data: CANGroup):
            if len(data.can_frames) == 0:
                data.can_frames = [CAN()]
            for frame in data.can_frames:
                frame: CAN
                f = Frame(
                    header=Header(stamp=self.get_clock().now().to_msg()),
                    id=int((frame.msg_raw[2] << 8) + frame.msg_raw[3]),
                    is_extended=frame.is_extended,
                    dlc=8,
                    data=frame.msg_raw[4:-1]
                )
                self.pub_to_can.publish(f)


    def handle_frame(self, msg: Frame):
        # Convertir Frame a bytearray compatible con decoder_can
        try:
            can_id = msg.id
            data = bytes(msg.data)
            can_frame = can_id.to_bytes(4, byteorder='big')  # Dummy para 2 bytes iniciales
            can_frame += data
            can_frame += bytes([0x08])  # Final según tu protocolo
            self.decode_can(can_frame)
        except Exception as e:
            self.logger.error(f"Error al convertir Frame a bytearray: {e}")
            traceback.print_exc()

    def decode_can(self, can_frame):
        try:
            _, data_raw, cobid, specifier, index, sub_index = decoder_can(msg=can_frame, extended=self.extended)
            data = bytearray(can_frame[8:-1])  # Extraer los datos útiles

            msg = CAN(
                is_extended=self.extended,
                cobid=cobid,
                specifier=specifier,
                index=index,
                sub_index=sub_index,
                data=data,
                msg_raw=bytearray(can_frame),
                header=Header(stamp=self.get_clock().now().to_msg())
            )
            """
            self.logger.info(
                f'Decoded: COB-ID={hex(cobid)}, Index={hex(index)}, SubIndex={sub_index}, Data={list(data)}'
            )"""
            self.pub_to_ros.publish(msg)

        except Exception as e:
            self.logger.error(f'Error decodificando CAN: {e}')
            traceback.print_exc()




def main(args=None):
    rclpy.init(args=args)
    node = CanTranslateNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
