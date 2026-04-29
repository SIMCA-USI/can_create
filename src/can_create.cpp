#include <rclcpp/rclcpp.hpp>
#include <can_msgs/msg/frame.hpp>

// Librerías de Linux para SocketCAN
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <net/if.h>
#include <linux/can.h>
#include <linux/can/raw.h>
#include <unistd.h>
#include <cstring>
#include <thread>
#include <atomic>

class CanCreateNode : public rclcpp::Node
{
public:
    CanCreateNode() : Node("can_create"), socket_fd_(-1), running_(true)
    {
        // En tu Python usabas una lista, aquí por simplicidad y rendimiento 
        // usaremos un parámetro de ROS2 (por defecto "can0"). 
        // Si necesitas varios buses, es mejor lanzar varios de estos nodos.
        this->declare_parameter<std::string>("can_interface", "can0");
        std::string can_name = this->get_parameter("can_interface").as_string();

        // 1. Configurar y conectar el SocketCAN a nivel de SO
        if (!setup_can_socket(can_name)) {
            RCLCPP_ERROR(this->get_logger(), "Error crítico al abrir %s", can_name.c_str());
            return;
        }

        // 2. Publisher ROS2 -> para mensajes recibidos
        std::string pub_topic = "CAN/" + can_name + "/receive";
        publisher_ = this->create_publisher<can_msgs::msg::Frame>(pub_topic, 10);

        // 3. Subscriber ROS2 -> para enviar al bus
        std::string sub_topic = "CAN/" + can_name + "/transmit";
        subscriber_ = this->create_subscription<can_msgs::msg::Frame>(
            sub_topic, 10,
            std::bind(&CanCreateNode::send_to_can, this, std::placeholders::_1)
        );

        // 4. Hilo dedicado para lectura (¡Adiós lag del Timer!)
        receive_thread_ = std::thread(&CanCreateNode::read_from_can, this);

        RCLCPP_INFO(this->get_logger(), "Nodo CAN C++ iniciado correctamente en %s", can_name.c_str());
    }

    ~CanCreateNode()
    {
        // Limpieza al cerrar el nodo
        running_ = false;
        if (socket_fd_ >= 0) {
            close(socket_fd_);
        }
        if (receive_thread_.joinable()) {
            receive_thread_.join();
        }
    }

private:
    int socket_fd_;
    std::atomic<bool> running_;
    std::thread receive_thread_;
    rclcpp::Publisher<can_msgs::msg::Frame>::SharedPtr publisher_;
    rclcpp::Subscription<can_msgs::msg::Frame>::SharedPtr subscriber_;

    // =====================================================
    //          CONFIGURACIÓN SOCKET CAN NATIVO
    // =====================================================
    bool setup_can_socket(const std::string& interface_name)
    {
        struct sockaddr_can addr;
        struct ifreq ifr;

        socket_fd_ = socket(PF_CAN, SOCK_RAW, CAN_RAW);
        if (socket_fd_ < 0) {
            RCLCPP_ERROR(this->get_logger(), "Error creando el socket");
            return false;
        }

        strcpy(ifr.ifr_name, interface_name.c_str());
        ioctl(socket_fd_, SIOCGIFINDEX, &ifr);

        addr.can_family = AF_CAN;
        addr.can_ifindex = ifr.ifr_ifindex;

        if (bind(socket_fd_, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
            RCLCPP_ERROR(this->get_logger(), "Error haciendo bind al socket");
            close(socket_fd_);
            return false;
        }
        return true;
    }

    // =====================================================
    //    LECTURA DESDE EL BUS CAN (HILO INDEPENDIENTE)
    // =====================================================
    void read_from_can()
    {
        struct can_frame frame;
        while (running_ && rclcpp::ok()) {
            // Esta función "read" se bloquea hasta que llega un mensaje.
            // No consume CPU mientras espera, pero reacciona instantáneamente.
            int nbytes = read(socket_fd_, &frame, sizeof(struct can_frame));

            if (nbytes > 0) {
                auto msg = can_msgs::msg::Frame();
                msg.id = frame.can_id & CAN_ERR_MASK; // Filtrar flags
                msg.is_rtr = (frame.can_id & CAN_RTR_FLAG) != 0;
                msg.is_extended = (frame.can_id & CAN_EFF_FLAG) != 0;
                msg.is_error = (frame.can_id & CAN_ERR_FLAG) != 0;
                msg.dlc = frame.can_dlc;
                
                msg.data.fill(0);
                for (int i = 0; i < frame.can_dlc && i < 8; ++i) {
                    msg.data[i] = frame.data[i];
                }

                publisher_->publish(msg);
            }
        }
    }

    // =====================================================
    //            ENVÍO DESDE ROS2 -> BUS CAN
    // =====================================================
    void send_to_can(const can_msgs::msg::Frame::SharedPtr msg)
    {
        if (socket_fd_ < 0) return;

        struct can_frame frame;
        frame.can_id = msg->id;
        
        if (msg->is_extended) frame.can_id |= CAN_EFF_FLAG;
        if (msg->is_rtr) frame.can_id |= CAN_RTR_FLAG;
        
        frame.can_dlc = msg->dlc;
        std::memcpy(frame.data, msg->data.data(), msg->dlc);

        // Enviar directamente al hardware
        if (write(socket_fd_, &frame, sizeof(struct can_frame)) != sizeof(struct can_frame)) {
            RCLCPP_ERROR(this->get_logger(), "Error al enviar trama CAN");
        }
    }
};

int main(int argc, char * argv[])
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<CanCreateNode>());
    rclcpp::shutdown();
    return 0;
}