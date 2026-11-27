import socket
import os
import argparse

class MyClient:
    def __init__(self, host, port, cache_size):
        self.host = host
        self.port = port
        self.cache_size = cache_size
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        try:
            self.client_socket.connect((self.host, self.port))
            client_addr = self.client_socket.getsockname()
            print("\n连接信息:")
            print(f"本机地址: {client_addr[0]}:{client_addr[1]}")
            print(f"服务器地址: {self.host}:{self.port}")
            welcome_msg = self.client_socket.recv(self.cache_size).decode('utf-8')
            print(f"服务器消息: {welcome_msg}")
            return True
        except Exception as e:
            print(f"连接失败: {e}")
            return False

    def begin_running(self):
        if not self.connect():
            return
        try:
            print("开始运行...")
            print("(1)输入'exit'退出 (2)输入'file:文件名'发送文件 (3)输入其他内容发送消息")
            while True:
                try:
                    message = input("请输入消息: ")
                    
                    if message.lower() == 'exit':
                        self.client_socket.send(message.encode('utf-8'))
                        print("正在断开连接...")
                        break
                    elif message.lower().startswith('file:'):
                        filename = message.split(':', 1)[1]
                        # filepath = os.path.join('client_data', filename)
                        filepath = f"client_data/{filename}"
                        if not os.path.exists(filepath):
                            print(f"错误: {filename}文件不存在")
                            continue
                        try:
                            # 发送文件传输请求
                            self.client_socket.send(message.encode('utf-8'))
                            # 发送文件内容
                            with open(filepath, 'rb') as f:
                                while True:
                                    data = f.read(self.cache_size)
                                    if not data:
                                        break
                                    self.client_socket.send(data)
                            self.client_socket.send(b'EOF')
                            response = self.client_socket.recv(self.cache_size).decode('utf-8')
                            print(f"文件发送成功, 服务器回复: {response}")
                        except Exception as e:
                            print(f"发送文件失败: {e}")
                            continue
                    else:
                        # 发送普通消息
                        self.client_socket.send(message.encode('utf-8'))
                        try:
                            response = self.client_socket.recv(self.cache_size).decode('utf-8')
                            print(f"服务器回复: {response}")
                        except Exception as e:
                            print("未收到服务器响应，连接可能已断开")
                            break
                except ConnectionResetError:
                    print("\n与服务器的连接已断开")
                    break
                except Exception as e:
                    print(f"\n发生错误: {e}")
                    break

        except KeyboardInterrupt:
            print("\n用户手动退出, 客户端关闭")
        except Exception as e:
            print(f"发生错误: {e}")
        finally:
            try:
                self.client_socket.close()
                print("客户端已关闭")
            except:
                pass

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', type=str, default='127.0.0.1', help='服务器IP地址')
    parser.add_argument('--port', type=int, default=5000, help='服务器端口')
    parser.add_argument('--cache_size', type=int, default=1024, help='接收数据时缓冲区大小')
    args = parser.parse_args()

    client = MyClient(args.host, args.port, args.cache_size)
    client.begin_running()