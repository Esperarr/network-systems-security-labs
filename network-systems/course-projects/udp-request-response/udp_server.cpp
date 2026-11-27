#include <winsock2.h>
#include <ws2tcpip.h>
#include <iostream>
#include <string>
#include <cstdlib>
#include <ctime>
#include <cctype>
#pragma comment(lib, "ws2_32.lib")
#define SERVER_PORT 12345
#define BUFFER_SIZE 1024

// 检查字符串是否为可打印字符
bool is_printable_string(const std::string& str) {
    for (char c : str)
        if (!isprint(static_cast<unsigned char>(c))) return false;
    return true;
}
// 反转字符串
std::string reverse(const std::string& str) {
    return std::string(str.rbegin(), str.rend());
}
int main() {
    // 初始化
    WSADATA wsaData;
    if (WSAStartup(MAKEWORD(2, 2), &wsaData) != 0) {
        std::cerr << "WSAStartup failed\n";
        return 1;
    }
    SOCKET sockfd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    if (sockfd == INVALID_SOCKET) {
        std::cerr << "Socket creation failed\n";
        WSACleanup();
        return 1;
    }
    sockaddr_in server_addr{}, client_addr{};
    int addr_len = sizeof(client_addr);
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(SERVER_PORT);
    server_addr.sin_addr.s_addr = INADDR_ANY;
    // 绑定 socket
    if (bind(sockfd, (sockaddr*)&server_addr, sizeof(server_addr)) == SOCKET_ERROR) {
        std::cerr << "Bind failed\n";
        closesocket(sockfd);
        WSACleanup();
        return 1;
    }
    std::cout << "Server is running on port " << SERVER_PORT << "...\n";
    char buffer[BUFFER_SIZE];
    while (true) {
        int recv_len = recvfrom(sockfd, buffer, BUFFER_SIZE - 1, 0,
                                (sockaddr*)&client_addr, &addr_len);
        if (recv_len <= 0) continue;
        buffer[recv_len] = '\0';
        std::string msg(buffer);
        // 打印接收到的消息（十六进制）用于调试
        std::cout << "Received message (" << recv_len << " bytes): ";
        for (int i = 0; i < recv_len; i++) {
            printf("%02X ", (unsigned char)buffer[i]);
        }
        std::cout << std::endl;
        // 检查消息格式
        size_t id_end = msg.find(' ');
        size_t req_pos = msg.find("REQ ");
        size_t last_newline = msg.find('\n');
        // 检查基本格式是否正确
        if (id_end == std::string::npos || req_pos == std::string::npos || last_newline == std::string::npos) {
            std::cout << "unknown format, no response\n";
            continue;  // 不回应
        }
        // 检查ID长度是否为16
        std::string id = msg.substr(0, id_end);
        if (id.length() != 16) {
            std::cout << "ID length is not 16, no response\n";
            continue;  // 不回应
        }
        // 检查数据部分是否包含空字符或其他特殊字符
        bool has_null = false;
        bool has_backslash = false;
        // 检查原始缓冲区中的数据部分
        int data_start = req_pos + 4;
        for (int i = data_start; i < last_newline && i < recv_len; i++) {
            if (buffer[i] == '\0') {
                has_null = true;
                break;
            }
            // 检查是否包含转义序列
            if (buffer[i] == '\\' && i + 1 < recv_len) {
                has_backslash = true;
                if (buffer[i + 1] == '0') {
                    has_null = true;
                    break;
                }
            }
        }
        // 提取数据
        std::string data = msg.substr(req_pos + 4, last_newline - (req_pos + 4));
        // 检查数据是否符合要求
        if (data.size() > 512 || !is_printable_string(data) || has_null || has_backslash) {
            // 对于错误的情况，返回错误响应
            std::string response = id + " RSP 1 \"错误信息\"\n";
            std::cout << "Sending error response: " << response;
            sendto(sockfd, response.c_str(), response.length(), 0,
                   (sockaddr*)&client_addr, addr_len);
        } else {
            // 对于符合格式的消息，返回正常响应
            std::string reversed = reverse(data);
            std::string response = id + " RSP 0 " + reversed + "\n";
            std::cout << "Sending normal response: " << response;
            sendto(sockfd, response.c_str(), response.length(), 0,
                   (sockaddr*)&client_addr, addr_len);
        }
    }
    // 关闭 socket 和清理 Winsock
    closesocket(sockfd);
    WSACleanup();
    return 0;
}
