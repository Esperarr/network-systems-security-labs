#include <iostream>
#include <string>
#include <cstdlib>
#include <ctime>
#include <winsock2.h>
#include <ws2tcpip.h>
#pragma comment(lib, "ws2_32.lib")
#define SERVER_PORT 12345
#define BUFFER_SIZE 2048

// 生成16位随机ID
std::string generate_random_id() {
    const char charset[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
    std::string id;
    for (int i = 0; i < 16; ++i)
        id += charset[rand() % (sizeof(charset) - 1)];
    return id;
}

int main() {
    // 初始化 Winsock
    WSADATA wsaData;
    if (WSAStartup(MAKEWORD(2, 2), &wsaData) != 0) {
        std::cerr << "WSAStartup failed.\n";
        return 1;
    }
    srand(static_cast<unsigned int>(time(nullptr)));
    SOCKET sockfd;
    char buffer[BUFFER_SIZE];
    sockaddr_in server_addr{};
    int addr_len = sizeof(server_addr);
    // 创建 UDP socket
    sockfd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    if (sockfd == INVALID_SOCKET) {
        std::cerr << "Socket creation failed: " << WSAGetLastError() << "\n";
        WSACleanup();
        return 1;
    }
    // 设置接收超时
    DWORD timeout = 3000; // 3秒超时
    if (setsockopt(sockfd, SOL_SOCKET, SO_RCVTIMEO, (const char*)&timeout, sizeof(timeout)) < 0) {
        std::cerr << "设置超时失败\n";
    }
    // 设置服务器地址
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(SERVER_PORT);
    server_addr.sin_addr.s_addr = inet_addr("127.0.0.1"); 
    // 选择输入模式
    std::cout << "Choose input mode:\n";
    std::cout << "1. only input data part (automatically add ID and REQ)\n"; // 只输入string，程序自动添加ID和REQ
    std::cout << "2. input full message (format: ID REQ data\\n)\n"; // 输入完整消息
    int mode;
    std::cin >> mode;
    std::cin.ignore(); // 清除换行符
    std::cout << "Client started. Press Ctrl+C to exit.\n";
    while (true) {
        std::string message;
        std::string id;
        if (mode == 1) {
            // 仅输入数据部分
            std::string input;
            std::cout << "\nplease input data part:";
            std::getline(std::cin, input);
            // 处理输入中的\n转义序列
            size_t pos = 0;
            while ((pos = input.find("\\n", pos)) != std::string::npos) {
                input.replace(pos, 2, "\n");
                pos += 1;
            }
            id = generate_random_id();
            message = id + " REQ " + input + "\n";
        } else {
            // 输入完整消息
            std::cout << "\nplease input full message (format: ID REQ data\\n):";
            std::getline(std::cin, message);
            // 处理输入中的\n转义序列
            size_t pos = 0;
            while ((pos = message.find("\\n", pos)) != std::string::npos) {
                message.replace(pos, 2, "\n");
                pos += 1;
            }
            // 如果用户没有在末尾添加换行符，自动添加
            if (message.empty() || message.back() != '\n') {
                message += '\n';
            }
            size_t id_end = message.find(' ');
            if (id_end != std::string::npos) {
                id = message.substr(0, id_end);
            } else {
                id = "Unknown ID";
            }
        }
        std::cout << "sending message to server:" << message;
        // 发送数据
        sendto(sockfd, message.c_str(), static_cast<int>(message.length()), 0,
               (sockaddr*)&server_addr, addr_len);
        // 接收响应，设置超时
        int recv_len = recvfrom(sockfd, buffer, BUFFER_SIZE - 1, 0,
                                (sockaddr*)&server_addr, &addr_len);
        // 输出server响应
        if (recv_len > 0) {
            buffer[recv_len] = '\0';
            std::cout << "received from server:" << buffer << std::endl;
        } else {
            if (WSAGetLastError() == WSAETIMEDOUT) {
                std::cout << "No response from server (timeout)" << std::endl;
            } else {
                std::cerr << "Error receiving data: " << WSAGetLastError() << std::endl;
            }
        }
        
        std::cout << "------------------------------\n";
    }
    // 关闭 socket 和清理 Winsock
    closesocket(sockfd);
    WSACleanup();
    return 0;
}
